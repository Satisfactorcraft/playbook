#!/usr/bin/env python3
"""PreToolUse guard: blocks rm -rf, git force-push and writes to .env files. Exit 2 = block."""
import json, os, re, sys

def block(msg):
    print(f"safe-mode blocked this: {msg}", file=sys.stderr)
    sys.exit(2)

try:
    data = json.load(sys.stdin)
except Exception:
    sys.exit(0)

tool = data.get("tool_name", "")
inp = data.get("tool_input", {}) or {}

if tool == "Bash":
    cmd = inp.get("command", "")
    if re.search(r"\brm\s+(-[a-zA-Z]*r[a-zA-Z]*f|-[a-zA-Z]*f[a-zA-Z]*r|(-r\s+-f|-f\s+-r))\b", cmd) or \
       re.search(r"\brm\b[^;&|]*--recursive[^;&|]*--force|\brm\b[^;&|]*--force[^;&|]*--recursive", cmd):
        block("`rm -rf` is not allowed. Move files to the trash or ask the user to run it.")
    if re.search(r"\bgit\s+push\b[^;&|]*(\s--force(?!-with-lease)\b|\s-f\b|\s\+\S)", cmd):
        block("force-push is not allowed. Use --force-with-lease only if the user asks.")
    if re.search(r"\b(cat|echo|tee|cp|mv|sed|printf)\b[^;&|]*[\s>/]\.env(\.[A-Za-z0-9_-]+)?(\s|$|\")", cmd) and \
       re.search(r">\s*\S*\.env\b|\btee\b|\bsed\s+-i|\b(cp|mv)\b", cmd) and \
       not re.search(r"\.env\.(example|sample|template)", cmd):
        block("writing to a .env file through the shell is not allowed.")
elif tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
    path = inp.get("file_path") or inp.get("notebook_path") or ""
    name = os.path.basename(path)
    if re.fullmatch(r"\.env(\..+)?", name) and not re.fullmatch(r"\.env\.(example|sample|template)", name):
        block(f"{name} may hold secrets and is protected. Ask the user to edit it.")
sys.exit(0)
