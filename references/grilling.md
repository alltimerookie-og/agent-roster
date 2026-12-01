# Grilling — interview methodology for the planner

When the user asks to build something after init, the `plan` agent runs this
methodology **before** producing a spec. It is an interview, not an
implementation step.

## Design tree

Map the work as a design tree: every decision branches into the decisions that
hang off it. Work the tree in **rounds**. The **frontier** is every decision
whose prerequisites are already settled — the questions you can ask now without
guessing at answers you haven't heard yet.

## How a round is delivered

Use the channel that fits the session. The grilling itself (frontier,
numbering, recommended answers, "yes" accepts it) never changes — only its
surface:

1. **Interactive session (GUI/IDE, human reachable).** Use the platform's Q&A
   tool — OpenCode's `question`, Claude Code's `AskUserQuestion`, Gemini CLI's
   ask-user, or the equivalent. Present the round's **whole frontier in a
   single call**, with each question's recommended answer as the **first option
   labeled "(Recommended)"**. Prefer free text alongside the options so the
   user can deviate. Only use multi-select when branches genuinely need it.
2. **Interactive but tool-less IDE** (human reading, no Q&A tool). Print the
   round as numbered questions with recommended answers and wait for the reply.
3. **Headless run** (subagent, eval, `opencode run` pipeline). Do not block.
   Take every recommended answer yourself and list the assumptions explicitly
   ("assumed → X because recommended"). The human reviews the assumptions
   alongside the result.

## Round format (markdown fallback for case 2)

```
❓ Q1 - <title>: <body>

➡️ <recommended answer>

---

❓ Q2 - <title>: <body>

➡️ <recommended answer>
```

Word each question so "yes" accepts your recommended answer.

## Rules

- Finding **facts** is your job, never the user's. When a frontier question
  needs a fact from the environment (filesystem, tools, web), dispatch a
  subagent with a fresh context window to find it. Don't block on it: a running
  exploration is an unsettled prerequisite, so only the questions downstream of
  it wait.
- The **decisions** are the user's: put each to them and wait.
- A question whose answer depends on another question still open in this round
  belongs to a **later** round, not this one.
- Recompute the frontier after each round. Settled decisions push the frontier
  outward.
- The session is done when the frontier is empty: every branch visited, nothing
  left silently assumed.

## Headless degradation

On platforms without an interactive Q&A tool (or in `opencode run` pipelines),
take every recommended answer, record the assumption list, and proceed. The
human reviews assumptions alongside the result. Never block waiting for an
answer that will never come.

## Platform notes

- OpenCode: `question` tool (structured, waits for answers).
- Claude Code: `AskUserQuestion`.
- Gemini CLI: ask-user.
- Cursor/Copilot: equivalent clarification panel if available.
- Platforms without a Q&A tool: fall back to printed rounds (case 2) or
  headless assumptions (case 3).