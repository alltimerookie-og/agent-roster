---
description: Build an agent roster using paid models only, with native-first fallbacks and third-party providers as a last resort
---

Use the `agent-roster` skill to set up an agent roster in this project with the **paid** tier.
The skill may be installed globally, but this invocation writes **only into the current project
root** — agents, config, commands, ledger and checkers. Never write into the platform's
user/global config.

Tier rules for this run:

- Candidate pool: paid models only. A model is paid if its catalog price is above 0, or (for models with no price data) if it is not recognisably free. On OpenCode, ids containing `-free` and `freellmapi/` providers are excluded from this tier.
- Ask which paid providers the user already has keys for. Never hardcode a paid provider list.
- Fallback chains: native platform models first, then third-party providers only when every native option is exhausted. Free models do not appear in a paid chain.
- Because this tier costs money, record the cost of the whole chain, not just the primary, in the justification.

Run the full grill unless the user's message already answered it. Verify with the platform's own introspection and a real task before writing any ledger entry. On OpenCode, run `python check_opencode_roster.py --project . --tier paid` before introspection.
