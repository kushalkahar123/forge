#!/usr/bin/env python3
"""Put a JSON dataset inside a tool page.

usage: python3 inline_data.py <page.html> <data.json> [--id data] [--out out.html]

Replaces the contents of <script type="application/json" id="data">…</script> with the
minified JSON, writing every "<" as \\u003c so the data can never close the script tag.
Edits the page in place unless --out is given. Keep data/*.json as the source of truth
and re-run this after every data change.
"""
import json, re, sys
a = sys.argv[1:]
if len(a) < 2: sys.exit(__doc__)
page, data = a[0], a[1]
sid = a[a.index('--id') + 1] if '--id' in a else 'data'
out = a[a.index('--out') + 1] if '--out' in a else page
html = open(page, encoding='utf-8').read()
blob = json.dumps(json.load(open(data, encoding='utf-8')), ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
pat = re.compile(r'(<script type="application/json" id="%s">)(.*?)(</script>)' % re.escape(sid), re.S)
if not pat.search(html): sys.exit('no <script type="application/json" id="%s"> in %s' % (sid, page))
html = pat.sub(lambda m: m.group(1) + blob + m.group(3), html, count=1)
open(out, 'w', encoding='utf-8').write(html)
print('inlined %d bytes of %s into %s' % (len(blob), data, out))
