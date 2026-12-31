# Open Changelog Standard (OCS)

**OCS 1.0 is a free, open, platform-independent specification for human-readable and machine-readable software changelogs. Changelogs.org is its founding initiative and a reference implementation.**

OCS complements established human-readable release-note conventions. It specifies a canonical JSON profile for automated exchange and a Markdown / plain-text profile for people. Use either profile or publish both. No Changelogs.org account, API key, WordPress installation, hosting service or subscription is required. The specification and schema are dedicated to the public domain under [CC0 1.0](LICENSE).

The standard is a young initiative, not an ISO, IETF or broadly adopted industry standard. Its applicability is independent of its initial WordPress catalog. The reference implementation is one possible consumer, not a normative dependency.

## Quick start

1. Keep your existing human-readable changelog if you have one. Create `changelog.json` using one of the [examples](examples/).
2. Use the actual version, publication date, stable ecosystem/package identifier and factual English descriptions. Categorize each change.
3. Validate locally. Publish from your repository or your own HTTPS website. Keep older history accessible.

```json
{
  "spec_version": "1.0",
  "product": "@example/parcel-client",
  "ecosystem": "npm",
  "releases": [
    {
      "version": "1.2.0",
      "date": "2026-12-24",
      "changes": [
        {"type": "added", "description": "Added paginated parcel queries."},
        {"type": "fixed", "description": "Fixed duplicate emails."}
      ]
    }
  ]
}
```

- [Specification](spec.md)
- [JSON Schema, Draft 2020-12](v1.json)
- [Examples for JavaScript, Python, PHP and APIs](examples/)
- [Local validator and CI](#validate-locally)
- [Adoption and pilot implementations](ADOPTION.md)
- [Contributing and RFC discussions](CONTRIBUTING.md)
- [Governance and specification stability](GOVERNANCE.md)

## Validate locally

Python 3.10+ and a local checkout are sufficient. Install dependencies once in a virtual environment:

```sh
python -m venv .venv
# Activate it using the command appropriate to your operating system.
python -m pip install -r requirements.txt
python ocs/validate_ocs.py changelog.json CHANGELOG.md CHANGELOG.txt
```

Pass only the files you publish; one or several files are accepted. Once dependencies are installed, the validator works offline. It uses the bundled schema, never an instance-supplied schema URL, and never uploads release data. For JSON it checks schema, duplicate keys, date validity and order, unique versions and fixed/affected version overlap. For Markdown/TXT it checks the OCS marker, heading grammar, categories, release dates, ordering and uniqueness, entry limits and description syntax. It cannot certify language, release completeness, publisher identity, vulnerability claims or ecosystem-specific range ordering. Review those separately.

## GitHub Actions

The included `action.yml` is a reusable composite action, not a marketplace listing. The repository's own workflow runs conformance tests and the local action. To integrate into another repository after this repository is published, copy the workflow template from [`examples/ci/validate-ocs.yml`](examples/ci/validate-ocs.yml) and replace the placeholder with the actual public repository owner/name and reviewed commit SHA.

Alternatively, copy `ocs/validate_ocs.py`, the schema and requirements into your project and run locally in any CI system. Use read-only credentials, pin the action to a reviewed commit, avoid `pull_request_target` for untrusted changes and review dependency pins. No external service credentials are required.

## Generate from existing release workflows

The [Conventional Commits converter](CONVENTIONAL-COMMITS.md) creates a local review bundle from a selected Git range or JSON commit-message list. The [integration directory](integrations/) contains adapters for semantic-release, Release Please, Changesets, Standard Version and GitHub release events, plus a reusable [generation action](generate/action.yml). All generate or prepare local files only. Confirm actual release dates, follow publisher permissions and review content before public distribution. Existing publishing pipelines remain responsible for releases.

The optional Changed writing hints in the browser and CLI are non-normative. The SchemaStore catalog submission is prepared but not submitted. [Opt-in editor configuration](integrations/vscode/) works independently of any catalog approval.

## Relationship to other conventions

Keep a Changelog is an established convention for human-readable release notes; OCS adds an explicitly structured exchange profile. Continue to keep an existing Markdown changelog and publish OCS JSON beside it. Conventional Commits and release generators can provide input, while OCS represents published changes, not commits. Neither automatic conversion nor native third-party support is implied.

## Governance

Changelogs.org is the founding initiative and current maintainer. Issues, proposals and review are public in this repository once it is published. Changes affecting format compatibility require a new version; editorial clarifications must preserve the OCS 1.0 contract. No claim is made that any external project endorses OCS. See [governance](GOVERNANCE.md) and [contribution guidance](CONTRIBUTING.md). The hosted documentation at https://www.changelogs.org/standard/ is a reference; the local specification and schema are sufficient for implementation.

## Source distribution history

This source distribution uses its own OCS files: [changelog.json](changelog.json), [CHANGELOG.md](CHANGELOG.md) and [CHANGELOG.txt](CHANGELOG.txt). The release identifiers 1.0 and 1.0.1 record source distribution revisions, not versions of the specification. OCS itself remains 1.0. The dates do not claim to be the first publication date of the specification.

## License

The specification, schema, examples and validator in this repository are offered under CC0 1.0. Third-party dependencies and referenced projects retain their licenses. See [LICENSE](LICENSE).
