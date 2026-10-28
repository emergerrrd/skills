## Skill Conventions

- Read and follow the [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices.md) when writing skills.
- Use `general-purpose` sub-agents for task delegation instead of defining custom, named sub-agents for better compatibility across harnesses. Include an `assets/<task-name>-prompt.md` in the skill for the `general-purpose` sub-agent to use.
- Keep reusable skills caller-agnostic: callers inject workflow-specific context and exceptions; callees define only their reusable contract and behavior.
- Use Python scripts for deterministic work such as parsing, validation, transformation, and repeatable checks; reserve model reasoning for judgment. Prefer the standard library. When a third-party package is genuinely needed, declare it with [PEP 723](https://peps.python.org/pep-0723/) inline metadata, run it with `uv run --locked`, and commit the adjacent `<script>.py.lock`.

## Development

After changing a `SKILL.md`, run the formatter to keep one line per paragraph and list item. `.oxfmtrc.json` limits it to `SKILL.md` files.

```sh
bunx oxfmt@0.59.0
```

When plugin skills change, bump the version in every corresponding `plugin.json` manifest.

## Resources/Documentation

Skills and other plugin components should be designed for compatibility with Claude Code and ChatGPT. See relevant documentation below:

- [Claude Code](https://code.claude.com/docs/en/tools-reference.md)
- [Claude Skills](https://code.claude.com/docs/en/skills.md)
- [ChatGPT Skills](https://learn.chatgpt.com/docs/build-skills.md)
