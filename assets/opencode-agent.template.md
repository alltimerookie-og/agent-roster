---
description: Writes and edits source code across files, runs builds/tests, and fixes the failures. Use for feature work, refactors and bug fixes.
mode: subagent
model: opencode/deepseek-v4.1-flash-free
steps: 30
permissions:
  - action: shell
    resource: git push *
    effect: ask
  - action: subagent
    resource: "*"
    effect: deny
---

