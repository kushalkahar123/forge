# EV Fit: Forge brief

Status: Live · Link: https://claude.ai/artifact/G9eBAaZHxxiBxAzFAyug4m · Artifact: 7aadf0ac-4398-43fa-b6bd-43b870341c96
Built: 2026-12-15 · Updated: 2026-12-18 · Data as of: 2026-12-16

## Raw idea
> Can an electric car handle my driving, and which one fits? (queued in hq/loop.md)

## Problem card
```
PROBLEM  Buyers in India weighing an electric car can't tell whether one will cope with their daily driving and long days, because brochures quote claimed ranges that real driving reaches only 60 to 93% of, and the gap differs by car.
PROMISE  Enter your normal day, your longest day, where you can charge and your budget; see the cheapest EV that handles it on tested range, how often you'd charge, how many stops a long day needs, and every EV in budget ranked.
USER     A car buyer in India considering an EV.      MOMENT  Before choosing between an EV and a petrol, CNG or hybrid car.
TODAY    The claimed range on the brochure, or a friend's anecdote  (fails because claimed range overstates by up to 40%, more on highways, and varies by model).
ASSUMED  Autocar India's tested km per kWh holds for every battery size of a model; the lower of two tests is used; untested models get 66% of claimed; Delhi on-road prices.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 4 | 5 | 4 | 4 | 4 | 25/30 | BUILD |

Range anxiety is the top reason Indian buyers hold back from EVs, and the decision is large (₹10–25 lakh). Autocar India's tested ranges for 15 models make the answer data-backed instead of brochure-backed.

## Blueprint
- Question: Will an EV handle my driving, and which is the cheapest that does?
- Archetype: Fit check + Ranker
- Personas (become the QA scenarios):
  1. 40 km a day, 250 km long day, home charging, ₹20 lakh: Tata Nexon EV 45 (350 km tested of 489 claimed), charge every 6 days, no stop; the Tiago EV 24 does it with one stop for ₹5.57 lakh less.
  2. Same with a 600 km day: XUV 3XO EV with 2 stops; the Punch EV 40 kWh for less.
  3. ₹10 lakh: MG Comet EV, one stop, 8 EVs in budget; the Blinq RYDE (an estimate) with two stops for ₹4.16 lakh less.
  4. Third row within ₹25 lakh: VinFast VF MPV 7 (339 km real); the Carens Clavis EV 42 kWh for ₹19.64 lakh.
  5. Public chargers only, 100 km a day: fast-charge every 2 days, flagged as hard work.
  6. 150 km a day on ₹10 lakh: the Comet needs a full charge every night; the Tiago 19.2 can't do it.
  7. 400 km a day: too far for EVs within ₹10 lakh.
- Inputs: daily km, longest day's km, charging at home or work vs public only, on-road budget, seats (any, 5+, third row).
- Logic: real range = tested km/kWh × battery (lower test if two; another pack of the same model scaled by its tested km/kWh; 66% of claimed, the lower quartile of tested cars, if the model is untested). Daily window 90→20% (home) or 15→80% (fast); a day fits if it is within 85% of real range. Long day on 94% highway range: first leg 100→15%, each stop 15→80%. Pick = cheapest car that fits daily with the fewest long-day stops.
- Output: the pick with real vs claimed range, charging interval, stops; a cheaper car with one more stop; estimate and public-charging flags; every EV in budget with a real-vs-claimed bar.
- Aha: claimed range is a poor guide (Creta Electric gets 91% of claimed, the Harrier EV 64%), and one stop on long days can halve the price.
- MVP: range and price only · Not now: charging-time per car, running cost vs petrol (Fuel Payback covers it), winter/AC factors, city charger maps.
- Trust: each car tagged "Autocar India test", "two tests, the lower used" or "estimate, not yet tested".
- Share: "Claimed 489 km, real 350 km: here's the EV that actually does your commute" is a sentence people forward.
- Money hook: test-drive leads; home-charger installation partners.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| Autocar India, every mass-market EV real-world range tested | tested range and km/kWh for 15 models | 2026-04-28 |
| Autocar India, Windsor vs Nexon EV range | highway 94% of overall | 2025-10-26 |
| Autocar India, Punch EV range test | Punch EV (35 kWh) | 2024-05-02 |
| CarDekho real-world tests (Windsor vs Punch; BE 6 vs XEV 9e) | second tests for 3 models | 2025-03-04 / 2025-08-08 |
| Autocar India model range pages ("Autocar Tested Range") and Ioniq 5 test | tests added in v2 (Ioniq 5, EV6, Sealion 7, M9 and others) | 2026-09-02 |
| CarDekho model pages (via catalogue/india.json) | on-road prices in New Delhi, battery sizes, claimed ranges: 71 models, 96 battery options | 2026-12-16 |

Conflicts and how they were resolved:
- Windsor: Autocar 308 km vs CarDekho 260 km. Punch EV: 229 vs 259. BE 6: 449 vs 506. The lower figure is used for each, and the car is tagged "two tests".
- The e-C3 X now claims 330 km on the same 29.2 kWh battery the eC3 was tested on at 228 km (246 claimed); the test is used with a note.
- Punch EV and BE 6 tests were on earlier versions (35 kWh Punch EV, BE 6 before SPORTEQ); km/kWh carried over with a note.
- Models with no published test are estimated at 66% of claimed, the lower quartile of the 20 tested cars, and labelled "estimate, not yet tested".
- Packs that cost more and go less far than another pack of the same model are dropped (XEV 9S 70 kWh).

Refresh: add new range tests to `data/build_ev.py` (check them with `catalogue/fetch_autocar_range.py`), rebuild the catalogue (catalogue/README.md), then from the repo root `python3 -I tools/ev-fit/data/build_ev.py catalogue/india.json tools/ev-fit/data/ev.json` and inline with `inline_data.py`.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 14/14 passed
Notes: the cheaper alternative keeps the pick's seating (no 4-seat Comet suggested to a 5-seat buyer); bars share a 700 km scale with a two-swatch key.

## Launch kit
- Name and tagline: EV Fit: real range, your driving.
- One line: Tell it how far you drive; see which electric car actually does it on tested range, not the brochure.
- WhatsApp: Thinking of an EV? Brochure ranges run 7 to 40% above what testers get. This shows which EV really handles your commute and road trips, and how often you'd charge:
- LinkedIn: EV brochure ranges in India run 7 to 40% above what testers actually get. I built a free checker that matches your daily and longest drives to the tested range of every EV on sale (71 models), and shows how often you'd charge and stop.
- X: Nexon EV 45: 489 km claimed, 350 km tested. At 40 km a day that's a charge every 6 days. Which EV fits your driving:
- Where the users are: r/CarsIndia, Team-BHP EV threads, EV owner WhatsApp groups, apartment-society groups asking about home chargers.
- Search phrases: real range of Nexon EV, best EV for highway trips India, EV range test India, which EV should I buy, EV without home charging.

## Money check
- Who could pay: carmakers and dealers for EV test-drive leads; home-charger installers; insurers.
- Models, ranked: 1) "Book a test drive" lead for the pick; 2) home-charger installation referral; 3) EV insurance quotes.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 200 test-drive leads a month at ₹500 (an assumed rate to test). Needs search traffic.

## Next
- Add range tests for the e Vitara, Sierra EV and Syros EV as they appear.
- Fast-charging time per car for the long-day stops.
- Link to Fuel Payback for EV vs petrol running cost.
- Count taps on "Book a test drive" for the pick.

## Changelog
- 2026-12-15: v1 shipped. 23 EV models, 39 battery options.
- 2026-12-18: v2. Every electric car on sale: 71 models, 96 battery options (was 23 and 39), from the all-India catalogue; 20 with a real-world test (Ioniq 5, EV6, Sealion 7 and M9 tests added); untested packs scaled from a tested pack of the same model, else estimated and flagged. Range bars scale to the cars shown; a missing battery size is handled. QA 14/14.
