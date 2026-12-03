# Dev

Skills for maintaining a developer machine from Claude Code or Codex.

## Setup

Install the plugin in Claude Code:

```bash
claude plugin marketplace add emergerrrd/skills
claude plugin install dev@emergerrrd-skills
```

Or in Codex:

```bash
codex plugin marketplace add emergerrrd/skills
codex plugin add dev@emergerrrd-skills
```

## Skills

| Skill | Description |
| --- | --- |
| [dev-cleanup](skills/dev-cleanup/SKILL.md) | Find disk space held by merged git worktrees and branches, Docker, platform SDKs and emulators, and package caches, and ask only before an irreversible loss. |

## Example prompts

- I'm low on disk space. What can I delete?
- Clean out merged worktrees and unused Docker images.
