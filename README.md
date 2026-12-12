# playbook

A Claude Code plugin marketplace. Each plugin groups related skills.

## Install

```bash
claude plugin marketplace add /home/jan/playbook
claude plugin install dev-tools@playbook
```

Or push the folder to GitHub and use `claude plugin marketplace add <owner>/playbook`.

## Plugins

| Plugin | What it gives you |
|---|---|
| `dev-tools` | Skills: bug-hunter, codedocs, commit-pr, changelog, readme-writer |
| `testing` | Skills: test-writer, flaky-test-hunter |
| `debugging` | Skills: debug-error, ci-fixer |
| `maintenance` | Skills: dep-upgrade, safe-refactor |
| `onboarding` | Skills: project-setup, explain-codebase |
| `writing` | Skill: humanizer |
| `design` | Skill: unslop |
| `opencomputers` | Skills: oc-design, opencomputers-lua, oc-lua-debug |
| `haiku-delegate` | 8 Haiku agents take easy work; your chat model does the rest |
| `tiered-models` | Sonnet main chat, Haiku agents, Opus advisor on demand with an escalation rule, `/tier` |
| `opus-planner` | `/plan-big`: Opus writes PLAN.md, Sonnet executes with Haiku helpers |
| `review-board` | `/review-board`: security, performance and readability reviewers in parallel, then a merge |
| `research-crew` | `/research`: parallel Haiku web researchers, Sonnet synthesis |
| `safe-mode` | Hooks: block `rm -rf`, force-push and `.env` edits; require a check after code changes |
| `memory-vault` | Loads your vault index at session start; `/remember` saves a note |

`haiku-delegate`, `tiered-models` and `opus-planner` each ship their own Haiku agents and each inject a delegation policy at session start, so install only one of them.
For `tiered-models`, run `/model sonnet` so Sonnet is the main chat model.
`memory-vault` reads `$CLAUDE_MEMORY_VAULT`, default `~/Dokumente/Claude-Memory`.

## Add a skill

```bash
scripts/new-skill.sh <plugin> <skill-name> "<when to use it>"
```

Then edit `plugins/<plugin>/skills/<skill-name>/SKILL.md`.

## Licenses

`humanizer` is MIT (Siqi Chen), `unslop` is CC BY 4.0. Their license files sit next to the skill.
Anthropic's document skills (docx, pdf, pptx, xlsx, ...) are proprietary and are not included.
