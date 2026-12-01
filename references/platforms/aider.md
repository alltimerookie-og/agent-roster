# Aider

Verified against https://aider.chat/docs/config/adv-model-settings.html , 2026-11-28.

## Files

- Main config: `.aider.conf.yml`.
- Per-model behaviour: `.aider.model.settings.yml` (a YAML list).
- Context and cost metadata: `.aider.model.metadata.json`.
- Each of the above is also read from the home directory; **files loaded last win**, in the
  order home → git root → launch directory. `--model-settings-file` and
  `--model-metadata-file` override the path.
- Conventions: see the "Specifying coding conventions" page in the Aider docs.

## Model identifiers

Use fully qualified `provider/model` names, e.g. `deepseek/deepseek-chat`. The prefix must
match the `litellm_provider` field in metadata. Aider relies on litellm's
`model_prices_and_context_window.json`; unknown context and cost produce a warning, not a
hard failure, because Aider reports provider errors rather than enforcing limits.

## The roster analogue

Aider has no subagents. It has a **two-model split**:

```yaml
# .aider.conf.yml
model: deepseek/deepseek-reasoner
architect: true

# .aider.model.settings.yml
- name: deepseek/deepseek-reasoner
  editor_model_name: deepseek/deepseek-chat
  weak_model_name: deepseek/deepseek-chat
  edit_format: diff
  use_repo_map: true
  extra_params:
    max_tokens: 64000
```

`editor_model_name` is the model that writes edits; `weak_model_name` handles cheap
housekeeping. `accepts_settings` declares supported settings such as `reasoning_effort` or
`thinking_tokens`.

Useful keys from the defaults: `edit_format` (`diff`, `udiff`, `whole`, `diff-fenced`),
`use_repo_map`, `editor_edit_format`, `editor_model_name`, `weak_model_name`, `reasoning_tag`,
`remove_reasoning`, `use_temperature`, `streaming`, `cache_control`, `extra_params`.

`aider/extra_params` is a special name whose `extra_params` apply to every model.

## Limits

No subagents, no per-role permissions, no fallback chain. Do not describe an Aider setup as
a six-agent roster. Build the strongest two-model split the catalog allows, write the
delegation doc as guidance for the human, and say what is missing.

Custom modes are not supported — only built-in `code`, `ask`, `architect` and `help`. Rules
come from `read:` keys and `CONVENTIONS.md`, not agent files.

## Verification

CLI flags: `--model`, `--editor-model`, `--weak-model`, `--reasoning-effort`,
`--thinking-tokens`, `--list-models <partial>`; in-chat `/models`, `/settings`, `/tokens`.
Debug with `--show-prompts` and `--show-repo-map`. Run a small edit with `--architect` and
confirm the editor model in the transcript.
