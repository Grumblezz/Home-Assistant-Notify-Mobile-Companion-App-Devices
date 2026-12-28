"""Tests for release tag and release note automation."""

import importlib.util
from pathlib import Path

TOOLS = Path(__file__).parent


def load_module(name: str, filename: str):
    """Load a tool module for focused release automation tests."""
    spec = importlib.util.spec_from_file_location(name, TOOLS / filename)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load {filename}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check_release = load_module("check_release_version", "check_release_version.py")
release_notes = load_module("generate_release_notes", "generate_release_notes.py")


def test_release_tag_pattern_accepts_canonical_date_tag():
    """The canonical date tag format is accepted."""
    assert check_release.TAG_PATTERN.fullmatch("2026.12.28")


def test_release_tag_pattern_rejects_v_prefix_and_bad_month():
    """Prefixed tags and invalid months are rejected."""
    assert not check_release.TAG_PATTERN.fullmatch("v2026.12.28")
    assert not check_release.TAG_PATTERN.fullmatch("2026.13.28")


def test_release_note_categories_conventional_commit_types():
    """Conventional commit types map to stable release sections."""
    assert release_notes.category("feat: add release automation") == "Features"
    assert release_notes.category("fix: handle missing tag") == "Bug fixes"
    assert release_notes.category("docs: document releases") == "Documentation"
    assert release_notes.category("chore: update tools") == "Maintenance"
    assert release_notes.category("Merge pull request #123") == "Other"
