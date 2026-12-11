---
name: "codedocs"
description: "Read a codebase and write developer docs as many Markdown files in a docs/ folder. Use only when the user explicitly invokes /codedocs, never on its own."
---

# codedocs

Write developer documentation for the current codebase as a set of Markdown files in `docs/`. The audience is a developer who has to work on this code: someone who knows the language and wants to understand how this project is put together, where things live, and why it works the way it does. Write in English.

Only run when the user invokes `/codedocs`. Anything after the command (a path, a module name, "only the networking part") narrows the scope. Respect it.

## 1. Survey before writing

In a large repo you can't read everything and you shouldn't try. Build a map first:

- List the tree (skip `.git`, `node_modules`, `target`, `dist`, `build`, vendored deps, generated files, lockfiles).
- Read the README, build/manifest files (`Cargo.toml`, `package.json`, `pyproject.toml`, rockspecs, Makefiles etc.), and entry points (`main.*`, `lib.rs`, `init.lua`, `index.*`, CLI definitions).
- Find the module boundaries. A "module" is whatever the project naturally splits into: a crate, a package, a top-level directory, a cohesive group of files. Aim for roughly 3 to 15 modules. Group tiny files together and split huge areas up.
- Then read each module's public surface and its central files in depth. Skim the rest.

Docs that only restate function signatures are useless. The value is in the stuff that takes a new dev hours to figure out: data flow, ownership, invariants, the surprising parts. Spend your reading time on those.

## 2. Handle an existing docs/ folder

If `docs/` already exists, update it in place. Don't regenerate it.

- Read every existing file first.
- Keep hand-written content. Rewrite a passage only when it's factually wrong for the current code, and say what changed in your final summary.
- Add files for modules that are missing. Update file lists, APIs and paths that drifted.
- If an existing file uses a different structure from the one below, keep its structure. Don't rename or move the user's files.
- Never delete a file. If something looks obsolete (it documents code that's gone), list it in the summary and let the user decide.

## 3. Output structure

```
docs/
├── index.md          # start here
├── architecture.md   # how the pieces fit together
└── modules/
    ├── <module-a>.md
    └── <module-b>.md
```

Use lowercase-hyphenated file names that match the module's name in the code.

### index.md
- One paragraph on what the project is and does.
- How to build, run and test it, taken from the actual build files and scripts. Don't invent commands.
- A table of modules: name, link, one-line purpose.
- A short "where to start reading" pointer for a new dev.

### architecture.md
- The big picture: main components and how they talk to each other (calls, messages, network, files, shared state).
- One or two Mermaid diagrams, max. Usually a component diagram, plus a sequence diagram for the single most important flow if that helps. Diagrams go only in this file. Keep them small enough to read. If one needs more than ~15 nodes, it's too detailed.
- Key design decisions and constraints you can see in the code (e.g. "all IO goes through X", "single-threaded event loop", "protocol is versioned in Y").
- Cross-cutting concerns: error handling, config, logging, persistence, concurrency. Cover only the ones that apply.

### modules/<name>.md
- **Purpose:** what this module is responsible for, and what it is not.
- **Files:** the important files with a one-line role each. Use real relative paths.
- **Public interface:** the functions/types/commands other modules use, with short explanations. Include signatures when they help. Don't dump every function.
- **How it works:** the internal logic a dev needs in order to change this safely. Include state, invariants and lifecycle.
- **Dependencies:** which other modules it uses and which use it. Link the other module docs.
- **Gotchas:** anything surprising, fragile or non-obvious. Only include what you actually saw in the code.

Leave out any section that would be empty or filler.

## 4. Accuracy rules

These docs are only useful if a dev can trust them.

- Every path, name, command and signature you write must exist in the code. If you didn't verify it, don't write it.
- When you're inferring intent ("this seems to exist because..."), say so. Don't state guesses as fact.
- Reference code by path (and symbol name if that helps), e.g. `src/net/proto.rs` → `Frame::decode`. Don't use line numbers, because they go stale immediately.
- Keep code snippets short and only where prose would be worse. Don't paste whole functions.
- Link between docs with relative Markdown links.

## 5. Style

- Direct and concrete. Short paragraphs, lists where things really are lists.
- No marketing tone, no "This powerful module elegantly...". Just say what it does.
- Explain why, not just what. "Retries 3 times because the OC modem drops the first packet after wake" beats "Retries 3 times".

## 6. Finish

Only write files. Don't run any git commands (no add, commit, branch or PR). The user reviews and commits themselves.

End with a short summary:
- files created
- files updated, with a one-line note on what changed
- anything that looked obsolete or that you couldn't figure out from the code