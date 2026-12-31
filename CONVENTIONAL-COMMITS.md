# Conventional Commits to OCS 1.0

This is an optional, non-normative conversion guide. OCS represents actual published releases, not raw commit history. The upstream commit convention defines feat, fix, optional scope, and an explicit breaking marker; the other type mappings below are OCS tooling choices, not types imposed by Conventional Commits.

| Commit type | OCS category |
| --- | --- |
| feat | added |
| fix | fixed |
| perf | performance |
| docs | documentation |
| refactor | refactoring |
| test | testing |
| build, ci | build |
| chore, style | maintenance |
| revert | reverted |
| security, sec | security (review required) |
| change, changed | changed |
| improve | improved |
| remove | removed |
| deprecate | deprecated |
| hardening | hardening |
| deps | dependency |
| breaking | breaking |
| migration | migration |

A ! in the header or a BREAKING CHANGE / BREAKING-CHANGE footer takes priority over ordinary categories. Explicit security remains security and retains the declared breaking detail. A security label is a publisher claim, not CVE evidence: the converter never invents advisory information. Scope and subject are retained. Unknown or non-conventional messages fail by default; with --allow-unmapped they become Other (or Breaking for an explicit footer) and produce review warnings. Merge commits are excluded from Git ranges. Reverts and internal commits are not silently discarded; review whether they belong in user-facing changelog entries. The converter does not infer a version, publication date, language or release completeness.

## Local Git example

Install dependencies once in your virtual environment: `python -m pip install -r requirements.txt`.

```sh
python ocs/from_commits.py --product @example/parcel-client --ecosystem npm \
  --version 1.2.0 --date 2026-12-24 \
  --from-ref v1.1.0 --to-ref v1.2.0 --output-dir ocs-review
```

The version and date here are fictional examples. Replace both with actual published release metadata. Use --from-root only for an explicitly selected first release. Complete Git history and explicit refs are required. No network fetches are performed. To keep prior releases, pass --history changelog.json; the existing file is validated, retained, and never overwritten. The output directory must not exist. Limits are 250 changes and 100 releases per file and 512 KiB; curate excess commits or archive older releases before retrying.

## Commit list example

Supply a local JSON array of full commit-message strings (for example ["feat: Added filters.","fix: Fixed duplicate emails."]) with --commits-file instead of Git refs. This works with other release tools and avoids misattributing monorepo changes.

The CLI writes changelog.json, CHANGELOG.md, CHANGELOG.txt and REVIEW.txt to the output directory. Review before publishing. JSON carries structured metadata; Markdown and TXT are the human-readable descriptions.

The browser and CLI validators separately offer optional writing hints on vague Changed descriptions and possible compatibility impact. A warning does not make an otherwise valid OCS document invalid.

Conventional Commits specification: https://www.conventionalcommits.org/en/v1.0.0/.
