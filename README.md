# AI tools and skills

A growing collection of skills for AI coding assistants. Skills are specialist knowledge packs that teach AI tools how to handle specific tasks well, encoding hard-won constraints, workflows, and patterns so you don't have to rediscover them every time.

Built for [Claude Code](https://claude.ai/code) and compatible with any tool that supports the [Agent Skills](https://agentskills.io) specification (GitHub Copilot, Cursor, Codex CLI, Gemini CLI, and others).

## Skills

| Skill | Description |
|-------|-------------|
| [html-to-pdf](skills/html-to-pdf/) | Create professional multi-page documents as HTML/CSS and export them to clean PDFs via WeasyPrint. Encodes pagination constraints, an export-inspect-fix workflow, and a troubleshooting playbook. |

## How to use

### Claude Code

Copy a skill folder into your project's `.claude/skills/` directory:

```bash
cp -r skills/html-to-pdf /path/to/your/project/.claude/skills/
```

Claude Code will automatically load the skill when it detects a relevant task.

### Other tools

Each skill follows the [Agent Skills specification](https://agentskills.io). The `SKILL.md` file contains the skill definition with YAML frontmatter. Consult your tool's documentation for how to install custom skills.

## Prerequisites

Skills may have their own dependencies. Check the skill's `SKILL.md` for details.

**html-to-pdf** requires:
- Python 3
- [WeasyPrint](https://weasyprint.org/) (`pip install weasyprint` or `brew install weasyprint`)
- [Poppler](https://poppler.freedesktop.org/) for page previews (`brew install poppler`)

## Contributing

If you've built a skill that encodes useful knowledge, feel free to open a PR. A good skill captures the kind of expertise that takes hours to learn and seconds to apply.

## Background

I wrote about the thinking behind this approach here: [I spent hours fighting page breaks. Then I taught the AI to judge its own work.](link-to-substack-post)

## License

MIT
