import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "jsonl_validator",
    ROOT / "scripts" / "jsonl_validator.py",
)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


class JsonlValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name: str, text: str) -> Path:
        path = self.root / name
        path.write_text(text, encoding="utf-8")
        return path

    def test_valid_jsonl(self):
        path = self.write("ok.jsonl", '{"id": 1, "text": "a"}\n{"id": 2, "text": "b"}\n')
        report = MODULE.validate(path)
        self.assertEqual(report.issues, [])
        self.assertEqual(report.valid_lines, 2)
        self.assertEqual(report.top_level_type, "dict")

    def test_invalid_json_line(self):
        path = self.write("bad.jsonl", '{"id": 1}\nnot json\n')
        report = MODULE.validate(path)
        self.assertEqual(report.invalid_lines, 1)
        self.assertEqual(report.issues[0].code, "invalid-json")

    def test_duplicate_key(self):
        path = self.write("dup.jsonl", '{"id": 1, "id": 2}\n')
        report = MODULE.validate(path)
        self.assertEqual(report.issues[0].code, "duplicate-key")

    def test_required_keys(self):
        path = self.write("req.jsonl", '{"id": 1}\n')
        report = MODULE.validate(path, required=["id", "text"])
        self.assertEqual(report.issues[0].code, "missing-required-key")

    def test_mixed_top_level_types(self):
        path = self.write("mixed.jsonl", '{"id": 1}\n[1, 2]\n')
        report = MODULE.validate(path)
        self.assertIn("mixed-top-level-type", {issue.code for issue in report.issues})

    def test_empty_lines_counted(self):
        path = self.write("empty.jsonl", '{"id": 1}\n\n{"id": 2}\n')
        report = MODULE.validate(path)
        self.assertEqual(report.empty_lines, 1)
        self.assertEqual(report.issues, [])

    def test_bom(self):
        path = self.root / "bom.jsonl"
        path.write_bytes(b"\xef\xbb\xbf" + b'{"id": 1}\n')
        report = MODULE.validate(path)
        self.assertEqual(report.issues, [])

    def test_required_keys_need_object(self):
        path = self.write("array.jsonl", '[1, 2]\n')
        report = MODULE.validate(path, required=["id"])
        self.assertEqual(report.issues[0].code, "required-keys-need-object")


if __name__ == "__main__":
    unittest.main()
