---
name: safe-refactor
description: Restructure code (rename, extract, split files, remove duplication, simplify) without changing its behavior, in small checked steps. Use when the user asks to refactor, clean up, restructure or untangle code.
---

# Safe Refactor

A refactor changes structure, never behavior. If behavior should change, that is a separate step the user asks for.

1. **Pin the behavior first.** Run the existing tests. If the code you are about to touch has none, write characterization tests that capture what it does today (including odd behavior) before you change it.
2. **State the goal and plan** in a few lines: what gets renamed, extracted, moved or deleted, and why it is better.
3. **Move in small steps.** One kind of change at a time (rename, then extract, then move). Run tests and the type checker / build after each step. Use the editor's or language's rename tooling where possible, and search for string references (config, templates, reflection, docs) that tooling misses.
4. **Keep the public surface** (exported names, CLI flags, API routes, file formats) unless the user agreed to change it. If it has to change, leave a deprecation shim or list every caller you updated.
5. **Do not mix in** bug fixes, formatting of untouched files or new features. Note any bugs you spot and report them separately.
6. **Report** what changed, what stayed the same on purpose, and the test results before and after.
