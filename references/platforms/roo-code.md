# Roo Code

Verified against https://docs.roocode.com/features/custom-modes , last updated 2026-05-15.

## Files

- Project modes: `.roomodes` (YAML preferred, JSON also accepted).
- Global modes: `custom_modes.yaml` (preferred) or `custom_modes.json`.
- Per-mode instructions: `.roo/rules-<slug>/` directory (preferred), `.roorules-<slug>` file
  (fallback), `.clinerules-<slug>` (legacy fallback).
- Shared rules: `.roo/rules/`.

Precedence: project mode → global mode → default. A project mode with the same slug
**completely replaces** the global one; no properties are merged.

## Mode schema

```yaml
customModes:
  - slug: reviewer            # ^[a-zA-Z0-9-]+$
    name: Reviewer
    description: Short UI summary
    roleDefinition: Detailed identity, placed at the start of the system prompt
    whenToUse: Use for reviewing diffs and PRs
    customInstructions: Additional rules, appended near the end of the system prompt
    groups:
      - read
      # - ["edit", { fileRegex: "\\.py$", description: Python only }]
```

`groups` values: `read`, `edit`, `command`, `mcp`. A tuple of `["edit", {fileRegex,
description}]` restricts editable paths. In YAML a single backslash usually suffices;
in JSON double-escape (`\\.md$`). Invalid regex is rejected with an error.

This is the native way to express a read-only role: give it only the `read` group.

## Model pin trap

Roo has **Sticky Models**: it remembers the last model used per mode and switches when you
switch modes. That is the nearest thing to a per-role model pin, but it is UI state, not a
declarative key in `.roomodes`. Set each mode's model once in the UI, then document the
intended pin in the roster file. Do not claim the pin lives in config.

## Delegation

Roo's `Orchestrator` mode plus `Boomerang Tasks` (`new_task`, `switch_mode`) is the native
delegation path. `whenToUse` is what the orchestrator reads to choose a mode, so write it
carefully; it takes precedence over the first sentence of `roleDefinition`.

## Fallback

No native model failover. API configuration profiles exist but are credential/endpoint
presets, not automatic fallback chains.

## Verification

After creating or importing modes, reload the VS Code window. Check the Modes page and
exercise each mode's tool limits (a reviewer should get a `FileRestrictionError` on edit).
