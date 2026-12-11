---
description: Review a change with security, performance and readability reviewers in parallel, then merge
argument-hint: [branch, path or "staged"; default is the working diff]
---

Target: $ARGUMENTS (if empty, the current working-tree diff).

1. In one message, call these three agents in parallel on the target: `reviewer-security`, `reviewer-performance`, `reviewer-readability`.
2. Pass their three reports, unchanged, to the `review-merger` agent.
3. Show me the merged report. Do not fix anything unless I ask.
