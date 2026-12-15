# Forge

Raw idea in, live micro-SaaS tool out.

Forge is a Claude skill. Give it a raw idea or a problem ("finding the right variant of the car"). It frames a problem statement, scores the idea and decides whether to build, reshape or kill it. Then it designs the smallest useful tool, sources dated data, builds a one-page web app, tests it on phone and desktop, and publishes it as a link that end users can open.

## Use it

- **In Claude (chat or Claude Code):** upload `dist/forge.skill` in the Skills section of your Claude settings. Then say `/forge <your idea>`, or just describe a problem.
- **In Claude Code on this repo:** nothing to install. The skill in `.claude/skills/forge/` loads automatically, and new tools are saved in `tools/`.

What to say:

| Say | Forge does |
|---|---|
| `/forge <idea>` | The whole pipeline, from raw idea to live link |
| `forge my next idea` | Builds the newest idea from the Forge HQ inbox |
| `frame: <idea>` | Problem statement and verdict only |
| `plan: <idea>` | Problem statement, verdict and blueprint, without building |
| `forge these: <idea>; <idea>` | Scores and ranks several ideas, then builds the best one |
| `update right-variant: <change>` | Changes a live tool and republishes it at the same link |

## The pipeline

1. **Frame.** A problem card: who, when, what they do today and why it fails, and a one-line promise.
2. **Filter.** Pain, reach, decision, data, build and money, each out of 5. Build, reshape or kill.
3. **Design.** One question, one answer. Three real users become the test cases.
4. **Source.** Real, dated data checked against a second source. Gaps are marked, never invented.
5. **Build.** One fast page that works on a phone, in light and dark.
6. **Prove.** Automated checks at three screen sizes, plus the users' scenarios.
7. **Ship.** A private link to share, a brief with a launch kit and a money check, and an entry in Forge HQ.

## Tools

| Tool | What it does | Data as of |
|---|---|---|
| [Right Variant](https://claude.ai/artifact/AFzSJb5PMWTnFxnGuCKw97) | Names the cheapest Hyundai Creta variant with the features you need, what you skip, and the next variant worth paying for | 15 Dec 2026 |

[Forge HQ](https://claude.ai/artifact/7Eru54kxmk4zAx4jaD6kk8) is the private control room: every tool with its scores and brief, plus an idea inbox. These claude.ai links open only for their owner until shared from the Share menu.

## Layout

```
.claude/skills/forge/     the skill: SKILL.md, references/, assets/ (page shell, brief template, HQ page), scripts/
tools/<slug>/             one folder per tool: index.html, data/ (dataset and refresh scripts), brief.md, qa/scenarios.json
hq/                       what is published as Forge HQ: index.html, registry.json, briefs/
dist/forge.skill          the packaged skill to upload to Claude
scripts/package-skill.sh  rebuilds dist/forge.skill after the skill changes
```

## Test a tool

Needs Node and Playwright with Chromium.

```
node .claude/skills/forge/scripts/qa.cjs tools/right-variant
```

It opens the page at phone, tablet and desktop widths in light and dark, runs `qa/scenarios.json`, and fails on errors, sideways scrolling or a failed scenario. Screenshots and `report.json` go to the tool's `qa/` folder and aren't committed.

To refresh a tool's data, follow the Refresh steps in its `brief.md`.
