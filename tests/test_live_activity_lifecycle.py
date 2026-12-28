import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BLUEPRINT = ROOT / "notify_devices.yaml"
README = ROOT / "README.md"


class LiveActivityLifecycleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.yaml_text = BLUEPRINT.read_text(encoding="utf-8")
        cls.readme_text = README.read_text(encoding="utf-8")

    def test_live_update_field_is_exposed_as_boolean(self):
        self.assertIn("  data_live_update:\n", self.yaml_text)
        self.assertIn(
            "    name: Live Activity / Live Update (Optional)\n", self.yaml_text
        )
        self.assertIn("      boolean:\n", self.yaml_text)

    def test_boolean_and_tag_validation_are_present(self):
        self.assertIn("data_live_update is not boolean", self.yaml_text)
        self.assertIn("data_tag | length > 64", self.yaml_text)
        self.assertIn("[A-Za-z0-9_-]", self.yaml_text)
        self.assertIn("data_live_update must be a boolean.", self.yaml_text)

    def test_android_title_validation_is_present(self):
        self.assertIn("live_update_android_title_missing", self.yaml_text)
        self.assertIn(
            "Android Live Updates require a non-empty notify_title.", self.yaml_text
        )

    def test_false_emits_false_and_other_combinations_remain_allowed(self):
        self.assertIn('("live_update",bool(data_live_update,false))', self.yaml_text)
        self.assertNotIn("data_live_update cannot be combined", self.yaml_text)
        self.assertIn("    required: true\n", self.yaml_text)

    def test_payload_emits_live_update_for_both_platforms(self):
        live_update_block = (
            "if data_live_update is defined and data_live_update is boolean "
            "and bool(data_live_update,false)==true"
        )
        compact_yaml = " ".join(self.yaml_text.split())
        self.assertIn('("live_update",bool(data_live_update,false))', compact_yaml)
        self.assertIn(
            "if data_live_update is defined and data_live_update is boolean",
            compact_yaml,
        )
        self.assertNotIn('manufacturer!="Apple" and data_live_update', compact_yaml)

    def test_existing_clear_mechanism_is_documented(self):
        self.assertIn("data_tag_clear_notification", self.yaml_text)
        self.assertIn('notify_message="clear_notification"', self.yaml_text)
        self.assertIn("data_live_update: true", self.readme_text)
        self.assertIn("data_live_update: false", self.readme_text)

    def test_live_environment_yaml_cases_exist(self):
        cases_dir = ROOT / "tests" / "live-environment" / "32-live-activity-lifecycle"
        yaml_cases = sorted(cases_dir.glob("*.yaml"))
        self.assertGreaterEqual(len(yaml_cases), 16)
        for case in yaml_cases:
            text = case.read_text(encoding="utf-8")
            self.assertIn("action: script.notify_mobile_app_devices", text)
            self.assertIn("240456ff9181b68ce5e8488f81d39948", text)


if __name__ == "__main__":
    unittest.main()
