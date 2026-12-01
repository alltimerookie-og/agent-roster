# OpenCode

Verified against `opencode debug agents` / `debug config` in a working project, 2026-11-28.

## Files

- Project: `opencode.json` or `opencode.jsonc`, plus `.opencode/` for agents, commands,
  skills and scripts.
- User: `~/.config/opencode/`.
- Instruction file: `AGENTS.md` (project-scoped).

## Agent definition

Agents are declared in config under **`agents`** (plural — verified with `opencode debug
config` and `opencode debug agents` on 2026-11-28), or as Markdown files in
`.opencode/agents/<name>.md`. A Markdown file needs frontmatter; its body must be empty to
inherit the stock prompt. File frontmatter keys:

| Key | Meaning |
|---|---|
| `description` | Routing text. Keep it short — it is always in context. |
| `mode` | `primary` or `subagent`. Only primaries appear in the agent cycle. |
| `model` | `provider/model#variant`. |
| `steps` | Step cap. Stops a runaway agent. |
| `permissions` | Ordered rule array. |
| `color`, `hidden` | Display only. |

Permissions use the V2 array form:

```jsonc
"permissions": [
  { "action": "*", "resource": "*", "effect": "allow" },
  { "action": "read", "resource": "*.env", "effect": "ask" },
  { "action": "edit", "resource": "*", "effect": "deny" },
  { "action": "shell", "resource": "git push *", "effect": "ask" }
]
```

Rules are ordered and **last match wins**, so a deny placed before a later allow does
nothing. Check the resolved list, not the source.

**Read-only is more than `edit` + `shell`.** In a live test a reviewer with both denied still
created a file through a browser tool's `filename` parameter. Add explicit denies for
`browser` and `skill: browser` to every read-only role, then probe with a harmless write.

### Silent-drop trap (observed in a live run)

If an agent uses object-form `permissions` (or any unsupported key such as `fallback`,
`constraints` or `python_project`), OpenCode discards the whole `agents` block:
`opencode debug config` shows `"agents": {}` and `opencode debug agents` returns `[]`.
There is no error. **Copy `assets/opencode-roster.template.jsonc` and edit only values**;
do not hand-author the structure. Run `scripts/check_opencode_roster.py --project <dir>`
and then `opencode debug agents` before claiming the roster exists.

## Model pin and variants

`opencode/<model>` or `opencode/<model>#<variant>`. Variants come from the model's
`reasoning_options` on models.dev or the live catalog. Some models have **no variants** —
pin those bare. A non-existent variant is a hard failure, not a fallback.

## Fallback

There is no native per-agent fallback. Install the package `opencode-runtime-fallback`
(plugin id `opencode-fallback`) and put the effective chain in `options.fallback_models` at the
top of its options. Order: native siblings, other native models, third party last, local
router last. A local router should be preflighted on its port before being relied on.

**v0.3.1 trap, verified from `dist/v1.js` and the plugin log:** `options.agents.<name>.
fallback_models` is **ignored** — the plugin logs `fallback_models: []` for every agent. Do not
write per-agent lists at all: they do nothing and imply per-role failover that this build cannot
provide. Put the one effective chain in the top-level `options.fallback_models`, shared by the
whole roster, ordered native siblings → other native → third party → local router last. Put
role-specific intent in `rules.md` instead. The plugin does dispatch the top-level chain on
rate-limit and key-limit errors; in a `--standalone` run the CLI can still end with the
original error, so a dispatch in the log is not proof the task recovered. A recovery test is
pending until the shared free quotas reset.

## Catalog and introspection

```sh
opencode models
opencode debug agents      # resolved agents, models, variants, steps, permissions
opencode debug config      # which config files and directories actually loaded
opencode plugin list       # confirm the fallback plugin is installed
```

Project agents load only when OpenCode is rooted at the project. A shared service started
elsewhere will not see them; use `--standalone` or restart from the project directory.

## Prompt inheritance

A Markdown agent file with frontmatter and an **empty body** inherits the base harness
system prompt. This was verified by running an empty-agent probe: it answered identically
to the stock general agent. Keep bodies empty on day one.

## Project-command collision

Project commands in `.opencode/commands/` override global commands of the same name,
silently. Check the global command directory before naming a new slash command.

## Tier commands

Copy the three concrete files from `assets/commands/` into `.opencode/commands/`:
`roster-free.md`, `roster-mixed.md`, `roster-paid.md`. Each fixes the tier and runs the skill,
so the user does not have to remember it. Verify a tier with:

```sh
python scripts/check_opencode_roster.py --project . --tier free   # or mixed, paid
```

The effective fallback chain lives in the plugin's **top-level** `options.fallback_models`
(v0.3.1 ignores `options.agents.<name>.fallback_models`; do not write per-agent lists). It is
one shared chain for the whole roster. Order it native-first: every `opencode/*` model that can
serve the roles, then other third-party providers, with `freellmapi/*` last as the local router.
`check_opencode_roster.py` fails on a missing, misordered or out-of-tier chain.
