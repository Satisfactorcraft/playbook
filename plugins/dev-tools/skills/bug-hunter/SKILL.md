---
name: "bug-hunter"
description: "Thorough bug hunt across a project, from logic errors down to cosmetic issues like misnamed variables, then files GitHub issues or an issues.md and fixes them on request. Use whenever bugs, code review, audits or 'fix the bugs' come up."
---

# Bug Hunter

The point of this skill is to find MORE bugs than a normal skim does, including the small stuff people usually wave through: a variable named `count` that holds a total, a typo in an identifier, a comment that describes code that no longer exists. Then report them somewhere durable (GitHub issues or `issues.md`) and, only when asked, fix them.

Two phases, kept separate:
1. **Hunt**: find, verify, report. Do not change code in this phase.
2. **Fix**: only when the user says to fix (e.g. "fix them", "fix #3 and #7").

The same behavior applies whether the user invoked the skill or you decided on your own that a hunt was warranted.

---

## Phase 1: Hunt

### 1. Figure out the mode

Run:
```bash
git rev-parse --is-inside-work-tree 2>/dev/null && git remote -v
gh repo view --json nameWithOwner 2>/dev/null
```
- **Repo mode**: it's a git repo with a GitHub remote and `gh` works. Findings become GitHub issues.
- **Local mode**: anything else (no git, no remote, no `gh` access). Findings go into `issues.md` in the project root.

If it's a GitHub repo but `gh` is not authenticated, say so and fall back to local mode rather than silently dropping the findings.

### 2. Pick the scope

Default: the whole project. If the user named files, folders, or a diff ("just the drone code", "what changed since testing"), scan only that.

Skip generated and vendored stuff (`target/`, `node_modules/`, `dist/`, `build/`, lockfiles, minified files) unless the user points at them.

For a big project, list the files first and work through them in order so nothing gets skipped. Track which files you have read.

### 3. Hunt in two passes

The reason for two passes: most missed bugs either sit on a single line nobody reads carefully, or live in the gap between two files. One pass catches the first kind, the other catches the second.

**Pass A: file by file, line by line.** Actually read every file in scope in full, not just the parts that look interesting. Go through the checklist below for each one.

**Pass B: across files.** Check how the pieces fit together:
- Every call matches the callee's current signature (argument count, order, types, return value handling)
- Names mean the same thing everywhere (a `user_id` that's sometimes a name, units that switch between ms and s)
- Config keys, event names, message/protocol fields and string IDs match between sender and receiver, letter for letter
- Things defined but never used, or used but never defined
- Error values that one side returns and the other side ignores

### Checklist

**Logic**
- Off-by-one errors, wrong loop bounds, `<` vs `<=`, 0- vs 1-based indexing (very relevant in Lua)
- Inverted conditions, wrong boolean operators, operator precedence surprises
- Wrong variable used (copy-paste bugs: `x` used where `y` was meant)
- Unreachable code, conditions that are always true or always false
- Integer division, overflow, float comparison with `==`
- State that's not reset between iterations or calls

**Error handling and edge cases**
- Empty input, nil/null/None, zero, negative numbers, very large values
- Errors swallowed, ignored return values, a failure path that leaves state half-updated
- Missing timeouts, retries that loop forever
- Resources (files, sockets, handles, locks) not closed on every path

**Concurrency and timing**
- Races, shared mutable state, assumptions about order of events or callbacks
- Blocking calls in places that must not block

**Security**
- Unsanitized input reaching shell commands, SQL, paths, HTML
- Secrets hardcoded or logged

**Cosmetic** (these count, report them too)
- Variable, function or file names that don't match what the thing actually does or holds
- Typos in identifiers, comments, log messages, user-facing strings
- Inconsistent naming style within the project (camelCase mixed with snake_case)
- Comments that are wrong or out of date, misleading docstrings
- Unused variables, imports, functions, dead code, commented-out code blocks
- Magic numbers that should be named constants
- Inconsistent formatting that hurts readability

### Language-specific extras

**Rust**
- `unwrap()` / `expect()` on values that can realistically fail at runtime
- Unchecked arithmetic that can overflow in release builds; `as` casts that truncate or change sign
- `unsafe` blocks: are the invariants actually upheld and documented?
- `clone()` used to dodge the borrow checker where a reference would do (cosmetic/perf)
- Ignored `Result`s (`let _ = ...`) on operations that matter
- `cargo clippy` warnings, if `cargo` is available

**Lua / OpenComputers**
- Missing `local`: accidental globals that leak between programs and collide
- Indexing a value that can be nil (`a.b.c` where `a.b` may not exist)
- `#` on tables with holes, 1-based indexing mistakes
- `component.x` used without checking the component exists (`component.isAvailable`)
- Event handling: `event.pull` without timeout where one is needed, listeners registered but never removed, `event.listen` handlers that error silently
- Long loops with no `os.sleep`/yield ("too long without yielding" crashes)
- Energy, inventory slot, and side assumptions (sides numbered wrong, slot indices off)
- Network/modem: ports not opened, message fields mismatched between sender and receiver, no handling for messages from unexpected senders
- `require` of modules that won't exist on the target machine (EEPROM/microcontroller code has no OpenOS libs and a tight size limit)

**JS / TS / web**
- `==` vs `===`, truthiness bugs with `0` and `""`
- Unhandled promise rejections, missing `await`
- `this` binding issues, stale closures in loops or React hooks
- Unescaped user content in HTML

For any other language, use the general checklist plus that language's well-known pitfalls.

### 4. Verify before reporting

A bug report that turns out to be wrong costs the user time, so confirm each finding before filing it:
- Read the surrounding code and the call sites, not just the suspicious line
- If the project has a build or tests, run them (`cargo build`, `cargo test`, `npm test`, etc.) and use the output
- If you can, construct the concrete input or sequence of events that triggers the bug

If you can't fully confirm a finding but it still looks plausible, report it marked **unconfirmed** and say what you'd need to check. Don't present a guess as a certainty, and don't drop a plausible finding just because you couldn't prove it.

### 5. Assign severity

- **critical**: crash, data loss, security hole, or the main feature doesn't work
- **high**: wrong behavior in normal use
- **medium**: wrong behavior in edge cases
- **low**: minor issues, small perf problems, fragile code that works today
- **cosmetic**: naming, typos, dead code, comments, style

### 6. Report

#### Repo mode: GitHub issues

1. Make sure the labels exist (ignore "already exists" errors):
   ```bash
   gh label create bug-hunt --color 5319e7 --description "Found by bug-hunter" 2>/dev/null || true
   gh label create bug --color d73a4a 2>/dev/null || true
   gh label create cosmetic --color c5def5 --description "Naming, typos, dead code, style" 2>/dev/null || true
   ```
2. Check for duplicates first:
   ```bash
   gh issue list --state open --limit 200 --json number,title,body,labels
   ```
   If a finding is already covered by an open issue, don't open a new one. If you have useful new info (another location, a reproduction), add a comment to the existing issue instead.
3. **Every real bug (critical through low) gets its own issue**, labels `bug` + `bug-hunt`. Title format: `[severity] short description` e.g. `[high] Drone returns to wrong station after second stop`. Body:
   ```markdown
   **Severity:** high
   **Location:** `src/drone.lua:142` (and `station.lua:88`)
   **Status:** confirmed | unconfirmed

   ## What's wrong
   Plain description of the bug.

   ## How it happens
   The input or sequence of events that triggers it, and what goes wrong as a result.

   ## Suggested fix
   Short description, or a small code sketch.
   ```
4. **All cosmetic findings go into ONE grouped issue**, labels `cosmetic` + `bug-hunt`, titled `[cosmetic] Cleanup from bug hunt`, with a checklist:
   ```markdown
   - [ ] `src/main.rs:31`: `count` holds a total, rename to `total`
   - [ ] `lib/net.lua:12`: typo in comment, "recieve" -> "receive"
   ```
   If an open `[cosmetic]` bug-hunt issue already exists, add the new items to it (edit the body or comment) rather than opening a second one.
5. Finish with a short summary in chat: how many issues were created, grouped by severity, with links. Mention anything unconfirmed.

#### Local mode: issues.md

Write (or update) `issues.md` in the project root. If it already exists, keep the existing entries, skip duplicates, and continue the numbering.

```markdown
# Issues

## Bugs

### 1. [high] Short description
- **Location:** `src/drone.lua:142`
- **Status:** confirmed
- **What's wrong:** ...
- **How it happens:** ...
- **Suggested fix:** ...
- [ ] fixed

## Cosmetic

- [ ] C1. `src/main.rs:31`: `count` holds a total, rename to `total`
- [ ] C2. `lib/net.lua:12`: typo "recieve" -> "receive"
```

Then give a short summary in chat.

---

## Phase 2: Fix (only when asked)

Don't start this phase on your own. Wait until the user asks for fixes.

By default, fix **all open bug-hunt issues**. If the user names specific ones ("fix #3 and #7", "just the critical ones"), fix only those.

### Repo mode

1. Get the open issues: `gh issue list --label bug-hunt --state open --json number,title,body`
2. Switch to the `claude` branch and update it:
   ```bash
   git fetch origin
   git checkout claude && git pull --ff-only origin claude
   ```
   If `claude` doesn't exist yet, create it from `testing` and push it.
3. Check that `testing` exists on the remote (`git ls-remote --heads origin testing`). If it doesn't, **ask the user** which branch to target. Don't guess `main`.
4. Fix each issue. Make one commit per issue (the grouped cosmetic issue can be one commit), with messages like `fix: drone returns to wrong station (#12)`. Follow any commit-attribution conventions in effect for the session.
   - Be careful with cosmetic renames of anything public or cross-file (exported functions, network message fields, config keys, saved-file formats). Rename every usage, and if it could break other programs or saved data, mention that in the PR instead of renaming blindly.
5. Run the build and tests if the project has them. Don't open a PR on top of a build you broke. If something fails and you can't fix it, stop and tell the user.
6. Push and open **one PR** from `claude` to `testing`:
   ```bash
   git push origin claude
   gh pr create --base testing --head claude --title "Bug hunt fixes" --body "..."
   ```
   The body lists each fix with one line on what changed, and has a `Fixes #n` line for EVERY issue being fixed (including the cosmetic one) so they close on merge. Follow any PR-description attribution conventions in effect for the session.
   - If a PR from `claude` to `testing` is already open, push to it and add the new `Fixes #n` lines to its description instead of opening a second one.
7. Tell the user what was fixed, link the PR, and flag any issue you skipped and why.

### Local mode

1. Read `issues.md`.
2. Fix the requested items (all open ones by default).
3. Tick them off in `issues.md` (`- [x] fixed`, `- [x] C1. ...`), and add a short note on what changed if the fix differs from the suggested fix.
4. Run the build or tests if there are any, then summarize in chat.

---

## Things to avoid

- Changing code during the hunt phase. The user decides what gets fixed.
- Padding the report with style nitpicks that aren't real problems (personal formatting preferences, "could use a different library"). Cosmetic means something is actually wrong or misleading.
- Filing the same bug twice, either within one hunt or against existing issues.
- Claiming a full scan when you only read part of the project. If you had to stop early (huge project), say which parts you covered.