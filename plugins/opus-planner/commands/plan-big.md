---
description: Have Opus write PLAN.md for a big task, then execute it step by step
argument-hint: <the task>
---

Task: $ARGUMENTS

1. Call the `planner` agent with this task. It writes `PLAN.md` in the project root. Wait for it.
2. Read `PLAN.md`. If it lists open questions, ask me before going on.
3. Execute the steps in order. Do the `sonnet` steps yourself. Send the `haiku` steps to the scout, reader, runner or chore agents (several in parallel when they are independent).
4. After each step, tick its box in `PLAN.md` and run the runner agent if the step changed code.
5. If a step turns out wrong or the plan no longer fits, stop and tell me. Call the planner again only for a revision; do not rewrite the plan yourself.
