# Choosing a model for each role

The output of this phase is a table of pins plus a one-line justification for each. If you
cannot write the justification from a catalog fact, you have not chosen a model yet.

## Step 0 — Tier

The grill (or a slash command) chooses one of three tiers. The tier is a **filter on the
candidate pool only** — it does not change roles, permissions or fallback ordering.

| Tier | Candidate pool |
|---|---|
| `free` | Only free models the platform can reach. |
| `mixed` | Free and paid models; free preferred for cheap roles when quality ties. |
| `paid` | Paid models only. |

Classify by the catalog, not by a hardcoded provider list:

1. A published price of `0`, or an explicit free-tier flag, means **free**.
2. A published price above `0` means **paid**.
3. No price data: on OpenCode, an id containing `-free` or a `freellmapi/` provider is free.
   Everywhere else, treat unknown price as **paid** — the conservative choice.
4. Paid providers are never hardcoded. The grill asks which the user has keys for, and the
   catalog read enumerates them.

Never let a paid model into a `free` roster through the fallback chain. The chain is part of
the tier.

## Step 1 — Hard filters

Apply these before scoring. A model that fails any filter is out, regardless of score.

| Filter | Rule |
|---|---|
| Reachable | The platform's own catalog lists it, and the credentials for it are present. |
| Tools | Any role that edits or runs commands needs tool calling. Confirm it is supported, not assumed. |
| Vision | `ui` needs image input if the user will send screenshots. No vision = disqualified. |
| Retention | Must satisfy the privacy answer from the grill. Unknown retention fails a strict answer. |
| Budget | Paid models are out if the user said free tier only. Include the cost of the fallback chain, not just the primary. |
| Variant | If you will pin an effort level, it must exist. A non-existent variant is a hard failure. |

## Step 2 — Tier by evidence

Split the survivors into three tiers:

1. **Measured** — published benchmark score from a named source, with a date.
2. **Unmeasured** — no published score you can source.
3. **Deprecated** — known retired, renamed, or unreliable.

**An unmeasured model never outranks a measured one on a quality-weighted role.** This is the
most common mistake in a roster: a flashy new model with no data scores high on context and
window size and displaces the one model with actual evidence. Put the tier above the numeric
score; only compare numbers inside a tier.

Context window and output limit are not quality. They are capacity. A 1M window on an
unmeasured model is a capacity win, not proof it reasons well.

## Step 3 — Normalise and weight

Normalise each factor across the candidate set, 0–1. Use log scale for context, output and
price — the difference between 8k and 32k matters far more than between 512k and 1M.

Default role weights. Adjust to the user's ranking from Batch 3, then say what you changed.

| Role | ctx | out | speed | tools | vision | quality | cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| `build` | .25 | .10 | .05 | .20 | 0 | .30 | .10 |
| `plan` | .20 | .15 | .05 | .05 | 0 | .45 | .10 |
| `coder` | .15 | .20 | .10 | .20 | 0 | .30 | .05 |
| `reviewer` | .25 | .10 | .05 | .10 | 0 | .40 | .10 |
| `ui` | .20 | .10 | .05 | .05 | .40 | .15 | .05 |
| `explore` | .25 | .10 | .30 | .10 | 0 | .10 | .15 |
| `design` | .25 | .15 | .05 | .05 | 0 | .40 | .10 |

Quality means the sourced benchmark score, or an explicit judgement when there is none —
and if there is none, the tier rule already pushed it below measured models.

## Step 4 — Pin the variant

Reasoning-heavy roles (`plan`, `reviewer`, `build`) take the highest effort the model offers.
`explore` takes a lower effort for latency. `ui` takes a balanced level unless the user said
quality first.

Check the actual variant list:

- Some models offer a ladder (`low`, `medium`, `high`, `max`). Use it.
- Some offer only `none`/`high`.
- Some offer **no variants at all**. Those must be pinned bare. Adding `#none` is a hard
  failure on several platforms, not a harmless suffix.

Record the variant beside the model id everywhere: config, catalog snapshot, ledger and pin
checker.

## Step 5 — Distinct models

Give each agent a different model where the catalog allows. Duplicates mean you built one
agent with several names. If the catalog is too small to fill the roster, say so, let two
roles share deliberately, and record why.

The score table may disagree with the final pin. That is allowed. A model wins on a quality
judgement the score cannot capture — a large context window, zero retention, vision,
tool-calling reliability — and the justification names that reason. Do not silently
override the score; write the disagreement down.

## Step 6 — Fallback chains

Per agent, in this order:

1. **Native siblings first.** Other models the platform serves directly, ordered by role fit
   — not by score alone. Keep switching to the next best native model while any remain.
2. **Other native models.** A different native provider the platform exposes, if it has one.
3. **Third-party providers, last.** A gateway or external provider (freellmapi, openrouter,
   huggingface) only when **every native option is exhausted**.
4. **Local router**, if the user runs one — preflight its port before relying on it.

Rules:

- Third party is a last resort, not a convenient shortcut. A third-party model must never
  appear ahead of a native model that can still serve the role.
- Every fallback model must belong to the selected tier. A `free` roster cannot fall back to
  a paid model; a `paid` roster does not silently drop to free.
- Never list the primary again under another name.
- Do not point every agent at the same fallback. Shared free quotas exhaust together.
- Record which chains were tested and which were only configured.

The fallback chain is part of the budget. A "free" roster whose fallback is a paid model is
not free under load.

## The justification format

One line per pin, copied into the ledger:

```
build: opencode/hy4-flash-free#high — 1M ctx, 65k out, no published benchmark;
       wins on capacity and retention, gives up the only measured quality score;
       revisit if a measured model gets a 1M window
```

If the line contains the phrase "best model" with no property named, rewrite it.

## Web research (model metadata enrichment)

After capturing the catalog, enrich each candidate from the web. Sources (in priority order):

1. **Provider docs** (opencode.ai, openrouter.ai, etc.) - official modalities, context, pricing, rate limits.
2. **LLM directories** (llmdir.com, modelcompare.dev, aimodelapis.com) - modalities, context, max output, capabilities.
3. **Community reports** (Reddit r/opencode, r/opencodeCLI, blogs) - usage limits, rate limits, real-world throughput. Always label as source_type: community with a caveat.

### Labeling rules

- Every data point gets source_url + retrieved date.
- source_type is one of: official, directory, community.
- Community data is clearly labeled unofficial and dynamic.
- If no data is found, leave as null/unpublished/unrated. Never fabricate.
- Usage limits for free-tier OpenCode models are typically unpublished; record community reports as observed, not fact.

