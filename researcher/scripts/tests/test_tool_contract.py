"""Offline tool declarations, example exchanges and JSON recovery messages."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).resolve().parents[3] / "skills/tool-design/scripts/description_generator.py"
sys.path.insert(0, str(SCRIPT.parent))
try:
    from description_generator import ErrorMessageGenerator, ToolSchemaBuilder, generate_tool_description
finally:
    sys.path.pop(0)


class ToolContractTests(unittest.TestCase):
    def setUp(self):
        self.builder = ToolSchemaBuilder("list_orders").set_description("Read matching orders.")
        self.builder.add_parameter("status", "string", "Filter", required=True, enum=["open", "closed"])
        self.builder.add_parameter("limit", "integer", "Maximum page size", default=10)
        self.builder.set_returns("object", "Result page", {"orders": {"type": "array"}})
        self.builder.add_error("DENIED", "Access denied", "Check permissions.")
        self.call = {"tool": "list_orders", "arguments": {"status": "open"}}
        self.result = {"orders": []}

    def test_example_is_checked_again_at_render_time(self):
        self.builder.add_example("Open orders", self.call, self.result)
        spec = self.builder.build()
        self.call["arguments"]["status"] = "wrong"
        self.assertIn('"open"', generate_tool_description(spec))
        spec.examples[0]["call"]["arguments"]["status"] = "wrong"
        with self.assertRaises(ValueError):
            generate_tool_description(spec)

    def test_missing_required_extra_wrong_type_and_enum_are_rejected(self):
        for args in [{}, {"status": "anything"}, {"status": "open", "tenant": "other"},
                     {"status": "open", "limit": True}, {"status": "open", "limit": 0.5}]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.builder.spec.examples.clear()
                self.builder.add_example("Open orders", {**self.call, "arguments": args}, self.result).build()

    def test_wrong_tool_or_inconsistent_result_is_rejected(self):
        with self.assertRaises(ValueError):
            self.builder.build()
        for call, result in [
            ({**self.call, "tool": "change_order"}, self.result),
            (self.call, {}), (self.call, {"orders": "none"}),
            (self.call, {"orders": [], "extra": True}), (self.call, {"orders": [float("nan")]}),
        ]:
            with self.subTest(call=call, result=result), self.assertRaises(ValueError):
                self.builder.spec.examples.clear()
                self.builder.add_example("Open orders", call, result).build()

    def test_duplicates_and_invalid_default_fail(self):
        with self.assertRaises(ValueError):
            self.builder.add_parameter("limit", "integer", "Other")
        with self.assertRaises(ValueError):
            self.builder.add_error("DENIED", "Other", "Stop")
        self.builder.add_example("Open orders", self.call, self.result)
        self.builder.add_parameter("view", "string", "Layout", default="admin", enum=["standard"])
        with self.assertRaises(ValueError):
            self.builder.build()

    def test_json_error_preserves_braces_quotes_and_newlines(self):
        error = ErrorMessageGenerator()
        message = 'No entry for "example"\n{key}'
        raw = error.generate("NOT_FOUND", {
            "error_code": "NOT_FOUND", "specific_message": message,
            "how_to_resolve": "Check ID", "correct_format": "CUST-######",
        })
        self.assertEqual(json.loads(raw), {"error": "NOT_FOUND", "message": message,
                                          "resolution": "Check ID", "example": "CUST-######"})
        raw = error.generate("INVALID_INPUT", {
            "field": "id", "received_value": "PRIVATE", "expected_format": "key",
        })
        self.assertNotIn("PRIVATE", raw)
        self.assertEqual(json.loads(error.generate("RATE_LIMITED", {"seconds": 3}))["retry_after"], 3)
        for code, details in [("RATE_LIMITED", {"seconds": True}), ("NOT_FOUND", {}),
                              ("DENIED", {"error_code": "NOT_FOUND"})]:
            with self.subTest(code=code), self.assertRaises(ValueError):
                error.generate(code, details)

    def test_demo_finishes_with_a_recoverable_error(self):
        result = subprocess.run([sys.executable, "-I", str(SCRIPT)], check=True,
                                capture_output=True, text=True, timeout=10)
        rendered = json.loads(result.stdout.splitlines()[-1])
        self.assertEqual(rendered["error"], "CURSOR_EXPIRED")
        self.assertTrue(rendered["resolution"])


if __name__ == "__main__":
    unittest.main()
