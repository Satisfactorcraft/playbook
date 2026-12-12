---
name: project-setup
description: Set up a new or bare repository with the basics (gitignore, formatter, linter, test command, CI, README, CLAUDE.md) using the ecosystem's standard tools. Use when the user starts a new project, says "set up this repo", or a repo is missing basic tooling.
---

# Project Setup

1. **Look first.** Detect the language and what already exists. Never overwrite existing config; add to it. Ask only if the language or framework is truly unclear.
2. **Pick standard, boring tools** for the ecosystem and say which ones, for example:
   - Python: `uv` or the existing tool, `ruff` (lint + format), `pytest`
   - JS/TS: the existing package manager, `eslint` + `prettier` (or `biome`), `vitest` or the existing runner, `tsc --noEmit`
   - Rust: `cargo fmt`, `cargo clippy`, `cargo test`
   - Go: `gofmt`, `go vet`, `go test`
3. **Add the basics:**
   - `.gitignore` for the language, editor files, `.env`, build output
   - formatter and linter config, plus one command each (script, Makefile target or task)
   - a test command with one passing example test if there are none
   - CI that runs lint, type check and tests on push and pull requests (GitHub Actions by default), with the same commands as locally
   - `README.md` with what it is, how to install, run and test
   - `CLAUDE.md` with the commands, layout and any project rules
   - `.env.example` if the code reads env vars; never commit real secrets
4. **Run everything once** (format, lint, test) and make it pass.
5. **Report** the files added, the commands to remember, and anything you left out on purpose.
