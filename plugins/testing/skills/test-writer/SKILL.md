---
name: test-writer
description: Write tests for existing code in the project's own framework and style, covering edge cases and error paths. Use when the user asks to add tests, raise coverage, or "test this function/module".
---

# Test Writer

Tests should look like the project's existing tests, run with its existing command, and fail when the code is wrong.

1. **Find the setup.** Look for the test framework and command (`package.json` scripts, `pyproject.toml`, `Cargo.toml`, `go.mod`, `Makefile`, CI config). Read two or three existing test files and copy their layout, naming, fixtures and assertion style. If there are no tests yet, pick the ecosystem default (pytest, Vitest/Jest, `cargo test`, `go test`) and say which one you chose.
2. **Read the code under test.** List its behaviors: normal inputs, boundaries (empty, zero, max, unicode, None/null), error paths, and side effects (files, network, time, randomness).
3. **Plan the cases** as a short list before writing. One behavior per test; name each test after the behavior (`returns_empty_list_when_no_matches`), not the function.
4. **Write the tests.** Mock only what is slow or nondeterministic (network, clock, randomness, external services). Do not mock the code under test. No sleeps; use fake timers or injected clocks.
5. **Run them.** Every new test must pass. Then sanity-check that they can fail: break the code briefly (or flip an assertion) and confirm the test goes red, then restore it.
6. **Report** which behaviors are covered, which are not and why, and any bug you found. If a test exposes a real bug, keep the test, mark it the way the framework allows (e.g. `xfail`, `.skip` with a reason) only if the user does not want the fix now, and say so plainly.

Never change production code just to make it easier to test without asking first.
