import json
import unittest
from pathlib import Path

import zscaler_api_client as client


class OperationPresetTests(unittest.TestCase):
    def test_all_fifty_presets_resolve_to_distinct_documented_operations(self):
        definitions = json.loads((Path(__file__).resolve().parents[1] / "data/zscaler_operation_presets.json").read_text())
        self.assertEqual(50, len(definitions))
        self.assertEqual(50, len(client.OPERATION_PRESETS))
        self.assertEqual(50, len({(preset["method"], preset["url"]) for preset in definitions}))
        self.assertEqual({"zia", "zpa", "zcc", "zdx", "zid"}, {preset["entry"]["product"] for preset in client.OPERATION_PRESETS})
        for preset in client.OPERATION_PRESETS:
            self.assertEqual(preset["method"], preset["entry"]["method"])
            self.assertEqual(preset["url"], preset["entry"]["url"])
            schema = preset["entry"].get("request_schema", {})
            template = client._preset_body_template(preset)
            self.assertTrue(set(schema.get("required", [])) <= template.keys())
            self.assertTrue(template.keys() <= schema.get("properties", {}).keys())

    def test_create_user_templates_leave_identifiers_and_secrets_for_user_input(self):
        preset = next(preset for preset in client.OPERATION_PRESETS if preset["label"] == "ZIA · Create user")
        template = client._preset_body_template(preset)
        self.assertEqual("", template["password"])
        self.assertEqual("", template["email"])
        self.assertNotIn("adminUser", template)
        self.assertIn("department", template)
        self.assertIn("groups", template)


if __name__ == "__main__":
    unittest.main()
