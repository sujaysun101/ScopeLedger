import unittest

from tools.export_gate import validate_and_checksum_export


class TestExportGate(unittest.TestCase):
    def test_blocks_empty_required_section(self):
        res = validate_and_checksum_export(
            {"scope1": [{"co2e": 12.5}], "scope2": "   "},
            required_sections=["scope1", "scope2", "governance"],
        )
        self.assertFalse(res["can_export"])
        self.assertEqual(res["missing_or_empty_sections"], ["scope2", "governance"])
        self.assertIsNone(res["checksum_line"])

    def test_emits_deterministic_checksum_and_partial_warning(self):
        sections = {"scope1": [{"co2e": 10}], "scope2": [{"co2e": 5}]}
        r1 = validate_and_checksum_export(sections, ["scope1", "scope2"], is_partial_snapshot=True)
        r2 = validate_and_checksum_export({"scope2": [{"co2e": 5}], "scope1": [{"co2e": 10}]}, ["scope1", "scope2"])
        self.assertTrue(r1["can_export"])
        self.assertEqual(r1["sha256"], r2["sha256"])
        self.assertEqual(r1["data_point_count"], 2)
        self.assertTrue(r1["checksum_line"].startswith("SHA256:"))
        self.assertEqual(len(r1["warnings"]), 1)

    def test_rejects_empty_required_list(self):
        with self.assertRaises(ValueError):
            validate_and_checksum_export({"a": 1}, [])


if __name__ == "__main__":
    unittest.main()
