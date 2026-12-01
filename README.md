# agent-roster

**A skill that creates a local agent harness for each project.**

Install it once per platform, invoke it from any project, and it builds a small,
deliberately specialised team — an orchestrator plus planner, implementer, reviewer, UI and
explorer specialists — entirely inside that project. Nothing is written to global config;
every agent, model pin, permission, fallback chain, command, ledger and checker lands in the
project you invoke it from.

A portable skill for coding agents. It interviews you about the work, reads the models your
platform can actually reach, assigns one model per role, writes the native config, and then
proves the roster loaded by running the platform's introspection and real tasks.

No API keys. No network calls from the skill. No third-party Python packages.

```
you ──▶ grill ──▶ platform catalog ──▶ roster config ──▶ introspection + real task
```

---

## Why

Most "agent setup" advice is a list of model names and a config file that may or may not be
valid. That produces rosters that look impressive and fight the actual work: every agent on
the same model, read-only roles that can still edit, fallback chains that were never tested
and pins for models the platform does not serve.

This skill takes the opposite position:

- **Grill first.** Budget, privacy, workload and risk tolerance change the mapping. They get
  settled before a file is written.
- **Pin from evidence.** A model must appear in the platform's own catalog output. Unmeasured
  is not the same as good, and a guess is not a pin.
- **Verify by running.** A config file is not a result. The platform's agent list and a real
  task are.

---

## What it does

Given a project and a short interview, it produces:

- **A role roster**, `build` (orchestrator), `plan`, `coder`, `reviewer`, `ui`, `explore`
  plus an optional read-only `design` critic (uses the **bundled** `impeccable` skill
  for audit/critique/polish/harden). Drop the roles you do not need.
- **One distinct model per agent**, with variants pinned explicitly where the model has them.
  Models with no variants are pinned bare.
- **Real permission boundaries**, read-only means the platform denies edits and shell, not a
  sentence in a prompt asking nicely.
- **Skill access** — agents can invoke any skill installed project-locally or globally;
  only `skill: browser` is denied for read-only roles (side-channel).
- **Fallback chains**, native where the platform supports them, plugin- or gateway-based
  where it does not, and an explicit "this platform has none" where that is the truth.
- **Delegation docs** (`AGENTS.md`, `CLAUDE.md`, rules files) so the orchestrator routes work
  to the right specialist.
- **A durable task ledger** with Done / In progress / Blocked / Next / Model failures, plus
  a `tasks.md` alias inside every agent's scoped folder.
- **Four scoped files per agent**, `memory.md` (shared subagent memory), `rules.md` (role
  rules), `hooks.md` (platform-neutral hook spec translated to native hooks where supported)
  and `tasks.md` (alias to the one ledger). All are written into the project, not the skill.
- **Two checkers**, a platform-agnostic pin/variant checker and an OpenCode structural
  checker that catches silently dropped config.

---

## Supported platforms

The skill ships with a capability matrix and per-platform schema notes. Coverage includes:

| Platform | Roster construct | Per-role model | Native fallback | Per-agent fallback |
|---|---|---|---|---|
| OpenCode | agents | yes | plugin (shared chain only) | No (one shared chain for the whole roster) |
| Claude Code | subagents | yes | `fallbackModel` | Yes |
| Codex CLI | custom agents | yes | no | No |
| Roo Code | custom modes | sticky (UI) | no | No |
| Zed | profiles + `subagent_model` | yes | no | No |
| Continue | model roles | yes | no | No |
| Aider | architect / editor | two models | no | No |
| Windsurf / Devin Local | subagents + rules | yes | Adaptive + Fusion | Yes |
| Cursor | subagents | yes | compatible-model fallback | Partial |
| Gemini CLI | agents + `modelChains` | yes | `modelChains` | Yes |
| GitHub Copilot | `.agent.md` | yes | no | No |
| Cline | modes / rules | runtime spawn only (no declarative agent schema) | no | No |
| Goose | recipes + rules | per-recipe pin | no | No |
| Amazon Q / Kiro CLI | rules only (Q) / `.kiro/agents/` JSON or MD (Kiro V3) | vendor models (Q) / per-agent (Kiro V3) | no | No |

The dedicated adapters are checked against official documentation. The lighter adapters are
documented leads: the skill re-verifies their keys before writing and says so when a platform
cannot express the roster honestly, for example, Amazon Q cannot reach third-party models.

---

## Tiers

The skill builds one of three rosters. A tier changes **only the candidate model pool**, roles, permissions and fallback ordering are identical across all three.

| Tier | Pool | Command |
|---|---|---|
| `free` | Free models only | `/roster-free` |
| `mixed` | Free + paid, paid only where it earns its cost | `/roster-mixed` |
| `paid` | Paid models only | `/roster-paid` |
| `long` | OpenCode only: beam-free (max) for build/plan, big-pickle for all others | `/roster-long` |

The command files are shipped as concrete assets in `assets/commands/`. Copy them to
`.opencode/commands/` on OpenCode or `.claude/commands/` on Claude Code:

- `init.md` → `/init`, tier chosen during the grill (defaults to `free`).
- `roster-free.md`, `roster-mixed.md`, `roster-paid.md` → each runs the skill with that tier
  fixed, so the user never has to remember the tier name.

Each writes only into the current project. On platforms without slash commands, the grill asks
which tier to use, defaulting to `free`.

**How free is classified:** published price `0`, an explicit free-tier flag, or (on OpenCode)
an id containing `-free` or a `freellmapi/` provider. Unknown prices are excluded from a
`free` roster and treated as paid elsewhere. Paid providers are never hardcoded, the grill
asks which keys the user has.

**Fallback order is native-first for every tier:** native platform models (siblings, then
cross-provider native), then third-party providers (`openrouter`, `huggingface`) only when
every native option is exhausted, then a local router (`freellmapi`) last, then
`big-pickle` as the absolute last resort. A third-party model never appears ahead of a
native model that can still do the job, and `big-pickle` (which trains on inputs) is always
last. Training hops require per-hop user consent recorded in `pins.json`
(`fallback_consent`). On OpenCode, `opencode-runtime-fallback` v0.3.1 reads only the
top-level `options.fallback_models`; its `options.agents.<name>.fallback_models` are ignored
(verified from the plugin source and log). So there is **one shared chain for the whole
roster** - do not write per-agent lists. Hopping is uncapped: it stops when a model under
its usage limit responds, or all candidates are exhausted. If the user has no third-party
provider and no freellmapi, the chain is just native consented hops + `big-pickle`. The
structural checker fails when the effective chain is missing, misordered, out of tier, or
has `big-pickle` anywhere but last:

```bash
python scripts/check_opencode_roster.py --project . --tier free   # or mixed, paid
```

`free` and `paid` reject pins of the opposite class. `mixed` accepts both classes by design, it is a valid pool, not a third classifier.

**Verification status of the tiers:** `free` has been run end to end. `mixed` and `paid` are
**classifier-tested only**, no live run has been done with a paid provider key, so they are
recorded as configured but untested. Do not treat a green `--tier mixed` or `--tier paid` as
proof that a paid provider responded.

### Quota reality (free tier)

Free-tier quotas are **unpublished and dynamic**. OpenCode does not publish per-model daily
request/token caps; community reports (Reddit, blogs) suggest ~200 req/day for big-pickle and
~1,000 req/day for deepseek-v4.1-flash, with resets every 7-14 hours. These are unofficial
and may have changed. The skill never invents quota numbers. Use `scripts/usage_calc.py`
during real sessions to build **observed** usage data (stored under `observed` in
`models.json` and rendered in `MODELS.md`). The registry checker validates the shape of
`usage_limits` (source_type: official/directory/community) but does not require it.

---

## Install once, configure per project

The repository **is** the skill, and the same steps work on **any coding platform/agent**
(OpenCode, Claude Code, Cursor, Windsurf, Zed, Continue, Aider, Roo Code, Copilot, Cline,
Gemini CLI, and anything else that loads skills by folder).

**Universal install (preferred):**

1. Copy the repo link **or** download the repo as a **zip**.
2. Give it to the agent/platform you use and ask it to set the skill up for you.

The agent handles the rest — extracting, placing it in the right global/user skills directory,
and confirming it loads.

**Manual install (optional):** clone it yourself into that platform's user/global skills
directory, then invoke it from any project:

```
OpenCode    ~/.config/opencode/skills/agent-roster
Claude Code ~/.claude/skills/agent-roster
Cursor      ~/.cursor/skills/agent-roster   (or .cursor/skills/agent-roster in the project)
Windsurf    ~/.codeium/windsurf/skills/agent-roster
Zed         ~/.config/zed/skills/agent-roster
Continue    ~/.continue/skills/agent-roster
Aider       ~/.aider/skills/agent-roster
```

A project-scoped copy also works if you only want the skill in one repo, but global install
is the intended setup: **one skill, many projects**. If your platform isn't listed, use its
global/user skill or plugin directory, or point the skill tool at this folder if it can load
skills by path.

### What the invocation writes

The skill's install directory is never a destination for roster files. Every invocation
configures **only the project you invoke it in**:

- Resolve the project root from where you were invoked, not from the skill's location.
- Write agents, config, slash commands, ledger, catalog and checkers into that project
  (`opencode.jsonc` + `.opencode/` for OpenCode, `.claude/` + `CLAUDE.md` for Claude Code, and
  the project-level equivalents elsewhere).
- Never write into user/global config (`~/.config/opencode/agents/`, `~/.claude/agents/`
  `~/.agents/`, etc.). Reading global config to detect conflicts is fine; modifying it is not.
- If the platform service is rooted outside the project, stop, project agents will not load.
  Do not "fix" it by writing them globally.
- One invocation = one project. A new project needs a new grill and new pins; never copy a
  roster between projects without re-checking catalog, tier and permissions.

**Requirements:** Python 3.8+ for the checkers. Nothing else.

---

## Quick start

From the **project root**, ask in plain language:

> Set up an agent roster for this project.

Or invoke the skill by name. If you already know the answers, put them in the first message;
the skill treats them as the interview and states anything it inferred. The roster lands in
that project; installing the skill globally does not make the agents global.

It asks in small batches about five things that actually change the result:

1. **Workload**, what the repo does, test/build commands, size, biggest file.
2. **Roles**, which specialists you want, which must be read-only, whether vision is needed.
3. **Trade-offs**, rank quality, speed, cost, context and privacy; budget; 429 behaviour.
4. **Risk**, commands that must ask first, subagent depth, ledger location, model likes and
   dislikes.
5. **Tier**, `free`, `mixed` or `paid`. A slash command pre-answers it; otherwise `free` is the
   default if the user will not say.

Headless runs infer from the repo, state the assumptions, mark pins provisional and proceed.

---

## Slash commands

Shipped in `assets/commands/`; copy them to `.opencode/commands/` (OpenCode) or
`.claude/commands/` (Claude Code). Each writes only into the current project.

| Command | Tier | What it does |
|---|---|---|
| `/init` | chosen in the grill (default `free`) | Run the full skill; the grill settles the tier. |
| `/roster-free` | `free` | Build a roster from free models only. |
| `/roster-mixed` | `mixed` | Free + paid, paid only where it earns its cost. |
| `/roster-paid` | `paid` | Build a roster from paid models only. |
| `/roster-long` | `free` (OpenCode only) | Long-session roster: beam-free at max for build/plan, big-pickle for all other roles, single fallback to beam-free at xhigh. Near-unlimited usage; no vision. |
| `/roster-restructure` | (any) | Propose a roster restructure based on observed usage data. Never moves a pin silently. |

On platforms without slash commands, the grill asks which tier to use, defaulting to `free`.

---

## How it works

```
detect → grill → read catalog → map roles → write config → verify → hand off
```

**1. Detect.** Repo markers decide the platform. If several platforms are in play, each gets
its own roster.

**2. Grill.** Five decisions get settled: workload, what you optimise for, what may leave the
machine, what must never run unattended, and the tier.

**3. Read the catalog.** Models come from the platform's own enumeration command or endpoint
with a source and a timestamp. A pin that is not in that output does not exist.

**4. Map roles.** Hard filters first (vision, context, tool calling, privacy), then role
weights, then judgement. One distinct model per agent where the catalog allows it.

**5. Write the config.** Native schema only. Copy a template, change values, keep agent
system prompts empty so the tested harness prompt is inherited.

**6. Verify.** Run the platform's introspection, then a real task through the orchestrator
and one through a subagent. Force a failure path. Only then write the ledger.

### The three hard gates

These stop the run; they are not suggestions.

- **Catalog gate**, if you cannot capture the platform's catalog output, the catalog step
  failed and nothing may be pinned from memory.
- **Schema gate**, never freehand a config. On OpenCode, object-form `permissions` or an
  unsupported top-level key silently discards the entire `agents` block. Start from
  `assets/opencode-roster.template.jsonc`.
- **Introspection gate**, an empty agent list means the roster does not exist, whatever the
  files say. No Done row until it passes.

---

## What gets written

A typical OpenCode run produces:

```
opencode.jsonc                  roster config + fallback plugin options
.opencode/agents/*.md           specialist definitions (frontmatter, empty body)
.opencode/commands/init.md           /init
.opencode/commands/roster-free.md    /roster-free
.opencode/commands/roster-mixed.md  /roster-mixed
.opencode/commands/roster-paid.md   /roster-paid
AGENTS.md                       delegation and routing rules
catalog.json                    captured model catalog (or .agent-roster/catalog.json)
pins.json                       agent → model map used by the checker
.opencode/TASKS.md              durable ledger (the one source of truth)
check_pins.py                   pin/variant checker
.agent-roster/agents/
  build/
    memory.md                   shared subagent memory (same body in every agent)
    rules.md                    role-scoped rules
    hooks.md                    platform-neutral hook spec, translated per platform
    tasks.md                    alias to .opencode/TASKS.md
  plan/                         same four files
  coder/                        same four files
  reviewer/                     same four files
  ui/                           same four files
  explore/                      same four files
  design/                       same four files (when the role is included; needs impeccable skill)
```

Every role, including `build`, gets its own four files. `memory.md` is shared between
subagents; `tasks.md` never becomes a second ledger. Other platforms get the equivalent files
in their native locations and schema.

---

## Checkers

### Pin and variant checker

Platform-agnostic: it reads two JSON files, so it works with any platform that can dump a
catalog.

```bash
python scripts/check_pins.py --catalog catalog.json --pins pins.json
python scripts/check_pins.py --catalog catalog.json --pins pins.json --strict-distinct
python scripts/check_pins.py --catalog catalog.json --pins pins.json --json
```

Exit `0` means every pin resolves. Exit `1` means a dead id, an invalid variant, a missing
vision requirement, insufficient context, or (with `--strict-distinct`) two agents sharing a
model. Warnings flag unpublished context or benchmark data, which the skill deliberately does
not invent.

### OpenCode structural checker

```bash
python scripts/check_opencode_roster.py --project . --tier free   # or mixed, paid
```

It fails on object-form permissions, unsupported keys, pins absent from the captured catalog,
non-empty agent bodies, a missing fallback plugin, and pins that do not match the selected
tier. This is the check that catches a config which looks valid but loads zero agents.

Neither checker proves the platform loaded anything. Follow with the platform's own command:

```bash
opencode debug config      # which config files loaded and what was parsed
opencode debug agents      # resolved agents, models, variants, permissions
opencode plugin list       # fallback plugin installed
```

---

## Definition of done

- [ ] Every pin belongs to the selected tier (`free` / `mixed` / `paid`); on OpenCode the
      structural checker passes with `--tier <tier>`.
- [ ] Every agent appears in the platform's own agent list.
- [ ] Each agent binds to the pinned model, read from the platform, not the file.
- [ ] No unintended system-prompt override.
- [ ] Permission matrix resolves as intended, including read-only roles.
- [ ] One real task completes through the orchestrator.
- [ ] One real task completes through a subagent.
- [ ] Failure paths fail loudly from the checkers (fake model id, invalid variant) and at run
      time for a missing key. Do not test a fake pin by prompting it: the runtime substitutes
      a model silently.
- [ ] Fallback forced once, or recorded as "configured, not tested".
- [ ] Ledger has a Done row naming the evidence.

---

## Repository layout

```
SKILL.md                            workflow, hard gates, anti-patterns
README.md                           this file
LICENSE                             MIT licence
references/
  grilling.md                       interview methodology (design tree, Q&A rounds)
  selection.md                      hard filters, evidence tiers, role weights
  verification.md                   definition of done, failure-path tests
  real-world-test.md                A/B setup, measures, recorded file layout, caveats
  platforms/
    README.md                       capability matrix and fallback summary
    opencode.md                     \
    claude-code.md                   |
    codex.md                         | verified adapters:
    roo-code.md                      | paths, schema, examples
    zed.md                           | introspection commands
    continue.md                      |
    aider.md                         |
    windsurf.md                     /
    lightweight-platforms.md        Cursor, Gemini CLI, Copilot, Cline
                                    Amazon Q / Kiro, Goose (leads to re-verify)
assets/
  impeccable/                      bundled impeccable skill (audit/critique/polish/harden)
    scripts/impeccable             launcher (binary downloads on first run)
    reference/                     craft-floor, audit, critique, etc.
  subagents/
    memory.md                       shared subagent memory template
    rules.md                        role-scoped rules template
    hooks.md                        platform-neutral hook spec template
    tasks.md                        ledger alias template
  ledger.md                         ledger template with evidence column
  delegation.md                     routing doc template
  catalog.example.json              catalog file shape
  pins.example.json                 pins file shape
  opencode-roster.template.jsonc    known-good OpenCode config skeleton
  opencode-agent.template.md        frontmatter + empty body
  commands/
    init.md                         /init
    roster-free.md                  /roster-free
    roster-mixed.md                 /roster-mixed
    roster-paid.md                  /roster-paid
    roster-long.md                  /roster-long (OpenCode only)
scripts/
  check_pins.py                     pin/variant checker
  check_opencode_roster.py          OpenCode structural checker
  check_registry.py                 model registry validator
  rank_models.py                    per-role model scoring
  render_registry.py                renders MODELS.md
  usage_calc.py                     live usage tracker (record/summary/apply)
  mock_429.py                       deterministic 429 provider for fallback tests
```

---

## Design principles

- **One distinct model per agent.** Duplicates waste the diversity a roster exists for.
- **Empty system prompts on day one.** The harness prompt is better tested than a persona
  written in a config file.
- **Read-only by permission.** A role that cannot edit is defined by a deny rule, not prose.
- **No invented data.** Missing context windows, prices and benchmark scores stay missing.
- **Say what the platform cannot do.** A reduced roster with an honest note beats an invented
  key.
- **Evidence or it did not happen.** Every verification claim names the command and its
  output.

---

## Limitations

- The lighter platform adapters are documented leads. The skill re-verifies their keys before
  writing; if it cannot, it stops rather than guessing.
- Schemas drift. Re-check the linked platform documentation after an upgrade.
- Free-tier quotas are shared across agents. Without a fallback plugin or gateway, a 429 stops
  the run.
- A roster is not a benchmark. Model choice is defensible from catalog data and role fit, not
  from a promise that it is "the best".

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `opencode debug agents` returns `[]` | Object-form `permissions`, a top-level `fallback`, or an unsupported key | Run `check_opencode_roster.py`; rebuild from the template |
| A pin looks healthy but is dead | OpenCode silently substitutes an unknown model id at run time | Run `check_pins.py` + `check_opencode_roster.py`; never test a pin by prompting it |
| A pin is reported dead | The model was removed or renamed | Re-run the catalog command; update config, `pins.json` and the delegation doc |
| Invalid variant | Variant not offered by the live model | Pin bare, or use a listed variant |
| A fallback-recovered run exits 1 | The original error event stays in the stream | Decide success from a completed assistant message, not the exit code |
| `check_opencode_roster.py` says "no catalog" | It defaults to `./catalog.json`, but the skill writes `.agent-roster/catalog.json` | Pass `--catalog .agent-roster/catalog.json`, or use the updated checker |
| `big-pickle` not last in chain | Checker enforces big-pickle as the absolute last hop | Reorder `fallback_models` so big-pickle is final |
| Reviewer pin is unavailable | Upstream model returns "Model is unavailable" (non-retryable) | Re-pin from `opencode models` + a plain-reply probe; the chain cannot cover it |
| `Model is unavailable` on a chain hop | That hop is dead upstream | Probe each hop before the forced 429; replace or drop it |
| Read-only role still edits | Ordered rules use last-match wins; a later allow overrode the deny | Inspect resolved permissions, not the source |
| Every agent hits 429 | Shared free quota; no fallback installed | Configure the fallback plugin or gateway; log the switch in Model failures |
| Project agents do not load | Tool started outside the project root | Restart from the project, or use the platform's standalone/project flag |
| Agent can't use a skill | `skill: *` not allowed, or skill not installed | Add `{ "action": "skill", "resource": "*", "effect": "allow" }` to the agent's permissions; install the skill project-locally or globally |
| `design` critic fails | Bundled `impeccable` binary missing or not executable | Run `assets/impeccable/scripts/impeccable context` once; the binary downloads on first run |

---

## Real-world test

Two runs are recorded here: the original Poké-app build below, and a smaller measured Python
task at the end of the section.

A small A/B run: the **same 83-word prompt** and the **same model** (`opencode/hy4-flash-free#high`)
were given to two identical project skeletons, one with the roster, one without. Task: build a
dependency-free full-stack Poké lookup app backed by the free, no-auth PokeAPI.

The prompt was first tightened with `optimizing-prompts`, then reused verbatim in both runs so
the only variable was the roster config. Full notes are in
[`references/real-world-test.md`](references/real-world-test.md). Neither generated app was
retained, so the test is recorded evidence, not a runnable example.

Recorded file layout (structure from the test notes, **not** a literal diff, the without-roster
tree was a scratch directory and is not committed):

```
with roster                     without roster
-------------------------------  -------------------------------
package.json                    (no package.json recorded)
server.js                       normalize.js
pokemon.test.js                 server.js
public/index.html               test/
opencode.jsonc                  public/index.html
```

| Measure | With roster | Without roster |
|---|---|---|
| Result | Completed | Completed |
| Source files | 3 (`server.js`, `test`, `public/index.html`) | 4 (`normalize.js`, `server.js`, `test/`, `public/index.html`) |
| Tests | `npm test` 2/2 pass | `npm test` 3/3 pass |
| Live API | 200 for `pikachu`; 400 for missing name | 200 for `pikachu`; 404 for unknown name |
| Runtime check | Static page + error path via curl | Static page + result card in a real browser |
| Delegation | `build` routed to `coder`, then verified and smoke-tested itself | Single agent did everything |
| Read-only probe | Reviewer denied the write after hardening | General agent created the file |

### Benefits observed

- **Routing happened without being asked.** The orchestrator read the delegation doc, picked
  `coder`, and then did its own verification pass, tests and a runtime smoke test, before
  reporting done.
- **Permissions are real boundaries.** After hardening, the read-only reviewer refused a write
  and the file was not created. The no-roster agent created it.
- **Failures get recorded.** When the first with-roster run hit a rate-limited subagent, the
  orchestrator logged the failure in the ledger and retried rather than silently degrading.
- **Native-first fallback is now enforced.** The first run pinned `freellmapi` and had no native
  fallback; it stalled. Rebuilding the roster with native pins and native-first chains let the
  same task finish.

### Drawbacks observed

- **It costs more tokens and time.** The orchestrator delegated, retried and verified; the
  single agent went straight to implementation. For a tiny app the extra coordination is
  visible overhead.
- **A read-only role is not automatically safe.** The reviewer initially bypassed `edit` and
  `shell` denies through a browser tool's `filename` parameter and created the file anyway.
  The skill now denies `browser` and `skill: browser` for read-only roles; that gap is exactly
  why the live probe exists.
- **Free quotas are shared.** A rate-limited subagent can stall a run even with a fallback
  plugin if every fallback entry points at the same exhausted provider.
- **Coverage is uneven.** The no-roster run split the normalizer into its own module and did a
  real browser check; the roster run did a curl smoke test. More agents do not guarantee a
  better result, they guarantee more checks only if you verify.
- **n=1.** Same model family, global agents still present in the no-roster project, and paid
  tiers untested without keys. Treat this as a demonstration, not a benchmark.
- **Fallback needed a valid trigger.** A dispatch was logged on rate-limit errors, but the CLI
  still ended with the original error, and per-agent chains are ignored by v0.3.1. Use the
  top-level chain; do not claim a task recovered unless its output actually succeeded. A later
  test (2026-11-30) proved recovery with a forced 429 — see "Verification status".

### Second run, measured (2026-11-29)

A smaller, fully retained A/B on a Python fixture (`calc.py` with `add` only, plus a failing
`subtract` test). Same prompt and model in both arms:

| Measure | With roster | Without roster |
|---|---|---|
| Steps | 9 | 5 |
| Tokens (all) | 236,673 | 103,438 |
| Tokens (non-cache) | 31,873 | 23,566 |
| Wall clock | 76.8 s | 34.3 s |
| Result | `pytest` 2/2 | `pytest` 2/2 |
| Extra work | installed pytest, then re-ran the suite | none |

Both arms wrote the same three-line `subtract` implementation. Both trees are kept under
`temp-test/ab/{with-roster,without-roster}` for a literal diff — unlike the Poké run, nothing
was discarded. Still n=1; read it as a demonstration, not a benchmark.

---

## Verification status

Validated on 2026-11-28:

- `quick_validate.py` → `Skill is valid!`, exit 0.
- End-to-end run in a scratch OpenCode project with five pinned models.
- `check_pins.py --strict-distinct` → exit 0.
- `check_opencode_roster.py` → exit 0.
- `opencode debug agents` listed every generated agent with its bound model (this echoes the
  config; it does not prove the model resolves — that is `check_pins.py`'s job).
- Orchestrator and subagent tasks completed.
- A read-only agent denied a write; fake-id and invalid-variant cases failed loudly in the
  checkers. (Later measurement, 2026-11-30: the *runtime* does not reject a fake pin — see
  below.)
- `mixed` and `paid` tiers: pin classification verified, **live paid-provider run not performed**
  (no key available). Fallback dispatch is logged, but task recovery through `opencode run`
  was not achieved on that date (superseded 2026-11-30 — see the table below).

Re-validated on 2026-11-29 and 2026-11-30 in `temp-test/` (project-local skill install, no
global writes). Every run used `opencode run --standalone --auto --format json` on free models,
so reported cost was `0.0` throughout:

| Run | Steps | Tokens (all) | Tokens (non-cache) | Wall clock | Result |
|---|---|---|---|---|---|
| Free `/init`, 5 roles | 27 | 1,725,843 | 174,483 | 347.4 s | PASS, quality **93/100** |
| A/B with roster | 9 | 236,673 | 31,873 | 76.8 s | `pytest` 2/2 |
| A/B without roster | 5 | 103,438 | 23,566 | 34.3 s | `pytest` 2/2 |
| Fallback, forced HTTP 429 | — | — | — | 3.9 / 4.0 s | recovered twice |

- **Checks:** `check_opencode_roster.py --catalog .agent-roster/catalog.json --tier free`
  → exit 0; `check_pins.py` → exit 0; `opencode debug agents` lists all five roles with their
  pinned models.
- **Probes:** `build` → `ROSTER-PRIMARY-OK` (5.6 s); delegation to `explore` → `README.md`
  (25.7 s); `plan` refused to create a file; `reviewer` was upstream-unavailable on
  `tidepool-alpha-free` and was re-pinned to `nemotron-3.5-super-vl-free` on 2026-11-30
  (probe `REVIEWER-PROBE-OK`, 4.5 s).
- **Failure paths:** a fake pin and an invalid variant fail in the checkers (exit 1); a missing
  provider fails at run time (`provider.no-route`). A fake pin does **not** fail at run time —
  OpenCode 2.1.4 silently substitutes an unknown id, even with the fallback plugin removed, so
  the checker is the only guard.
- **Fallback:** recovery proven with a deterministic 429 primary (local mock provider). Plugin

### Phase D completion (2026-11-30)

- `temp-test/e2e-free` regenerated onto the 3-entry native-only fallback chain (no
  self-fallback, no `freellmapi/auto`); `check_opencode_roster.py --tier free` exits 0;
  `opencode debug agents` lists all five roles with their pinned models.
- Registry subsystem shipped and verified: `check_registry.py`, `rank_models.py`
  (`--role all`, `--tier`), `render_registry.py` (writes `.agent-roster/MODELS.md`),
  `assets/registry/models.schema.json`, `assets/registry/MODELS.template.md`,
  `assets/commands/models-refresh.md`.
- `assets/opencode-roster.template.jsonc` fallback chain corrected to 3 native hops;
  `scripts/mock_429.py` promoted from `temp-test/`.
- `quick_validate.py` -> `Skill is valid!`; internal link check -> 0 broken.
- Free-tier skill development is complete. Mixed/paid remain classifier-tested only
  (no paid key); next-version features (usage-aware selection, third-party primary pins)
  remain deliberately deferred.
  log: `Planned fallback … mock429/always-429 -> opencode/beam-free`, then
  `V2 fallback dispatched`; the fallback's own output completed (`FALLBACK-429-OK`), twice. The
  CLI still exits 1 because the original error event is emitted, so exit code alone understates
  a recovered run.
- **Adapters:** all six re-verified on 2026-11-30 (Cursor, Gemini CLI, GitHub Copilot, Cline,
  Amazon Q / Kiro CLI, Goose).
- **Not covered:** live `mixed` and `paid` runs (no paid provider key); tier classification only.

Full measurements and per-test detail: [`temp-test/TEST-REPORT.md`](temp-test/TEST-REPORT.md).

The first draft of that run failed with a silently dropped `agents` block. The hard gates
templates and structural checker in this repository are the direct result. The Poké A/B run
then exposed the read-only side-channel and the third-party fallback trap; native-first
fallbacks and browser/skill denies are the direct result of that.

---

## Contributing

Issues and pull requests are welcome, especially:

- A platform adapter that has drifted from its official schema.
- A capability the matrix claims but the platform does not actually support.
- A failure path the checkers miss.

Please include the platform version and the command output that demonstrates the problem.
Schema claims without a source link will be treated as leads, not facts.

---

## Next version (planned)

Two things the current skill deliberately does not do. They are written down here so a
later build can pick them up without re-deriving the design, and so nobody mistakes them
for features that already ship.

1. **Usage-aware model selection and thinking budget.** Today the grill settles budget,
   privacy and risk, but the mapping is a one-shot choice: each agent gets one model and
   one effort variant. The next version should make selection a function of the platform's
   daily or monthly limit against the capability and performance ratio of each candidate,
   platform-agnostic, so it works wherever a quota is exposed (OpenCode's per-provider
   free quotas, Claude Code's rate limits, gateway dashboards, and similar). Concretely:
   record the limit and observed throughput in the catalog, weight candidates by
   capability per token and by latency, and assign a thinking/reasoning budget per role
   that fits inside the limit instead of always pinning the highest effort. The same role
   would keep a higher effort on a paid pool and drop to a balanced or bare variant on a
   tight free pool, with the trade-off written into the ledger. This requires limit data
   the skill currently refuses to invent, which is why it is not in this version.

2. **Model roster support for third-party-provider-based agents.** Today the skill pins
   `opencode/*` models and uses third-party providers (OpenRouter, freellmapi, Hugging
   Face) only as fallback, and only OpenCode is exercised end to end. The next version
   should support building a roster whose primary pins come from third-party providers
   when the platform can reach them, under the same evidence rules (catalog, variants,
   provenance) and the same permission and fallback machinery. That means per-platform
   catalog enumeration for those providers, tier classification that does not assume
   "free means OpenCode free", and honest documentation of which platforms actually
   expose third-party model selection.

Both are deliberately out of scope of this version: the first needs limit data the skill
will not fabricate, and the second needs live verification on each platform before any
claim can be made.

---

## License

MIT, see [`LICENSE`](LICENSE). You may use, modify and redistribute this skill, including
commercially, as long as the licence notice is kept.
