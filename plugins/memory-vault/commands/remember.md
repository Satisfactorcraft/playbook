---
description: Save one fact as a note in the memory vault and link it from MEMORY.md
argument-hint: <the fact to remember>
---

Fact to save: $ARGUMENTS

Vault: `$CLAUDE_MEMORY_VAULT` if set, otherwise `~/Dokumente/Claude-Memory`.

1. Read `MEMORY.md` and search the vault. If a note already covers this fact, update that note instead of creating a new one.
2. Otherwise create one note, one fact per note, in the matching folder: `user/`, `feedback/`, `projects/` or `reference/`. Use the vault's `_templates/memory-template.md`, or `${CLAUDE_PLUGIN_ROOT}/templates/memory-template.md` if the vault has none. Kebab-case file name matching the `name:` field.
3. Add one line `- [[note-name]] — short hook` to the right section of `MEMORY.md`. Never put note content in `MEMORY.md`.
4. Never save secrets, passwords, tokens or the user's email address. If the fact contains one, save the fact without it and say so.
5. If an existing note turns out to be wrong, fix or delete it.

Report the note path and the one line you added.
