---
description: Propose a roster restructure based on observed usage data. Never moves a pin silently.
---

# /roster-restructure - observed-usage-driven restructure

## Procedure

1. Run `python .agent-roster/scripts/usage_calc.py summary --project .` to review observed data.
2. Run `python .agent-roster/scripts/usage_calc.py restructure --project . --threshold 5` to generate `.agent-roster/restructure-proposal.md`.
3. Read the proposal. It contains proposed pin changes, chain reorder, and observed data summary.
4. **Never auto-apply.** Show the proposal to the user and ask for accept/reject.
5. On accept: manually update `opencode.jsonc` and `pins.json`, then run `check_opencode_roster.py` and `check_pins.py`.
6. On reject: delete `restructure-proposal.md` and keep current pins.
7. Record the decision in `.opencode/TASKS.md`.

## Threshold

Default threshold is 5 observed samples per model. Pass `--threshold N` to change.

## Privacy

Free tier: no consent needed. Mixed/paid: consent required for training models.