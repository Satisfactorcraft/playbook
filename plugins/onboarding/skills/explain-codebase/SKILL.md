---
name: explain-codebase
description: Give a fast, accurate tour of an unfamiliar codebase - what it does, how it is laid out, how a request or command flows through it, and where to start. Use when the user asks "how does this repo work", "explain this project", "where is X handled", or is new to a codebase.
---

# Explain Codebase

Explain from evidence in the code, not from file names alone. Say when you are guessing.

1. **Survey.** Read the README, CLAUDE.md, manifest files and top-level folders. Skip vendored and generated code. Note the language, framework, entry points (main, CLI, server routes, handlers) and how to run it.
2. **Trace one real path** end to end: one request, command or user action from the entry point to the result (and the database or file it touches). Name the actual functions and files on the way.
3. **Map the parts.** For each main folder or module: one line on what it owns and what it depends on. Point out shared building blocks (config, auth, data access, error handling) and project conventions.
4. **Flag the tricky bits**: surprising coupling, global state, code generation, magic config, dead code, places with no tests.
5. **Answer in this shape:**
   - What it is (2-3 sentences)
   - How to run and test it
   - Layout (short tree or table)
   - How a request/command flows (the traced path, with `file:line` references)
   - Where to start for common changes
   - Open questions you could not answer from the code

If the user asked about one feature ("where is login handled"), skip the full tour and trace only that path.
