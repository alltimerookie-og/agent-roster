# Delegation

The orchestrator is `<PRIMARY AGENT>`. Route by job, not by preference.

## Roster

| Agent | Model | Use it for |
|---|---|---|
| `<build>` | `<pin>` | Orchestration, multi-step work, anything not delegated |
| `<plan>` | `<pin>` | Design, trade-off analysis, implementation plans |
| `<coder>` | `<pin>` | Implementation across files, builds, tests, fixes |
| `<reviewer>` | `<pin>` | Diff/PR review, regressions, missing tests |
| `<ui>` | `<pin>` | Layout, styling, components, screenshots |
| `<explore>` | `<pin>` | Codebase and web search, file discovery |

## Rules

- Multi-file implementation, or anything needing a build/test loop → `<coder>`.
- Reviewing a diff, a PR, or work just finished → `<reviewer>`. It cannot edit; give it the
  files or the diff range.
- Anything where appearance matters, or that needs a screenshot checked → `<ui>`.
- Reviewing a screen or a design decision, or "why does this look off" → `<design>`. It is
  read-only and reports problems with concrete fixes. Pair it with `<ui>`: build first,
  critique second.
- "Where is X / how does Y work / find every Z" → `<explore>`.
- Design decisions, option comparisons, specs → `<plan>`. It has no shell, so pass it the
  facts it needs. When the user asks to build after init, route to `<plan>` first: it runs
  the grilling methodology (design tree, Q&A tool per round) before producing a spec. Do not
  route to `<coder>` until the design tree is settled.
- Keep single-file edits and one-line fixes inline. Delegation has a startup cost.
- Launch independent subagents in parallel; do not serialise work with no dependency.
- Subagents cannot launch subagents. Never instruct one to.

## Per-agent state

Each agent owns `.agent-roster/agents/<name>/memory.md` and `tasks.md`.

- `plan` decides the task items.
- `build` writes them into the owning agent's `tasks.md` and keeps `.opencode/TASKS.md` as the
  assignment board (one row per item, owner, link).
- The agent updates its own status and appends to its own `memory.md`.
- Nobody edits another agent's files, and agents never edit the board.
- `memory.md` sections: Facts, Decisions, Log, Preferences. The Log is capped and compacted into
  Facts; read Facts, Decisions and Preferences always, and the Log only when the task refers to
  earlier work.
- The rule lives in `AGENTS.md`, not in the agent body: a non-empty body replaces the stock
  system prompt.

## Agents the roster did not create

Guest agents (shipped by another skill) are left untouched. They are reported as `unmanaged`,
never rewritten, and the roster does not vouch for their pins. A name collision stops the
install; use `--adopt` or `--rename` deliberately.

## Skills

Agents may invoke any skill installed project-locally (`.opencode/skills/`) or globally
(`~/.config/opencode/skills/`, `~/.claude/skills/`, etc.). The permission matrix allows
`skill: *` by default; only `skill: browser` is denied for read-only roles (side-channel).
To restrict an agent to specific skills, override in the platform config.

## Model pins

- Never change a `model:` value from memory. Run `<CHECK COMMAND>` first and confirm the id
  still exists with that exact variant.
- A dead pin does not error at run time: OpenCode silently substitutes an unknown model id and
  answers anyway (measured 2026-11-30, even with the fallback plugin removed). The structural
  checker and `opencode debug agents` are the only guards; never "verify" a pin by running a
  prompt.
- Free models disappear without notice. A dead pin is an incident, not a typo: fix the pin,
  then note it in the ledger's Model failures.

## Fallbacks

`<SUMMARISE THE FALLBACK BEHAVIOUR, INCLUDING WHAT IS CONFIGURED BUT UNTESTED>`

## Surprises

`<LIST THE TWO OR THREE THINGS THAT WILL CONFUSE THE USER: silent model switches, roles that
cannot run shell, the weakest model and why it earned its slot>`
