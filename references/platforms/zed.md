# Zed

Verified against https://zed.dev/docs/ai/agent-panel and `/docs/ai/agent-profiles`, 2026-11-28.

## Config

Profiles live in Zed `settings.json` under `agent.profiles`. Built-ins: `Write`, `Ask`,
`Minimal`.

```json
{
  "agent": {
    "profiles": {
      "ask": {
        "name": "Ask",
        "tools": {
          "read_file": true,
          "grep": true,
          "terminal": false,
          "edit_file": false
        },
        "enable_all_context_servers": false,
        "context_servers": {},
        "default_model": { "provider": "zed.dev", "model": "claude-sonnet-4-5" }
      }
    }
  }
}
```

Exact provider and model IDs depend on configured LLM providers. Picking a profile or model
also saves it as `agent.default_profile` / `agent.default_model`; `agent.favorite_models`
enables quick cycling.

## Two separate controls

| Setting | Controls |
|---|---|
| Agent profile | Which tools are *available* in the thread. |
| Tool Permissions | Whether a permission-gated call is allowed, denied, or confirmed. |

A read-only role needs both: remove `edit_file` from the profile, then use Tool Permissions
to make `terminal` confirm or deny. Profiles alone do not enforce approval.

## Agent path boundaries

Profiles apply to the Zed Agent only. External Agents (ACP) and Terminal Threads do not use
them unless their integration explicitly supports similar behaviour.

## Model support

Tool calling must be supported by the specific model and provider; Zed shows "No tools" when
it is not. Zed-hosted models support it out of the box. Verify this before pinning a model
to an acting role.

## Permissions in detail

`agent.tool_permissions` has a `default` (`confirm`/`allow`/`deny`) and a `tools` map. Each
tool can define `always_allow`, `always_deny` and `always_confirm` lists of entries with
`pattern` and `case_sensitive`. MCP tools are addressed as `mcp:<server>:<tool>`.
Precedence: deny > confirm > allow > tool default > global default.

## Subagents and limits

Zed supports a subagent model setting: `agent.subagent_model` with `provider`, `model`,
`enable_thinking`, `effort` and `speed`. That allows a reduced roster. There is no native
fallback chain. Switch profile/model for one thread only with `cmd-enter`/`alt-enter`.

Config paths: `~/.config/zed/settings.json` (Windows `%APPDATA%\Zed\settings.json`) and
`.zed/settings.json`. Skills: `.agents/skills/<name>/SKILL.md`. External agents are declared
under `agent_servers` with an ACP command.

Instruction files: `AGENTS.md` is primary, plus `~/.config/zed/AGENTS.md`. Project order is
`.rules`, `.cursorrules`, `.windsurfrules`, `.clinerules`,
`.github/copilot-instructions.md`, `AGENT.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` —
first match wins.

## Verification

Open the profile selector and confirm each profile's tools and default model. Run a thread
with the read-only profile and confirm the edit tool is absent. Useful palette commands:
`agent: manage profiles`, `agent: open active thread as markdown`, `zed: open settings file`.
