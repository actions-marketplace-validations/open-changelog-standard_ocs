"""Conformance fixtures for the bundled OCS 1.0 structural validator."""
import copy
import importlib.util
import json
import re
from pathlib import Path
import tempfile
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT / "ocs"))
spec = importlib.util.spec_from_file_location("validate_ocs", ROOT / "ocs" / "validate_ocs.py")
ocs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ocs)


class TestOCS(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = ocs.load_schema()
        cls.base = json.loads((ROOT / "examples/javascript/changelog.json").read_text())
        cls.markdown = (ROOT / "examples/javascript/CHANGELOG.md").read_text()

    def setUp(self):
        self.doc = copy.deepcopy(self.base)

    def json_pass(self):
        return ocs.validate_json(json.dumps(self.doc), self.schema)

    def json_fail(self):
        with self.assertRaises(ocs.InvalidOCS):
            self.json_pass()

    def md_fail(self, value):
        with self.assertRaises(ocs.InvalidOCS):
            ocs.validate_markdown(value, self.schema)

    def test_readme_json_examples(self):
        readme = (ROOT / "README.md").read_text()
        snippets = re.findall(r"(?ms)^```json\s*\n(.*?)^```", readme)
        self.assertTrue(snippets)
        for snippet in snippets:
            ocs.validate_json(snippet, self.schema)

    def test_examples_all_profiles(self):
        files = [p for p in (ROOT / "examples").glob("*/*") if p.name in {"changelog.json", "CHANGELOG.md", "CHANGELOG.txt"}]
        self.assertEqual(len(files), 12)
        for file in files:
            with self.subTest(file=file.name, project=file.parent.name):
                self.assertEqual(ocs.validate_file(file, self.schema), 1)

    def test_version_1_0_only(self):
        self.doc["spec_version"] = "1.1"
        self.json_fail()
        self.md_fail(self.markdown.replace("OCS:1.0", "OCS:1.1"))

    def test_package_identity(self):
        self.doc["product"] = "bad/pkg/extra"
        self.json_fail()

    def test_newline_identity(self):
        self.doc["product"] += "\n"
        self.json_fail()

    def test_unknown_type(self):
        self.doc["releases"][0]["changes"][0]["type"] = "unknown"
        self.json_fail()

    def test_bad_date(self):
        self.doc["releases"][0]["date"] = "2026-02-31"
        self.json_fail()
        self.md_fail(self.markdown.replace("2026-12-24", "2026-02-31"))

    def test_duplicate_release(self):
        self.doc["releases"].append(copy.deepcopy(self.doc["releases"][0]))
        self.json_fail()
        self.md_fail(self.markdown + "\n## " + self.markdown.split("## ", 1)[1])

    def test_date_order(self):
        new = copy.deepcopy(self.doc["releases"][0])
        new.update(version="2.0.0", date="2026-12-25")
        self.doc["releases"].append(new)
        self.json_fail()
        new_md = self.markdown.split("## ", 1)[1].replace("1.2.0", "2.0.0").replace("2026-12-24", "2026-12-25")
        self.md_fail(self.markdown + "\n## " + new_md)

    def test_unknown_keys(self):
        self.doc["extra"] = "x"
        self.json_fail()

    def test_duplicate_keys(self):
        with self.assertRaises(ocs.InvalidOCS):
            ocs.validate_json('{"product":"x","product":"y"}', self.schema)

    def test_remote_schema_hint_is_not_used(self):
        self.doc["$schema"] = "https://never-resolve.invalid/schema.json"
        self.assertEqual(self.json_pass(), 1)

    def test_advisory_only_security(self):
        self.doc["releases"][0]["changes"][0]["advisory"] = {"url":"https://example.org/advisory"}
        self.json_fail()

    def test_fixed_version_not_affected(self):
        self.doc["releases"][0]["changes"][0] = {"type":"security","description":"Fixed access control.","advisory":{"url":"https://example.org/advisory","fixed_version":"1.2.0","affected_versions":["1.2.0"]}}
        self.json_fail()
        self.doc["releases"][0]["changes"][0]["advisory"]["affected_versions"] = ["1.1.0"]
        self.assertEqual(self.json_pass(), 1)

    def test_description(self):
        self.doc["releases"][0]["changes"][0]["description"] = " invalid "
        self.json_fail()
        self.md_fail(self.markdown.replace("Added paginated", " Added paginated"))

    def test_lone_surrogate_rejected(self):
        self.doc["releases"][0]["changes"][0]["description"] = "\ud800"
        self.json_fail()

    def test_md_marker_required(self):
        self.md_fail(self.markdown.replace("<!-- OCS:1.0 -->", ""))

    def test_md_acronyms_and_brackets(self):
        md = self.markdown.replace("### Added", "### API").replace("### Fixed", "### ui").replace("## 1.2.0", "## [1.2.0]")
        self.assertEqual(ocs.validate_markdown(md, self.schema), 1)

    def test_md_empty_category(self):
        self.md_fail(self.markdown.replace("### Added", "### Improved\n### Added"))

    def test_md_nested_list_html_extra_heading(self):
        for fragment in ("  - Nested", "- <b>HTML</b>", "#### Heading"):
            with self.subTest(fragment=fragment):
                self.md_fail(self.markdown + fragment + "\n")

    def test_limits(self):
        self.doc["releases"][0]["changes"] *= 126
        self.json_fail()
        self.md_fail(self.markdown + "- X\n" * 250)

    def test_read_limits(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "changelog.txt"
            path.write_bytes(b" "* (ocs.MAX_BYTES+1))
            with self.assertRaises(ocs.InvalidOCS):
                ocs.validate_file(path, self.schema)
            path.write_bytes(b"\xff")
            with self.assertRaises(ocs.InvalidOCS):
                ocs.validate_file(path, self.schema)
            with self.assertRaises(ocs.InvalidOCS):
                ocs.validate_file(Path(temp), self.schema)


if __name__ == "__main__":
    unittest.main()
