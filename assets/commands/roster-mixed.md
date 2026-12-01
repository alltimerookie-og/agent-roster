---
description: Build an agent roster using free and paid models, paid only where it earns its cost, with native-first fallbacks
---

Use the `agent-roster` skill to set up an agent roster in this project with the **mixed** tier.
The skill may be installed globally, but this invocation writes **only into the current project
root** — agents, config, commands, ledger and checkers. Never write into the platform's
user/global config.

Tier rules for this run:

- Candidate pool: free and paid models the platform can reach. Prefer free where quality ties; spend on roles that benefit most (usually `build`, `coder`, `reviewer`, `ui`).
- Ask which paid providers the user already has keys for. Never hardcode a paid provider list.
- Fallback chains: native platform models first, then third-party providers only when every native option is exhausted. A `mixed` chain may contain both free and paid models, but the order must be by role fit and native-first, not by convenience.
- Write down the cost trade for every paid pin.

Run the full grill unless the user's message already answered it. Verify with the platform's own introspection and a real task before writing any ledger entry. On OpenCode, run `python check_opencode_roster.py --project . --tier mixed` before introspection.
