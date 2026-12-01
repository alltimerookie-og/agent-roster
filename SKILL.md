---
name: agent-roster
description: Build and install a multi-agent roster for a coding platform — an orchestrator plus planner, implementer, reviewer, UI and explorer specialists — each pinned to a different model the platform can reach, with per-agent permissions, fallback chains, a task ledger and a pin checker that catches dead model ids and invalid variants. Use this whenever the user asks to set up agents, subagents, custom modes, roles, a model roster, per-agent models, "which model for which job", or to configure Claude Code, Codex, Cursor, OpenCode, Gemini CLI, Roo Code, Cline, Aider, Continue, GitHub Copilot, Windsurf, Zed, Amazon Q or Goose with more than one model. Also use for "set it up like you did before", "make me a team of agents", "split this into specialists", or any request to stop using one general assistant for everything.
---

# Build an agent roster

A roster turns one general assistant into a small team: a builder that orchestrates, a
planner that only thinks, an implementer that writes, a reviewer that only reads, a UI
specialist that can see, and an explorer that searches.

The point is not the number of agents. It is that **each agent's model and permissions are
chosen for its job**, and that the choice is defensible from evidence instead of vibes.

## The one rule

**Grill first. Pin from evidence. Verify by running.**

- Do not write a config before you know the work, the budget and the risk tolerance.
- Do not pin a model you have not seen in the platform's own catalog.
- Do not report success from reading a file. Run the platform's introspection command and
  a real task.

Everything below assumes that order. Skipping the grill produces a roster that looks
impressive and fights the user's actual work.

## Scope — global skill, project-local roster

Install the skill **once per platform** in that platform's user/global skills directory
(`~/.config/opencode/skills/agent-roster`, `~/.claude/skills/agent-roster`, or the equivalent
for the platform). Invoke it from any project. Each invocation configures **that project
only**; the skill's own install location is never a destination for roster files.

- Set the project root first — the repo you were invoked in, not the folder holding the skill.
  Every path written below is relative to that project root.
- Write agents, config, slash commands, ledger, catalog and checkers into the project:
  `opencode.jsonc` + `.opencode/` for OpenCode, `.claude/` + `CLAUDE.md` for Claude Code, and
  the project-level equivalents elsewhere.
- **Never write into user/global config**: no `~/.config/opencode/agents/`,
  `~/.config/opencode/opencode.jsonc`, `~/.claude/agents/`, `~/.claude/commands/`,
  `~/.agents/`, `~/.continue/config.yaml`, or any other user-level location. Reading global
  config to detect conflicts is fine; modifying it is not.
- If the platform service is rooted somewhere other than the project, stop and say so.
  Project-scoped agents will not load there. Do not "fix" it by writing them globally.
- If a platform only offers user-level config (for example Continue's `~/.continue/config.yaml`),
  say that plainly, keep the roster as project documentation, and ask before touching the
  user-level file. Never assume consent to write it.
- One invocation = one project. A new project means a new grill and new pins; never copy a
  roster between projects without re-checking catalog, tier and permissions.

## Hard gates (these override everything below)

Three failures account for almost every broken roster. The run is not finished until all
three pass, however convincing the files look.

1. **Catalog gate.** Every pin must appear in text you captured from the platform's own
   catalog command. If you cannot capture that text, stop and say the catalog step failed.
   Never write a catalog from memory, and never use a rounded timestamp as evidence.
2. **Schema gate.** Copy the platform's native template and change only values. Never
   freehand the config. For OpenCode, copy `assets/opencode-roster.template.jsonc` and
   `assets/opencode-agent.template.md`, then run
   `scripts/check_opencode_roster.py --project <dir>` until it exits 0. Object-form
   `permissions`, a top-level `fallback`, `constraints` and `python_project` are not
   OpenCode keys; one of them makes the entire `agents` block disappear silently.
3. **Introspection gate.** Run the platform's own agent-list command. An empty list means
   the roster does not exist, whatever the files say. Fix that before writing a ledger
   entry. A checkmark is allowed only for a command you actually ran and captured.
4. **Headless runs** may hit the session step limit on complex rosters (6+ agents). If the
   run ends before all agents are in the config, resume with `--continue` and ask the
   agent to finish writing the remaining entries. Verify with `check_opencode_roster.py`
   and `opencode debug agents` before marking Done.

A failed gate means the roster is In progress. There is no partial credit for "configured".

## Phase 0 — Set the project root, then detect the platform

Resolve the project root from the directory you were invoked in. Confirm it with the user if
there is any doubt: this is where every roster file will be written, and only here. Then look
for markers in that root before asking anything. The repo usually answers
"which platform" on its own.

| Marker | Platform |
|---|---|
| `opencode.json`, `opencode.jsonc`, `.opencode/` | OpenCode |
| `.claude/`, `CLAUDE.md`, `.mcp.json` | Claude Code |
| `.codex/`, `config.toml` with `model_providers` | Codex CLI |
| `.cursor/`, `.cursorrules` | Cursor |
| `GEMINI.md`, `.gemini/` | Gemini CLI |
| `.roomodes`, `.roo/` | Roo Code |
| `.clinerules/`, `.clinerules` | Cline |
| `.aider.conf.yml`, `.aider.model.settings.yml` | Aider |
| `.continue/`, `config.yaml` with `roles:` | Continue.dev |
| `.github/copilot-instructions.md`, `.github/agents/` | GitHub Copilot |
| `.windsurf/`, `.windsurfrules` | Windsurf |
| `.zed/`, `settings.json` with `language_models` | Zed |
| `.amazonq/` | Amazon Q Developer |
| `.goose/`, `recipes/` | Goose |

If markers conflict or none exist, ask which platform(s) the user actually works in. A repo
can legitimately need two rosters (say OpenCode locally and Claude Code in CI) — treat each
as its own build.

Then read `references/platforms/README.md` for the capability matrix, and the matching
`references/platforms/<platform>.md` for exact file paths, schema and examples. For Cursor,
Gemini CLI, Copilot, Cline, Amazon Q and Goose, read `lightweight-platforms.md` first —
those entries are leads, and your first job is to verify their keys against the linked docs
before writing anything.

**Do not invent keys.** Every platform file names the authoritative doc. If a key is not in
that doc, it does not exist, and the roster has to express the intent another way.

## Phase 1 — Grill

Read `references/grilling.md` and run it. Ask in small batches, three or four questions at a
time, and reflect the answer back before moving on.

The grill exists to settle five things that change the model mapping:

1. **What work happens here** — languages, test and build commands, repo size, biggest file.
2. **What the user optimises for** — quality, speed, cost, privacy, or context window. Ask
   them to rank, not to pick one.
3. **What is allowed to leave the machine** — which providers, retention rules, whether free
   tiers that train on data are acceptable.
4. **What must never run unattended** — pushes, hard resets, migrations, deploys, deletions.
5. **Which tier** — `free`, `mixed` (free + paid), or `paid`. A slash command pre-answers this;
   otherwise default to `free` if the user will not say.

Do not ask what the repo already answers. Do not accept "whatever you think" for budget or
privacy; those two are the ones users regret.

If the run is headless (no human to answer), infer from the repo, write the assumptions in
one short block, and proceed. Say plainly that they are assumptions.

## Phase 2 — Read the catalog

Enumerate the models the platform can actually reach, from the platform itself, not from
memory. Each platform file names its enumeration command or endpoint.

For every candidate record: id, context window, max output, price in/out, vision support,
tool-calling support, reasoning/effort variants, retention or training policy, and a
benchmark score only if one is published. The tier from the grill decides which of these
candidates may be pinned; see `references/selection.md` Step 0.

Two rules that keep this honest:

- **Unmeasured is not good.** A model with no published score must not outrank a measured
  model on a quality-weighted role. Tier them: measured, unmeasured, deprecated.
- **Provenance or it did not happen.** Every number gets a source URL and a date. A number
  you cannot source is a guess, and guesses do not get pinned.

Write the catalog to a file in the repo (for example `.agent-roster/catalog.json`) so the
pin checker and the next session can reuse it. Include the command you ran, the exact
timestamp and the source URL or endpoint. If any of those are missing, the catalog is a
draft and nothing may be pinned from it - go back and capture the real output.

### Web research - enrich the catalog with published + community data

For every candidate, research from the web (provider docs, LLM directories like
llmdir.com / modelcompare.dev, community reports on Reddit r/opencode / r/opencodeCLI
and blogs). Record with full provenance (source URL + retrieval date). Never invent.

- **Modalities**: input/output modalities from the provider's model card or an LLM
  directory. Label source type: `official` (provider docs) or `directory`.
- **Usage limits / rate limits**: per-model daily request/token quotas. Most free-tier
  providers do **not** publish these. Record community-reported values (e.g. Reddit
  threads) clearly labeled `source_type: "community"` with a caveat ("unofficial,
  dynamic, may have changed"). If no data exists, leave as `null` / "unpublished" -
  never fabricate a number.
- **Benchmarks**: LMArena, SWE-bench Verified, Artificial Analysis only, each with
  `source_url` and `retrieved`. A model with no published score is `unrated`.
- **Context / max output**: from provider docs or LLM directories when published.

Store enriched data in `.agent-roster/models.json` under `modalities`, `usage_limits`,
`benchmarks`, `context`, `max_output`. The registry checker validates the shape.

### Registry — the governed view of the catalog

The catalog is the raw snapshot; the registry is the curated, scored view. Build it once per
refresh and let the scripts keep it honest:

1. Ask the user to pick the most intelligent reachable model. Use it as the researcher.
2. Fill `.agent-roster/models.json` from the catalog: provider, id, variants, context,
   max output, tier, `trains_on_inputs`, modalities, limits, and benchmarks from **LMArena,
   SWE-bench Verified and Artificial Analysis only** (each with `source_url` and `retrieved`).
   A model with no published score is `unrated` — never given a fabricated number.
3. Validate: `python .agent-roster/scripts/check_registry.py --project .`
4. Score per role: `python .agent-roster/scripts/rank_models.py --role all --tier <tier>`.
5. Render the human view: `python .agent-roster/scripts/render_registry.py --project .`
   which writes `.agent-roster/MODELS.md`.

Staleness: warn at 7 days, hard-block pin writes at 30 (`--accept-stale` needs a ledger row).
Refresh is `/roster-refresh`; it emits a proposed pin diff and never moves a pin by itself.

Live usage: `scripts/usage_calc.py` records per-model token/request usage observed during
a session (`record`), aggregates it (`summary`), and merges it into `models.json` under an
`observed` block that is additive only - it never overwrites published `context`,
`max_output` or `limits` (`apply`). Observed numbers are measured, not published, and are
labelled as such in `models.json` and `MODELS.md`. Run `check_registry.py` after `apply`.

Modalities and benchmarks are optional but preferred. Modalities come from the provider's
model card (input/output). Benchmarks come only from LMArena, SWE-bench Verified and
Artificial Analysis, each with `source_url` and `retrieved` date. A model with no published
score stays `unrated` - never `0`, never a fabricated number. Ranking must not treat
`unrated` as zero-quality; it is simply unknown.

Scope is only providers that are configured **and** answering their model-listing endpoint.

## Phase 3 — Map roles to models

Read `references/selection.md`. Default roster:

| Role | Job | Hard requirement |
|---|---|---|
| `build` | orchestrates, holds the plan, delegates | strong tool use, large context |
| `plan` | designs and analyses, never edits | reasoning quality, read-only |
| `coder` | writes and fixes code, runs tests | strong code, tool use |
| `reviewer` | critiques diffs, finds regressions | reasoning, read-only |
| `ui` | layout, styling, screenshots | **vision required** |
| `explore` | finds files and answers "where is X" | speed, cheap, large context |
| `design` (optional) | critiques a screen/UI for UX, a11y, craft; read-only | reasoning, no vision needed; uses the bundled `impeccable` skill (audit/critique/polish/harden + craft-floor) |

Rules:

- **Selection is scripted, not vibes.** Hard filters first (tier, reachable, privacy), then a
  weighted score per role (`rank_models.py`), then the top pick is recorded in `pins.json`
  with a one-line reason. No pin is chosen from memory.
- **One distinct model per agent** where the catalog allows it. Duplicates waste the
  diversity the roster exists for.
- **Privacy gates the pin.** A free-tier model that trains on inputs is flagged; it can be
  pinned only with explicit per-model consent recorded in `pins.json`. Under the paid/mixed
  tiers such a model is a hard filter — if a role empties, stop and say so.
- **Pin the variant/effort level explicitly** when the model has them. Some models have
  none — pin those bare. A variant that does not exist is a hard failure, not a fallback.
- **Fallback chain, native first:** native siblings, then other native models, then
  third-party providers (`openrouter`, `huggingface`) only when every native option is
  exhausted, then a local router (`freellmapi`) last, then `big-pickle` as the absolute last
  resort. Every member must belong to the selected tier. On platforms with genuine per-agent
  fallback (Claude Code, Gemini CLI, Windsurf, Cursor partial), express it per role using that
  role's own ranked list. On OpenCode v0.3.1 there is **one shared chain for the whole
  roster**, in the plugin's top-level `options.fallback_models`; per-agent lists are ignored
  and must not be written. The shared chain is ordered by consensus across roles, with
  `big-pickle` last. If the user has no 3rd-party provider and no freellmapi, the chain is
  just native consented hops + `big-pickle`. Hopping is uncapped: it stops when a model
  under its usage limit responds, or all candidates are exhausted. Training models require
  per-hop user consent recorded in `pins.json` (`fallback_consent`). Record each agent's
  intended fallback order (numbered, with stop conditions) in its `rules.md` as advisory
  documentation, since OpenCode cannot enforce per-agent chains.
- **Write down the trade.** For each pin: what it won on, what it gave up, and what would
  make you change it. "Best free model" is not a reason; "1M context and vision, no
  published benchmark" is.

If the catalog cannot fill a role honestly, say so and leave the role on the platform
default rather than pinning something unsuitable.

## Phase 4 — Write the config

Use the platform's native schema. Per platform, the roster usually needs:

1. **Agent definitions** - one file or block per role, with model, description and
   permissions. No `steps` cap - fallbacks handle quota exhaustion; step budgeting is
   unnecessary.
2. **Permission matrix** — deny by default where the role is read-only; ask on destructive
   shell commands; allow edits only for roles that should edit. Close tool side-channels too:
   a browser tool can write files through a `filename` parameter even when `edit` and `shell`
   are denied, so read-only roles also deny `browser` and `skill: browser`.
3. **Fallback configuration** — native if the platform has it, otherwise a documented
   wrapper or a note that it does not exist. On OpenCode with `opencode-runtime-fallback`
   v0.3.1, the only effective chain is the top-level `options.fallback_models`. Do not write
   `options.agents.<name>.fallback_models`: it is ignored by the plugin and implies a
   per-role failover that does not exist. Express role intent in `rules.md` instead.
4. **Delegation doc** — a short `AGENTS.md`/`CLAUDE.md`/rules section saying which role to
   use for what, so the orchestrator routes correctly.
5. **Task ledger** — a durable state file with Done / In progress / Blocked / Next / Model
   failures. Templates are in `assets/`.
6. **Pin checker** — copy `scripts/check_pins.py` unchanged, with `assets/catalog.example.json`
   and `assets/pins.example.json` as the file shapes. Run it as
   `python check_pins.py --catalog catalog.json --pins pins.json`. Do not invent a different
   pins schema (`pinned_models`, `fallback_chains`) — the bundled checker will not read it,
   and a checker you wrote yourself is not evidence. Add a slash command or task that runs it.
7. **Tier and init commands** — on OpenCode copy the files from `assets/commands/` to
   `.opencode/commands/`; on Claude Code copy them to `.claude/commands/`. They are `init.md`
   (`/init`, tier chosen during the grill, defaulting to `free`) plus `roster-free.md`,
   `roster-mixed.md` and `roster-paid.md` (each runs the skill with that tier fixed). Each
   writes only into the current project. The skill may be installed globally; the commands and
   agents it creates are project files. Platforms without slash commands ask the tier in the
   grill instead.
8. **Per-agent scoped files** — every generated role, including `build`, gets its own set of
   four files under `.agent-roster/agents/<name>/`: `memory.md`, `rules.md`, `hooks.md` and
   `tasks.md`. Copy the templates from `assets/subagents/` and fill the `{{ROLE}}`, `{{JOB}}`,
   `{{HARD_REQUIREMENTS}}`, `{{HOOKS}}` and `{{LEDGER}}` placeholders.

   - `memory.md` is the **shared** subagent memory: the same durable facts in every agent's
     copy. `build` owns it; subagents read it before work and append dated, one-line facts
     after. No task state, no secrets, no conversation dumps.
   - `rules.md` holds only this role's scoped rules. House rules stay in `AGENTS.md` /
     `CLAUDE.md`; the instruction file and permission matrix win on conflict.
   - `hooks.md` is the platform-neutral hook specification. It explains events and the
     exit-0 / exit-2 contract, and *each platform adapter translates it into native hook
     config* where hooks exist. Where they do not, leave it as documentation and enforce with
     permission denies. A Markdown file alone enforces nothing.
   - `tasks.md` is an **alias** to the one shared ledger (`.opencode/TASKS.md` on OpenCode,
     or the platform equivalent). `assets/ledger.md` stays the ledger template. Never create a
     second ledger per agent.

   These four files are mandatory for every role. The grill decides their content, not whether
   they exist. Generate them in the current project only — never in the skill's install
   directory or in user/global config.

Keep custom system prompts empty unless the user asks for one. On most platforms an empty
body inherits the harness prompt, which is better tested than anything you will write.

**Skill access:** allow `skill: *` for all agents so globally installed skills are usable.
Deny only `skill: browser` for read-only roles (side-channel). Agents can invoke any skill
installed project-locally or globally.

**Bundled impeccable:** the `impeccable` skill is bundled at `assets/impeccable/` (23MB
including the platform binary; downloads on first run if missing). The `design` critic
uses it via `assets/impeccable/scripts/impeccable <verb>`. No external installation
required — the dependency is self-contained. When generating the `design` agent's
`rules.md`, reference the bundled path: `assets/impeccable/scripts/impeccable context`
and `assets/impeccable/reference/craft-floor.md`. For
an OpenCode Markdown agent that means frontmatter followed by a blank body — model,
description, steps and permissions all belong in frontmatter, not in a prose "Model:"
heading. If the platform requires a body, keep it to routing and constraints, never persona.

For OpenCode specifically, start from the bundled template, then run the structural gate:

```sh
python scripts/check_opencode_roster.py --project <dir> --tier <free|mixed|paid>
```

It fails on object-form permissions, invented top-level keys, pins absent from the catalog,
populated agent bodies, missing fallback plugin, and pins that do not match the selected
tier. Fix every failure before Phase 5. A green checker is necessary but not sufficient —
it does not prove the platform loaded.

## Phase 5 — Verify

Reading the file back proves nothing. Run the platform's own introspection, then a real task.
Full matrix in `references/verification.md`. Treat step 1 as a gate: if the agent list is
empty or shorter than the roster you intended, stop — the config is broken, and the rest of
the checks are meaningless. Do not write a single Done row or checkmark until it passes.
Minimum:

1. The platform lists every agent you created.
2. Each agent binds to the model you pinned — read the model from the agent's own banner or
   debug output, not from the config you just wrote.
3. No unintended system-prompt override.
4. Permissions resolve to the intended matrix, including the read-only roles.
5. One real task completes end-to-end through the orchestrator, and one through a subagent.
6. Failure paths fail loudly **from the checkers**: a fake model id and an invalid variant.
   A missing key must error at run time. Do not test a fake pin by running a prompt — OpenCode
   answers anyway, silently substituting a model (measured 2026-11-30), so a dead pin looks
   healthy. The structural checker and `opencode debug agents` are the only guards.

If the platform has fallbacks, force one in a throwaway copy of the project and record what
actually happened. A fake model id is not a valid trigger for the same reason: it never reaches
the fallback layer. Use a primary that returns a retryable failure (429/503/overloaded), e.g. a
local mock OpenAI-compatible endpoint that always returns 429. A dispatch in a plugin log is
**not** proof the task recovered: in our OpenCode `--standalone` probes the chain dispatched but
the CLI still ended non-zero with the original error event. Only claim a successful switch when
the fallback agent's own output completed. If you cannot show that, mark the chain "configured,
not tested" in the ledger. An untested fallback is a rumour, and an inferred recovery is a guess.

## Phase 6 — Hand off

Tell the user, in this order:

1. How to start the platform so the roster loads (project-scoped config often only loads
   when the tool is rooted at the project).
2. How to switch between primary agents and how to invoke subagents.
3. What will surprise them — silent model switches on quota, roles that cannot run shell,
   the weakest model in the roster and why it still earns its slot.
4. What to run when a model disappears: the pin checker.

Then write the ledger entry. Each Done row must name the evidence: the command and its
output, the task completed, the failure path caught. Do not log unverified work as Done,
and never pre-tick a verification item you have not executed.

5. Grilling on build: tell the user that when they ask to build something, the `plan`
   agent will grill them first (design tree, Q&A tool per round) before routing to
   `coder`. Point them at `references/grilling.md`.

## /roster-long mode (OpenCode only)

A special mode for long-running sessions. Uses `beam-free#max` for `build` and `plan`,
`big-pickle` (bare) for all other roles. Single fallback: `beam-free#xhigh`.

- **Benefit**: near-unlimited usage (big-pickle has the highest free-tier daily cap).
- **Caveat**: no vision support (big-pickle and beam-free are text-only).
- **Not available on other platforms** (OpenCode only).
- Fallback chain: `opencode/beam-free#xhigh` (single hop).

## Phase 7 - Restructure (optional, observed-usage-driven)

After enough real sessions, observed usage data may suggest better pins or chain
order. Run `python scripts/usage_calc.py restructure --project .` to generate a
proposal at `.agent-roster/restructure-proposal.md`. The proposal shows per-role
pin changes, chain reorder, and observed data summary. **Never auto-apply** - show
the proposal to the user and require explicit accept. On accept, update config and
pins, then re-run both checkers. On reject, delete the proposal. Record the
decision in the ledger. Observed data overrides published/community data only when
a model has >= 5 observed samples (configurable via `--threshold`).

## Anti-patterns

- Pinning by reputation. A famous model that the platform does not serve is a dead pin.
- Giving every agent the same model. That is one agent with extra files.
- Custom system prompts on day one. They replace tested behaviour with yours.
- Read-only roles with shell access "just in case". That is the whole point of the role.
- Reporting "configured" when the only evidence is the config file you wrote.
- A slash command that shadows an existing global one. Check the name first; project
  commands usually win silently.
