# Task ledger

Durable state for work in `<PROJECT>`. Read this before planning; update it when work lands.
Protocol lives in `<INSTRUCTION FILE>` → Task ledger.

## Done

| Date | Task | Files | Evidence (command + actual result) |
|---|---|---|---|
| | | | |

## In progress

| Task | Next step |
|---|---|
| | |

## Blocked

| Task | Reason | Unblocks when |
|---|---|---|
| | | |

## Next

1. Nothing queued.

## Model failures

| Model | Task | Outcome |
|---|---|---|
| | | |

---

Protocol:

- Read this file before planning work; the ledger is the only memory a fresh session gets.
- On finishing a task, move or add the entry to `Done` with the date, the files touched and
  the evidence. Never tick a check you did not execute or pre-fill a "verified" claim.
- If work stops unfinished, put it in `In progress` with the next concrete step.
- If work cannot proceed, put it in `Blocked` with the reason and what unblocks it.
- Keep `Next` ordered: the top item is what a fresh session should pick up first.
- Record every model failure (429, timeout, dead id, invalid variant) as
  `model -> task -> outcome` under Model failures. Patterns there signal a pin needs replacing.
