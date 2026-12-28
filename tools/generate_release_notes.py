"""Generate categorized release notes from Git commit history."""

import argparse
import subprocess
from collections import OrderedDict
from pathlib import Path

SECTIONS = OrderedDict(
    [
        ("Features", ("feat", "feature")),
        ("Bug fixes", ("fix", "bug")),
        ("Documentation", ("docs", "doc")),
        ("Tests", ("test", "tests")),
        ("Build and automation", ("build", "ci")),
        ("Maintenance", ("chore", "refactor", "perf")),
        ("Other", ("",)),
    ]
)


def run_git(*args: str) -> str:
    """Run a Git command and return standard output."""
    return subprocess.run(
        ["git", *args],
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def previous_tag(tag: str) -> str | None:
    """Find the newest tag reachable before the requested tag."""
    result = subprocess.run(
        ["git", "tag", "--merged", f"{tag}^", "--sort=-creatordate"],
        check=True,
        capture_output=True,
        text=True,
    )
    tags = result.stdout.splitlines()
    return tags[0] if tags else None


def category(subject: str) -> str:
    """Map a conventional commit subject to a release-note section."""
    prefix = subject.split(":", 1)[0].lower()
    prefix = prefix.split("(", 1)[0].strip()
    for section, prefixes in SECTIONS.items():
        if section != "Other" and prefix in prefixes:
            return section
    return "Other"


def main() -> int:
    """Generate and write release notes for a tag."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    prior = previous_tag(args.tag)
    revision = f"{prior}..{args.tag}" if prior else args.tag
    source_revision = run_git("rev-parse", args.tag)
    subjects = run_git(
        "log",
        revision,
        "--pretty=format:%h %s",
    )

    grouped: dict[str, list[str]] = {section: [] for section in SECTIONS}
    for line in subjects.splitlines():
        if not line:
            continue
        commit_hash, subject = line.split(" ", 1)
        grouped[category(subject)].append(f"- {subject} ({commit_hash})")

    lines = [
        f"# {args.tag}",
        "",
        f"Changes since `{prior}`." if prior else "Initial release notes.",
        "",
        f"Source revision: `{source_revision}`",
        "",
    ]
    for section, entries in grouped.items():
        if not entries:
            continue
        lines.extend([f"## {section}", "", *entries, ""])

    Path(args.output).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote release notes to {args.output}")
    if prior:
        print(f"Changes: {prior}..{args.tag}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
