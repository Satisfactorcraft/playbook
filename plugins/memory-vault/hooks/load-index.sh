#!/usr/bin/env bash
# Prints MEMORY.md of the vault as session context. Vault path: $CLAUDE_MEMORY_VAULT or ~/Dokumente/Claude-Memory.
vault="${CLAUDE_MEMORY_VAULT:-$HOME/Dokumente/Claude-Memory}"
[ -f "$vault/MEMORY.md" ] || exit 0
python3 - "$vault" <<'PY'
import json, sys
v = sys.argv[1]
idx = open(f"{v}/MEMORY.md", encoding="utf-8").read()
ctx = (f"Memory vault at {v}. Index below; open the notes relevant to the task. "
       "Save new durable facts with /remember.\n\n" + idx)
print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": ctx}}))
PY
