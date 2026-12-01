---
description: Build an OpenCode roster optimized for long-running sessions - beam-free at max for orchestration/planning, big-pickle for all other roles, single fallback to beam-free at xhigh.
---

# /roster-long - long-session OpenCode roster

OpenCode only. This mode is not available on other platforms.

## Tier
Fixed to `free` (all models are free OpenCode native models).

## Role → model mapping

| Role | Model | Variant | Rationale |
|---|---|---|---|
| `build` | `opencode/beam-free` | `max` | Deep reasoning, 1M ctx, no-training. Orchestrator needs max effort. |
| `plan` | `opencode/beam-free` | `max` | Same model as build - deep reasoning for design/analysis. |
| `coder` | `opencode/big-pickle` | (bare) | Near-unlimited free usage. Good enough intelligence for code. |
| `reviewer` | `opencode/big-pickle` | (bare) | Near-unlimited free usage. Read-only critique. |
| `ui` | `opencode/big-pickle` | (bare) | Near-unlimited free usage. |
| `explore` | `opencode/big-pickle` | (bare) | Near-unlimited free usage. Fast search. |
| `design` (optional) | `opencode/big-pickle` | (bare) | Near-unlimited free usage. |

## Fallback chain

Single shared chain, one hop:
```
opencode/beam-free#xhigh
```

`beam-free#xhigh` is the only fallback. When any agent hits a usage limit or
transient error, it falls back to beam-free at xhigh intelligence. No other
hops, no third-party providers, no local router.

## Caveats

- **No vision support.** `big-pickle` and `beam-free` are text-only. The `ui` role
  cannot inspect screenshots. Use `audit`/`critique` from the impeccable skill
  with text descriptions instead, or switch to a vision-capable model for ui.
- **Shared quota.** All `opencode/*` models share the same free allowance. The
  benefit is `big-pickle`'s near-unlimited daily cap (community-reported ~200
  req/day minimum, often much higher), not independent quotas.
- **No per-agent chains.** OpenCode v0.3.1 uses one shared chain for the whole
  roster.

## Permissions

Same as standard roster: read-only roles deny edit/shell/subagent/browser/skill:browser.
Skill access: `skill: *` allowed for all agents.

## When to use

- Long-running sessions where quota exhaustion is the primary concern.
- Projects that don't need vision (no UI screenshots, no image analysis).
- Free-tier users who want maximum request volume over model diversity.

## When NOT to use

- Projects requiring vision (ui role, design critic with screenshots).
- Projects needing diverse model strengths (reasoning + code + search).
- Mixed/paid tiers (this mode is free-only).