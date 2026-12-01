# Platform capability matrix

Read the matching file before writing any config. The schema facts in the dedicated files
were checked against official docs; the ones in `lightweight-platforms.md` are leads that
must be re-verified before use.

Do not invent a key because the roster needs it. If a platform cannot express a
capability, say so and use the nearest native construct.

| Platform | Config location | Roster construct | Per-role model | Per-role tool limits | Subagents | Native fallback | Instruction file | Introspection |
|---|---|---|---|---|---|---|---|---|
| [OpenCode](opencode.md) | `opencode.json(c)`, `.opencode/agents/*.md` | agents | yes | yes, ordered rules | yes | plugin | `AGENTS.md` | `opencode debug agents` |
| [Claude Code](claude-code.md) | `.claude/agents/*.md`, `~/.claude/agents/` | subagents | yes | `tools` / `disallowedTools` | yes | `fallbackModel` | `CLAUDE.md` / `AGENTS.md` | `/tasks`, `/model`, `--debug` |
| [Codex CLI](codex.md) | `.codex/agents/*.toml`, `~/.codex/config.toml` | custom agents | yes | feature flags only | yes | no | `AGENTS.md` | config reference |
| [Roo Code](roo-code.md) | `.roomodes`, `custom_modes.yaml` | custom modes | sticky (UI) | `groups` | orchestrator mode | no | `.roo/rules-*` | Modes page |
| [Zed](zed.md) | settings.json `agent.profiles` | profiles + subagent_model | yes | tool map + `tool_permissions` | `subagent_model` | no | `AGENTS.md` / `.rules` | profile selector |
| [Continue](continue.md) | `~/.continue/config.yaml` | model roles | yes per role | no | no | no | `.continue/rules/` | config reference |
| [Aider](aider.md) | `.aider.conf.yml`, `.aider.model.settings.yml` | architect/editor | two models | no | no | no | conventions file | `--list-models` |
| [Windsurf / Devin Local](windsurf.md) | `.devin/agents/*.md`, `.devin/rules/*.md` | subagents + rules | yes | `allowed-tools` | yes (experimental) | Adaptive + Fusion | `AGENTS.md` | `devin doctor` |
| [Others](lightweight-platforms.md) | Cursor, Gemini CLI, Copilot, Cline, Amazon Q, Goose | varies | varies | varies | varies | varies | varies | varies |

## How to choose the construct

- If the platform has real agents with their own model field (OpenCode, Claude Code,
  Codex), build the full roster.
- If it has named roles that map to models (Continue's `roles`, Aider's architect/editor,
  Roo's sticky modes), build a reduced roster and say which roles could not be expressed.
- If it only has always-on rules and a model picker (Cline, Goose, Amazon Q/Kiro), do not
  call it a full roster. Write the delegation doc and rules, pin the primary model, and say
  which roles must be chosen in the UI.
- Amazon Q/Kiro cannot reach third-party models at all. If the user asked for free or
  third-party models, stop before designing.

Native fallback exists on Claude Code (`fallbackModel`), Cursor (compatible-model fallback),
Gemini CLI (`modelChains`) and Devin Local (Adaptive + Fusion). Everywhere else, a 429 stops
the run unless a gateway handles it.

## Third-party models

"Supports third-party models" is a spectrum, and it changes what you can promise:

| Kind | Platforms | What you can configure |
|---|---|---|
| Open catalog + custom providers | OpenCode, Aider, Zed, Continue, Goose | nearly any provider, including local |
| Gateway via base URL | Claude Code (`ANTHROPIC_BASE_URL`), Codex (`model_providers`) | anything speaking the expected wire API |
| BYOK model picker | Cursor, Cline, Roo | provider keys plus a UI choice per model |
| Vendor catalog only | Amazon Q | no third-party model pin — say so |

If the user asked for free models and the platform only offers a vendor catalog, stop and
tell them before writing anything.

## Re-verification

These schemas drift within a release cycle. Before writing config, fetch the linked doc for
the chosen platform once and confirm the keys you plan to use. This takes one request and
prevents an hour of debugging a silently ignored field.
