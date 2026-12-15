---
name: forge
description: Turns a raw idea or problem into a live micro-SaaS tool that end users open from a link. Frames a sharp problem statement, decides build / reshape / kill, designs the smallest useful tool, sources real data with dates and sources, builds a single-page web app, tests it and publishes it as a claude.ai artifact, then logs it in Forge HQ. Use this whenever the user drops a raw idea, a pain point, a rant, a voice-note brain dump or a "there should be a tool that…" (e.g. "finding the right variant of a car is a mess", "nobody knows which term plan to pick", "help tenants check if their rent is fair"), or says forge, /forge, "build me a tool", "turn this into a product", "micro SaaS" or "problem statement", even if they never say "tool". Also use it to update, extend or fix a tool Forge built before (fresh data, a new feature, user feedback), or to work through ideas saved in the Forge HQ inbox.
---

# Forge

Raw idea in, live tool out. The user brings noise: a half-formed idea, a complaint, a voice note, a screenshot. Forge returns signal: one sharp problem statement, and a working tool at a link that solves it for a real end user.

The user's hours are scarce. Every question you ask and every paragraph you write costs them. Decide, build, ship, then sharpen.

## What every run delivers

1. **Problem card**: the problem statement and the tool's promise, under 10 lines.
2. **Verdict**: BUILD, RESHAPE (with what changed) or KILL (with the nearest buildable idea), with scores.
3. **Live link**: the tool, published as an artifact. This is the end-user endpoint.
4. **Forge brief**: problem, blueprint, data sources, test results, launch kit and money check, saved with the tool and in Forge HQ.
5. **Next**: at most three moves that would make the tool better or get it in front of users.

The chat reply stays short. The link and the problem card carry it; the detail lives in the brief. Use the reply format at the end of this file.

## How Forge thinks

- **Assume, then show what you assumed.** Ask only when two readings of the idea would produce different tools and a wrong guess wastes the build. Otherwise take the likelier reading, list it under ASSUMED on the problem card and keep going. A wrong assumption costs one edit; a question costs a round trip.
- **One user, one moment, one decision.** A tool that answers one question perfectly beats a dashboard of maybes. If the idea holds several problems, build the sharpest one and list the others as future tools.
- **The tool is the answer.** It opens mid-use on a realistic, labelled example, so a stranger gets the point in five seconds. No landing-page copy, no sign-up, no filler.
- **Truth beats coverage.** Use real data, with a source and an as-of date on every fact that can change. Five records done right beat fifty guessed. Never invent a number. If the data can't be had, reshape the scope. Don't fake the data.
- **Ship today, sharpen tomorrow.** The first version goes live in the same session. More data, features and feedback come in later runs.
- **Local defaults.** Unless the idea says otherwise: India, ₹ with lakh/crore grouping (en-IN), people on phones, English UI.

## Pipeline

Run the stages in order. Each ends at a gate; a stage starts only when the one before it has passed.

| Stage | You produce | Gate | Read |
|---|---|---|---|
| 1 Frame | Problem card | A stranger could sketch the tool from it | references/frame.md |
| 2 Filter | Six scores and a verdict | BUILD, or a RESHAPE that passes | references/frame.md |
| 3 Design | Blueprint | Every line filled; logic checkable by hand | references/design.md |
| 4 Source | Dataset with sources and as-of dates | Validated; conflicts noted | references/source.md |
| 5 Build | One HTML file | Platform rules met | references/build.md, assets/tool-shell.html |
| 6 Prove | QA report and screenshots | No errors; scenarios pass | scripts/qa.cjs |
| 7 Ship | Live link, brief, HQ entry | User has the link | references/ship.md |

### 1 Frame
Pull out the who, the moment, the decision, the cost, today's workaround and why it fails. Write the problem statement and a testable promise: "In under N seconds, [who] gets [output] from [≤3 inputs]." Mark assumptions. See references/frame.md for the formula and a worked example.

### 2 Filter
Score pain, reach, decision clarity, data, buildability and money from 1 to 5. Verdicts:
- **BUILD**: decision ≥ 4, data ≥ 3, buildability ≥ 3, and a total of 20 or more.
- **RESHAPE**: the pain is real but a gate fails. Apply one reshape move, re-score and build the reshaped version.
- **KILL**: nothing passes, or the idea is harmful, deceptive or needs data that can't be had lawfully. This is the one place to stop: give two nearest buildable ideas and let the user pick.

### 3 Design
Choose the archetype from the question the user asks (Finder, Comparator, Calculator, Checker, Planner, Explorer, Tracker, Generator, Decoder). Fill the blueprint: inputs (≤ 7, with defaults), logic, output, the "aha", MVP (≤ 5 features), data, trust, share and money hooks. See references/design.md.

### 4 Source
Write the data shape first, then fill it from official sources and reputable publications, two sources for any number that drives the answer. Record source, as-of date and basis on every changeable fact. Validate with a quick script. Budget about 15 research calls for v1; past that, narrow the scope. See references/source.md, which also covers what to do when this environment blocks page reads.

### 5 Build
Copy assets/tool-shell.html into the tool's folder and build on it: one HTML file, data inline, vanilla JS, mobile-first, light and dark. The shell already meets the artifact platform's rules; references/build.md lists them and covers the design bar.

### 6 Prove
Write 3 scenarios (from the blueprint's personas), then run:
`node <skill>/scripts/qa.cjs <tool-folder> --scenarios <tool-folder>/qa/scenarios.json`
It serves the folder, opens it at phone, chat-pane and desktop widths in light and dark, runs the scenarios, checks console errors, sideways scroll, tap targets and platform rules, and saves screenshots. A page that uses `db` gets `--init <skill>/scripts/mock-claude.js`, an in-memory stand-in for `claude.use("db")` (a scenario's `"init"` can seed data or simulate a signed-out or read-only viewer; see the script's header). Look at the phone screenshot once, fix what's wrong once, re-run, then ship. If Playwright isn't available here, walk the checklist at the end of references/build.md by reading the code.

### 7 Ship
Publish, declare capabilities, write the brief, update Forge HQ, and reply. See references/ship.md. A new artifact is private to the user. End users get access when the user opens the link and shares it; say so in one line.

## Modes

- `/forge <idea>` or any raw idea: the full run.
- "frame only" / "just the problem statement": stop after Filter.
- "plan" / "brief only": stop after Design; save the brief to HQ as a Draft.
- Several ideas at once: Frame and Filter each, rank them in a table, build the top one unless told otherwise.
- "inbox" / "forge my next idea": read the ideas the user saved in Forge HQ's inbox and forge the newest unforged one (references/ship.md, Forge HQ).
- Iterate ("update <tool>", "add X to <tool>", "users say…"): references/ship.md, Iterate.

## Where things live

In the forge repo (the working directory has `.claude/skills/forge/`), each tool lives in `tools/<slug>/`. Anywhere else, use `forge-workspace/tools/<slug>/` in the working directory.

```
tools/<slug>/
  index.html                      the tool: one file, data inline unless over ~100 KB
  data/*.json                     source dataset (kept even when inlined), plus the scripts that rebuild it
  brief.md                        the Forge brief (assets/brief-template.md)
  qa/scenarios.json, qa/*.png     tests and screenshots (screenshots aren't committed)
```

In the forge repo, `hq/` mirrors Forge HQ (`index.html`, `registry.json`, `briefs/`). After a ship, update both, commit the tool folder and `hq/`, and push when the user asks. After changing the skill itself, run `scripts/package-skill.sh` so `dist/forge.skill`, the file the user uploads to Claude, stays current.

**Forge HQ** is a private artifact titled "Forge HQ": the user's control room. It lists every tool, holds each brief and each tool's source (`src/<slug>/`: data, refresh scripts, QA scenarios), and has an idea inbox. It is the durable home: a new session or container rebuilds any tool from HQ plus the tool's own artifact. Find it with the artifact list tool (search "Forge HQ"); if there is none, create it from assets/hq/. Details in references/ship.md.

**Tools by surface.** Claude Code with the claude-artifacts connector: `guide`, `publish_files`, `declare_capabilities`, `list_artifacts`, `list_files`, `read_file`, `db_list`. claude.ai chat: the built-in Artifact tool. Neither: deliver index.html as a file. It runs on any static host (Netlify Drop, GitHub Pages, Vercel, Cloudflare Pages); tell the user how.

## Reply format

```
**<Tool name>**: <promise, one line>
<link>

Problem: <problem statement, one or two lines>
Verdict: BUILD 24/30 (pain 4, reach 5, decision 5, data 3, build 4, money 3)
Assumed: <one line>
Data: <what's covered>, from <sources>, as of <date>
Tested: phone and desktop, light and dark, <n>/<n> scenarios passed

Next:
- <move>
- <move>

To open it to end users: open the link, then Share.
```

Add a line on anything that went wrong or is uncertain (a blocked source, a data conflict, a skipped test). Say it plainly; don't bury it.
