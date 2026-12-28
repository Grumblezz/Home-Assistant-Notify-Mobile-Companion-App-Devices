"""Preview notification data and check which inputs the blueprint rejects.

The runner reads examples from YAML, asks Home Assistant's template engine
what it would send, and compares the answer to what each example expects.
It does not connect to a server or send notifications.
"""

import argparse
import asyncio
import json
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import yaml
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import TemplateError
from homeassistant.helpers.config_validation import SCRIPT_SCHEMA
from homeassistant.helpers.selector import NumberSelector
from homeassistant.helpers.template import Template
from homeassistant.util.yaml import load_yaml_dict

ROOT = Path(__file__).resolve().parents[1]


def walk(node: Any) -> Iterator[dict[str, Any]]:
    """Yield the mappings inside a tree of YAML values in document order.

    :param node: A parsed YAML value, such as a script step or sequence.
    :type node: Any
    :return: An iterator over the mappings in the tree.
    :rtype: Iterator[dict[str, Any]]

    Example:
        >>> list(walk([{"action": "notify.example"}]))
        [{'action': 'notify.example'}]
    """
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk(value)


def check_case(
    payload: Template, guards: list[tuple[Template, str]], case: Any
) -> None:
    """Check one example against the blueprint's guards or outgoing payload.

    :param payload: The template that builds the ordinary notification payload.
    :type payload: Template
    :param guards: Error conditions paired with the message each one produces.
    :type guards: list[tuple[Template, str]]
    :param case: One YAML example with inputs and an expected result.
    :type case: Any
    :return: None
    :rtype: None
    :raises ValueError: If the example is malformed or the result differs.
    :raises TemplateError: If Home Assistant cannot render a template.

    Example:
        With a score guard that rejects ``1.1`` with ``"Out of range"``,
        ``check_case(payload, guards, {"variables": {"data_relevance_score": 1.1},
        "expected_errors": ["Out of range"]})`` returns ``None``.
    """
    if not isinstance(case, dict) or not isinstance(case.get("variables"), dict):
        raise ValueError("case must have a variables mapping")
    if set(case) - {"name", "variables", "expected_payload", "expected_errors"}:
        raise ValueError("unknown case key")
    if ("expected_payload" in case) == ("expected_errors" in case):
        raise ValueError("specify exactly one of expected_payload and expected_errors")

    variables = case["variables"]
    errors = [
        message for condition, message in guards if condition.async_render(variables)
    ]
    if "expected_errors" in case:
        expected = case["expected_errors"]
        if (
            not isinstance(expected, list)
            or not expected
            or not all(isinstance(message, str) for message in expected)
        ):
            raise ValueError("expected_errors must be a non-empty list of strings")
        if sorted(errors) != sorted(expected):
            raise ValueError(f"expected errors {expected!r}, got {errors!r}")
        return
    if errors:
        raise ValueError(f"unexpected validation errors: {errors!r}")
    expected = case["expected_payload"]
    if not isinstance(expected, dict) or not isinstance(expected.get("data"), dict):
        raise ValueError("expected_payload must contain a nested data mapping")
    actual = payload.async_render(variables)
    # JSON comparison distinguishes booleans, integers, floats, and strings.
    if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError(f"expected {expected!r}, got {actual!r}")


def _load_templates(
    blueprint_path: Path, hass: HomeAssistant
) -> tuple[Template, list[tuple[Template, str]]]:
    blueprint = load_yaml_dict(blueprint_path)
    sequence = blueprint["sequence"]
    SCRIPT_SCHEMA(sequence)
    for field in blueprint["fields"].values():
        if "number" in field.get("selector", {}):
            NumberSelector(field["selector"]["number"])

    # The first payload is the base notification; the later one adapts it for the car.
    source = next(
        (node["servicedata"] for node in walk(sequence) if "servicedata" in node), None
    )
    if source is None:
        raise ValueError("blueprint is missing the notification payload template")
    payload = Template(source, hass)
    [validation] = [
        node["parallel"]
        for node in sequence
        if node.get("alias") == "Validate notification inputs"
    ]
    guards = []
    for branch in validation:
        for action in branch["sequence"]:
            [condition] = action["if"]
            [stop] = action["then"]
            if condition["condition"] != "template" or stop["error"] is not True:
                raise ValueError("unsupported notification input guard")
            guards.append((Template(condition["value_template"], hass), stop["stop"]))
    return payload, guards


async def run(blueprint_path: Path, case_paths: list[Path], config_dir: str) -> int:
    """Load the blueprint and report pass or fail for each YAML example.

    :param blueprint_path: The blueprint to check.
    :type blueprint_path: Path
    :param case_paths: One or more YAML files containing test cases.
    :type case_paths: list[Path]
    :param config_dir: An isolated directory for the local template engine.
    :type config_dir: str
    :return: Zero when all cases pass, otherwise one.
    :rtype: int
    :raises FileNotFoundError: If the blueprint is missing.
    :raises HomeAssistantError: If Home Assistant cannot load the blueprint YAML.
    :raises ValueError: If the blueprint's validation or payload layout is unsupported.
    :raises voluptuous.Invalid: If Home Assistant rejects the script or selector schema.

    Example:
        ``await run(Path("notify_devices.yaml"), [Path("cases.yaml")], config_dir)``
        returns ``0`` if all examples match.
    """
    payload, guards = _load_templates(blueprint_path, HomeAssistant(config_dir))
    passed = failed = 0
    for path in case_paths:
        try:
            cases = yaml.safe_load(path.read_text(encoding="utf-8"))
            if not isinstance(cases, list) or not cases:
                raise ValueError("expected a non-empty YAML list of cases")
        except (OSError, ValueError, yaml.YAMLError) as exc:
            print(f"FAIL {path}: {exc}")
            failed += 1
            continue
        for index, case in enumerate(cases, start=1):
            name = case.get("name", index) if isinstance(case, dict) else index
            try:
                check_case(payload, guards, case)
            except (TemplateError, ValueError) as exc:
                print(f"FAIL {path}: {name}: {exc}")
                failed += 1
            else:
                print(f"PASS {path}: {name}")
                passed += 1
    print(f"{passed} passed, {failed} failed")
    return int(failed != 0)


def main() -> int:
    """
    Read command-line arguments and run the checks in a temporary directory.

    :return: Zero when all cases pass, otherwise one.
    :raises SystemExit: If argument parsing handles help or rejects the arguments.
    :raises OSError: If the temporary directory cannot be created or the blueprint cannot be read.
    :rtype: int

    Example:
        >>> uv run --locked python tools/check_notification_payloads.py cases.yaml
        Prints the results and exits with status ``0`` if all cases pass.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="+", type=Path, help="YAML case file(s)")
    parser.add_argument("--blueprint", type=Path, default=ROOT / "notify_devices.yaml")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="notify-payload-check-") as config_dir:
        return asyncio.run(run(args.blueprint, args.cases, config_dir))


if __name__ == "__main__":
    raise SystemExit(main())
