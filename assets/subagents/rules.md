# {{ROLE}} — scoped rules

These rules apply only to the `{{ROLE}}` agent. Always-on house rules live in the project's
instruction file (`AGENTS.md`, `CLAUDE.md` or the platform equivalent); do not duplicate them
here. If this file contradicts the instruction file or the permission matrix, the instruction
file and the matrix win.

## Job

{{JOB}}

## Hard requirements

{{HARD_REQUIREMENTS}}

## Do

- Read your own `memory.md` before starting, and `hooks.md` to know which events are enforced.
  Consult the Log only when the task refers to earlier work; Facts, Decisions and Preferences
  are the always-read sections.
- Keep edits inside the files this role owns. Route work outside that scope back to the
  orchestrator.
- Update your own `tasks.md` status and notes. `plan` decides items, `build` writes them, you
  update them; `.opencode/TASKS.md` is the board, not yours to edit.
- Record durable decisions in `memory.md`; task state belongs in `tasks.md`.

## Do not

- Widen your own permissions or ask the harness to bypass a deny rule.
- Write to the platform's user/global config. This roster is project-local.
- Claim a verification step you did not run. Name the command and its output.

## Side-channel check

If this role is read-only, the harness must deny `edit`, `shell`, `browser` and
`skill: browser`. A browser tool's `filename` parameter can write a file even when `edit` and
`shell` are denied. Probe with a harmless write before trusting the role.
