---
name: debug-error
description: Track down the cause of an error, exception, stack trace or wrong output step by step instead of guessing. Use when the user pastes an error, says something "doesn't work", crashes, or behaves wrong.
---

# Debug Error

Find the cause before changing code. A fix you cannot explain is a guess.

1. **Read the whole error.** The first line of your own code in the stack trace, the exception type, and the message. Look for the *first* error in logs, not the last; later ones are often fallout.
2. **Reproduce it** with the smallest command or input you can. If you cannot reproduce it, ask for the exact steps, versions and environment, and say what you tried.
3. **Form one hypothesis at a time.** Write it down ("`user` is None because the session expired"). Pick the cheapest check that would prove it wrong: a print/log, a debugger breakpoint, a one-line test, `git bisect` for regressions, or comparing with a version that works.
4. **Narrow down.** Halve the search space each step: comment out half the input, check the value at the midpoint of the call chain, bisect commits. Check the boring causes early: wrong file/branch, stale build or cache, wrong env var, wrong dependency version, typos.
5. **Fix the cause, not the symptom.** No blanket `try/except`, no `?.` sprinkled until it stops crashing. If the real fix is large, say so and offer a smaller safe one too.
6. **Prove it.** Rerun the reproduction. Add a regression test where the project has tests. Remove debug prints.
7. **Report** in three lines: what was wrong, why it happened, what changed.
