# Claude Code

Verified against https://code.claude.com/docs/en/sub-agents , 2026-11-28.

## Files and precedence

Subagent files: `.claude/agents/*.md` (project), `~/.claude/agents/*.md` (user).
Scans recursively; identity comes from the `name` field, not the filename.

Precedence, highest first: managed settings → `--agents` CLI flag → project → user → plugin.
Nested project directories closer to the working directory win over higher ones.

## Frontmatter

Only `name` and `description` are required.

| Key | Meaning |
|---|---|
| `name` | Unique, ≤256 chars, no `:`. Cannot start with `-`. |
| `description` | When Claude should delegate. Combined custom descriptions over 15,000 tokens warn at startup. |
| `tools` | Allowlist, comma string or YAML list, e.g. `Read, Grep, Glob`. |
| `disallowedTools` | Denylist applied before `tools`. A specifier like `Bash(git push *)` removes the whole tool. |
| `model` | Alias `sonnet`/`opus`/`haiku`/`fable`/`best`/`default`/`opusplan`/`sonnet[1m]`/`opus[1m]`, full model ID, or `inherit`. |
| `permissionMode` | `default`, `acceptEdits`, `auto`, `dontAsk`, `bypassPermissions`, `plan`, `manual`. |
| `maxTurns` | Stop after N agentic turns; result marked partial. |
| `autoCompactWindow` | Lower the auto-compact window, ≥100000. |
| `skills`, `mcpServers`, `hooks` | Preload or scope these to the agent. |
| `effort` | `low`/`medium`/`high`/`xhigh`/`max`; availability depends on model. |
| `memory` | `user`/`project`/`local` persistent memory scope. |
| `background`, `omitClaudeMd`, `initialPrompt`, `experimental.cacheTtl`, `isolation`, `color` | Behaviour and display. |

Unknown fields are ignored without an error. Verify with `claude --debug`; the log at
`~/.claude/debug/<session-id>.txt` names unrecognised fields (v2.1.296+).

## Body and prompt inheritance

The Markdown body is the system prompt the subagent receives; it does **not** get the
Claude Code system prompt. An empty `prompt` with `--agents` leaves the session system
prompt unchanged (v2.1.281+). Prefer an empty body unless the user asked for a persona:
the harness prompt is better tested than one you write.

## Model resolution

Order: per-invocation `model` parameter → frontmatter `model` → `CLAUDE_CODE_SUBAGENT_MODEL`
→ parent conversation model. A family alias like `opus` may follow the parent's exact
version rather than a fixed one — pin a full model ID when you need determinism.

Trap: if an `availableModels` allowlist blocks the pinned model, Claude Code silently
substitutes a permitted one and only warns for top-level agents. Check `/tasks` while a
subagent runs to see the model it actually used (v2.1.242+).

`CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` overrides every agent's `model` field. Never set it
when running a roster.

## Permissions

`tools`/`disallowedTools` control tool availability. Specific command approval belongs in
`permissions.deny` in settings, e.g. `Bash(git push *)` — a specifier in `disallowedTools`
removes Bash entirely instead.

`Agent(worker, researcher)` in `tools` restricts which subagent types may be spawned when
running as the main session agent via `--agent`. Omitting `Agent` prevents spawning.

Subagents inherit the parent's sandbox and permission mode. A custom agent cannot create a
separate read-only sandbox by itself.

## Fallback

Claude Code **does** have native failover: the top-level `fallbackModel` setting holds an
ordered chain used when the primary is overloaded. `"default"` is a keyword for the default
model. There are also automatic fallbacks on safety-flagged requests and when a pinned
subagent model is blocked by `availableModels`.

```json
{ "model": "claude-opus-5-5", "fallbackModel": ["claude-sonnet-5", "default"] }
```

Confirm the accepted shape in the current settings reference before writing — the key is
versioned. Provider-level failover can also live in a gateway.

## Catalog and third-party models

`/model` opens the picker; `/model <alias|name>` selects directly. Relevant settings keys:
`model`, `availableModels`, `modelPicker`, `modelOverrides`. Third-party providers are wired
through `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN` (an LLM gateway) or Bedrock/Vertex
and similar integrations. Confirm the base URL before claiming a catalog entry is reachable.

Context file: `CLAUDE.md`. Where it is absent, `AGENTS.md` is read (v2.1.277+). Load order:
managed policy → user `~/.claude/CLAUDE.md` → project `CLAUDE.md` / `.claude/CLAUDE.md` →
`CLAUDE.local.md`.

Diagnostics: `claude doctor`, `claude --debug`, `/status`, `/context all`, `/tasks` (shows
the model a running subagent actually uses).

## Scoped agent files and hooks

The skill writes `.agent-roster/agents/<name>/{memory,rules,hooks,tasks}.md` for every role.
Claude Code does not read those files as config; they are the neutral spec.

Translate `hooks.md` into native hooks in the project's `.claude/settings.json`:
`PreToolUse`, `PostToolUse`, `Stop`, `SessionStart` and `SessionEnd` are the events used by the
template. Exit 0 allows, exit 2 blocks and feeds the error text back to the agent. A hook's
`command` runs from the project root, so keep scripts in the project. Use the subagent
frontmatter `hooks` key to scope a hook to one agent where supported, and a permission deny in
`permissions.deny` where no hook event fits.

The frontmatter `memory: user|project|local` key is Claude Code's own persistent memory and is
**not** the same thing as the skill's shared `memory.md`. Do not point them at each other.
`tasks.md` is an alias to the project ledger, not a Claude Code task list.

## Tier commands

Claude Code supports project slash commands, so copy the same three concrete files from
`assets/commands/` into `.claude/commands/`: `roster-free.md`, `roster-mixed.md`,
`roster-paid.md`. Each fixes the tier for the skill run.

The tier filter decides which models may be pinned and used in `fallbackModel`. Native
Anthropic models come first; third-party gateways (`ANTHROPIC_BASE_URL`, Bedrock, Vertex) are
last-resort entries, used only after native models are exhausted. A `free` tier on Claude
Code is usually impossible — say so instead of pretending a paid catalog has free entries.
