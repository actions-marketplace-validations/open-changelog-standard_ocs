# OCS in existing release workflows

These independent, locally runnable adapters use the unchanged OCS 1.0 specification. They are original integrations, not endorsed upstream plug-ins and not marketplace offerings. They never publish or change the project's release version. A generated review bundle contains three OCS files and REVIEW.txt; confirm the release facts, English descriptions, actual security/compatibility impact and disclosure rights before publishing. Raw commit input may contain internal data.

- [Conventional Commits mapping and CLI](../CONVENTIONAL-COMMITS.md): convert a selected local Git range or JSON commit-message list.
- [GitHub Actions](github-actions/published-release.yml): a workflow template for real published release events and a [reusable local generation action](../generate/action.yml). Supply an explicit previous release ref and actual release data.
- [semantic-release](semantic-release/): local success-hook capture, then convert using actual publication date.
- [Release Please](release-please/): post-release workflow step based on actual release outputs.
- [Changesets](changesets/): select exactly one published package and supply package-specific curated changes.
- [Standard Version](standard-version/): post-publish adapter after a verified downstream publication.
- [SchemaStore registration preparation](schemastore/): catalog-entry proposal, tests and PR draft. Not submitted.
- [VS Code opt-in](vscode/): direct editor support while the SchemaStore submission remains pending.

Workflows and integration fixtures are tested locally; hosted workflow execution and actual external publication must be tested in the owner's GitHub repository. There is no need to change existing release tooling, and no Changelogs.org account, API key or service is required.
