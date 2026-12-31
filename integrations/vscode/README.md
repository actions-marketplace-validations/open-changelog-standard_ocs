# Optional VS Code workspace association

For a project intentionally using OCS, add the supplied json.schemas entry to that project's existing .vscode/settings.json (merge, do not overwrite existing settings). This is a local workspace opt-in, not a global file association. A project may instead include the optional "$schema" URI at the root of its OCS JSON document. The official offline structural validator still checks release order and duplicates.

Use a local copy of v1.json instead of the HTTPS URL if your editor is configured for offline work. Other editors can manually associate the same schema using their JSON-schema settings.
