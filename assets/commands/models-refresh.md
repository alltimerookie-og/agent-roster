Refresh `.agent-roster/models.json` and `.agent-roster/MODELS.md`, then propose pin changes.

Arguments: `$ARGUMENTS` (optional: `--accept-stale`, `--tier free|mixed|paid`)

## Preconditions

1. A provider/model listing must be reachable. Run `opencode models` and confirm the
   selected tier's provider answers. If the provider you pinned does not answer its
   model-listing endpoint, it is out of scope — say so, do not fabricate entries.
2. The resolver is the model the user chose at init (the most intelligent reachable one).
   Do not silently substitute a weaker model. If it is unavailable, ask the user to pick
   again from the reachable list.

## Steps

1. Enumerate: `opencode models` (plus provider docs for context/limits if the listing lacks them).
2. For every model in scope record: provider, id, variants, context, max output, tier,
   `trains_on_inputs`, modalities, limits. Benchmark scores come only from LMArena,
   SWE-bench Verified and Artificial Analysis, each with `source_url` and `retrieved`
   date. **Never invent a score** — leave it out (rendered as `—`).
3. Write `models.json` with `version`, `generated` (now, ISO-8601 UTC), `models`.
4. Validate: `python .agent-roster/scripts/check_registry.py --project .`
   - Exit 1 = invalid, fix it.
   - Exit 2 = stale-locked variant; pass `--accept-stale` only with a ledger row.
5. Render: `python .agent-roster/scripts/render_registry.py --project .`
6. Rank: `python .agent-roster/scripts/rank_models.py --role all --tier <tier>`.
7. **Propose** a pin diff. Do not move a pin silently: show old -> new per role with the
   one-line reason (score + rank). Write it to the ledger as a proposed change and let the
   user accept it. A pin only changes through an explicit accept, then re-run
   `check_pins.py` and `check_opencode_roster.py`.

## Staleness

- 7 days: warning only.
- 30 days: pin writes blocked unless `--accept-stale`, which must add a ledger row naming
  the date and the reason the data is still trusted.
