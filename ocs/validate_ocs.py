#!/usr/bin/env python3
"""Offline structural validation for OCS 1.0 JSON, Markdown and TXT."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import sys

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry
if __package__:
    from .quality import changed_hint
else:
    from quality import changed_hint

MAX_BYTES = 512 * 1024
MAX_RELEASES = 100
MAX_CHANGES = 250
VERSION = r"[vV]?[0-9][0-9A-Za-z._+\-]{0,98}"
HEADING = re.compile(r"## (?:\[(" + VERSION + r")\]|(" + VERSION + r")) - ([0-9]{4}-[0-9]{2}-[0-9]{2})", re.ASCII)
HTML_TAG = re.compile(r"</?[a-z!][^>]*>", re.IGNORECASE | re.ASCII)


class InvalidOCS(ValueError):
    """Fixed diagnostic message, without untrusted release-note content."""


def fail(message):
    raise InvalidOCS(message)


def read_utf8(path):
    # Regular files only; do not read named pipes, devices, or directories.
    if not path.is_file():
        fail("Input is not a regular file.")
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        fail("Document exceeds 512 KiB.")
    try:
        return raw.decode("utf-8")
    except UnicodeError:
        fail("Document is not UTF-8.")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            fail("Duplicate JSON member.")
        result[key] = value
    return result


def invalid_constant(_value):
    fail("Non-JSON numeric constant.")


def parse_json(text):
    try:
        return json.loads(text, object_pairs_hook=unique_object, parse_constant=invalid_constant)
    except (json.JSONDecodeError, RecursionError):
        fail("Invalid or excessively nested JSON.")


def schema_path():
    root = Path(__file__).resolve().parent
    # The source repository and the copyable CI starter share identical bytes.
    local = root / "v1.json"
    return local if local.is_file() else root.parent / "v1.json"


def load_schema():
    schema = parse_json(read_utf8(schema_path()))
    Draft202012Validator.check_schema(schema)
    return schema


def real_date(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value, re.ASCII):
        return False
    try:
        dt.date.fromisoformat(value)
        return True
    except ValueError:
        return False


def description_ok(value):
    return bool(value) and len(value) <= 1600 and value == value.strip() and not re.search(r"[\x00-\x1f\x7f\ud800-\udfff]", value)


def release_order(version, date, seen, previous):
    if not re.fullmatch(VERSION, version, re.ASCII):
        fail("Invalid release version.")
    if not real_date(date):
        fail("Invalid release date.")
    if version in seen:
        fail("Duplicate release version.")
    if date > previous:
        fail("Release dates must be newest first.")
    seen.add(version)


def validate_json(text, schema):
    doc = parse_json(text)
    # Reject control characters and lone UTF-16 surrogates in JSON strings;
    # some regular-expression engines accept a final newline with '$'.
    def check_strings(value, depth=0):
        if depth > 64:
            fail("Excessive JSON nesting.")
        if isinstance(value, str) and re.search(r"[\x00-\x1f\x7f\ud800-\udfff]", value):
            fail("Invalid control character in JSON string.")
        if isinstance(value, dict):
            for key, child in value.items():
                check_strings(key, depth + 1)
                check_strings(child, depth + 1)
        elif isinstance(value, list):
            for child in value:
                check_strings(child, depth + 1)
    check_strings(doc)
    # Never resolve an instance-supplied $schema; only local refs in bundled schema.
    validator = Draft202012Validator(schema, format_checker=FormatChecker(), registry=Registry())
    error = next(validator.iter_errors(doc), None)
    if error is not None:
        fail("JSON schema validation failed: " + str(error.validator) + ".")
    seen = set()
    previous = "9999-12-31"
    for release in doc["releases"]:
        release_order(release["version"], release["date"], seen, previous)
        previous = release["date"]
        for change in release["changes"]:
            if not description_ok(change["description"]):
                fail("Invalid change description.")
            advisory = change.get("advisory")
            if advisory and advisory.get("fixed_version") in advisory.get("affected_versions", []):
                fail("Advisory fixed version cannot also be explicitly affected.")
    return len(seen)


def validate_markdown(text, schema):
    types = set(schema["properties"]["releases"]["items"]["properties"]["changes"]["items"]["properties"]["type"]["enum"])
    phase = 0
    seen = set()
    previous = "9999-12-31"
    count = 0
    group = None
    group_count = 0
    for number, line in enumerate(re.split(r"\r\n|\r|\n", text), 1):
        if not line.strip():
            continue
        if phase < 2:
            expected = ("# Changelog", "<!-- OCS:1.0 -->")[phase]
            if line != expected:
                fail(f"Invalid OCS 1.0 heading or marker at line {number}.")
            phase += 1
            continue
        match = HEADING.fullmatch(line)
        if match:
            if (seen and not count) or (group and not group_count):
                fail(f"Empty release or category before line {number}.")
            if len(seen) >= MAX_RELEASES:
                fail("Too many releases.")
            version, date = match[1] or match[2], match[3]
            release_order(version, date, seen, previous)
            previous = date
            count = group_count = 0
            group = None
            continue
        if line.startswith("### ") and seen:
            if group and not group_count:
                fail(f"Empty category before line {number}.")
            group = line[4:].lower()
            if group not in types:
                fail(f"Unknown category at line {number}.")
            group_count = 0
            continue
        if line.startswith("- ") and group:
            description = line[2:]
            if not description_ok(description) or HTML_TAG.search(description):
                fail(f"Invalid change description at line {number}.")
            count += 1
            group_count += 1
            if count > MAX_CHANGES:
                fail("Too many changes in a release.")
            continue
        fail(f"Unexpected Markdown or TXT structure at line {number}.")
    if phase != 2 or not seen or not count or not group_count:
        fail("Document requires a release and at least one change in each category.")
    return len(seen)


def validate_file(path, schema):
    formats = {".json": validate_json, ".md": validate_markdown, ".markdown": validate_markdown, ".txt": validate_markdown}
    validator = formats.get(path.suffix.lower())
    if not validator:
        fail("Unsupported extension. Use JSON, MD, MARKDOWN or TXT.")
    return validator(read_utf8(path), schema)


def editorial_warnings(path):
    text = read_utf8(path)
    hints = []
    if path.suffix.lower() == ".json":
        doc = parse_json(text)
        for i, release in enumerate(doc["releases"], 1):
            for j, change in enumerate(release["changes"], 1):
                hint = changed_hint(change["type"], change["description"])
                if hint:
                    hints.append(f"Release {i}, change {j}: {hint}")
    else:
        group = ""
        for i, line in enumerate(re.split(r"\r\n|\r|\n", text), 1):
            if line.startswith("### "):
                group = line[4:].lower()
            elif line.startswith("- "):
                hint = changed_hint(group, line[2:])
                if hint:
                    hints.append(f"Line {i}: {hint}")
    return hints


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("documents", type=Path, nargs="+", help="Local OCS documents")
    args = parser.parse_args(argv)
    try:
        schema = load_schema()
        for index, path in enumerate(args.documents, 1):
            try:
                releases = validate_file(path, schema)
            except InvalidOCS as error:
                print(f"Document {index}: {error}", file=sys.stderr)
                return 1
            print(f"Document {index}: OCS 1.0 structural checks passed ({releases} release(s)).")
            hints = editorial_warnings(path)
            for hint in hints[:50]:
                print(f"Document {index}, review: {hint}")
            if len(hints)>50:
                print(f"Document {index}: {len(hints)-50} additional editorial warning(s).")
    except (InvalidOCS, OSError, UnicodeError, ValueError, RecursionError) as error:
        # Do not echo arbitrary input or local paths on failure.
        print("OCS validation failed:", type(error).__name__, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
