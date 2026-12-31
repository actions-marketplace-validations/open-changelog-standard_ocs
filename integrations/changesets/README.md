# Changesets integration

Keep Changesets' existing versioning and publishing workflow. In the successful publishing job, capture the `published` and `publishedPackages` (v1), or `published-packages` (v2 publish subaction), outputs into a local JSON file. The adapter selects exactly one package matching `--product`. Supply a curated JSON array of full Conventional Commit messages for that package. Do not rely on every monorepo commit being part of each package release. Obtain the date from the published package/release metadata.

```json
{"published":"true","publishedPackages":[{"name":"@example/parcel-client","version":"1.2.0"}]}
```

```sh
python ocs/release_adapter.py --tool changesets --metadata release.json \
  --product @example/parcel-client --ecosystem npm \
  --date "$PUBLISHED_DATE" --commits-file package-commits.json --output-dir ocs-review
```

Changesets may contain curated changes that were not recorded as Conventional Commits. Review package-specific input and add those changes explicitly, rather than automatically dropping them. No publication or changes to the existing Changesets workflow are performed by the adapter. See https://github.com/changesets/action for current outputs.
