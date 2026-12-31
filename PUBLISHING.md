# Publishing the OCS reference tooling

The reference tooling uses its own SemVer release versions. These are unrelated to the stable **OCS 1.0 specification**.

## GitHub

Create a release on the reviewed commit, with tag and title `v1.0.2`. Review the green conformance checks, then publish. The root `action.yml` is the validator action; the generation action in the subdirectory can be used via its repository path. The Marketplace listing is optional and requires accepting GitHub's applicable terms. Avoid claiming a listing before it exists.

## PyPI

Package name: `ocs-validator` (subject to availability when registering). The console commands are `ocs-validator`, `ocs-convert`, `ocs-from-commits` and `ocs-release`.

1. Set up a PyPI account with MFA if not already done. In the account's Publishing settings, create a pending trusted publisher for project `ocs-validator`, repository owner `open-changelog-standard`, repository `ocs`, workflow filename `publish-pypi.yml`, environment `pypi`.
2. Configure the repository's `pypi` environment so only approved release tags may publish. Review environment protections available on your plan. Keep the environment and OIDC scope narrow; do not generate or share a permanent PyPI token.
3. After the matching GitHub tag has been published and its tests passed, manually dispatch the Publish reference CLI to PyPI workflow **on that tag**. The build job has read-only GitHub permissions; a separate publication job requests OIDC identity.
4. Verify the resulting PyPI project and version, and install it in a fresh environment. Only then link the PyPI release from public docs.

Official instructions: https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/ and https://docs.pypi.org/trusted-publishers/using-a-publisher/.

The repository does not contain PyPI credentials. The publishing workflow is manual, not triggered by a push or pull request. Package creation and Marketplace publication have not yet been performed.
