# OCS governance

## Scope and stewardship

Open Changelog Standard (OCS) is an open, platform-independent specification initiated by Changelogs.org. The specification, schema and original reference tooling are available under CC0 1.0. Implementers may use them without registering with Changelogs.org. The commercial service and its catalog are not governed by this document.

At launch, the founding maintainer administers the repository and records decisions. The project does not claim an independent standards body or external maintainers. Additional independent maintainers may be appointed as participation grows; appointments and responsibilities should be documented publicly. A maintainer's commercial interest must be disclosed when relevant to a proposal.

## Proposing a change

1. Open a public proposal issue with a concrete interoperability problem, examples, alternatives, security implications and compatibility analysis.
2. Allow community review. For a normative proposal, aim for at least 14 days of public review before a decision; extend the period if substantive questions remain.
3. Record the decision, rationale, objections and resulting compatibility impact in the issue. The current maintainers seek consensus; when consensus is unavailable they explain the decision publicly.
4. Submit a pull request updating the specification, schema when applicable, reference tools and positive/negative conformance fixtures.
5. The maintainers review the tests and publish the accepted version with release notes. An unmerged proposal is not normative.

Editorial and implementation corrections may be reviewed without a full RFC. Security reports that require confidentiality should follow the security contact in CONTRIBUTING.md; publish an appropriate summary when it is safe to do so.

## Stability and access

The published OCS 1.0 schema MUST NOT be silently changed. Compatible editorial clarifications do not change the schema. Proposed normative extensions require an explicitly versioned specification; breaking changes require a new major version. Release a new schema at a new versioned identifier rather than replacing an old schema.

The canonical OCS 1.0 schema URL is https://www.changelogs.org/schema/v1.json. The project intends to keep it publicly accessible without login, tracking requirements or payment. The public repository also contains the schema and specification so implementations can pin and validate against local copies. This is a stewardship commitment, not an uptime guarantee. Independent mirrors and implementations are permitted under CC0 1.0.

Commercial classification, coverage and product policies are separate from conformance to OCS.
