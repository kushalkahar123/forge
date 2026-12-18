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

Ten tools for buying a car in India, each covering the whole market. Each page links to the other nine.

| Tool | What it does | Data as of |
|---|---|---|
| [Car Budget](https://claude.ai/artifact/31fDs2mKMdkynUwJWX2CTr) | The on-road price your pay supports with fuel, insurance and servicing counted, and which of 288 models fit | 16 Dec 2026 |
| [EV Fit](https://claude.ai/artifact/G9eBAaZHxxiBxAzFAyug4m) | The cheapest of 71 electric cars that handles your daily and longest drives on tested range | 16 Dec 2026 |
| [Fuel Payback](https://claude.ai/artifact/QDjhtZAXj1hKgJ1XuJGyBN) | Which fuel version of a car (63 multi-fuel models) costs least for your km, and when the extra pays back | 16 Dec 2026 |
| [Safe Pick](https://claude.ai/artifact/SJYUNPrZ7yCjWzKgxYhAku) | The safest Bharat NCAP-rated car in your budget, and every unrated car on sale | 16 Dec 2026 |
| [Right Variant](https://claude.ai/artifact/AFzSJb5PMWTnFxnGuCKw97) | The cheapest version of any car (288 models, 2,103 versions) with your must-haves, what you skip and the next step up | 16 Dec 2026 |
| [Used Price](https://claude.ai/artifact/Qnm5oJ1uJmjKMJw8CYiMzr) | A used car's asking price against every similar CarWale listing in India (522 models, 159 cities) | 18 Dec 2026 |
| [Quote Check](https://claude.ai/artifact/7nPTyWoKp4o9omrStDGLLL) | Every line of a dealer's on-road quote checked, in all 36 states and union territories | 16 Dec 2026 |
| [Year-End Deals](https://claude.ai/artifact/4WcUsXQzqnSo2PR163SUT6) | Whether a December discount beats January's prices for 25 brands, with 76 offers | 18 Dec 2026 |
| [Loan Check](https://claude.ai/artifact/Fb9bYSANhZEa9MWGD2VPLT) | A car loan offer's true yearly rate against a bank loan or ten lenders' published rates | 9 Dec 2026 |
| [Claim or Pay](https://claude.ai/artifact/KKScTX5kHvPCq5F1dii7nj) | Whether to claim a repair on insurance or pay and keep the no-claim bonus | 18 Dec 2026 |

[Forge HQ](https://claude.ai/artifact/7Eru54kxmk4zAx4jaD6kk8) is the private control room: every tool with its scores and brief, plus an idea inbox. These claude.ai links open only for their owner until shared from the Share menu.

## Layout

```
.claude/skills/forge/     the skill: SKILL.md, references/, assets/ (page shell, brief template, HQ page), scripts/
tools/<slug>/             one folder per tool: index.html, data/ (dataset and refresh scripts), brief.md, qa/scenarios.json
catalogue/                every car model and version on sale in India (india.json) and the scripts that rebuild it
hq/                       what is published as Forge HQ: index.html, registry.json, briefs/
kit/                      the Car Buying Kit hub page (not published yet)
dist/forge.skill          the packaged skill to upload to Claude
scripts/package-skill.sh  rebuilds dist/forge.skill after the skill changes
scripts/kit.py            writes the shared kit blocks (more tools, copy, reset) into every tool page from hq/registry.json
```

## Test a tool

Needs Node and Playwright with Chromium.

```
node .claude/skills/forge/scripts/qa.cjs tools/right-variant
```

It opens the page at phone, tablet and desktop widths in light and dark, runs `qa/scenarios.json`, and fails on errors, sideways scrolling or a failed scenario. Screenshots and `report.json` go to the tool's `qa/` folder and aren't committed.

To refresh a tool's data, follow the Refresh steps in its `brief.md`. Five tools build from `catalogue/india.json`; `catalogue/README.md` says how to rebuild it.
