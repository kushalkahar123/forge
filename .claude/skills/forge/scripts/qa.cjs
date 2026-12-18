#!/usr/bin/env node
/*
  Forge QA: prove a tool page before it ships.

  node qa.cjs <tool-folder | index.html> [--scenarios <file.json>] [--init <mock.js>] [--out <dir>] [--no-shots]

  - Serves the tool's folder on localhost (so fetch('data/x.json') works).
  - Opens it at phone (390x844), pane (720x900) and desktop (1280x860) widths, light and dark.
  - Fails on: page errors, console errors, sideways scroll, failed scenarios, missing <!DOCTYPE>/<title>.
  - Warns on: platform rules (claude:search, viewport meta, blocked APIs, hosts the artifact frame
    would block), tap targets under 40px, inputs under 16px.
  - --init runs a script before the page's own, in every view and scenario (repeat it for several).
    scripts/mock-claude.js stands in for window.claude.use(...), so a page that uses db can be
    tested outside Claude.
  - Runs scenarios: [{"name", "viewport"?: "phone"|"pane"|"desktop", "init"?: "js run before the page",
      "steps": [{"click": sel} | {"check": sel} | {"uncheck": sel} | {"fill": [sel, value]} |
                {"select": [sel, value]} | {"press": [sel, key]} | {"wait": ms} | {"eval": "js"}],
      "expect": [{"sel", "text"?, "contains"?, "notContains"?, "count"?, "visible"?}]}]
    Each scenario starts from a fresh browser context (empty localStorage).
  - Writes <out>/report.json and screenshots (default out: <tool-folder>/qa). Exit code 1 on failure.

  Needs Playwright with Chromium. Set FORGE_CHROMIUM to a browser binary if the default isn't found.
*/
'use strict';
const fs = require('fs');
const path = require('path');
const http = require('http');

let chromium;
try { ({ chromium } = require('playwright')); } catch (e) {
  try { ({ chromium } = require('playwright-core')); } catch (e2) {
    console.error('Playwright is not installed here. Use the checklist in references/build.md, or install it: npm i -D playwright && npx playwright install chromium');
    process.exit(2);
  }
}

const args = process.argv.slice(2);
if (!args[0] || args[0] === '-h' || args[0] === '--help') {
  console.log('usage: node qa.cjs <tool-folder | index.html> [--scenarios file.json] [--init mock.js] [--out dir] [--no-shots]');
  process.exit(args[0] ? 0 : 2);
}
const opt = (name, def) => { const i = args.indexOf(name); return i > -1 ? args[i + 1] : def; };
let target = path.resolve(args[0]);
let root = fs.statSync(target).isDirectory() ? target : path.dirname(target);
const page0 = fs.statSync(target).isDirectory() ? 'index.html' : path.basename(target);
const outDir = path.resolve(opt('--out', path.join(root, 'qa')));
const scenFile = opt('--scenarios', fs.existsSync(path.join(root, 'qa', 'scenarios.json')) ? path.join(root, 'qa', 'scenarios.json') : null);
const shots = !args.includes('--no-shots');
const initFiles = args.flatMap((a, i) => a === '--init' && args[i + 1] ? [args[i + 1]] : []);
const initJS = initFiles.length ? initFiles.map(f => fs.readFileSync(path.resolve(f), 'utf8')).join(';\n') : null;
fs.mkdirSync(outDir, { recursive: true });

const VIEWPORTS = { phone: { width: 390, height: 844 }, pane: { width: 720, height: 900 }, desktop: { width: 1280, height: 860 } };
const ALLOWED = ['fonts.googleapis.com', 'fonts.gstatic.com', 'cdnjs.cloudflare.com', 'cdn.jsdelivr.net', 'unpkg.com', 'cdn.tailwindcss.com', 'code.jquery.com', 'cdn.plot.ly'];
const report = { target: path.join(root, page0), at: new Date().toISOString(), failures: [], warnings: [], runs: [], scenarios: [] };
const fail = m => report.failures.push(m);
const warn = m => report.warnings.push(m);

// ---- static checks on the source ----
const src = fs.readFileSync(path.join(root, page0), 'utf8');
if (!/^\s*<!DOCTYPE html>/i.test(src)) fail('Page does not start with <!DOCTYPE html>.');
const title = (src.match(/<title>([^<]*)<\/title>/i) || [])[1];
if (!title || !title.trim()) fail('Missing <title>.');
else if (title.trim().split(/\s+/).length > 5) warn(`Title "${title.trim()}" is long; aim for two to four words.`);
// Match up to the same quote that opened the value: an apostrophe inside a "..." value is text.
const search = (src.match(/<meta\s+name=["']claude:search["']\s+content=(["'])([\s\S]*?)\1/i) || [])[2];
if (!search) warn('Missing <meta name="claude:search"> right after the title.');
else if (search.length > 600) warn(`claude:search is ${search.length} characters; keep it under 600.`);
if (!/<meta[^>]+name=["']viewport["'][^>]+width=device-width/i.test(src)) warn('Missing viewport meta with width=device-width.');
if (/\{\{[A-Z_]/.test(src)) fail('Unreplaced {{PLACEHOLDER}} left in the page.');
for (const [re, what] of [[/\balert\s*\(/, 'alert()'], [/\bconfirm\s*\(/, 'confirm()'], [/\bprompt\s*\(/, 'prompt()'], [/window\.open\s*\(/, 'window.open()'], [/window\.print\s*\(/, 'window.print()'], [/<a[^>]+\sdownload[\s>=]/i, '<a download>']]) {
  if (re.test(src)) warn(`Uses ${what}, which the artifact frame refuses.`);
}
for (const m of src.matchAll(/<(script|link|img|iframe|source|video|audio)\b[^>]*\s(?:src|href)=["'](https?:)?\/\/([^/"']+)/gi)) {
  const host = m[3].toLowerCase();
  if (!ALLOWED.some(a => host === a || host.endsWith('.' + a))) warn(`<${m[1]}> loads from ${host}, which the artifact frame blocks.`);
}

// ---- tiny static server ----
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.cjs': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.csv': 'text/csv', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.mp4': 'video/mp4', '.mp3': 'audio/mpeg', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname).replace(/^\/+/, '') || page0;
  const file = path.resolve(root, rel);
  if (!file.startsWith(root) || !fs.existsSync(file) || fs.statSync(file).isDirectory()) { res.writeHead(404); return res.end('not found'); }
  res.writeHead(200, { 'content-type': TYPES[path.extname(file).toLowerCase()] || 'application/octet-stream' });
  fs.createReadStream(file).pipe(res);
});

async function withPage(browser, vp, theme, fn, init) {
  const ctx = await browser.newContext({ viewport: VIEWPORTS[vp], deviceScaleFactor: 1, colorScheme: theme });
  if (initJS) await ctx.addInitScript(initJS);
  if (init) await ctx.addInitScript(init);
  const page = await ctx.newPage();
  const errors = [];
  const external = new Set();
  page.on('pageerror', e => errors.push('page error: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
  page.on('request', r => {
    const u = new URL(r.url());
    if (/^https?:$/.test(u.protocol) && !['127.0.0.1', 'localhost'].includes(u.hostname) && !ALLOWED.some(a => u.hostname === a || u.hostname.endsWith('.' + a))) external.add(u.hostname);
  });
  try { return await fn(page, errors, external); } finally { await ctx.close(); }
}

async function load(page, theme) {
  await page.goto(`http://127.0.0.1:${server.address().port}/${page0}`, { waitUntil: 'load' });
  if (theme) await page.evaluate(t => document.documentElement.setAttribute('data-theme', t), theme);
  await page.waitForTimeout(400);
}

async function overflow(page) {
  return page.evaluate(() => {
    const w = document.documentElement.clientWidth;
    const sw = Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);
    if (sw <= w + 1) return null;
    const wide = [...document.querySelectorAll('body *')].filter(el => el.getBoundingClientRect().right > w + 1 && getComputedStyle(el).position !== 'fixed')
      .slice(0, 3).map(el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).join('.') : ''));
    return { scrollWidth: sw, width: w, wide };
  });
}

async function ergonomics(page) {
  return page.evaluate(() => {
    const vis = el => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none'; };
    const small = [];
    for (const el of document.querySelectorAll('button, a[href], select, input:not([type=hidden]), summary, [role=button], label')) {
      if (!vis(el)) continue;
      if (el.matches('input[type=radio], input[type=checkbox]') && el.closest('label')) continue; // the label is the target
      if (el.matches('a') && el.closest('p, li, td') && getComputedStyle(el).display === 'inline') continue; // inline text links
      if (el.matches('label') && !el.querySelector('input')) continue;
      const r = el.getBoundingClientRect();
      if (r.height < 40 && (r.width < 40 || el.matches('button, select, input, summary, [role=button], label'))) small.push((el.id ? '#' + el.id : el.tagName.toLowerCase()) + ` (${Math.round(r.width)}x${Math.round(r.height)})`);
    }
    const tinyInputs = [...document.querySelectorAll('input:not([type=hidden]):not([type=radio]):not([type=checkbox]):not([type=range]), select, textarea')]
      .filter(el => vis(el) && parseFloat(getComputedStyle(el).fontSize) < 16).map(el => el.id ? '#' + el.id : el.tagName.toLowerCase());
    return { small: small.slice(0, 8), smallCount: small.length, tinyInputs: tinyInputs.slice(0, 5) };
  });
}

async function runStep(page, s) {
  if (s.click) return page.click(s.click);
  if (s.check) return page.check(s.check, { force: true });
  if (s.uncheck) return page.uncheck(s.uncheck, { force: true });
  if (s.fill) return page.fill(s.fill[0], String(s.fill[1]));
  if (s.select) return page.selectOption(s.select[0], String(s.select[1]));
  if (s.press) return page.press(s.press[0], s.press[1]);
  if (s.wait) return page.waitForTimeout(s.wait);
  if (s.eval) return page.evaluate(s.eval);
  throw new Error('unknown step ' + JSON.stringify(s));
}

async function checkExpect(page, e) {
  const loc = page.locator(e.sel);
  const n = await loc.count();
  if (e.count !== undefined) return n === e.count ? null : `${e.sel}: expected ${e.count} matches, found ${n}`;
  if (!n) return `${e.sel}: not found`;
  const first = loc.first();
  if (e.visible !== undefined) { const v = await first.isVisible(); if (v !== e.visible) return `${e.sel}: expected visible=${e.visible}`; }
  const text = (await first.innerText()).replace(/\s+/g, ' ').trim();
  if (e.text !== undefined && text !== e.text) return `${e.sel}: expected "${e.text}", got "${text.slice(0, 160)}"`;
  if (e.contains !== undefined && !text.includes(e.contains)) return `${e.sel}: expected to contain "${e.contains}", got "${text.slice(0, 160)}"`;
  if (e.notContains !== undefined && text.includes(e.notContains)) return `${e.sel}: should not contain "${e.notContains}"`;
  return null;
}

(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const launch = process.env.FORGE_CHROMIUM ? { executablePath: process.env.FORGE_CHROMIUM } : {};
  const browser = await chromium.launch(launch);
  try {
    for (const vp of Object.keys(VIEWPORTS)) {
      for (const theme of ['light', 'dark']) {
        await withPage(browser, vp, theme, async (page, errors, external) => {
          await load(page, theme);
          const run = { viewport: vp, theme, errors: [...errors] };
          const ov = await overflow(page);
          if (ov) { run.overflow = ov; fail(`${vp}/${theme}: sideways scroll (page ${ov.scrollWidth}px in ${ov.width}px); widest: ${ov.wide.join(', ')}`); }
          if (errors.length) fail(`${vp}/${theme}: ${errors.slice(0, 3).join(' | ')}`);
          if (vp === 'phone' && theme === 'light') {
            const er = await ergonomics(page);
            run.ergonomics = er;
            if (er.smallCount) warn(`phone: ${er.smallCount} tap targets under 40px, e.g. ${er.small.join(', ')}`);
            if (er.tinyInputs.length) warn(`phone: inputs under 16px (iOS will zoom): ${er.tinyInputs.join(', ')}`);
          }
          if (external.size) warn(`${vp}/${theme}: requests to ${[...external].join(', ')} would be blocked in the artifact frame.`);
          if (shots) {
            const f = path.join(outDir, `${vp}-${theme}.png`);
            await page.screenshot({ path: f, fullPage: vp !== 'desktop' });
            run.screenshot = f;
          }
          report.runs.push(run);
        });
      }
    }

    if (scenFile) {
      const scenarios = JSON.parse(fs.readFileSync(scenFile, 'utf8'));
      for (const [i, sc] of scenarios.entries()) {
        const vp = sc.viewport || 'phone';
        await withPage(browser, vp, 'light', async (page, errors) => {
          const res = { name: sc.name || `scenario ${i + 1}`, viewport: vp, passed: true, problems: [] };
          try {
            await load(page);
            for (const s of sc.steps || []) { await runStep(page, s); await page.waitForTimeout(80); }
            for (const e of sc.expect || []) { const p = await checkExpect(page, e); if (p) res.problems.push(p); }
          } catch (err) { res.problems.push('step failed: ' + err.message.split('\n')[0]); }
          if (errors.length) res.problems.push(...errors.slice(0, 3));
          res.passed = res.problems.length === 0;
          if (!res.passed) fail(`scenario "${res.name}": ${res.problems.join(' | ')}`);
          if (shots) { const f = path.join(outDir, `scenario-${i + 1}.png`); await page.screenshot({ path: f, fullPage: true }); res.screenshot = f; }
          report.scenarios.push(res);
        }, sc.init);
      }
    } else warn('No scenarios given (qa/scenarios.json). Write three from the blueprint personas.');
  } finally {
    await browser.close();
    server.close();
  }

  fs.writeFileSync(path.join(outDir, 'report.json'), JSON.stringify(report, null, 2));
  const passed = report.scenarios.filter(s => s.passed).length;
  console.log(`Forge QA: ${report.failures.length ? 'FAIL' : 'PASS'}  ·  ${report.runs.length} views  ·  scenarios ${passed}/${report.scenarios.length}  ·  ${report.warnings.length} warnings`);
  for (const f of report.failures) console.log('  ✗ ' + f);
  for (const w of report.warnings) console.log('  ! ' + w);
  for (const s of report.scenarios) console.log(`  ${s.passed ? '✓' : '✗'} ${s.name}`);
  console.log('  report: ' + path.join(outDir, 'report.json'));
  process.exit(report.failures.length ? 1 : 0);
})().catch(e => { console.error('Forge QA crashed: ' + e.message); try { server.close(); } catch (_) {} process.exit(2); });
