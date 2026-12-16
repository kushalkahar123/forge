#!/usr/bin/env python3
"""Assemble the direction prototypes: src/<name>.html + fx.css + fx.js + rv-core.js + the Right Variant
dataset (read from tools/right-variant/index.html) -> dist/<name>.html. Run from anywhere."""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
src = (ROOT / 'tools/right-variant/index.html').read_text(encoding='utf-8')
data = re.search(r'<script type="application/json" id="data">(.*?)</script>', src, re.S).group(1)
json.loads(data)  # must parse
fxcss = (HERE / 'src/fx.css').read_text(encoding='utf-8')
fxjs = (HERE / 'src/fx.js').read_text(encoding='utf-8')
core = (HERE / 'src/rv-core.js').read_text(encoding='utf-8')
out = HERE / 'dist'
out.mkdir(exist_ok=True)
for page in sorted((HERE / 'src').glob('*.html')):
    html = page.read_text(encoding='utf-8')
    html = html.replace('/*@FXCSS*/', fxcss).replace('/*@FXJS*/', fxjs).replace('/*@CORE*/', core).replace('@DATA@', data)
    (out / page.name).write_text(html, encoding='utf-8')
    print('built', page.name, len(html))
