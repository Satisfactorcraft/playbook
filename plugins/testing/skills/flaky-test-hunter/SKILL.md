---
name: flaky-test-hunter
description: Find out why a test passes sometimes and fails other times, then fix the root cause. Use when the user mentions flaky, intermittent, random or "only fails in CI" tests.
---

# Flaky Test Hunter

A flaky test is a real bug, either in the test or in the code. Retries and skips hide it; the goal is to find the cause.

1. **Reproduce.** Run the single test in a loop (e.g. `for i in $(seq 50); do <cmd> || break; done`, `pytest --count=50` with pytest-repeat, `go test -count=50 -run X`). Also try the full file and the full suite, random order if the runner supports it (`pytest -p random_order`, `jest --randomize`), and parallel vs serial. Note which setup makes it fail.
2. **Classify** with the usual suspects:
   - **Order dependence**: shared global state, DB rows, files, env vars or singletons left behind by another test.
   - **Timing**: sleeps, timeouts, race conditions, unawaited async work, animations, polling.
   - **Time and date**: `now()`, time zones, DST, month ends, slow CI clocks.
   - **Randomness**: unseeded random, hash/set ordering, UUIDs in snapshots.
   - **Environment**: network, ports in use, locale, file system case, CPU count, missing env in CI.
   - **Resource leaks**: open handles, unclosed servers, temp files.
3. **Prove the cause.** Make the failure deterministic (fix the seed, run the polluting test first, freeze time, add an artificial delay). If you cannot make it fail on purpose, you have not found it yet.
4. **Fix the root cause**: isolate state, await properly, inject the clock, seed randomness, use free ports, clean up in teardown. Do not add retries, longer sleeps or skips as the fix.
5. **Verify** with the same loop from step 1 (at least 50 green runs) and report the cause, the fix, and the command you used to check it.
