# semantic-release integration

The included local plugin uses the documented success hook. Add it **after** your existing plugins in your release configuration. It does not choose versions, create tags, publish packages, touch existing changelogs or change release notes.

```json
[
  "./integrations/semantic-release/index.cjs",
  { "outputDir": "ocs-release-input" }
]
```

On successful publication it writes the released version and full commit messages to two local files. They may contain internal details; do not upload them. In your existing post-publish step, obtain the actual publication date from your registry/release metadata (UTC date in YYYY-MM-DD) and run:

```sh
python ocs/release_adapter.py --tool semantic-release \
  --metadata ocs-release-input/release.json \
  --commits-file ocs-release-input/commits.json \
  --product @example/parcel-client --ecosystem npm \
  --date "$PUBLISHED_DATE" --output-dir ocs-review
```

Review the generated JSON, Markdown, TXT and REVIEW.txt before making them public. Use a fresh output directory for each run. Configure dependencies with `python -m pip install -r requirements.txt`. A failure in post-publish tooling cannot undo a published release; retain existing release recovery procedures. This is a local integration, not a published npm plugin. Plugin lifecycle reference: https://semantic-release.org/developer-guide/plugin/.
