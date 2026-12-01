# Codex CLI

Verified against https://developers.openai.com/codex/agent-configuration/subagents and
`/codex/config-file/config-reference`, 2026-11-28.

## Files

- User config: `~/.codex/config.toml`.
- Project overrides: `.codex/config.toml` — loaded only when the project is trusted.
- Profiles: `$CODEX_HOME/<name>.config.toml`, selected with `--profile <name>`.
- Custom agents: `.codex/agents/*.toml` (project) or `~/.codex/agents/*.toml` (user).
- Instruction file: `AGENTS.md`.

Project-local config **cannot** set `model_provider`, `model_providers`, `profile`,
`profiles`, `notify`, `openai_base_url`, `chatgpt_base_url` or `otel`. Put provider settings
in user config.

## Custom agent file

One agent per TOML file. Required keys:

| Key | Purpose |
|---|---|
| `name` | Agent name Codex uses when spawning. Source of truth; filename is convention only. |
| `description` | Human-facing guidance for when to use it. |
| `developer_instructions` | Core behaviour instructions. |

Optional model keys: `model`, `model_reasoning_effort`, `model_reasoning_summary`,
`model_verbosity`.

Reasoning efforts seen in the docs: `low`, `medium`, `high`, `xhigh`, `max`, `ultra` —
availability depends on the model. Higher effort costs time and tokens.

Capabilities can be reduced by setting feature keys to `false` in the agent file:
`features.shell_tool`, `features.apps`, `features.plugins`, `features.memories`,
`features.request_permissions_tool`. Individual skills can be disabled with `skills.config`.

**Limitation:** custom agents cannot override parent `sandbox_mode`, `approval_policy`,
`model_provider` or `mcp_servers`. A "read-only" agent is enforced by its instructions, not
by a separate sandbox. Say this plainly when building a reviewer role.

Built-in agents: `default`, `worker`, `explorer`. A custom agent with the same name wins.

## Global settings

```toml
[agents]
enabled = true
max_concurrent_threads_per_session = 8
default_subagent_model = "gpt-6-luna"
default_subagent_reasoning_effort = "high"
```

Explicit spawn values beat these defaults; the custom agent file's `model` beats both.
Precedence overall: explicit spawn → `[agents]` default → parent value.

## Model pin and providers

`model = "gpt-6.2-sol"` style — a bare model ID, not `provider/model`. Third-party providers
are declared in user config:

```toml
model_provider = "my-gateway"

[model_providers.my-gateway]
base_url = "https://gateway.example/v1"
env_key = "MY_GATEWAY_KEY"
```

Built-in provider IDs `openai`, `ollama`, `lmstudio` are reserved. A custom catalog can be
supplied with `model_catalog_json` (path) or `[model_providers.<id>] model_catalog_url`.
`wire_api` currently accepts `responses` only.

## Fallback

No native model failover. `request_max_retries` and `stream_max_retries` retry the same
provider. Document that a 429 stops the run unless a gateway handles failover.

## Permissions for read-only roles

Custom agent files inherit the parent's sandbox, but the session can choose a permission
profile: `default_permissions = ":read-only"`, `":workspace"` or `":danger-full-access"`,
with custom profiles defined as `[permissions.<name>]` tables. Do not combine
`default_permissions` with `sandbox_mode` / `[sandbox_workspace_write]`.

## Verification

Read the config reference after writing — the schema is large and versioned. Useful checks:
`codex debug models` (raw catalog; extract `.models[].slug`), `codex doctor`, `/debug-config`,
`/agents`, `/subagents`, `/status`. Note that the `[profiles.x]` config table is no longer
read — a profile must be its own `$CODEX_HOME/<name>.config.toml` file selected with
`--profile`.
