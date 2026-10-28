# Raindrop maintainer scripts

These scripts maintain the [search-raindrop](../../plugins/raindrop/skills/search-raindrop/SKILL.md) skill and aren't shipped with the plugin.

## Updating the search-raindrop references

[update-references.py](update-references.py) generates the skill's [references/](../../plugins/raindrop/skills/search-raindrop/references/) and its endpoint allowlist, [scripts/endpoints.json](../../plugins/raindrop/skills/search-raindrop/scripts/endpoints.json), from the [official Raindrop docs](https://developer.raindrop.io/llms.txt) using [manifest.json](manifest.json). Don't edit the generated files by hand.

1. Check for drift from the repository root:

   ```bash
   python3 scripts/raindrop/update-references.py --check
   ```

   It writes nothing and exits with an error if a doc page or `GET` endpoint is new, an allowed endpoint has disappeared, or a generated file is stale.

2. If the check reports a new page or endpoint, add it to [manifest.json](manifest.json) under a reference's `sources` or `endpoints`, or list it under `ignored_pages` or `excluded_endpoints`. Only add read-only `GET` endpoints.

3. Regenerate the files:

   ```bash
   python3 scripts/raindrop/update-references.py
   ```

4. Review the diff, then bump `version` in both [.claude-plugin/plugin.json](../../plugins/raindrop/.claude-plugin/plugin.json) and [.codex-plugin/plugin.json](../../plugins/raindrop/.codex-plugin/plugin.json).
