# Add OCS to your repository

Keep your existing release workflow. OCS is a structured companion to your release notes, not a replacement for them.

## 60-second validation

Copy [validate-ocs.yml](examples/ci/validate-ocs.yml) into your project at `.github/workflows/validate-ocs.yml` and add a valid `changelog.json`. The workflow uses the published repository. Pin its action to a reviewed commit SHA before running on a production pipeline.

## Generate a review bundle on new releases

Copy [ocs-on-release.yml](starter/ocs-on-release.yml) into `.github/workflows/ocs-on-release.yml`. It targets the reference-tooling release **v1.0.2**; that tag is now published. Pin to its reviewed commit SHA for production CI.

Set **Settings > Secrets and variables > Actions > Variables** in your repository:

| Variable | Example | Meaning |
| --- | --- | --- |
| OCS_PRODUCT | `@example/client` | Stable project identifier |
| OCS_ECOSYSTEM | `npm` | Ecosystem identifier |
| OCS_SOURCE | `markdown` | Default: dated CHANGELOG.md; or `commits` |
| OCS_PREVIOUS_TAG | `v1.1.0` | Required for commits mode; update for every release |
| OCS_UPLOAD_REVIEW | `true` | Optional and off by default. Enables download of the generated bundle. |

Markdown mode accepts the OCS human profile or simple Keep a Changelog documents with dated release headings and single-line categorized bullets. Unreleased drafts are excluded. Ambiguous or unsupported release lines fail instead of being silently dropped. The latest version and UTC publication date must agree with the GitHub release. The converter does not infer advisories from prose.

Commits mode converts an explicitly selected Git range using Conventional Commits; it rejects unrecognized commit messages by default. In either mode, review the output before publishing. The workflow never commits generated files or publishes assets.

Opt into artifact uploads only if the resulting text may be shared with everyone who can read the repository. Public-repository artifacts are not a private review channel. If upload is disabled, use the local CLI to regenerate the bundle for review. Release events generated using `GITHUB_TOKEN` may not trigger a new workflow; for those pipelines, use the existing post-release adapters.

For an installation without cloning, install the published [Python CLI](https://pypi.org/project/ocs-validator/) in your environment: `python -m pip install ocs-validator` (or `pipx install ocs-validator`). A local checkout and wheel build remain alternatives.
