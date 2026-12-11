#!/usr/bin/env bash
# Usage: scripts/new-skill.sh <plugin> <skill-name> "<description>"
# Creates the skill (and the plugin, if new) and registers the plugin in marketplace.json.
set -euo pipefail
cd "$(dirname "$0")/.."
plugin=$1 skill=$2 desc=${3:-"TODO: when should Claude use this skill?"}
dir=plugins/$plugin
mkdir -p "$dir/.claude-plugin" "$dir/skills/$skill"
[ -f "$dir/.claude-plugin/plugin.json" ] || printf '{\n  "name": "%s",\n  "description": "%s",\n  "version": "0.1.0",\n  "author": { "name": "Jan" }\n}\n' "$plugin" "$plugin skills" > "$dir/.claude-plugin/plugin.json"
[ -f "$dir/skills/$skill/SKILL.md" ] || printf -- '---\nname: %s\ndescription: %s\n---\n\n# %s\n\nTODO\n' "$skill" "$desc" "$skill" > "$dir/skills/$skill/SKILL.md"
python3 - "$plugin" <<'PY'
import json,sys
p=sys.argv[1]; f=".claude-plugin/marketplace.json"
m=json.load(open(f))
if not any(x["name"]==p for x in m["plugins"]):
    m["plugins"].append({"name":p,"source":f"./plugins/{p}","description":f"{p} skills"})
    json.dump(m,open(f,"w"),indent=2); open(f,"a").write("\n")
PY
echo "Created plugins/$plugin/skills/$skill/SKILL.md"
