---
description: Build an agent roster using only free models, with native-first fallbacks and third-party providers as a last resort
---

Use the `agent-roster` skill to set up an agent roster in this project with the **free** tier.
The skill may be installed globally, but this invocation writes **only into the current project
root** — agents, config, commands, ledger and checkers. Never write into the platform's
user/global config.

Tier rules for this run:

- Candidate pool: free models only. A model is free if its catalog price is 0, it is marked as a free tier, or (on OpenCode) its id contains `-free` or its provider is `freellmapi`. Unknown prices are excluded from a free roster.
- Fallback chains: native platform models first, then third-party providers only when every native option is exhausted. Every fallback member must be free.
- No paid provider may appear in a pin or a fallback chain, including as a last resort.

Run the full grill unless the user's message already answered it. Verify with the platform's own introspection and a real task before writing any ledger entry. On OpenCode, run `python check_opencode_roster.py --project . --tier free` before introspection.
