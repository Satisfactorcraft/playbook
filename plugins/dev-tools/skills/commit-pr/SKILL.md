---
name: commit-pr
description: Write a commit message or pull request description from the actual diff. Use when the user asks for a commit message, PR title or description, or says "commit this".
---

# Commit and PR messages

1. Read the real change: `git status`, `git diff` (and `--staged`), `git log -10 --oneline` to match the project's style.
2. Commit message:
   - Subject: imperative, under 72 characters, no trailing period. Follow the repo's convention if it uses one (for example `feat:` prefixes).
   - Body (only if the why is not obvious): wrap at 72, say why the change was made, not a line-by-line list of what changed.
   - One logical change per commit. If the diff mixes two, say so and suggest splitting.
3. PR description: what changed, why, how it was tested, anything reviewers should look at first. Link issues if the branch or commits mention them.
4. Never add attribution or co-author lines unless the user asks.
5. Only commit, push or open a PR when the user says to. Otherwise return the text.
