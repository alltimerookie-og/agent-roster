# {{ROLE}} — hooks

Hooks are deterministic lifecycle scripts. Instructions tell an agent what to know; hooks make
the harness enforce what it must do. A hook is not a suggestion the model may forget — the
harness intercepts an event and runs a script, which decides whether the action continues.

This Markdown file is the **platform-neutral specification** for this agent. It does not run by
itself. Each platform adapter translates the events below into that platform's native hook
config (for example Claude Code's `settings.json`, Cursor's `.cursor/hooks.json`, or Devin
Local's `.devin/hooks.v1.json`). Where a platform has no hooks, say so plainly and enforce the
rule with a permission deny instead.

## Events

| Event | When it fires | Typical use |
|---|---|---|
| `sessionStart` | Session boots | Inject current model pins and repo context |
| `preToolUse` | Before a tool call | Block edits to secrets; require approval for destructive commands |
| `postToolUse` | After a tool call | Run a formatter or linter after a file write |
| `subagentStart` / `subagentStop` | Around a delegated task | Log which role ran and which model it used |
| `beforeShellExecution` | Before a shell command | Gate network calls, pushes, deletions |
| `afterFileEdit` | After a write | Format, lint, or record the diff |
| `stop` | Agent claims it is finished | Run the test suite; block completion on failure |
| `sessionEnd` | Session closes | Write an audit trail |

## Contract

The harness pauses at the event, runs the script with the event payload on stdin, and reads the
result from exit status or JSON:

- **Exit 0** — allow the action to proceed.
- **Exit 2** — block the action; the error text is fed back to the agent so it must fix the
  problem before continuing.
- Other non-zero exits — hook failure. Some platforms fail open (the action proceeds), so do
  not rely on them for security; set the platform's fail-closed option where it exists.

Keep hook scripts short, deterministic and local. A hook must not call a paid model or a
network service unless the grill explicitly allowed it.

## Hooks for this role

{{HOOKS}}

## Off-platform roles

If the platform has no native hook mechanism, leave `{{HOOKS}}` as documentation and put the
hard rules into the agent's permission matrix. Do not claim enforcement you have not configured.
