# SchemaStore registration preparation

SchemaStore is a catalog of known JSON schemas. Editors can offer schema selection, field suggestions and validation. Submission is not registration: the maintainers decide whether to accept the contribution.

1. Publish the standalone OCS repository and check that https://www.changelogs.org/schema/v1.json serves the unchanged Draft 2020-12 schema.
2. Fork https://github.com/SchemaStore/schemastore with your authorized GitHub account.
3. Insert the supplied `catalog-entry.json` as one entry in the existing externally hosted-schema catalog under `src/api/json/catalog.json`, respecting its current ordering and instructions. Do not replace the catalog.
4. Run SchemaStore's current tests and open the pull request with the supplied draft, following https://github.com/SchemaStore/schemastore/blob/master/CONTRIBUTING.md. Do not submit a generic `changelog.json` association: the empty fileMatch is intentional.
5. Until accepted, users can use the explicit schema URI or the optional VS Code workspace configuration. Do not claim automatic recognition or acceptance.

The `fixtures/` examples allow local positive and negative tests of the schema. The proposal keeps the existing OCS schema ID and all OCS 1.0 fields unchanged. No fork or pull request has been created by this source distribution.
