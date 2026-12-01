# Lightweight platform adapters

These entries were researched from official docs on 2026-11-28 and re-verified on 2026-11-30
(Cursor, Cline, Amazon Q / Kiro, Goose). Vendor schemas move quickly. Confirm the keys you
intend to use against the linked docs before writing config. If a doc has moved, follow its
redirect and note the new canonical URL in the ledger.

## Cursor — https://cursor.com/docs

- Rules: `.cursor/rules/*.mdc` with frontmatter `description`, `globs`, `alwaysApply`.
  Precedence: Team Rules → Project Rules → User Rules. `AGENTS.md` also works at the root
  and in nested directories; more specific wins.
- **Subagents are supported**: `.cursor/agents/` (project) and `~/.cursor/agents/` (user).
  Frontmatter: `name`, `description`, `model`, `readonly`, `is_background`. `model: inherit`
  is the default; a specific model ID works (`composer-2`, `gpt-5.6-sol`) and effort can be
  expressed as a variant parameter, e.g. `claude-opus-5[effort=high]`.
- CLI config: `~/.cursor/cli-config.json` (global) or `<project>/.cursor/cli.json`. Required:
  `version`, `editor.vimMode`, `permissions.allow`, `permissions.deny`. Optional: `model`,
  `maxMode`, `approvalMode`, `sandbox.*`. Permission tokens: `Shell(cmd)`, `Read(path)`,
  `Write(path)`, `WebFetch(domain)`, `Mcp(server:tool)`. **Deny beats allow.**
- Cursor falls back to a compatible model when the configured one is blocked or unavailable.
- Enumerate/select with `/model`.
- **Hooks** (official docs: https://cursor.com/docs/hooks): project config is
  `.cursor/hooks.json` with `"version": 1` and a `hooks` object; user config is
  `~/.cursor/hooks.json`. Re-verified 2026-11-30 — the documented events are
  `sessionStart` / `sessionEnd`, `beforeSubmitPrompt`, `preToolUse` / `postToolUse` /
  `postToolUseFailure`, `beforeShellExecution` / `afterShellExecution`,
  `beforeMCPExecution` / `afterMCPExecution`, `beforeReadFile`, `afterFileEdit`,
  `afterAgentResponse`, `preCompact`, `stop`, `subagentStart` / `subagentStop` and
  `workspaceOpen`. Project hook commands run from the project root, so use paths like
  `.cursor/hooks/format.sh`. Exit 0 allows, exit 2 blocks; other non-zero exits fail open by
  default, so set `failClosed: true` for security hooks. `matcher` filters by tool name or
  subagent type. Hooks can be command-based or prompt-based, and plugins carry their own
  hooks. Never write user-level hooks for a project roster.

## Gemini CLI — https://github.com/google-gemini/gemini-cli

- Settings: `~/.gemini/settings.json` (user), `.gemini/settings.json` (project overrides).
  Other layers: system defaults, environment variables, CLI flags.
- `general.defaultApprovalMode`: `default` / `auto_edit` / `plan`; YOLO is a CLI flag.
  `general.maxAttempts` caps retries at 10.
- `modelConfigs` supports aliases, `customAliases`, `customOverrides`, `modelDefinitions`,
  `modelIdResolutions` and **`modelChains`** — availability policy chains, i.e. the native
  fallback mechanism.
- `agents.overrides` sets per-agent configuration including a custom model config.
- Context: `GEMINI.md` by default (`context.fileName` can change it), global
  `~/.gemini/GEMINI.md`, hierarchical workspace files and just-in-time loading. Inspect with
  `/memory show` and `/memory reload`.
- Custom commands: `~/.gemini/commands/` or `.gemini/commands/`, TOML with required
  `prompt`, optional `description`, `{{args}}`, `!{...}` and `@{...}` substitutions.
  Project overrides user.
- `/model` and `--model` select the main model but **do not** override sub-agent models —
  use `agents.overrides` for those.

## GitHub Copilot — https://docs.github.com/copilot

- Custom agents are Markdown files ending `.agent.md`, e.g. `.github/agents/reviewer.agent.md`
  or `~/.copilot/agents/local-coder.agent.md`. Frontmatter: `name`, **required** `description`,
  `target` (`vscode` / `github-copilot`), `tools`, `model`, `model-policy`,
  `disable-model-invocation`, `user-invocable`, `mcp-servers`, `metadata`. Prompt limit is
  30,000 characters.
- `tools`: omit or `["*"]` for all, a specific list (`["read","grep","glob","edit","execute"]`),
  or `[]` to disable. Aliases include `execute`, `read`, `edit`, `search`, `agent`, `web`,
  `todo`. MCP tools use `server/tool` or `server/*`.
- Per-agent model is supported with `model:` plus `model-policy: required`; example:
  `model: LOCAL-PROVIDER/LOCAL-MODEL`.
- Instructions: `.github/copilot-instructions.md`; path-specific
  `.github/instructions/NAME.instructions.md` with `applyTo` glob frontmatter. Precedence
  personal > repository > organization. Agents also read `AGENTS.md` / `CLAUDE.md` /
  `GEMINI.md`; the nearest `AGENTS.md` wins.
- Re-check the CLI reference for resolved-config/debug commands before claiming one.

## Cline — https://docs.cline.bot

Re-verified 2026-11-30 against https://docs.cline.bot/getting-started/config and
https://docs.cline.bot/features/subagents.

- Global `~/.cline/` (`rules/`, `workflows/`, `skills/`, `hooks/`, `agents/`, `plugins/`,
  `data/settings/`); project `.cline/` with the same layout. Legacy `.clinerules/` (plus its
  `workflows/`, `skills/`, `hooks/` folders) is still read for compatibility. `AGENTS.md` and
  `~/.agents/AGENTS.md` are auto-detected; skills also load from `.agents/skills/`.
- Rules are Markdown with optional `paths: ["glob", ...]` frontmatter for conditional
  activation; rules without frontmatter are always on. Workspace rules beat global rules.
- **Subagents are runtime-spawned, not declarative roles.** Cline decides when to call the
  `spawn_agent` tool, and a subagent gets its own context, the current mode's built-in tools,
  no MCP tools, and may spawn further subagents. Approving `spawn_agent` approves everything
  the subagent does. `.cline/agents/` exists in the documented directory layout, but no public
  schema page for those files was found on 2026-11-30 — do not promise per-role model pins or
  role files on Cline without checking again.
- Per-agent model: `--model <id>`, `-P/--provider <id>`, `--thinking
  <none|low|medium|high|xhigh>`, in-chat `/model` and `/chat-mode`.
- Tool limits are Auto-Approve toggles (read/edit/execute/browser/MCP), not an allow/deny
  list; command-level restrictions need a hook (`.cline/hooks/`, `CLINE_HOOKS_DIR`).
- No native model failover — 429/5xx has documented exponential-backoff retry guidance.
- Debug: `cline doctor`, `cline doctor log`, `cline config agents`,
  `cline config tools --json`; log at `~/.cline/data/logs/cline.log` (`CLINE_LOG_PATH`).
  `CLINE_DIR` and `CLINE_DATA_DIR` relocate config and data.

## Amazon Q Developer / Kiro CLI — https://docs.aws.amazon.com/amazonq, https://kiro.dev/docs

Re-verified 2026-11-30. Two generations, and they differ on the point that matters — whether a
model can be pinned per role.

**Amazon Q Developer CLI (legacy JSON profiles), rebranded to Kiro CLI:**

- Project `.amazonq/cli-agents/*.json`, global `~/.aws/amazonq/cli-agents/*.json`. Load order
  is project first, then global, then the built-in agent; a same-name local agent wins.
- Keys: `name` (must match the filename), `description`, `prompt`, `tools[]`,
  `allowedTools[]`, `toolsSettings`, `mcpServers`, `resources`, `hooks` (`agentSpawn`,
  `userPromptSubmit`).
- Validate with `q agent validate --path <file>`; dump the schema with `/agent schema` or
  `echo '/agent schema' | q chat --no-interactive`. Migrate profiles with
  `q agent migrate --force`.
- Run with `q chat --agent <name>`; default via `q settings chat.defaultAgent`.
- **Model is per chat, not per agent** in this generation: `q chat --model <id>`, `/model`,
  `q settings chat.defaultModel`. No chain, no fallback.
- Models are vendor-provided only (e.g. `claude-3.7-sonnet`, `claude-4-sonnet`). It cannot
  satisfy a third-party or free-tier request — say so before designing a roster.

**Kiro CLI V3 (successor) — https://kiro.dev/docs/custom-agents/configuration-reference/:**

- Project `.kiro/agents/`, global `~/.kiro/agents/`. An agent is JSON or **Markdown with YAML
  frontmatter** (frontmatter = config, body = system prompt). Migrate old profiles with
  `/upgrade-agent`.
- Keys: `name`, `description`, `prompt` (or the Markdown body), **`model`**, `tools`
  (`read` / `write` / `shell` / `web` / `subagent/<name>` / `@mcp` / `@builtin` / `*`),
  `permissions.rules` (`capability`, `match`, `effect` = `allow` / `ask` / `deny`, deny wins),
  `mcpServers`, `resources` (`file://`, `skill://`, `knowledgeBase`), `hooks` (array with
  PascalCase triggers such as `SessionStart`, `PreToolUse`, `PostToolUse`), `includeMcpJson`,
  `welcomeMessage`.
- `model` pins per agent, but the docs are explicit that **an unavailable model can fail the
  first prompt instead of falling back**; Kiro restores the previously active model. There is
  still no fallback chain.
- Legacy `allowedTools`, `toolsSettings`, `toolAliases`, `keyboardShortcut` and object-form
  hooks are CLI 2.x fields; `/upgrade-agent` converts them.
- Rules in `.amazonq/rules/` (Q) and steering files in `.kiro/steering/` (Kiro).

## Goose — https://goose-docs.ai (formerly block.github.io/goose)

Re-verified 2026-11-30.

- Config: `~/.config/goose/config.yaml` (Windows `%APPDATA%\Block\goose\config\config.yaml`),
  plus `permission.yaml`, `secrets.yaml`, `permissions/tool_permissions.json`, `prompts/`.
  Every extension is an MCP server; `available_tools` on an extension narrows what it exposes.
- Recipes are YAML/JSON with `version`, `title`, `description`, `instructions`, `prompt`,
  `activities`, `extensions`, `parameters`, `response`, `retry`, `settings`, `sub_recipes`.
  `settings` carries `goose_provider`, `goose_model`, `temperature` and `max_turns` — that
  is the per-recipe model pin. Global model is `active_provider` / `providers.<name>.model`.
- Subagents are recipes and subrecipes. A recipe with an explicit `extensions` block does not
  get the platform defaults, so delegation needs `summon` listed (`type: platform`,
  `name: summon`); recipes with `sub_recipes` get `summon` injected automatically. Search
  paths: cwd, `GOOSE_RECIPE_PATH`, `GOOSE_RECIPE_GITHUB_REPO`.
- External subagents: another CLI agent can be registered as an MCP server under a
  `subagent:` block in `config.yaml` (e.g. `codex mcp-server`, keys passed via `env_keys`).
- Modes: `auto` / `approve` / `smart_approve`, with granular tool permissions.
- Context files: `AGENTS.md` and `.goosehints`; global `~/.config/goose/.goosehints`; project
  local overrides global; hints can pull in other files with `@file`. Custom names via
  `CONTEXT_FILE_NAMES` (JSON array).
- Commands: `goose run --recipe`, `goose recipe validate`, `goose info -v` (settings dump),
  `goose session diagnostics --session-id <id>`. Logs: `~/.local/state/goose/logs/cli/<date>/`
  (Windows `%LOCALAPPDATA%\Block\goose\logs\cli\`). No native fallback.

## Fallback summary across these six

Cursor (compatible-model fallback) and Gemini CLI (`modelChains`) have native fallback.
Cline documents retry with backoff only; Copilot, Amazon Q/Kiro and Goose have none
documented. Do not claim a chain exists on those platforms.
