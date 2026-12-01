---
description: Initialise an agent roster for this project (tier chosen during the grill, defaults to free)
---

Use the `agent-roster` skill to set up an agent roster in this project. The skill may be
installed globally, but this invocation writes **only into the current project root** — agents,
config, commands, ledger and checkers. Never write into the platform's user/global config.

Tier is not fixed by this command. Run the full grill and let the tier (`free`, `mixed` or
`paid`) be settled there, defaulting to `free` if the user will not say. If the user already
named a tier in their message, treat it as the answer and proceed.

Whichever tier results, apply its rules: candidate pool, fallback chains and checker
invocation all follow the selected tier. On OpenCode, run
`python check_opencode_roster.py --project . --tier <tier>` before introspection.

Verify with the platform's own introspection and a real task before writing any ledger entry.