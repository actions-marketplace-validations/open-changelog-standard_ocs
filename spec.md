# Open Changelog Standard 1.0

Open Changelog Standard (OCS) 1.0 is a free, open and platform-independent specification for human-readable and machine-readable software changelogs. Changelogs.org is its founding initiative, current maintainer and a reference implementation. It supports human-readable Markdown and plain text and canonical machine-readable JSON. It can be used without the Changelogs.org platform, hosting, an account, API key, subscription or WordPress dependency. The platform’s initial monitored catalog covers WordPress; the standard applies to any software. OCS is not a certification or a broadly adopted industry standard.

## Profiles

JSON is the canonical structured profile. Markdown is the human-readable profile. A project may use either; publishing both is recommended. The Markdown profile may also use a plain-text CHANGELOG.txt with identical syntax. Other WordPress readme.txt and vendor TXT conventions are compatibility formats, not OCS profiles.

## JSON

Use UTF-8, strict JSON (no comments or duplicate member names), and the schema at https://www.changelogs.org/schema/v1.json. The top-level object contains spec_version (exactly "1.0"), product (stable lowercase package identifier), ecosystem (stable lowercase ecosystem identifier), and releases. For WordPress use wordpress-plugin, wordpress-theme, wordpress-premium-plugin or wordpress-premium-theme. Other ecosystems may define stable identifiers, for example npm, pypi, composer, api, web-app, desktop, cli or saas; do not identify packages by display names. An ecosystem plus product identifies a package within its publisher-authorized source; provenance must be verified independently.

The optional root `$schema` URI is an editor hint. Use https://www.changelogs.org/schema/v1.json. Do not fetch untrusted schema hints. Product names may use one namespace, such as `@scope/pkg` or `vendor/package`. Each lowercase segment starts with a letter or digit and allows letters, digits, dot, underscore and hyphen up to 120 characters. An optional release `url` links to the full release. Release and advisory URLs require HTTPS and a DNS domain, omit credentials and ports, and have a 300-character limit.

Each release has version (the exact released identifier), date (real publication date, YYYY-MM-DD), and changes (one or more typed entries). Order releases newest publication date first; for equal dates keep the publisher's intended order, latest first. Do not duplicate versions. Never substitute discovery dates or unpublished versions. A change contains type and description (one single-line statement). **Language:** Change descriptions MUST be written in English. Product names, code identifiers, proper names and quoted interface text may retain their original spelling or language. Publishers may provide separate localized changelogs. Automated structural validation does not establish language compliance; the publisher must review it. 

## Categories

Core set (8): added, improved, changed, fixed, security, breaking, removed, deprecated.

Extended categories (25): hardening, performance, compatibility, maintenance, other, reverted, accessibility, documentation, dependency, translation, migration, privacy, ui, api, refactoring, testing, build, configuration, licensing, reliability, infrastructure, observability, data, integration, compliance.

Changed denotes an intentional change in behavior, not necessarily an improvement.

Split independent changes. For one change with several effects, use the first applicable category in this order: Security, Breaking, Removed, Deprecated, Fixed, a specific subject such as API or Hardening, then Added, Improved or Changed. Use Other only as a last resort. Use Hardening for preventive safeguards.

- Reliability. Keeps the service running or restores it after a failure, for example through retries or failover.
- Infrastructure. Changes the runtime environment, such as servers, networks, containers or cloud resources.
- Observability. Changes what operators can see through logs, metrics, traces or alerts.
- Data. Changes how records are stored, imported, exported or processed during normal use.
- Integration. Changes a connection to another product or service, such as a payment provider or calendar.
- Compliance. Adapts the product to a named regulation, standard or audit requirement. This label does not certify compliance.

## Writing guidance (optional)

Use sentence case and active voice. Preserve the spelling of product names, acronyms and identifiers. Describe current behavior in the present tense. For resolved bugs, start with “Fixed” and name the problem. Example: “Fixed duplicate emails.” Include the affected users, conditions and any required action when known. These recommendations do not affect validation. For examples, see [GitHub’s guide to release notes](https://docs.github.com/en/contributing/style-guide-and-content-model/style-guide#release-notes).

## Security advisories

Only security changes may include `advisory`. Supply the public HTTPS url. Optionally add cve, up to 20 unique ids for GHSA, OSV or other records, and a verified fixed_version. Use affected_versions for up to 100 unique exact versions and affected_ranges for up to 100 unique ranges. Either list may be omitted. Omit unknown fields.

Use one bound (<= 2.4.0) or a lower and upper bound (>= 1.0.0, < 2.4.1). Operators are >, >=, < and <= with at most one space after an operator or comma. Both bounds in one string must match. Combine separate strings and exact versions as alternatives. Exclude the fixed version. Compare using the ecosystem’s version rules. If ordering is unknown or claims conflict, require review. Validators check syntax only. A publisher claim is not independent proof.

The following example uses fictional advisory IDs and URLs.

```json
{
    "spec_version": "1.0",
    "product": "team-library",
    "ecosystem": "web-app",
    "releases": [
        {
            "version": "4.2.2",
            "date": "2026-12-24",
            "changes": [
                {
                    "type": "security",
                    "description": "Viewers could rename shared folders even when they had read-only access.",
                    "advisory": {
                        "url": "https://example.org/advisories/team-library-4-2-2",
                        "cve": "CVE-2026-00000",
                        "ids": [
                            "GHSA-xxxx-xxxx-xxxx"
                        ],
                        "affected_versions": [
                            "3.9.9"
                        ],
                        "affected_ranges": [
                            ">= 4.0.0, < 4.2.2"
                        ],
                        "fixed_version": "4.2.2"
                    }
                },
                {
                    "type": "hardening",
                    "description": "You must now confirm your password before you can transfer workspace ownership."
                },
                {
                    "type": "privacy",
                    "description": "Activity logs now omit personal email addresses."
                }
            ],
            "url": "https://example.org/releases/4.2.2"
        }
    ],
    "$schema": "https://www.changelogs.org/schema/v1.json"
}
```

## Limits

Limit a document to 512 KiB UTF-8, 100 releases, 250 entries per release and 1,600 Unicode characters per description. Release and advisory URLs are bounded to 300 characters; use public DNS HTTPS links, never credentials. Keep older history in separately linked documents if necessary. Consumer-specific import limits may be lower.

## Markdown

Start with "# Changelog" then "<!-- OCS:1.0 -->". Use "## VERSION - YYYY-MM-DD" (brackets around VERSION also allowed), one or more "### Type" category headings (case-insensitive category names, canonical examples `### UI` and `### API`), and "- description" lines. Blank lines are allowed. Use the same version, dates, ordering, uniqueness and limits as JSON. Do not embed HTML other than the marker, nested lists or extra headings. Optional advisory metadata in JSON may be rendered in human-readable text on the corresponding Security line; the Markdown validator checks structure, not the truth of that text. The Markdown profile does not encode the package identity; the publisher's source establishes identity.

## Discovery

Start with the product page on the verified publisher site. Prefer an explicit HTML link in the page head. On a single-product site, try /changelog.json next, then /.well-known/changelog.json. These paths are OCS conventions. The well-known path is a proposal, not a registered endpoint.

```html
<link rel="alternate" type="application/json" title="OCS 1.0" href="/changelog.json">
```

For WordPress, keep readme.txt as required by the directory. Publish changelog.json alongside the plugin or theme in its source repository and link to a stable HTTPS copy from the product page. On multi-product sites use a distinct URL per package. Check the publisher, ecosystem and product before importing. Respect robots.txt and access limits.

## History and archives

Keep the newest releases in changelog.json. Before exceeding 100 releases or 512 KiB, move older releases to separate files such as /history/2025-01.json. Link each archive from the project history page. Each file must validate independently with the same product and ecosystem, newest first. Keep versions unique across files. Do not add a pagination field to OCS 1.0.

## Governance

Propose changes through a [public issue in the specification repository](https://github.com/open-changelog-standard/ocs/issues), or email bot@changelogs.org. Include an example, expected behavior and compatibility impact. Breaking changes require a new major version.

## Compatibility and adoption

The profile is versioned independently from software versions. Publish at a stable HTTPS URL, preferably alongside the software. Provide original notes and accurate metadata; never silently change version identifiers. A validator checks format only, not provenance, vulnerability status or completeness. The badge is a self-declared format claim, not an endorsement.

Keep a Changelog provides a human-readable convention. OCS complements it with structured version, date, category, package identity and optional advisory data. Keep your original CHANGELOG.md or release notes and publish an OCS JSON file alongside them. Convert and validate rather than assuming ordinary Markdown is OCS-compliant. Conventional Commits and release generators can be inputs; OCS represents the released changes, not commit history. Native support in existing third-party tools is not assumed.

### Repository and CI example (non-normative)

Use the same OCS 1.0 schema for any software ecosystem. Store changelog.json in your repository alongside human-readable notes and a locally pinned schema. The [CI starter](https://www.changelogs.org/standard/1.0/ci-starter.zip) includes the schema, an example GitHub Actions workflow and a local Python checker for JSON, Markdown and TXT structure, strict JSON keys, version uniqueness and date order. It does not upload data or resolve untrusted schema hints. Additional semantic and publisher review remain necessary. The [standalone source package](https://www.changelogs.org/standard/1.0/repository.zip) provides the specification, identical schema, CC0 license, conformance fixtures, examples and a reusable composite GitHub action. These files can be used without the reference platform. Native third-party support and broad adoption are not assumed. Optional, non-normative tooling in the source package maps Conventional Commits to OCS and adapts existing release pipelines; it requires actual publication metadata and review before publishing. Editor associations are opt-in. Writing hints do not change structural validity or the schema.

Existing conventions are acknowledged: Keep a Changelog (https://keepachangelog.com/), Common Changelog (https://common-changelog.org/), WordPress Plugin Readmes (https://developer.wordpress.org/plugins/wordpress-org/how-your-readme-txt-works/), and OSV (https://ossf.github.io/osv-schema/). The OCS prose and JSON schema are offered under CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/); third-party materials are not relicensed.
