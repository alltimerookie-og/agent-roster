# Windsurf / Devin Local

Windsurf documentation now resolves to **Devin Local** under docs.devin.ai, 2026-11-28. The
legacy Windsurf paths are still imported but may be deprecated; confirm which product the
user actually runs.

## Files

- Always-on rules: `AGENTS.md`, `AGENTS.local.md` (personal, keep out of VCS), `AGENT.md`.
  Read at the workspace root and in directories down to the working file.
- Rule files: `.devin/rules/*.md` with `trigger` frontmatter; `.devin/global_rules.md`.
- Legacy imported by default: `.windsurf/rules/*.md`, `.windsurf/global_rules.md`,
  `.windsurfrules`. If both `global_rules.md` files exist, only `.devin/global_rules.md` loads.
- Skills: `.devin/skills/<name>/SKILL.md` (workspace), `~/.config/devin/skills/<name>/`
  (global), also `.agents/skills/` and legacy `.windsurf/skills/`.
- MCP: `.devin/mcp_config.json` (project), `.devin/mcp_config.local.json` (local),
  `~/.config/devin/mcp_config.json` (user).
- Hooks: `.devin/hooks.v1.json`. Translate the neutral `hooks.md` spec into this file where
  the installed version supports the matching event; otherwise leave it as documentation and
  enforce the rule with the permission tokens below. Do not write user-level hooks for a
  project roster.

## Rule triggers

| `trigger:` | When it reaches the agent |
|---|---|
| `always_on` | Every session |
| `glob` | When working on files matching `globs` |
| `model_decision` | When the agent judges the description relevant |
| `manual` | Only when invoked |

Keep always-on rules short: they cost tokens on every message. Prefer a skill for anything
needed only sometimes, and use a rule to point at it.

```markdown
---
trigger: glob
globs: "**/*.test.ts"
---

All test files must use describe/it blocks and mock external API calls.
```

## Roster construct

Devin Local has experimental subagents at `agents/<name>.md` or `agents/<name>/AGENT.md`
with frontmatter `name`, `description`, `model`, `allowed-tools` (alias `tools`) and
`max-nesting`. Model IDs are short names (`opus`, `sonnet`, `swe`, `codex`, `gemini`) or full
IDs (`swe-1-6-fast`). User config also supports `agent.model`, `agent.subagent_model` and
`agent.pinned_models`. So a real roster **is** expressible.

Permissions use `Read(...)`, `Write(...)`, `Exec(...)`, `Fetch(...)` and
`mcp__server__tool`, with deny winning over ask and allow.

Fallback is native: Adaptive routing and Fusion. Workflows live in `.devin/workflows/`
(Desktop) with a 12k-character limit. Rules have a fifth trigger, `agent`, in addition to
`always_on`, `glob`, `model_decision` and `manual`.

Config files: `~/.config/devin/config.json` (Windows `%APPDATA%\devin\config.json`),
`.devin/config.json`, `.devin/config.local.json` — JSONC.

## Verification

`devin models list --format json` enumerates models. `devin doctor` (or `--json`), `/config`
and `/model` inspect the resolved setup. Open **Customize** in the Agents window to see
loaded rules, skills, MCPs, hooks and subagents.
