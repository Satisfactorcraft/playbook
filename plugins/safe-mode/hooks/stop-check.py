#!/usr/bin/env python3
"""Stop hook: if this turn edited code but ran no test/build/lint command, block once with a reminder."""
import json, re, sys

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)
if data.get("stop_hook_active"):
    sys.exit(0)

path = data.get("transcript_path")
if not path:
    sys.exit(0)

edited = checked = False
try:
    with open(path, encoding="utf-8") as f:
        lines = f.readlines()
except Exception:
    sys.exit(0)

CHECK = re.compile(r"\b(pytest|unittest|npm (run )?(test|build|lint)|pnpm (test|build|lint)|yarn (test|build|lint)|cargo (test|build|check|clippy)|go (test|build|vet)|make\b|tsc\b|eslint|ruff|mypy|flake8|bash -n|python3? -m py_compile|claude plugin validate|node --check)")
CODE = re.compile(r"\.(py|js|jsx|ts|tsx|rs|go|c|h|cpp|java|kt|lua|rb|sh|php)$")

# Walk back to the last real user message; only look at this turn.
turn = []
for line in reversed(lines):
    try:
        e = json.loads(line)
    except Exception:
        continue
    msg = e.get("message") or {}
    content = msg.get("content")
    if e.get("type") == "user" and isinstance(content, str):
        break
    if e.get("type") == "user" and isinstance(content, list) and any(b.get("type") == "text" for b in content if isinstance(b, dict)):
        break
    turn.append(e)

for e in turn:
    content = (e.get("message") or {}).get("content")
    if not isinstance(content, list):
        continue
    for b in content:
        if not isinstance(b, dict) or b.get("type") != "tool_use":
            continue
        name, inp = b.get("name"), b.get("input") or {}
        if name in ("Edit", "Write", "MultiEdit") and CODE.search(inp.get("file_path", "")):
            edited = True
        if name == "Bash" and CHECK.search(inp.get("command", "")):
            checked = True

if edited and not checked:
    print(json.dumps({"decision": "block", "reason": "You changed code this turn but ran no test, build, lint or syntax check. Run one now and report the real result, or say plainly that nothing could be run."}))
sys.exit(0)
