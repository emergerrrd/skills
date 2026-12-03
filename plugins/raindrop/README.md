# Raindrop

Search your saved [Raindrop.io](https://raindrop.io/) bookmarks and highlights from Claude Code or Codex. An alternative to the [Raindrop MCP server](https://help.raindrop.io/integrations/mcp).

It only reads: the bundled helper sends `GET` requests to an allowlist of API paths and never changes your library.

## Setup

1. Install the plugin in Claude Code:

   ```bash
   claude plugin marketplace add emergerrrd/skills
   claude plugin install raindrop@emergerrrd-skills
   ```

   Or in Codex:

   ```bash
   codex plugin marketplace add emergerrrd/skills
   codex plugin add raindrop@emergerrrd-skills
   ```

2. Create a test token in [Raindrop's integration settings](https://app.raindrop.io/settings/integrations) and export it as `RAINDROP_TOKEN` in your shell. Consider adding it to your `~/.zshenv` (or `~/.bashrc` for bash) so the shells agents run can see it.

## Skills

| Skill | Description |
| --- | --- |
| [search-raindrop](skills/search-raindrop/SKILL.md) | Search bookmarks and highlights, and read collections, tags, and filters. |

## Example prompts

- Find Raindrop yellow highlights about agent memory.
- What did I bookmark about software engineering this year?
- Search Raindrop for my favorited highlights with the "economics" tag.
