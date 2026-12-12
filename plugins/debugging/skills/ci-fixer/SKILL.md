---
name: ci-fixer
description: Read a failing CI run (GitHub Actions, GitLab CI and similar), find the real failure and fix it locally without skipping tests. Use when the user says CI, the pipeline, a check or a build is red or failing.
---

# CI Fixer

1. **Get the logs.** For GitHub: `gh run list --limit 5`, then `gh run view <id> --log-failed`. Otherwise ask for the log or the job URL. Find the first real error, not the cleanup steps after it.
2. **Sort the failure:**
   - **Code**: compile error, failing test, lint or type error. Reproduce locally with the exact command from the workflow file.
   - **Environment**: different runtime version, missing secret or env var, OS difference, cache, missing system package. Compare the workflow's setup steps with the local setup.
   - **Flaky**: passes on rerun with no change. Hand off to the flaky-test approach; do not just rerun.
   - **Infra**: runner outage, rate limit, network. Say so and stop; nothing in the code to fix.
3. **Reproduce locally** with the same command and versions the CI uses (read `.github/workflows/*.yml` or the equivalent). If you cannot, say what differs.
4. **Fix the cause.** Update code, lockfile, workflow versions or config as needed. Never skip, delete or loosen a test, raise a timeout, or add `continue-on-error` just to get green; if that seems like the only way, ask first.
5. **Check locally**, then push and watch the next run. Report what failed, why, and what changed.
