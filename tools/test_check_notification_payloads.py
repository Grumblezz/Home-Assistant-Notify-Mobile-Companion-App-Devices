"""Verify that the payload checker accepts passing files and reports failures."""

import asyncio
import sys
from pathlib import Path

import pytest
import yaml
from homeassistant.util.yaml import load_yaml_dict

from check_notification_payloads import ROOT, main, run

CASES = Path(__file__).with_name("notification-cases")


def test_core_fields_are_first_and_message_is_required() -> None:
    """Keep the primary notification content at the start of the script editor."""
    blueprint = load_yaml_dict(ROOT / "notify_devices.yaml")
    fields = blueprint["fields"]
    field_names = list(fields)

    assert field_names[:3] == ["notify_message", "notify_title", "data_subtitle"]
    assert field_names.index("notify_message") < field_names.index("notify_devices")
    assert fields["notify_message"]["required"] is True


def test_person_targeting_field_and_merge_logic() -> None:
    """Keep person targeting backward-compatible and deduplicate recipients."""
    blueprint = load_yaml_dict(ROOT / "notify_devices.yaml")
    people = blueprint["fields"]["notify_people"]
    assert people["selector"] == {
        "entity": {"multiple": True, "filter": {"domain": "person"}}
    }

    sequence = (ROOT / "notify_devices.yaml").read_text(encoding="utf-8")
    assert "notify_people is defined and notify_people is list" in sequence
    assert "person_mobile_app_devices: >-" in sequence
    assert "for person in states.person|map(attribute='entity_id')|list" in sequence
    assert "'person': person" in sequence
    assert "'device_id': did" in sequence
    assert "'mobile_app_entity': dt" in sequence
    assert "'service': service" in sequence
    assert "'devices': ns_supported_devices.devices" in sequence
    assert "ns_supported_devices.devices|map(attribute='device_id')|list" in sequence
    assert (
        'notify.mobile_app_\'~(service_entity|replace("device_tracker.",""))'
        in sequence
    )
    assert "people_with_mobile_app_devices: >-" in sequence
    assert "excluded_devices: >-" in sequence
    assert "devices_in_selected_zone: >-" in sequence
    assert "state_attr(z,'persons')|default([], true)" in sequence
    assert "'zone': z" in sequence
    assert "'devices': ns_zone_members.device_id|unique|list" in sequence
    assert "zone_devices['devices']" in sequence
    assert "{{ns_people.people|unique|list}}" in sequence
    assert "all_devices|reject('in',excluded_devices)|list" in sequence
    assert "person_devices['devices']" in sequence
    assert "person_devices['devices']|map(attribute='device_id')|list" in sequence
    assert "person_devices['person'] in notify_people" in sequence
    assert (
        "(notify_devices|select('in',mobile_app_devices)|list+"
        "ns_person_devices.device_id)|unique|list" in sequence
    )


def test_visual_cases(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Run the real payload and invalid-input examples together.

    :param tmp_path: Isolated Home Assistant configuration directory.
    :type tmp_path: Path
    :param capsys: Captures the runner's output.
    :type capsys: CaptureFixture[str]
    :return: None
    :rtype: None
    """
    status = asyncio.run(
        run(
            ROOT / "notify_devices.yaml",
            [
                CASES / "ios-visual-payloads.yaml",
                CASES / "ios-visual-validation.yaml",
                CASES / "attachments.yaml",
                CASES / "ios-shortcuts.yaml",
                CASES / "raw-payload.yaml",
                CASES / "android-progress.yaml",
            ],
            str(tmp_path),
        )
    )
    assert status == 0
    assert "0 failed" in capsys.readouterr().out


def test_wrong_expectation(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Verify that a mismatched expectation fails a single-file run.

    :param tmp_path: Isolated configuration and test fixture directory.
    :type tmp_path: Path
    :param capsys: Captures the runner's output.
    :type capsys: CaptureFixture[str]
    :return: None
    :rtype: None
    """
    case = tmp_path / "wrong.yaml"
    case.write_text(
        "- name: wrong expected error\n"
        "  variables: {data_relevance_score: 1.1}\n"
        "  expected_errors: [wrong error]\n",
        encoding="utf-8",
    )

    assert asyncio.run(run(ROOT / "notify_devices.yaml", [case], str(tmp_path))) == 1
    assert "wrong expected error" in capsys.readouterr().out


@pytest.mark.parametrize(
    ("case_data", "diagnostic"),
    [
        ({"variables": []}, "case must have a variables mapping"),
        (
            {"variables": {}, "expected_erors": ["typo"]},
            "unknown case key",
        ),
        (
            {"variables": {}, "expected_errors": ["error"], "expected_payload": {}},
            "specify exactly one of expected_payload and expected_errors",
        ),
        (
            {"variables": {}, "expected_errors": ["error", 42]},
            "expected_errors must be a non-empty list of strings",
        ),
        (
            {
                "variables": {"data_relevance_score": 1.1},
                "expected_payload": {"data": {}},
            },
            "unexpected validation errors",
        ),
        (
            {"variables": {}, "expected_payload": {"data": []}},
            "expected_payload must contain a nested data mapping",
        ),
        (
            {
                "variables": {
                    "manufacturer": "Apple",
                    "notify_message": "Not live",
                    "data_tag": "not_live",
                    "data_live_update": False,
                },
                "expected_payload": {
                    "message": "Not live",
                    "data": {"tag": "not_live", "live_update": 0},
                },
            },
            "'live_update': False",
        ),
    ],
)
def test_invalid_case(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    case_data: dict[str, object],
    diagnostic: str,
) -> None:
    """Report a bad case by name and return a failure status.

    :param tmp_path: Directory for the temporary case and Home Assistant configuration.
    :type tmp_path: Path
    :param capsys: Captures the runner's output.
    :type capsys: pytest.CaptureFixture[str]
    :param case_data: An invalid example or one with an incorrect expectation.
    :type case_data: dict[str, object]
    :param diagnostic: Text expected in the failure report.
    :type diagnostic: str
    :return: None
    :rtype: None

    Example:
        A numeric expectation for a Boolean payload fails even if the
        values compare equal in Python.
    """
    path = tmp_path / "bad-case.yaml"
    path.write_text(
        yaml.safe_dump([{"name": "bad case", **case_data}]), encoding="utf-8"
    )

    assert asyncio.run(run(ROOT / "notify_devices.yaml", [path], str(tmp_path))) == 1
    output = capsys.readouterr().out
    assert f"FAIL {path}: bad case:" in output
    assert diagnostic in output


def test_cli_continues_after_bad_files(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Report bad files but still check subsequent files in the same CLI run.

    :param tmp_path: Directory for the temporary case files.
    :type tmp_path: Path
    :param capsys: Captures the command's output.
    :type capsys: pytest.CaptureFixture[str]
    :param monkeypatch: Supplies command-line arguments and restores them after the test.
    :type monkeypatch: pytest.MonkeyPatch
    :return: None
    :rtype: None

    Example:
        An empty file followed by a valid file reports both results
        and returns status ``1``.
    """
    malformed = tmp_path / "malformed.yaml"
    malformed.write_text("- [", encoding="utf-8")
    missing = tmp_path / "missing.yaml"
    empty = tmp_path / "empty.yaml"
    empty.write_text("[]", encoding="utf-8")
    passing = CASES / "ios-visual-payloads.yaml"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "check_notification_payloads.py",
            "--blueprint",
            str(ROOT / "notify_devices.yaml"),
            *(str(path) for path in (malformed, missing, empty, passing)),
        ],
    )

    assert main() == 1
    output = capsys.readouterr().out
    assert f"FAIL {malformed}:" in output
    assert f"FAIL {missing}:" in output
    assert f"FAIL {empty}: expected a non-empty YAML list of cases" in output
    assert f"PASS {passing}:" in output
    assert output.rstrip().endswith("3 failed")
