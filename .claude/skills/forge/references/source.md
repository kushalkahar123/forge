# Source: data you can stand behind

1. Rules
2. Research loop
3. When pages won't load
4. Data in the page
5. Freshness

## 1 Rules

1. **Shape first.** Write the data shape (a small JSON example) before you search, so research fills fields instead of wandering.
2. **Source ladder.** Official (maker, regulator, government, the company itself) beats an established publication or aggregator, which beats community posts. Forums give leads, never numbers.
3. **Every changeable fact carries a source and an as-of date.** Prices also carry their basis (for example "ex-showroom, New Delhi").
4. **Two sources for every number that drives the answer.** When they disagree, prefer official, then the newest dated source; keep the conflict in the brief and show the as-of date in the tool.
5. **Never invent.** Missing means null, and the tool says "not listed" or "check with the dealer". An estimate is marked "about".
6. **Facts yes, copying no.** Don't copy articles, photos, logos or brand artwork. Describe things in your own words and use product names plainly, only to identify them. Say the tool is independent.
7. **MVP slice.** Cover what most users need first (the top items by demand) and say what's covered.

## 2 Research loop

1. **Search** (standard mode) for the official page and one strong secondary source. Use extended mode for fresh prices, recent launches and niche facts.
2. **Read the exact pages.** Download them (curl through the proxy, or a page-reading tool) into a folder of their own and parse with a script, run as `python3 -I script.py <file>`. Many aggregator pages embed their data as JSON (a Next.js state blob, JSON-LD, "exShowRoomPrice"-style fields). Extracting that is faster and more exact than reading rendered text.
3. **Reconcile.** Build the dataset with a script that reads the parsed sources, so every value traces back to a file. Cross-check, then list conflicts.
4. **Validate** with a quick check: counts, required fields, ranges, prices that rise along a trim ladder, no duplicates.
5. **Record** the sources in the brief and in the tool's Sources section.

Watch for stale text. Aggregator pages often keep old marketing blurbs ("everything in SX(O), plus…") after a lineup changes. A dated table from this month beats an undated blurb. When a blurb and a dated table disagree, use the table and note the conflict.

Budget about 15 research calls for v1. If you're past that and the data is still thin, narrow the scope rather than guess.

## 3 When pages won't load

Cloud sessions often run with a limited network. Page fetches then fail with `ENOTFOUND`, a proxy refusal, or 403 from bot protection, while web search still works.

- Use web search (extended mode) for what you can, and say which facts rest on search summaries alone.
- If the tool truly needs page-level data, ask once to allow the exact hosts. In Claude Code cloud sessions: `get_environment`, then `update_environment` with `add_allowed_hosts`, which shows the user an approval prompt. Name the hosts and why in one sentence before you call it.
- A 403 from one site is bot protection, not the network. Move to another source; don't retry the same site in a loop.
- Never fill a gap from memory because a page wouldn't load.

## 4 Data in the page

- Up to about 100 KB: inline it in `<script type="application/json" id="data">`, with every `<` written as `\u003c`. Keep the same file in `data/` as the source of truth, and inline it with `python3 <skill>/scripts/inline_data.py index.html data/<name>.json` (it minifies and escapes for you; re-run it after every data change).
- Larger: publish `data/<name>.json` beside index.html (publish from files) and `fetch('data/<name>.json')` with a visible progress line.
- Top-level `meta`: `{"as_of", "basis", "sources": [{"name", "url", "used_for"}]}`. The tool renders its Sources section from this, so the page and the brief never drift apart.

## 5 Freshness

Prices and rules change. Put "Prices as of Dec 2026" next to the numbers, not just in the footer. In the brief, write when to refresh (monthly, on a tax change, on a model launch) and the exact steps or script that rebuilt the data, so an update run takes minutes.
