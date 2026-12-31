# Publishing the OCS reference tooling

The reference tooling uses its own SemVer release versions. These are unrelated to the stable **OCS 1.0 specification**.

## GitHub

The first public release is [v1.0.2](https://github.com/open-changelog-standard/ocs/releases/tag/v1.0.2). For subsequent releases, create a tag matching the version in `pyproject.toml` on a reviewed commit. Review the green conformance checks, then publish. The root `action.yml` is the validator action; the generation action in the subdirectory can be used via its repository path. The Marketplace listing is optional and requires accepting GitHub's applicable terms. Avoid claiming a listing before it exists.

## PyPI

Package: [ocs-validator](https://pypi.org/project/ocs-validator/). First published as [1.0.2](https://pypi.org/project/ocs-validator/1.0.2/) using Trusted Publishing. The console commands are `ocs-validator`, `ocs-convert`, `ocs-from-commits` and `ocs-release`.

1. The existing PyPI project uses a configured trusted publisher: owner `open-changelog-standard`, repository `ocs`, workflow `publish-pypi.yml`, environment `pypi`. Maintainers must keep MFA enabled and review authorized publishers. No new pending publisher is required for subsequent versions.
2. Configure the repository's `pypi` environment so only explicitly approved release tags may publish (add the new exact tag before dispatching and remove obsolete permissions when appropriate). Review environment protections available on your plan. Keep the environment and OIDC scope narrow; do not generate or share a permanent PyPI token.
3. After the matching GitHub tag has been published and its tests passed, manually dispatch the Publish reference CLI to PyPI workflow **on that tag**. The build job has read-only GitHub permissions; a separate publication job requests OIDC identity.
4. Verify the resulting PyPI project and version, and install it in a fresh environment. Only then link the PyPI release from public docs.

Official instructions: https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/ and https://docs.pypi.org/trusted-publishers/using-a-publisher/.

The repository does not contain PyPI credentials. The publishing workflow is manual, not triggered by a push or pull request. The first tagged publication completed successfully on 2026-12-31. [GitHub Actions publication run](https://github.com/open-changelog-standard/ocs/actions/runs/52971461265).
