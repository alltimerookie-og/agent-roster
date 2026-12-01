# Memory — {{ROLE}}

Durable, project-local state for **this agent only**. Read it before starting work and append
after you finish. Never store secrets, credentials or anything you would not commit.

Keep it short. The Log is append-only but capped at ~100 lines; when it overflows, compact the
entries into Facts and truncate it. A memory that grows forever becomes a context tax on every
task.

## Facts

- _Stable truths about this project: paths, commands, invariants, who owns what._

## Decisions

- _Decisions this agent took, dated, with the reason. One line each._

## Log

- _Append-only, newest last. Compaction target when it reaches the cap._

## Preferences

- _User corrections and working preferences. Most recent first._
