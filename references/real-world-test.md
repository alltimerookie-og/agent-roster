# Real-world test (A/B)

A worked example of what the roster actually changes, recorded on 2026-11-28.

## Setup

- Two identical project skeletons, same task: build a dependency-free full-stack Poké lookup
  app backed by the free, no-auth [PokeAPI](https://pokeapi.co/).
- **Same 83-word prompt** in both runs. It was first tightened with `optimizing-prompts`, then
  reused verbatim so the only variable was the roster config.
- **Same model**: `opencode/hy4-flash-free#high`.
- One skeleton had the roster in `opencode.jsonc`; the other had none.

## Measures

| Measure | With roster | Without roster |
|---|---|---|
| Result | Completed | Completed |
| Source files | 3 (`server.js`, `test`, `public/index.html`) | 4 (`normalize.js`, `server.js`, `test/`, `public/index.html`) |
| Tests | `npm test` 2/2 pass | `npm test` 3/3 pass |
| Live API | 200 for `pikachu`; 400 for missing name | 200 for `pikachu`; 404 for unknown name |
| Runtime check | Static page + error path via curl | Static page + result card in a real browser |
| Delegation | `build` routed to `coder`, then verified and smoke-tested itself | Single agent did everything |
| Read-only probe | Reviewer denied the write after hardening | General agent created the file |

## Recorded file layout

These are the structures recorded in the test notes, not a literal diff of committed sources.

**With roster** — recorded structure, not retained:

```
package.json        scripts and module type
server.js           HTTP server, proxy, normalizer, static serving
pokemon.test.js     node:test fixtures for the normalizer
public/index.html   single-page UI
opencode.jsonc      the roster used to generate this app
```

**Without roster** — recorded structure, not committed:

```
normalize.js        normalizer split into its own module
server.js           HTTP server, proxy, static serving
test/               node:test fixtures
public/index.html   single-page UI
```

## Benefits observed

- **Routing happened without being asked.** The orchestrator read the delegation doc, picked
  `coder`, and then ran its own verification pass — tests and a runtime smoke test — before
  reporting done.
- **Permissions are real boundaries.** After hardening, the read-only reviewer refused a write
  and the file was not created. The no-roster agent created it.
- **Failures get recorded.** When the first with-roster run hit a rate-limited subagent, the
  orchestrator logged the failure in the ledger and retried rather than silently degrading.
- **Native-first fallback is now enforced.** The first run pinned `freellmapi` and had no native
  fallback; it stalled. Rebuilding the roster with native pins and native-first chains let the
  same task finish.

## Drawbacks observed

- **It costs more tokens and time.** The orchestrator delegated, retried and verified; the
  single agent went straight to implementation. For a tiny app the extra coordination is
  visible overhead.
- **A read-only role is not automatically safe.** The reviewer initially bypassed `edit` and
  `shell` denies through a browser tool's `filename` parameter and created the file anyway.
  The skill now denies `browser` and `skill: browser` for read-only roles; that gap is exactly
  why the live probe exists.
- **Free quotas are shared.** A rate-limited subagent can stall a run even with a fallback
  plugin if every fallback entry points at the same exhausted provider.
- **Coverage is uneven.** The no-roster run split the normalizer into its own module and did a
  real browser check; the roster run did a curl smoke test. More agents do not guarantee a
  better result — they guarantee more checks only if you verify.
- **n=1.** Same model family, global agents still present in the no-roster project, and paid
  tiers untested without keys. Treat this as a demonstration, not a benchmark.
- **Fallback is partly broken in the current plugin.** The log shows a dispatch on rate-limit
  and key-limit errors, but the CLI still ended with the original error, and per-agent chains
  are ignored by v0.3.1. Use the top-level chain; do not claim a task recovered from a fallback
  unless its output actually succeeded.

## Artifacts and what is not available

- Neither generated app is retained. Both arms lived in scratch directories; the demo that was
  once kept in the package has been removed because its fallback config did not match the
  documented v0.3.1 behaviour. **There is no runnable example and no literal diff.**
- The file-layout section above and the measure table are the recorded evidence. A reconstructed
  `normalize.js` or synthetic unified diff would misrepresent the test and is deliberately not
  included.
- Re-running both arms to capture a real diff costs quota and still shares the same model family
  and free pool; do not treat a future re-run as an independent benchmark either.
