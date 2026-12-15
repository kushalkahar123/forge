# Build: the tool page

1. Start from the shell
2. Platform rules (the page breaks without them)
3. Design bar
4. Code
5. Pre-ship checklist

## 1 Start from the shell

Copy `assets/tool-shell.html` to `forge-workspace/tools/<slug>/index.html`. It gives you:

- A `<claude-header>` with the tool's name and promise. With `ui: {claims: "all"}` declared, the platform adds Share, Comment and People to the end of this row; on any other host it is just a header.
- A main band for the tool: inputs and the answer card.
- "How it works" (method in three lines) and "Sources", rendered from `meta` in the data.
- A footer for the disclaimer and the independence line.
- Helpers: `$`, `esc`, `inr` (₹ with en-IN grouping), `lakh`, a safe `store`, `copyText` with a fallback, and a block-scoped script placed last.

Replace every `{{…}}` placeholder. Delete what the tool doesn't use.

When the artifact platform's `guide` tool is available, call it with intent "other" (and read its pages topic) before the first publish of a session. The rules below are a snapshot of it and it may have changed.

## 2 Platform rules

- One complete HTML document starting with `<!DOCTYPE html>`.
- `<title>`: the tool's name, two to four words, sentence case, no explainer after a dash or colon.
- `<meta name="claude:search" content="…">` right after the title: two to four plain sentences, under 600 characters, on what the tool is, what a person does in it, how it looks, and other names for it. It names no person and no one's saved data. Update it whenever the page changes.
- `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- Only these load from outside: Google Fonts (fonts.googleapis.com, fonts.gstatic.com) and scripts or styles from cdnjs.cloudflare.com, cdn.jsdelivr.net/npm, unpkg.com. Everything else is blocked with no error on the page, including fetch to other hosts and remote images. Prefer no libraries at all; if you need one, use a UMD build pinned to an exact version.
- The frame refuses alert, confirm, prompt, window.print, page-started downloads, window.open, clipboard reads, camera, microphone and location. Build dialogs into the page. Offer Copy through `navigator.clipboard.writeText` from a click, with a fallback. Link out with a plain `<a href="https://…">`.
- Handle form submit in script with `preventDefault()`.
- Only a plain `#name` passes through the URL; no query strings, no `#key=value`.
- localStorage is for conveniences only, wrapped in try/catch.
- Anything from data, other viewers or Claude goes in as text (`textContent` or `esc()`), never as markup.
- Script last in `<body>`, wrapped in `{ }`. One error blanks the whole tool.
- Works at 360–400 px and about 700 px (beside a chat) with no sideways scroll: `min-width: 0` on grid and flex children, wrapping rows, tables in `overflow-x: auto` wrappers.
- 44 px tap targets, 16 px inputs (iOS zooms below that), visible focus, motion off under `prefers-reduced-motion`.
- Light and dark: tokens with `light-dark()`, overrides for `:root[data-theme=light]` and `:root[data-theme=dark]`, and an explicit body background.
- Up to 16 MiB per page. Over about 100 KB of data, publish it as a separate file (references/source.md).

## 3 Design bar

The page is judged in its first second, like work from a good studio.

- **The tool is the picture.** The working interface fills the first screen under a modest title. It opens mid-use on a realistic example, labelled once in a small line ("Example: …").
- **Colour and type come from the subject.** One dominant colour, one support, one sharp accent, in flat fields that run edge to edge. A car tool might borrow from number plates or paint chips; a farm tool from soil and crop. Any Google Font, with fallbacks.
- **Avoid the clichés:** purple gradients, cream with a serif and rust, navy or black with amber or neon, emoji icons, tracked uppercase eyebrows, 01/02/03 section numbers, accent bars on cards, a coloured word in the headline, slogans, Bricolage Grotesque.
- **Type sizes:** titles 32–52 px with line-height around 1.05; body 16–17 px; nothing below 13 px; labels in sentence case.
- **Every fact once.** Show comparisons as bars or steps. Big numbers for the key figures, the accent for what matters.
- **Trust in plain view:** the as-of date sits next to the prices; sources are linked; the tool says it is independent of the brands it covers.

## 4 Code

- Vanilla JS. Data in arrays; render with `map().join('')` and escape on the way in.
- Small pure functions for the logic (`filter`, `score`, `pick`, `explain`) so QA scenarios can check them and a person can read them.
- State in one object; one `render()` that reads it; inputs update state and call `render()`.
- Stable ids on every control, because QA scenarios select by id.
- Keep it small. Most tools are 400–900 lines including data.

## 5 Pre-ship checklist

Use this when `scripts/qa.cjs` can't run, and skim it anyway when it can.

- [ ] Opens with a labelled example; the answer is visible without scrolling on a 390 × 844 phone.
- [ ] Each persona gets the answer the blueprint predicts.
- [ ] Nothing matches → a helpful nearest miss, not a blank.
- [ ] No console errors; no sideways scroll at 390, 720 or 1280 px.
- [ ] Reads well in light and dark.
- [ ] Title, `claude:search` and viewport tags present; no blocked APIs; no external hosts beyond the allowed ones.
- [ ] Sources and as-of date visible; the disclaimer and independence line are present.
- [ ] Data inserted as text; script last and wrapped.
