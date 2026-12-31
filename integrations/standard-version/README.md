# Standard Version integration

Standard Version prepares versions, release notes and Git tags. A tag alone does not establish a release date. Keep the existing project pipeline, and run the OCS adapter after the separate publishing step reports success. Use a full local history and explicit previous/new release tags.

After publishing, provide local JSON metadata with the actual version, for example:

```json
{"published":true,"version":"1.2.0"}
```

```sh
python ocs/release_adapter.py --tool standard-version --metadata release.json \
  --product @example/parcel-client --ecosystem npm --date "$PUBLISHED_DATE" \
  --from-ref v1.1.0 --to-ref v1.2.0 --output-dir ocs-review
```

This is a post-publish adapter, not an upstream preset or new dependency on the deprecated tool. Prefer your existing maintained release tooling; no need to migrate merely to use OCS.
