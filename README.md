# claude-skills

Claude Code skills.

## web-build-secure

Build and security-review AI-built (vibe-coded) websites and web apps. Use when vibe coding, building a site with Claude Code, Lovable or v0, reviewing an AI-built app, or before launching one.

The skill includes `RULEBASE.template.md`, a stack-neutral data-journey rulebase template mapped to OWASP ASVS 5.0.

### Install

For all your projects, copy the skill folder into your personal skills directory:

```bash
cp -r .claude/skills/web-build-secure ~/.claude/skills/
```

For one project only, copy it into that project instead:

```bash
cp -r .claude/skills/web-build-secure /path/to/project/.claude/skills/
```

Keep the folder name `web-build-secure`, and keep `SKILL.md` and `RULEBASE.template.md` together in it.

### Use

Type `/web-build-secure` in Claude Code.

Claude also starts the skill without a command when you build, debug or launch a web app, or when you ask if an app is ready to ship.
