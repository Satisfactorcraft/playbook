---
name: changelog
description: Generate or update a CHANGELOG from git history in Keep a Changelog format. Use when the user asks for a changelog, release notes, or "what changed since the last release".
---

# Changelog

1. Find the range: the last tag (`git describe --tags --abbrev=0`) to `HEAD`, or the range the user names. If there are no tags, use the whole history and say so.
2. Read `git log <range> --no-merges --format='%h %s%n%b'`. Read the diff when a subject is unclear.
3. Group into Keep a Changelog sections: Added, Changed, Deprecated, Removed, Fixed, Security. Skip pure refactors, formatting and CI noise unless users would notice.
4. Write entries for users, not for developers: what they can now do or what no longer breaks. One line each. Reference PR or issue numbers if the log has them.
5. If `CHANGELOG.md` exists, add an `Unreleased` (or the new version) section at the top and keep the existing style. Otherwise create it. Never invent changes that are not in the history.
