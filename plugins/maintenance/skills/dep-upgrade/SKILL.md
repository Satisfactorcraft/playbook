---
name: dep-upgrade
description: Upgrade project dependencies safely, reading changelogs for breaking changes and fixing the code that breaks. Use when the user asks to update, bump or upgrade packages, fix outdated or vulnerable dependencies, or handle a Dependabot/Renovate PR.
---

# Dependency Upgrade

1. **Take stock.** Find the package manager from the lockfile and list what is outdated (`npm outdated`, `pnpm outdated`, `pip list --outdated` / `uv pip list --outdated`, `cargo outdated`, `go list -u -m all`, `composer outdated`). Run the vulnerability check if there is one (`npm audit`, `pip-audit`, `cargo audit`, `govulncheck`).
2. **Make sure the baseline is green.** Run the tests and build before changing anything, so you know which failures are new.
3. **Plan batches.** Patch and minor updates together; each major update on its own. Security fixes first. Keep the user's version range style (`^`, `~`, pinned).
4. **Read the changelog** for every major bump (release notes, `CHANGELOG.md`, migration guide). Search the codebase for each removed or renamed API it lists.
5. **Upgrade one batch**, update the lockfile with the project's own tool, then fix the code, run tests and build. If a major bump needs a big migration, stop and report the effort instead of half-migrating.
6. **Report** a table: package, old → new, breaking changes found, what you changed. List anything you held back and why.

Do not delete the lockfile to "fix" conflicts, and do not switch package managers.
