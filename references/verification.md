# Verification

"Config written" is not a result. Readback proves the file exists; only the platform proves
the roster loaded. Run these checks in order and record the evidence.

## Definition of done

- [ ] Every pin belongs to the selected tier (`free`, `mixed`, `paid`). On OpenCode run
  `python scripts/check_opencode_roster.py --project <dir> --tier <tier>`.
- [ ] Every role, including `build`, has its four scoped files in
  `.agent-roster/agents/<name>/`: `memory.md`, `rules.md`, `hooks.md`, `tasks.md`. All
  placeholders are filled and `tasks.md` points at the single shared ledger.
- [ ] Every agent appears in the platform's agent list. **An empty or short list is a hard
  failure** — stop here and fix the config; the remaining checks prove nothing.
- [ ] Every agent binds to the pinned model and variant, read from the platform, not the file.
- [ ] No unintended system-prompt override.
- [ ] Permission matrix resolves as designed, including read-only roles.
- [ ] One real task completes through the orchestrator.
- [ ] One real task completes through a subagent.
- [ ] Failure paths fail loudly from the checkers (fake model id, invalid variant) and at run
  time for a missing key. A fake pin is silently substituted at run time, so test it with the
  checker, never by prompting it.
- [ ] Fallback tested by forcing a failure, if the platform supports fallback.
- [ ] Ledger has the entry, with the evidence named.

## 1. Load

Restart the platform from the project root. Project-scoped config often does not load for a
session rooted elsewhere, or for a shared background service started in another folder.

Check that the project config is in the platform's loaded-config list. If it is not, nothing
else matters.

## 2. Agent list

Use the platform's own introspection command. It is named in the matching platform file.
Compare the returned list with the roster you intended: ids, model ids, variants, step or
turn caps, permission rules.

On OpenCode, `opencode debug config` shows which config files loaded and what was parsed;
`opencode debug agents` shows resolved agents. If `debug config` reports `"agents": {}`
while your file has agents, the block was discarded — usually by object-form `permissions`
or an unsupported key. Run `scripts/check_opencode_roster.py --project <dir>` first.
Never treat a swallowed command error as a pass: if introspection did not print an agent
list, it did not verify anything. Capture the output.

Common trap: a property merely existing is not evidence it has content. Check the value —
an empty system prompt is fine, a populated one is an override you may not have intended.

## 2a. Tier and fallback order

Check the pins and the fallback chains together:

- Every pin and fallback member belongs to the selected tier. A `free` roster must not fall
  back to a paid model; a `paid` roster must not silently drop to free.
- Native platform models come first. A third-party provider (freellmapi, openrouter,
  huggingface) may appear only after every native model capable of the role is listed.
- On OpenCode, `python scripts/check_opencode_roster.py --project <dir> --tier <tier>` checks
  pin classification **and** the effective fallback chain: it fails on a missing or empty
  top-level `options.fallback_models`, a per-agent fallback list, a third-party or local model
  ahead of a native one, and any chain member outside the selected tier. It cannot prove the
  chain fired — that still needs a real forced failure.

Record any native list you could not complete, and say that third party was reached early
because native options were exhausted.

## 3. Model binding

Invoke each agent with a one-line task and read the model it reports. If the platform prints
a banner with the agent name and model, capture it. If not, use its introspection output.

Do not infer the binding from the config. A platform can silently ignore a key, fall back on
a quota error, or shadow a project agent with a global one.

## 4. Permissions

Check the resolved permission rules, not the source. Ordered rule sets often use last-match
wins; a deny placed before an allow may do nothing.

For each read-only role, confirm edits and shell are denied, and that `browser` and
`skill: browser` are denied too — a browser tool's `filename` parameter can write files even
when `edit` and `shell` are blocked. Try a harmless write through that role and confirm no
file appears. This is the check most people skip, and the one that matters most.

## 5. Functional tasks

Run two tasks, not one:

- **Primary path:** a small real edit through the orchestrator, ending in the project's test
  or build command. This proves the pin, the tools and the permission model together.
- **Delegation path:** a task the orchestrator hands to a subagent, with the subagent's
  result visible in the output. This proves the role description routes correctly.

For a UI role, open the result in a browser and look at it. For a design/critique role,
confirm it changed nothing.

## 6. Failure paths

Test in a throwaway copy of the project, never the real one:

1. Replace one model id with a fake one. The checker must name it and fail.
2. Give a model a variant it does not support. The checker must name it and fail.
3. Point an agent at a provider whose key is missing. The platform must error clearly.

If any of these pass silently, the checker is decoration. Fix it before shipping.

**The runtime is not a second guard.** Measured on OpenCode 2.1.4 (2026-11-30): a pin that
names a model the provider does not serve does **not** error at run time — OpenCode silently
substitutes a model and answers, even with the fallback plugin removed. A dead pin looks like
a working agent. Only the structural checker (`check_pins.py` against the captured catalog)
and `opencode debug agents` catch it, so run them every time; do not "verify" a pin by running
a prompt. A real runtime failure path needs `--model <unknown-provider>/<model>` on the CLI or
a provider with no key.

## 7. Fallback

Configure one agent with a failing primary and a working sibling as fallback. Send it a real
task. It should continue on the sibling and say, somewhere, that it switched.

A dead model id is the wrong primary for this test: OpenCode substitutes it silently before the
plugin ever sees an error (section 6), so a completed answer proves nothing. Use a primary that
returns a retryable failure — 429, 503, `service unavailable`, `overloaded`, quota. Deterministic
way to get one, no quota luck required:

1. Run a tiny local OpenAI-compatible server that answers every `/v1/chat/completions` with
   HTTP 429 and a `rate limit` body.
2. Register it in the throwaway `opencode.jsonc` under `"provider"` (`npm:
   "@ai-sdk/openai-compatible"`, `options.baseURL`), and point one agent at it.
3. Keep the real chain in `options.fallback_models`, then run a one-line task.

Expected evidence, in `~/.config/opencode/opencode-fallback.log`: `Planned fallback for session
…: <mock> -> <sibling>` followed by `V2 fallback dispatched`. The sibling's own output is the
proof the task finished. Note that OpenCode 2.1.4 still emits the original error event and exits
non-zero in this case, so the exit code alone understates the result; the completed output plus
the two log lines are the evidence.

Record whether the chain actually fired. If it did not, mark the chain "configured, not tested"
in the ledger. Do not claim it works.

## 8. Ledger

Write the Done row only after the checks above pass. Name the evidence: the command run, its
actual output, the task completed, the screenshot read, the failure path caught. "Verified"
without the method is not evidence, and a pre-ticked checklist is worse than an empty one.
If a command failed or produced no output, record it under Model failures or leave the item
unchecked.

Log every 429, timeout, dead id and invalid variant under Model failures as
`model -> task -> outcome`. Patterns there are the signal that a pin needs replacing.
