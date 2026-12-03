A personal collection of skills for engineering. Here you'll find skills for development workflows, personal learning, and software conventions shaped by experience and ideas drawn from [books](https://goodreads.com/emergerrrd) and [online media](https://emergerrrd.raindrop.page/history-74393229).

## Installation

Add this repo as a plugin marketplace, then install the plugins you want.

<details>
<summary><strong>Claude Code</strong></summary>

```bash
claude plugin marketplace add emergerrrd/skills
claude plugin install raindrop@emergerrrd-skills
```

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
codex plugin marketplace add emergerrrd/skills
codex plugin add raindrop@emergerrrd-skills
```

</details>

Start a new session afterward to load the skills.

## Plugins

### [raindrop](plugins/raindrop)

I read a lot online, and when something resonates, I save it on [Raindrop.io](https://raindrop.io/) so I can come back to it later. These skills help me find relevant bookmarks or highlights for whatever I'm working on.

They're an alternative to the [Raindrop MCP server](https://help.raindrop.io/integrations/mcp) and need `RAINDROP_TOKEN` in the environment to work.

| Skill | Description |
| --- | --- |
| [search-raindrop](plugins/raindrop/skills/search-raindrop/SKILL.md) | Search saved Raindrop bookmarks and highlights, and read collections, tags, and filters, through a read-only Python helper. |

### [dev](plugins/dev)

Skills for maintaining a developer machine. They run the chores whose commands I'd otherwise look up each time.

| Skill | Description |
| --- | --- |
| [dev-cleanup](plugins/dev/skills/dev-cleanup/SKILL.md) | Find disk space held by merged git worktrees and branches, Docker, platform SDKs and emulators, and package caches, and ask only before an irreversible loss. |

## Maintenance

Maintainer tooling lives in [scripts/](scripts/), outside the plugins, so it isn't shipped to skill users.

See the [raindrop scripts README](scripts/raindrop/README.md) for how to update the `search-raindrop` API references.

## References

Skills and other plugin components here are designed for compatibility with Claude Code and ChatGPT and based on the following references.

Claude

- [Claude Cowork](https://claude.com/docs/cowork/overview.md)
- [Claude Code](https://code.claude.com/docs/en/tools-reference.md)
- [Claude Skills](https://code.claude.com/docs/en/skills.md)
- [Claude Plugins](https://code.claude.com/docs/en/plugins.md)
- [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md)

ChatGPT

- [ChatGPT](https://help.openai.com/en/articles/9260256-chatgpt-capabilities-overview.md)
- [ChatGPT Skills](https://learn.chatgpt.com/docs/build-skills.md)
- [ChatGPT Plugins](https://learn.chatgpt.com/docs/build-plugins.md)
- [ChatGPT prompting guide](https://learn.chatgpt.com/docs/prompting.md)

## License

[MPL-2.0](LICENSE), except the generated Raindrop API references, which remain Raindrop.io's content. Each generated reference says so at the top.
