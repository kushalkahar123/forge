# Forge build loop: 15–16 Dec 2026

Asked by the user at 17:00 UTC on 15 Dec 2026: keep building new tools for 8 hours, until
**01:00 UTC on 16 Dec**, and carry on after the 5-hour usage limit resets.

Each round:
1. Ideas the user saved in the HQ inbox (db collection `ideas`, status "new") come first.
2. Otherwise, the next idea in the queue below.
3. Run the full Forge pipeline, publish the tool, then update HQ (registry, brief, `src/<slug>/`,
   this file) and commit to the local repo, so a reset container loses nothing.

Theme of the queue: car-buying decisions in India. These share Right Variant's audience and
launch communities, and their data comes from sites this environment can read (CarDekho,
CarWale, Autocar India, Hyundai), plus web search.

## Queue

| # | Slug | Problem | Status |
|---|---|---|---|
| 1 | fuel-payback | Which fuel version of a car (petrol, diesel, CNG, hybrid, electric) pays back its extra price for how far I drive? | done |
| 2 | claim-or-pay | Should I claim insurance for this repair, or pay myself and keep my no-claim bonus? | done |
| 3 | car-budget | How much car can I afford on my income, and what will it cost every month? | done |
| 4 | safe-pick | What is the safest car I can buy within my budget? | done |
| 5 | year-end-deals | Which car has the best discount this month, and is a year-end deal worth it? | done |
| 6 | ev-fit | Can an electric car handle my driving, and which one fits? | done |
| 7 | quote-check | Is my dealer's on-road price quote fair? | done |
| 8 | loan-check | Is this car loan a good deal? (flat-rate quotes, fees, true yearly rate, against bank rates) | done |
| 9 | used-price | Is this used car's asking price fair? | done |
| 10 | bh-series | BH-series or state registration: which costs less for me? | next (research started, see notes below) |
| 11 | service-cost | What will servicing this car cost over the years I keep it? | queued |

### Notes for #10, BH series (researched 16 Dec, 00:15 UTC)
- Rule, confirmed by two sources (Autocar India, "BH number plate: eligibility, cost and how to apply"; CarWale news, "MoRTH introduces BH series vehicle number"): two-year tax = invoice price before GST × slab × 1.25 ÷ 15 × 2. Slabs: 8% under ₹10 lakh, 10% for ₹10–20 lakh, 12% above ₹20 lakh; diesel +2 points, electric −2 points. From the 14th year, tax is annual at half the two-year amount. ₹100 a day late fee after 7 days (CarWale).
- Eligible: defence, central and state government and PSU staff, and private-sector staff whose employer has offices in 4+ states or UTs (Form 60).
- Third sources for the formula: Bajaj General Insurance and Poonawalla Fincorp blogs (₹15 lakh car at 10%: ₹25,000 every two years).
- Still needed before building: GST rates to get from ex-showroom to the pre-GST invoice price (GST changed in Sep 2025; check the current rates), and what a state plate costs on a move (road tax in the new state for the remaining years, refund rules in the old one). The state side can reuse Quote Check's road-tax bands (`src/quote-check/data/quote.json`).

## Done

| Time (UTC) | Tool | Link | Result |
|---|---|---|---|
| 17:17, 15 Dec | Fuel Payback | https://claude.ai/artifact/QDjhtZAXj1hKgJ1XuJGyBN | Live. 16 models, 327 versions (326 after a dedupe fix at 19:08), 5 fuels; QA 8/8. |
| 17:24, 15 Dec | Claim or Pay | https://claude.ai/artifact/KKScTX5kHvPCq5F1dii7nj | Live. IRDAI-style rules, two sources each; QA 8/8. |
| 19:08, 15 Dec | Car Budget | https://claude.ai/artifact/31fDs2mKMdkynUwJWX2CTr | Live. Pay, cash and km to an on-road price, all running costs counted, 16 models checked; QA 8/8. |
| 19:21, 15 Dec | Safe Pick | https://claude.ai/artifact/SJYUNPrZ7yCjWzKgxYhAku | Live. 38 Bharat NCAP ratings, two sources each, Delhi prices; 24 untested models flagged; QA 8/8. |
| 19:39, 15 Dec | Year-End Deals | https://claude.ai/artifact/4WcUsXQzqnSo2PR163SUT6 | Live. Reshaped to "is this December deal worth it?": resale gap vs January rise in rupees; 14 brands' January rises, 13 offers from two outlets; QA 9/9. |
| 19:48, 15 Dec | EV Fit | https://claude.ai/artifact/G9eBAaZHxxiBxAzFAyug4m | Live. 23 EV models, 39 battery options; real range from Autocar India's tests (lower of two where CarDekho also tested), cautious estimates for 8 untested; QA 9/9. |
| 20:06, 15 Dec | Quote Check | https://claude.ai/artifact/7nPTyWoKp4o9omrStDGLLL | Live. 16 states' road tax from two sites (4,612 on-road breakdowns), TCS, IRDAI third-party, handling-charge rulings; verdict per line and a dealer message; QA 9/9. |
| 20:20, 15 Dec | Loan Check | https://claude.ai/artifact/Fb9bYSANhZEa9MWGD2VPLT | Live. Flat, reducing and 0% offers to a true yearly rate (fees, advance EMIs, lost discount), against a bank loan at 8–10% from December 2026 rates; EMI to ask for; QA 9/9. Also finished the launch kits of the EV Fit, Year-End Deals and Quote Check briefs. |
| 00:13, 16 Dec | Used Price | https://claude.ai/artifact/Qnm5oJ1uJmjKMJw8CYiMzr | Live. 14 cars, 6 cities: 3,592 CarWale and CarDekho listings fitted per car (year, trim, fuel, gearbox, km, owners, city); CarWale's own valuations as the check; QA 9/9. The session was idle from about 20:30 to 00:05 (usage limit). |

## Scheduled check-ins

One-shot messages into this session (send_later), hourly from 18:05 UTC, with a final
wrap-up at 01:01 UTC: trig_01RwCwqbhzax63fheUtr34aM, trig_0112VqNvNLFdUKVhCuCXuVtm,
trig_01YUjLFxkMkjVrZPRwmcHZBW, trig_01LPc9ioy36SLgqbeyoTJQi2, trig_018VTkAP9JdyEy8VGBAsqAPt,
trig_01UvNKCmgHT26kGqAFrDgb1z, trig_012d1YX475chUiSwho7fa1vG, trig_01Pa5xJ1oy6wcYkPtiaHE5Q1 (end).

## Restoring a fresh container

The git repo lives at `/home/user/forge-repo` (GitHub `kushalkahar123/forge` was not reachable
from this session). If it is gone, rebuild it from this HQ artifact:
- `repo/skill/forge/**` → `.claude/skills/forge/**`
- `repo/README.md`, `repo/CLAUDE.md`, `repo/scripts/package-skill.sh` → same paths;
  `repo/gitignore.txt` → `.gitignore`
- `index.html`, `registry.json`, `briefs/`, `loop.md` → `hq/`
- `src/<slug>/**` → `tools/<slug>/**`, plus `tools/<slug>/index.html` read from the tool's
  artifact (`artifact_slug` in registry.json) and `tools/<slug>/brief.md` from `briefs/<slug>.md`
- then `scripts/package-skill.sh`, `git init -b main` and commit.

## Loop end
Stopped building at 00:20 UTC on 16 Dec with about 40 minutes left: BH Series needs the GST and re-registration rules above, more than the time allowed at Forge's two-source standard. The session was idle from about 20:30 to 00:05 UTC (usage limit), so #10 and #11 carry over. At 00:17 UTC all ten tools passed the QA script again: 85 of 85 scenarios, three widths, light and dark, no console errors.
