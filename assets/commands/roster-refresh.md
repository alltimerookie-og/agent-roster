---
description: Refresh the agent-roster model registry from live provider listings, emit a changelog and proposed pin diff, never move a pin on your own.
---

# /roster-refresh — model registry refresh

## Procedure

1. Run `python scripts/check_registry.py --project .` — fail if the registry is >30 days old.
2. Run `python scripts/rank_models.py --registry .agent-roster/models.json --role <role>` for each roster role.
3. Regenerate `.agent-roster/MODELS.md` via `python scripts/render_registry.py`.
4. Emit a changelog entry and a proposed pin diff into `.agent-roster/refresh-proposals.md`.
5. Never change `pins.json` as part of refresh; proposals go to the ledger.

## Staleness

- 0–7 days: fresh, no action.
- 7–30 days: warn, suggest refresh.
- >30 days: hard block refresh of pins; user may `--accept-stale`.

## Privacy

- free tier: models flagged `trains_on_inputs` are pinnable only with per-model consent
  recorded in `pins.json`.
- mixed/paid: hard filter; stop if a roster role would be left without a model.
