# Right Variant: Forge brief

Status: Live (private until you share it) · Link: https://claude.ai/artifact/AFzSJb5PMWTnFxnGuCKw97 · Artifact: 4afa0e9c-6da4-447a-8d52-f6638fc6dfae
Built: 2026-12-15 · Updated: 2026-12-18 · Data as of: 2026-12-16

## Raw idea
> finding the right variant of the car

## Problem card
```
PROBLEM  A buyer in India who has settled on a model can't tell which of its versions
         is the cheapest one with the features they actually want, so they overpay
         for a higher trim or miss a feature they cared about.
PROMISE  Pick any car on sale, tell it your fuel, gearbox, budget and must-haves; get
         the one version to buy, what you skip, and the next step up worth paying
         for, in 30 seconds.
USER     First-time or family car buyer who has shortlisted a model.
MOMENT   The week before the showroom visit or booking.
TODAY    Spec tables on CarDekho and CarWale, the dealer, YouTube variant explainers.
         (fails because tables list features by trim, not by need; dealers upsell;
         videos take 20 minutes and go stale with every price revision)
ASSUMED  India, ex-showroom and on-road New Delhi prices, English, phone first.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 5 | 3 | 4 | 3 | 24/30 | BUILD |

v1 was reshaped to one model (the Creta), because truthful per-version data was the
bottleneck. v2 (16-18 Dec 2026) reads every version's own CarDekho variant page, so it
covers every private car on sale.

## Blueprint
- Question: Which version of this car should I buy?
- Archetype: Finder + Comparator
- Personas (became the QA scenarios):
  1. Family buyer: Creta petrol automatic, ₹16 lakh, sunroof, rear camera, auto AC, cruise → S (O) IVT, ₹15.71 lakh, ₹3.51 lakh under the top trim.
  2. Highway commuter: Creta diesel manual, no limit, ADAS.
  3. First-car buyer: any engine, ₹12.5 lakh, Android Auto and CarPlay.
  4. Another car: the Maruti Swift keeps the must-haves and says what it can't check.
  Edge cases also tested: an impossible combination (manual + paddle shifters), over budget
  (₹13 lakh + 360° camera), an electric car (only its fuels and gearboxes), a luxury car
  (crore prices), a failed data load (retry).
- Inputs: the car (288 models from every brand), fuel (any, petrol, diesel, CNG, electric,
  hybrid, as the car has them), gearbox (any, manual, automatic), budget (scale set per
  model), must-haves (popular features first, 46 in all).
- Logic: keep versions that match fuel and gearbox and have every must-have. A feature
  CarDekho doesn't list for a version is "not listed: check with the dealer", never a yes or
  a no; a must-have listed for no version is reported as not checked; a cheaper version that
  might qualify is flagged. The cheapest within budget wins; nearest-in-budget prefers the
  best-equipped. The top trim and the next step up are taken within the same powertrain
  (fuel, gearbox, engine, battery, automatic type, power).
- Output: the variant as a number plate, its price and on-road estimate, ticked must-haves,
  how much less than the top trim and what that skips, the next step up and what it adds,
  a cheaper engine or gearbox if one fits, special editions. Below: a price ladder of every
  variant (tap to compare) and what each trim adds.
- Aha: "₹3.51 lakh less than the top King Lounge Edition iVT. You skip: …" (the saving next to what it costs you).
- MVP: every model, New Delhi prices, 46 features. Not now: city on-road prices, colours,
  waiting periods, EMI, accounts.
- Trust: dated sources with links, "check with the dealer" where the source is unclear,
  an independence disclaimer in the footer.
- Share: "Copy summary" gives a WhatsApp-ready line; the link opens on a worked example.
- Money hook: a "Get the on-road quote for this variant" step after the pick (lead referral).

## Data and sources
| Source | Used for | As of |
|---|---|---|
| CarDekho variant pages (one per version, 2,103 pages) | Every version on sale, ex-showroom and New Delhi on-road price, engine, and the 46 features each page lists | 16 Dec 2026 |
| CarDekho model pages | The list of models and versions on sale (catalogue/india.json) | 16 Dec 2026 |
| CarWale model pages | Mileage where CarDekho gives none (claimed, owners' and expert-tested figures); price cross-check | 16 Dec 2026 |
| Autocar India model pages | ARAI mileage where CarDekho and CarWale give none | 16 Dec 2026 |

Checks and conflicts:
- Validated against the hand-built v1 Creta data: 25 shared features agree on all 38 versions,
  except where CarDekho is more specific (King MT has no adaptive cruise; King DCT and diesel
  AT have paddles, which v1 flagged as unclear; SX has semi-leatherette).
- Forward-collision warning and auto braking agree on every page that lists both, so either
  answers "ADAS: collision warning and auto braking".
- Gearbox type is read from the version name and spec: Maruti's 5-speed "AT" versions are AGS
  AMTs; Audi S tronic and Porsche PDK are DCTs; an "AMT" with more than 6 speeds is left untyped.
- The data is 280 KB, so it is published as data/variants.json and fetched, with a retry line.

Refresh: on the 1st of each month. From the repo root (each download goes in its own new folder under raw/):
1. Rebuild the catalogue as catalogue/README.md describes (brand, model and spec pages, then
   `python3 -I catalogue/build.py raw/cd catalogue/india.json`).
2. `python3 -I catalogue/fetch_variants.py catalogue/india.json raw/cd` (every version's page; reruns resume).
3. `python3 -I tools/right-variant/data/build_variants.py catalogue/india.json raw/cd/variants tools/right-variant/data/variants.json`
4. Re-run QA (prices in the scenarios will need updating), then republish index.html and data/variants.json.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 14/14 passed · warnings: 0
Notes: fixed before ship: rupee rounding (₹1.075 lakh showed as 1.07), acronyms lower-cased
mid-sentence ("level-2 adas"), "within your budget" shown when budget wasn't the problem,
"via adapter" listed as an addition, no hint that the first answer is a worked example.

## Launch kit
- Name and tagline: Right Variant. The cheapest version of any car with everything you actually want.
- One line: Pick the car, fuel, gearbox, budget and must-haves; it names the one version to buy and what you'd skip.
- WhatsApp: "Buying a new car? This picks the exact version for your budget and must-haves, and shows how much you save against the top model. Took 30 seconds: <link>"
- LinkedIn: "The Creta alone comes in 38 versions. Most buyers need one, and the spec tables don't tell you which. I built a small tool for every car on sale in India: choose fuel, gearbox, budget and the features you can't live without, and it names the cheapest version that has all of them, what you'd skip and the next one worth stretching for. Prices as of December 2026. <link>"
- X: "288 cars, 2,103 versions. You need one. Tell it your budget and must-haves and it names the cheapest version that has them all, plus what you skip. <link>"
- Where the users are: r/CarsIndia, Team-BHP Creta threads, buyer and owner groups on WhatsApp and Facebook, comments under "Creta variants explained" videos, Quora "which Creta variant should I buy".
- Search phrases: which variant to buy, value for money variant, cheapest variant with sunroof, creta s(o) vs sx, cheapest automatic variant.

## Money check
- Who could pay: dealers and car-buying platforms (leads), loan and insurance providers (referrals), dealer websites (white-label). Buyers won't pay for this.
- Models, ranked: 1) lead referral from a "Get the on-road quote" step; 2) loan and insurance referrals; 3) white-label for dealer sites; 4) ads (weak).
- Arithmetic, against a ₹1,00,000/month yardstick: at an assumed ₹300–800 per qualified
  new-car lead (check with a dealer or platform before relying on it), ₹1 lakh/month is about
  125–330 leads. If 2–3% of visitors ask for a quote, that needs roughly 4,000–16,000
  visitors a month. With every model covered, the traffic is there to win in search; first
  prove the click rate.

## Next
- Share the link in two buyer communities and note which must-haves people pick.
- Add a "Get the on-road quote" button that only counts taps, to test the money hook.
- On-road prices for the chosen version in other cities.
- Refresh prices and features monthly from the catalogue.

## Changelog
- 2026-12-15: v1 shipped. Hyundai Creta, 38 variants, prices as of December 2026.
- 2026-12-18: v2. Every private car on sale: 288 models, 2,103 versions, each with New Delhi prices, engine, gearbox type, mileage and 46 features from its own CarDekho variant page. "Not listed" never counts as yes or no; must-haves no version lists are reported as not checked; top trim and next step within the same powertrain; per-model budget scale; crore prices for luxury cars; data fetched with a retry. Old Creta-only scripts removed. QA 14/14.
