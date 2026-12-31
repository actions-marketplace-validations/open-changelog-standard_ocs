import json
from pathlib import Path
import tempfile
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ocs"))
import from_markdown as m
import validate_ocs as v


class MarkdownConversion(unittest.TestCase):
    def setUp(self):
        self.schema = v.load_schema()
        self.source = """# Changelog

All notable changes are documented here.

## [Unreleased]
### Added
- Internal draft.

## [1.2.0] - 2026-12-30
### Added
- Add PDF export.
### Fixed
- Prevent duplicate emails.

## [1.1.0] - 2026-12-25
### Changed
- Update the default endpoint.

[1.2.0]: https://example.org/releases/1.2.0
"""

    def convert(self, text=None, **kw):
        return m.convert(self.source if text is None else text, "@example/client", "npm", self.schema, **kw)

    def test_keep_a_changelog(self):
        result = self.convert(expect_version="v1.2.0", expect_date="2026-12-30")
        data = json.loads(result["changelog.json"])
        self.assertEqual(len(data["releases"]), 2)
        self.assertEqual(data["releases"][0]["changes"][1]["type"], "fixed")
        self.assertNotIn("Internal draft", result["changelog.json"])
        self.assertIn("Unreleased drafts excluded", result["REVIEW.txt"])
        self.assertEqual(v.validate_markdown(result["CHANGELOG.txt"], self.schema), 2)

    def test_ocs_markdown(self):
        result = self.convert((ROOT / "examples/javascript/CHANGELOG.md").read_text())
        self.assertEqual(v.validate_json(result["changelog.json"], self.schema), 1)

    def test_reject_ambiguous(self):
        for text in (
            self.source.replace("### Added\n- Add PDF export.", "### Unknown\n- Add PDF export."),
            self.source.replace("- Add PDF export.", "- Add PDF export.\n  continuation"),
            self.source.replace("2026-12-30", "unknown"),
            self.source.replace("- Add PDF export.", ""),
            self.source.replace("## [1.1.0]", "## [1.2.0]"),
            self.source.replace("# Changelog", "# Changelog\n<!-- OCS:1.1 -->"),
        ):
            with self.subTest(text=text):
                with self.assertRaises(v.InvalidOCS):
                    self.convert(text)

    def test_release_mismatch(self):
        for opts in ({"expect_version":"1.0.0"}, {"expect_date":"2026-12-31"}):
            with self.assertRaises(v.InvalidOCS):
                self.convert(**opts)

    def test_cli_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = root / "CHANGELOG.md"
            doc.write_text(self.source)
            args = [str(doc), "--product", "example", "--ecosystem", "npm", "--output-dir", str(root / "review")]
            self.assertEqual(m.main(args), 0)
            self.assertEqual(m.main(args), 1)
            self.assertTrue((root / "review/changelog.json").is_file())


if __name__ == "__main__":
    unittest.main()
