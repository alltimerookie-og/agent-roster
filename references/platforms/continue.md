# Continue.dev

Config facts from https://docs.continue.dev/customize/deep-dives/configuration , 2026-11-28.
Role names should be re-checked against `/reference` before pinning.

## Files

- User config: `~/.continue/config.yaml` (macOS/Linux), `%USERPROFILE%\.continue\config.yaml`
  (Windows).
- Workspace config: `.continuerc.json` (legacy), with `mergeBehavior: merge | overwrite`.
- Advanced: `config.ts` exporting `modifyConfig(config): Config`.
- `config.json` is deprecated. The `slashCommands` array is deprecated — use prompt files.

Editing `config.yaml` in the IDE refreshes Continue automatically.

## Roster analogue: model roles

Continue assigns models to **roles** rather than spawning subagents. The docs sidebar lists
chat, edit, apply, autocomplete, embed and rerank roles. Roles are the closest native
mapping to "which model for which job".

```yaml
models:
  - name: fast-chat
    provider: openai
    model: some-fast-model
    roles: [chat]
  - name: editor
    provider: anthropic
    model: some-editor-model
    roles: [edit, apply]
```

Confirm the exact role names and `roles` syntax in the current `/reference` page before
writing — this part of the schema changes with releases.

Rules live in `.continue/rules/*.md` or the `rules` block of `config.yaml`, with frontmatter
`name` (required), `globs`, `regex`, `description` and `alwaysApply`. Prompt files replace
the old slash-command array. Model entries accept `defaultCompletionOptions` with
`reasoning`, `reasoningBudgetTokens`, temperature and `maxTokens`; identifiers are
`provider/model` or Hub slugs via `uses: owner/item`.

Debug with the VS Code Continue Console (`Continue: Enable Console`, `Continue: Focus on
Continue Console View`) and `~/.continue/logs/core.log`.

## Limits

No subagent spawning, no per-role tool sandbox, no automatic model failover. A "reviewer"
role can be expressed as a prompt/rule, but not as a read-only execution context — say so.

Context and cost data for a model can be declared in the config; check the Model Capabilities
page before relying on a context-window figure.

## Verification

Open the config via the gear icon in the chat input and confirm the editor reloaded it, then
ask Continue which model is active for chat and for edit.
