"""Validate release tags against the blueprint version."""

import re
import sys
from pathlib import Path

BLUEPRINT_PATH = Path("notify_devices.yaml")
TAG_PATTERN = re.compile(r"^20\d{2}\.(0[1-9]|1[0-2])\.(0[1-9]|[12]\d|3[01])$")
VERSION_PATTERN = re.compile(
    r"\*\*Version:\s*(20\d{2}\.(0[1-9]|1[0-2])\.(0[1-9]|[12]\d|3[01]))\*\*"
)


def main() -> int:
    """Check the command-line tag and blueprint version."""
    if len(sys.argv) != 2:
        print("Usage: python tools/check_release_version.py <tag>")
        return 2

    tag = sys.argv[1]
    if not TAG_PATTERN.fullmatch(tag):
        print(f"Invalid release tag '{tag}'. Expected YYYY.MM.DD.")
        return 1

    blueprint = BLUEPRINT_PATH.read_text(encoding="utf-8")
    match = VERSION_PATTERN.search(blueprint)
    if match is None:
        print(f"Could not find a date-based Version in {BLUEPRINT_PATH}.")
        return 1

    blueprint_version = match.group(1)
    if tag != blueprint_version:
        print(
            f"Release tag '{tag}' does not match blueprint version "
            f"'{blueprint_version}'."
        )
        return 1

    print(f"Release tag and blueprint version match: {tag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
