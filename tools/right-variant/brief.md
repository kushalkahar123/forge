# Right Variant: Forge brief

Status: Live (private until you share it) · Link: https://claude.ai/artifact/AFzSJb5PMWTnFxnGuCKw97 · Artifact: 4afa0e9c-6da4-447a-8d52-f6638fc6dfae
Built: 2026-12-15 · Updated: 2026-12-15 · Data as of: 2026-12-15

## Raw idea
> finding the right variant of the car

## Problem card
```
PROBLEM  A buyer in India who has settled on a model (here the Hyundai Creta) can't
         tell which of its 38 variants is the cheapest one with the features they
         actually want, so they overpay for a higher trim or miss a feature they
         cared about.
PROMISE  Tell it your fuel, gearbox, budget and must-haves; get the one variant to
         buy, what you skip, and the next step up worth paying for, in 30 seconds.
USER     First-time or family car buyer who has shortlisted the Creta.
MOMENT   The week before the showroom visit or booking.
TODAY    Spec tables on CarDekho and CarWale, the dealer, YouTube variant explainers.
         (fails because tables list features by trim, not by need; dealers upsell;
         videos take 20 minutes and go stale with every price revision)
ASSUMED  India, ex-showroom Delhi prices, one model first, English, phone first.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 5 | 3 | 4 | 3 | 24/30 | BUILD |

Reshaped from "the right variant of any car" to one model first: truthful per-variant
data is the bottleneck, and adding a model later is a data job, not a rebuild.

## Blueprint
- Question: Which Creta variant should I buy?
- Archetype: Finder + Comparator
- Personas (became the QA scenarios):
  1. Family buyer: petrol automatic, ₹16 lakh, sunroof, rear camera, auto AC, cruise → S(O) iVT, ₹15.71 lakh.
  2. Highway commuter: diesel manual, no limit, Level-2 ADAS → King Diesel, ₹18.95 lakh.
  3. First-car buyer: any engine, ₹12.5 lakh, wireless CarPlay → EX, ₹12.12 lakh.
  Edge cases also tested: an impossible combination (manual + paddle shifters), over budget
  (₹13 lakh + 360° camera), unclear source data (diesel automatic + paddles + ADAS).
- Inputs: fuel (any, petrol, diesel), gearbox (any, manual, automatic), budget (₹11 lakh to
  no limit), must-haves (14 popular features, 19 more behind "More features").
- Logic: keep variants that match fuel and gearbox and have every must-have (features that
  depend on the gearbox are handled per gearbox; unclear ones are flagged, never assumed).
  The cheapest within budget wins; on a tie, plain paint and better mileage win.
- Output: the variant as a number plate, its price and on-road estimate, ticked must-haves,
  how much less than the top trim and what that skips, the next step up and what it adds,
  a cheaper engine or gearbox if one fits, special editions. Below: a price ladder of every
  variant (tap to compare) and what each trim adds.
- Aha: "₹2.98 lakh less than the top King iVT. You skip: …" (the saving next to what it costs you).
- MVP: one model, Delhi prices, 33 features. Not now: other models, city on-road prices,
  colours, waiting periods, EMI, accounts.
- Trust: dated sources with links, "check with the dealer" where the source is unclear,
  an independence disclaimer in the footer.
- Share: "Copy summary" gives a WhatsApp-ready line; the link opens on a worked example.
- Money hook: a "Get the on-road quote for this variant" step after the pick (lead referral).

## Data and sources
| Source | Used for | As of |
|---|---|---|
| CarDekho: 2026 Hyundai Creta variants explained | Features of each trim, engine outputs | 15 Dec 2026 |
| CarDekho: Creta variants and prices | Ex-showroom and on-road prices of all 38 variants, mileage | Dec 2026 |
| CarWale: Creta price | Cross-check of base, top and automatic price ranges | Dec 2026 |
| Cars24 report on the December 2026 price hike (V3Cars figures) | Cross-check of 9 variant prices | Dec 2026 |
| Business Today: Creta Lounge Edition | What the Lounge Edition adds, launch price | 10 Sep 2026 |

Conflicts and how they were resolved:
- CarDekho's per-variant "key features" blurbs are stale (they list the discontinued SX(O)
  and put ADAS on SX). Features come only from the dated 15 Dec 2026 article tables.
- The article says King's electronic parking brake and paddle shifters come "with CVT only",
  which is doubtful for the turbo DCT and diesel automatic. Marked unclear; the tool tells the
  buyer to check with the dealer.
- V3Cars blocks automated reads (403). Its December figures were read through Cars24's report
  and search results; all 9 matched CarDekho.

Refresh: on the 1st of each month, and when Hyundai launches or drops a variant or edition.
Scripts and data live in the forge repo under `tools/right-variant/data/` (a copy is in
Forge HQ under `src/right-variant/`). Run from `tools/right-variant/`; each download goes in its own new folder:
1. `curl -sL -A "Mozilla/5.0" https://www.cardekho.com/hyundai/creta/variants.htm -o raw/cd-variants/page.html`
2. `curl -sL -A "Mozilla/5.0" <the newest CarDekho "Creta variants explained" article> -o raw/cd-explained/page.html`
3. `python3 -I data/extract_variants.py raw/cd-variants/page.html raw/cd-variants/variants.json`
4. `python3 -I data/tables.py raw/cd-explained/page.html raw/cd-explained/tables.json`
5. `python3 -I data/build_creta.py raw/cd-explained/tables.json raw/cd-variants/variants.json data/creta.json`
   (update `as_of` and the sources in the script's meta block first)
6. `python3 ../../.claude/skills/forge/scripts/inline_data.py index.html data/creta.json`
7. Re-run QA (prices in the scenarios will need updating), then republish.
On 15 Dec 2026, step 5 reproduced the shipped data byte for byte.

## QA
2026-12-15 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 8/8 passed · warnings: 0
Notes: fixed before ship: rupee rounding (₹1.075 lakh showed as 1.07), acronyms lower-cased
mid-sentence ("level-2 adas"), "within your budget" shown when budget wasn't the problem,
"via adapter" listed as an addition, no hint that the first answer is a worked example.

## Launch kit
- Name and tagline: Right Variant. The cheapest Creta with everything you actually want.
- One line: Pick fuel, gearbox, budget and must-haves; it names the one Creta variant to buy and what you'd skip.
- WhatsApp: "Buying a Creta? This picks the exact variant for your budget and must-haves, and shows how much you save against the top model. Took 30 seconds: <link>"
- LinkedIn: "The Creta comes in 38 variants. Most buyers need one, and the spec tables don't tell you which. I built a small tool: choose fuel, gearbox, budget and the features you can't live without, and it names the cheapest variant that has all of them, what you'd skip and the next variant worth stretching for. Prices as of December 2026. <link>"
- X: "38 Creta variants. You need one. Tell it your budget and must-haves and it names the cheapest variant that has them all, plus what you skip. <link>"
- Where the users are: r/CarsIndia, Team-BHP Creta threads, buyer and owner groups on WhatsApp and Facebook, comments under "Creta variants explained" videos, Quora "which Creta variant should I buy".
- Search phrases: which creta variant to buy, creta value for money variant, creta variant with sunroof, creta s(o) vs sx, cheapest creta automatic.

## Money check
- Who could pay: dealers and car-buying platforms (leads), loan and insurance providers (referrals), dealer websites (white-label). Buyers won't pay for this.
- Models, ranked: 1) lead referral from a "Get the on-road quote" step; 2) loan and insurance referrals; 3) white-label for dealer sites; 4) ads (weak).
- Arithmetic, against a ₹1,00,000/month yardstick: at an assumed ₹300–800 per qualified
  new-car lead (check with a dealer or platform before relying on it), ₹1 lakh/month is about
  125–330 leads. If 2–3% of visitors ask for a quote, that needs roughly 4,000–16,000
  visitors a month. One model won't get there alone; 8–10 models at about 1,000 visitors
  each can. First prove the click rate on the Creta.

## Next
- Share the link in two buyer communities and note which must-haves people pick.
- Add a "Get the on-road quote" button that only counts taps, to test the money hook.
- Add the next two models by search interest (same page, new data file).
- City on-road prices (Mumbai, Bengaluru, Pune, Hyderabad, Chennai).

## Changelog
- 2026-12-15: v1 shipped. Hyundai Creta, 38 variants, prices as of December 2026.
