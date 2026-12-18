#!/usr/bin/env python3
"""Keep the Car Buying Kit's shared parts in step across every tool page.

    python3 scripts/kit.py            # rewrite the kit blocks in every live tool and the hub
    python3 scripts/kit.py --check    # exit 1 if any page is out of step (writes nothing)

Reads hq/registry.json (each tool's name, url and `kit` fields, plus the top-level `kit`)
and writes, between markers, into tools/<slug>/index.html:
  - /* kit:css */ … /* /kit:css */   shared styles, at the end of the page's <style>
  - <!-- kit:more --> … <!-- /kit:more -->   "More tools for buying a car", before <footer>
  - /* kit:js */ … /* /kit:js */     KIT, kitText, kitShare, kitCopy, at the top of the page's script
and wraps the header's name and promise in <div class="hd"> so every header stacks the same way.
In kit/index.html (the hub) it writes the tool list between <!-- kit:list --> markers.
Run it after adding a tool, renaming one, or publishing the hub; then republish the pages it changed.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = json.loads((ROOT / 'hq' / 'registry.json').read_text())
KIT = REG.get('kit') or {}
BY = {t['slug']: t for t in REG['tools']}
ORDER = [s for s in KIT.get('order', []) if s in BY and BY[s].get('status') == 'Live' and BY[s].get('url')]
STEPS = dict(KIT.get('steps', []))
e = lambda s: html.escape(str(s), quote=True)
WORDS = 'zero one two three four five six seven eight nine ten eleven twelve'.split()
count = lambda n: WORDS[n] if n < len(WORDS) else str(n)

CSS = """/* kit:css (scripts/kit.py writes this block; edit it there) */
claude-header .hd{flex:1 1 260px;display:grid;gap:2px;min-width:0}
claude-header .hd .promise{flex:none}
.kit-acts{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;margin-top:12px}
.kit-btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:9px 18px;border-radius:999px;border:1px solid var(--ink);background:var(--ink);color:var(--bg);font:600 15px/1.2 var(--f-body);cursor:pointer}
.kit-btn.alt{background:transparent;color:var(--ink);border-color:var(--line)}
.kit-btn[hidden],.kit-fallback[hidden]{display:none}
.kit-fallback{flex:1 1 100%;width:100%;min-height:7em;font:inherit;font-size:16px;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:10px 12px}
.kit-more{border-top:1px solid var(--line)}
.kit-more .kit-sub{color:var(--muted);margin-top:8px;max-width:70ch}
.kit-grid{list-style:none;margin:18px 0 0;padding:0;display:grid;gap:10px;grid-template-columns:repeat(auto-fill,minmax(min(100%,250px),1fr))}
.kit-grid a{display:grid;align-content:start;gap:3px;height:100%;min-height:44px;padding:12px 14px;border:1px solid var(--line);border-radius:12px;text-decoration:none;color:var(--ink);background:var(--bg)}
.kit-grid a:hover{border-color:var(--ink)}
.kit-grid b{font:700 18px/1.2 var(--f-display)}
.kit-grid span{color:var(--muted);font-size:15px;line-height:1.4}
.kit-all{margin-top:16px;font-weight:600}
.kit-all a{display:inline-flex;align-items:center;min-height:44px}
@media(max-width:899px){body>footer{padding-bottom:max(88px,calc(64px + env(safe-area-inset-bottom,0px)))}}
/* /kit:css */"""

JS = """/* kit:js (scripts/kit.py writes this block; edit it there) */
  const KIT = {name: %s, url: %s};
  const kitText = sel => { const el = document.querySelector(sel); return el ? el.textContent.replace(/\\s+/g, ' ').trim() : ''; };
  const kitShare = lines => lines.filter(Boolean).join('\\n') + '\\n\\nChecked with ' + KIT.name + ', a free tool: ' + KIT.url;
  async function kitCopy(text, btn) {
    let ok = false;
    try { await navigator.clipboard.writeText(text); ok = true; } catch (e) {
      const t = document.createElement('textarea'); t.value = text; t.setAttribute('readonly', '');
      t.style.cssText = 'position:fixed;top:0;left:0;opacity:0'; document.body.appendChild(t); t.select();
      try { ok = document.execCommand('copy'); } catch (e2) { ok = false; }
      t.remove();
    }
    const box = btn && btn.closest('.kit-acts');
    let fb = box && box.querySelector('.kit-fallback');
    if (!ok && box) {
      if (!fb) { fb = document.createElement('textarea'); fb.className = 'kit-fallback'; fb.readOnly = true; fb.setAttribute('aria-label', 'Summary to copy'); box.appendChild(fb); }
      fb.value = text; fb.hidden = false; fb.focus(); fb.select();
    } else if (fb) fb.hidden = true;
    if (btn) {
      btn.dataset.label = btn.dataset.label || btn.textContent;
      btn.textContent = ok ? 'Copied' : 'Copy the text below';
      clearTimeout(kitCopy.t); kitCopy.t = setTimeout(() => { btn.textContent = btn.dataset.label; }, 2200);
    }
    return ok;
  }
/* /kit:js */"""


def more_html(slug):
    items = ''.join(
        f'\n      <li><a href="{e(BY[s]["url"])}" rel="noopener"><b>{e(BY[s]["name"])}</b><span>{e(BY[s]["kit"]["question"])}</span></a></li>'
        for s in ORDER if s != slug)
    sub = (f'Part of the {e(KIT["name"])}: {count(len(ORDER))} free tools for buying a car in India, '
           'each answering one question with dated data.')
    hub = (f'\n    <p class="kit-all"><a href="{e(KIT["url"])}" rel="noopener">See all {count(len(ORDER))} in the {e(KIT["name"])}</a></p>'
           if KIT.get('url') else '')
    return f"""<!-- kit:more (scripts/kit.py writes this block) -->
<section class="band kit-more" id="more-tools" aria-labelledby="kitTitle">
  <div class="wrap">
    <h2 id="kitTitle">More tools for buying a car</h2>
    <p class="kit-sub">{sub}</p>
    <ul class="kit-grid">{items}
    </ul>{hub}
  </div>
</section>
<!-- /kit:more -->
"""


def list_html():
    out = []
    for key, label in KIT.get('steps', []):
        tools = [BY[s] for s in ORDER if BY[s]['kit']['step'] == key]
        if not tools:
            continue
        cards = ''.join(f"""
        <li><a class="tool" href="{e(t['url'])}" rel="noopener">
          <span class="plate"><span class="ind">IND</span><span class="txt">{e(t['name'])}</span></span>
          <b class="q">{e(t['kit']['question'])}</b>
          <span class="ex">{e(t['kit']['example'])}</span>
          <span class="go">Open {e(t['name'])}</span>
        </a></li>""" for t in tools)
        out.append(f"""
      <section class="step" aria-labelledby="st-{e(key)}">
        <h2 id="st-{e(key)}">{e(label)}</h2>
        <ul class="cards">{cards}
        </ul>
      </section>""")
    return '<!-- kit:list (scripts/kit.py writes this block) -->' + ''.join(out) + '\n      <!-- /kit:list -->'


def put(src, start, end, block, anchor_re, where, pre='', post=''):
    """Replace start…end with block, or the first time insert pre+block+post at anchor_re
    (before or after its match). pre and post stay outside the markers, so a second run
    changes nothing."""
    i, j = src.find(start), src.find(end)
    if i != -1 and j != -1:
        return src[:i] + block + src[j + len(end):]
    m = re.search(anchor_re, src, re.S)
    if not m:
        raise SystemExit(f'anchor {anchor_re!r} not found')
    k = m.start() if where == 'before' else m.end()
    return src[:k] + pre + block + post + src[k:]


def tool_page(slug, src):
    t = BY[slug]
    # header: name and promise stacked in one block
    if 'class="hd"' not in src:
        src, n = re.subn(r'(<claude-header>\s*)(<a class="name"[^>]*>.*?</a>)\s*(<span class="promise">.*?</span>)',
                         r'\1<div class="hd">\2\3</div>', src, count=1, flags=re.S)
        if not n:
            raise SystemExit(f'{slug}: header not found')
    src = put(src, '/* kit:css', '/* /kit:css */', CSS, r'\n</style>', 'before', pre='\n')
    src = put(src, '<!-- kit:more', '<!-- /kit:more -->\n', more_html(slug), r'<footer\b', 'before')
    js = JS % (json.dumps(t['name'], ensure_ascii=False), json.dumps(t['url']))
    # the page's own script is the last <script> block; its body opens with "{"
    last = src.rfind('<script>')
    head, tail = src[:last], src[last:]
    tail = put(tail, '/* kit:js', '/* /kit:js */', js, r'^<script>\s*\{\n', 'after', post='\n')
    return head + tail


def main():
    check = '--check' in sys.argv
    stale = []
    pages = [(ROOT / 'tools' / s / 'index.html', s) for s in ORDER]
    hub = ROOT / 'kit' / 'index.html'
    if hub.exists():
        pages.append((hub, None))
    for path, slug in pages:
        src = path.read_text()
        new = tool_page(slug, src) if slug else put(src, '<!-- kit:list', '<!-- /kit:list -->', list_html(), r'<!-- kit:list -->', 'after')
        if new != src:
            stale.append(path.relative_to(ROOT))
            if not check:
                path.write_text(new)
    verb = 'out of step' if check else 'updated'
    print(f'{len(stale)} page(s) {verb}' + (': ' + ', '.join(map(str, stale)) if stale else ''))
    if check and stale:
        sys.exit(1)


if __name__ == '__main__':
    main()
