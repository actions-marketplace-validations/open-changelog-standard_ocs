# Release Please integration

Keep your existing Release Please config and actions. Run OCS conversion only when the root component's `release_created` output is exactly `true`. For a multi-component project, use its path-prefixed outputs and a curated component-specific commit list. The adapter expects a JSON object containing release_created, version, tag_name and optionally sha and html_url. The actual published date comes from the release metadata, not the current time. The previous tag and current tag are explicit inputs.

Insert the [post-release step](step.yml) after your existing root Release Please action (id: release) and a checkout with complete history and locally available tags. Set the project identity and previous tag for the actual release. Obtain the actual publication date from the release API; the example uses the read-only GitHub CLI in the existing authenticated CI job. The step only produces a local review bundle, not a push or new package release.

Official output reference: https://github.com/googleapis/release-please-action#outputs.
