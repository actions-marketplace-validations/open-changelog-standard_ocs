#!/usr/bin/env python3
"""Convert a dated OCS or simple Keep a Changelog Markdown document locally."""

import argparse
import json
from pathlib import Path
import re
import sys

if __package__:
    from . import validate_ocs as v
    from . import from_commits as c
    from .quality import changed_hint
else:
    import validate_ocs as v
    import from_commits as c
    from quality import changed_hint

UNRELEASED = re.compile(r"## (?:\[Unreleased\]|Unreleased)", re.IGNORECASE)
LINK = re.compile(r"\[[^\]\r\n]+\]: https?://\S+")
MARKER = "<!-- OCS:1.0 -->"


def convert(text, product, ecosystem, schema, expect_version=None, expect_date=None):
    """Preserve dated releases and explicit categories; reject ambiguous syntax."""
    lines = text.splitlines()
    marked = any(line.strip() == MARKER for line in lines)
    if marked:
        v.validate_markdown(text, schema)
    else:
        if not lines or next((line for line in lines if line.strip()), "") != "# Changelog":
            v.fail("Expected # Changelog as the first non-empty line.")
    types = set(schema["properties"]["releases"]["items"]["properties"]["changes"]["items"]["properties"]["type"]["enum"])
    releases = []
    release = None
    category = None
    group_count = 0
    skip = False
    footer = False
    warnings = []
    if not marked:
        warnings.append("Keep a Changelog import: preamble and reference-link definitions are not release notes. Review original source.")
    for number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        if line == "# Changelog" or line == MARKER:
            if release is not None:
                v.fail(f"Unexpected document header at line {number}.")
            continue
        if line.startswith("<!-- OCS:"):
            v.fail(f"Unsupported OCS format marker at line {number}.")
        if not marked and UNRELEASED.fullmatch(line):
            if releases:
                v.fail(f"Unreleased section must precede dated releases at line {number}.")
            skip = True
            if "Unreleased drafts excluded." not in warnings:
                warnings.append("Unreleased drafts excluded.")
            continue
        if line.startswith("## "):
            match = v.HEADING.fullmatch(line)
            if not match:
                v.fail(f"Missing or invalid release version/date at line {number}.")
            if footer:
                v.fail(f"Unexpected release after reference definitions at line {number}.")
            if release is not None and (not release["changes"] or category is None or group_count == 0):
                v.fail(f"Empty release before line {number}.")
            release = {"version": match[1] or match[2], "date": match[3], "changes": []}
            releases.append(release)
            if len(releases) > v.MAX_RELEASES:
                v.fail("Too many releases. Archive older releases explicitly.")
            skip = False
            category = None
            group_count = 0
            continue
        if skip:
            continue
        if not marked and LINK.fullmatch(line):
            if release is not None:
                footer = True
            continue
        if release is None:
            if marked or line.startswith("#"):
                v.fail(f"Unexpected heading before releases at line {number}.")
            continue
        if footer:
            v.fail(f"Unexpected content after reference definitions at line {number}.")
        if line.startswith("### "):
            if category is not None and not group_count:
                v.fail(f"Empty category before line {number}.")
            group_count = 0
            category = line[4:].lower()
            if category not in types:
                v.fail(f"Unknown category at line {number}.")
            continue
        if line.startswith("- ") and category:
            description = line[2:]
            if not v.description_ok(description) or v.HTML_TAG.search(description):
                v.fail(f"Invalid change description at line {number}.")
            release["changes"].append({"type": category, "description": description})
            group_count += 1
            if len(release["changes"]) > v.MAX_CHANGES:
                v.fail("Too many changes in a release.")
            hint = changed_hint(category, description)
            if hint:
                warnings.append(f"Line {number}: {hint}")
        else:
            v.fail(f"Unsupported Markdown structure at line {number}; use one bullet per change.")
    if not releases:
        v.fail("No dated releases found.")
    if not group_count:
        v.fail("Empty last category or release.")
    if expect_version is not None and releases[0]["version"].lstrip("vV") != expect_version.lstrip("vV"):
        v.fail("Latest changelog version does not match the actual published version.")
    if expect_date is not None and releases[0]["date"] != expect_date:
        v.fail("Latest changelog date does not match the actual publication date.")
    doc = {"spec_version":"1.0", "product":product, "ecosystem":ecosystem, "releases":releases}
    json_text = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    md = c.human(doc)
    for content, validate in ((json_text, v.validate_json), (md, v.validate_markdown)):
        if len(content.encode("utf-8")) > v.MAX_BYTES:
            v.fail("Output exceeds 512 KiB. Archive older releases explicitly.")
        validate(content, schema)
    review = "Review required before publication.\nConfirm dates, version, English descriptions and security claims. No advisory is inferred.\n"
    if warnings:
        review += "\n" + "\n".join(warnings) + "\n"
    return {"changelog.json":json_text, "CHANGELOG.md":md, "CHANGELOG.txt":md, "REVIEW.txt":review}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("document", type=Path)
    p.add_argument("--product", required=True)
    p.add_argument("--ecosystem", required=True)
    p.add_argument("--expect-version")
    p.add_argument("--expect-date")
    p.add_argument("--output-dir", type=Path, required=True)
    a = p.parse_args(argv)
    try:
        if a.document.suffix.lower() not in {".md", ".markdown", ".txt"}:
            v.fail("Use a Markdown or plain-text changelog.")
        files = convert(v.read_utf8(a.document), a.product, a.ecosystem, v.load_schema(), a.expect_version, a.expect_date)
        c.write_bundle(a.output_dir, files)
        print("Generated 3 structurally valid OCS files and review checklist. Review before publication.")
        return 0
    except v.InvalidOCS as error:
        print(str(error), file=sys.stderr)
        return 1
    except (OSError, ValueError, UnicodeError) as error:
        print("Conversion failed:", type(error).__name__, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
