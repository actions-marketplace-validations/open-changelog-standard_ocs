# SchemaStore registration

The [OCS 1.0 submission](https://github.com/SchemaStore/schemastore/pull/7170) is open and awaiting maintainer review. SchemaStore’s automated JSON schema and precommit checks passed. This is not yet acceptance or catalog registration.

The proposal registers an immutable copy of the canonical OCS schema in the public GitHub repository. The schema's original canonical `$id` remains https://www.changelogs.org/schema/v1.json. The included catalog entry exactly reflects the submitted URL.

An empty `fileMatch` deliberately avoids treating every generic `changelog.json` as OCS. Users can select the schema explicitly or use the opt-in editor configuration in the adjacent [VS Code directory](../vscode/).

Positive and negative fixtures are in `fixtures/`. No schema content has been modified.
