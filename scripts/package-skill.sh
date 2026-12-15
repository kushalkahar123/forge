#!/usr/bin/env bash
# Rebuild dist/forge.skill, the file to upload to Claude, from .claude/skills/forge.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist
python3 - <<'PY'
import os, re, sys, zipfile

root = '.claude/skills'
skill = os.path.join(root, 'forge')
text = open(os.path.join(skill, 'SKILL.md'), encoding='utf-8').read()
m = re.match(r'---\n(.*?)\n---\n', text, re.S)
if not m:
    sys.exit('SKILL.md must start with --- frontmatter ---')
front = m.group(1)
name = re.search(r'^name:\s*(.+)$', front, re.M)
desc = re.search(r'^description:\s*(.+)$', front, re.M)
if not name or name.group(1).strip() != 'forge':
    sys.exit('frontmatter needs name: forge')
if not desc or len(desc.group(1)) > 1024 or re.search(r'[<>]', desc.group(1)):
    sys.exit('frontmatter description is missing, over 1024 characters, or has < or >')

out = 'dist/forge.skill'
count = 0
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for dirpath, dirnames, files in os.walk(skill):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith('.') and d not in ('__pycache__', 'node_modules'))
        for f in sorted(files):
            if f.startswith('.') or f.endswith('.pyc'):
                continue
            path = os.path.join(dirpath, f)
            z.write(path, os.path.relpath(path, root))
            count += 1
print(f'built {out} ({count} files)')
PY
