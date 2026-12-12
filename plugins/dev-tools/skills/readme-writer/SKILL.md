---
name: readme-writer
description: "Write or improve a README from the real project: what it is, how to install, run and test it. Use when the user asks for a README or says the docs are missing or outdated."
---

# README writer

1. Learn the project first: read the manifest (`package.json`, `pyproject.toml`, `Cargo.toml`, ...), entry points, existing docs and scripts. Run the install and run commands if safe, so the README only says what works.
2. Sections, in order, skipping any that do not apply:
   - Name and one sentence on what it does and who it is for.
   - Install.
   - Quick start: the smallest example that works, copy-pastable.
   - Usage or configuration: options, environment variables (names only, never values).
   - Development: how to run tests and the build.
   - License.
3. Put every command in a fenced code block with the right language tag. No leading `$`.
4. Plain, short sentences. No badges unless they exist already, no marketing words, no feature list that the code does not back up.
5. When improving an existing README, keep its structure and voice and fix what is wrong or missing; do not rewrite it wholesale.
