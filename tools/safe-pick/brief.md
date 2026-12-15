# Safe Pick: Forge brief

Status: Live · Link: https://claude.ai/artifact/SJYUNPrZ7yCjWzKgxYhAku · Artifact: cce7817d-9e0f-4481-8752-045d6b83ec86
Built: 2026-12-15 · Updated: 2026-12-15 · Data as of: 2026-12-15

## Raw idea
> What is the safest car I can buy within my budget? (queued in hq/loop.md)

## Problem card
```
PROBLEM  Buyers in India who want a safe car can't see which cars in their budget scored best in crash tests, because ratings are scattered across news articles, some apply only to certain versions, and many popular cars were never tested.
PROMISE  Enter the most you'll spend on-road; see the safest crash-rated car that fits, the full ranking by adult and child scores, and which popular cars in your budget have no rating.
USER     A car buyer in India, often a parent, shortlisting new cars.      MOMENT  Before visiting showrooms, while picking two or three models.
TODAY    "It has 5 stars" from an ad, a dealer or a YouTube video  (fails because 5 stars covers scores from 27 to 32, some ratings cover only top versions, and untested cars are never mentioned).
ASSUMED  Bharat NCAP scores are comparable across cars; the cheapest version with your fuel and gearbox is the entry price; Delhi on-road prices.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 5 | 4 | 4 | 3 | 25/30 | BUILD |

Safety is the second question every family buyer asks after price, and the answers are scattered. Reshaped from "is this car safe" to "the safest car within my budget", which ranks 38 rated cars at once and surfaces untested ones.

## Blueprint
- Question: Within my budget, which crash-tested car protects adults and children best?
- Archetype: Finder + Ranker
- Personas (become the QA scenarios):
  1. Up to ₹10 lakh, anything: Skoda Kylaq (30.88/32, 45/49) from ₹8.59 lakh; for ₹53,600 more the Tata Punch EV scores 31.09; 13 rated cars fit; 13 popular cars in budget are unrated.
  2. Same, ranked for adults: Hyundai Venue (31.15/32).
  3. ₹7 lakh: Tata Punch from ₹6.67 lakh; only three rated cars fit.
  4. ₹7 lakh automatic: nothing rated fits; the cheapest is the Baleno Delta AMT at ₹8.48 lakh.
  5. 7 seats within ₹20 lakh: Mahindra XUV 7XO; the XEV 9S is ₹2.37 lakh more.
  6. Electric within ₹20 lakh: Tata Punch EV.
  7. Mid-size SUV within ₹15 lakh: Kia Seltos.
- Inputs: budget (on-road), body, fuel, gearbox, rank by adults, children or both.
- Logic: keep each rated car whose cheapest version with the chosen fuel and gearbox is within budget; rank by adult score ÷ 32, child score ÷ 49, or their average; ties go to the cheaper car. A "stretch" line names the closest-priced safer car within 20% over budget.
- Output: the safest car with its scores, stars and entry price; the next two; the stretch option; the ranked list with two meters per car; popular cars in budget with no Bharat NCAP rating.
- Aha: under ₹10 lakh, five-star cars differ by up to 6 adult points, and many best-sellers were never tested.
- MVP: Bharat NCAP only, entry versions · Not now: Global NCAP scores side by side, ADAS, used cars, per-version safety kit.
- Trust: every score checked against two sources, test month shown, version limits stated (Baleno, Aircross, Syros, XUV 3XO, BE 6).
- Share: "Safest under ₹10 lakh: Skoda Kylaq, 30.88/32" is a sentence people forward.
- Money hook: test-drive and on-road quote leads for the top three.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| Autocar India, every car crash-tested by Bharat NCAP; CarDekho, all 5-star Bharat NCAP cars | all 38 ratings (30 scores in both lists) | 2026-12-10 / 2026-11-02 |
| Autocar India and BNCAP-quoting reports (Sierra, Invicto) | Sierra child 44.73 and Invicto child 45 (the Autocar list has typos) | 2026-12-15 |
| CarWale; CarLelo; V3Cars | Sierra EV, XEV 9S, 2026 Verna and Sorento | 2026-12-15 |
| Autocar India; CarWale | Baleno scores by version | 2025-06 |
| CarDekho first-half 2025 list | second source for the Syros | 2025 |
| CarWale, Bharat NCAP explained | points needed for each star | 2026-12-15 |
| CarDekho model pages | on-road prices in New Delhi; Global NCAP stars for untested models | 2026-12-15 |

Conflicts and how they were resolved:
- Autocar's running list gives the Sierra 44.43 and the Invicto 44.90 for children; the official BNCAP listing and the car-specific reports say 44.73 and 45. Used those.
- XUV 3XO: child score rose from 43 to 45 for cars built after a 2026 update; the BNCAP page still shows 43. Used 43 and noted the update.
- XEV 9e (32/32): left out because CarDekho lists it as no longer on sale. BE 6: CarDekho now sells it as the BE 6 SPORTEQ; kept with a note.

Refresh: when Bharat NCAP publishes a result, add a row to `RATED` in `data/build_safe.py` (two sources), fetch the model page, run the extractor and `python3 data/build_safe.py <variants.json> data/safe.json`, then inline with `inline_data.py`. Refresh prices monthly.

## QA
2026-12-15 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 8/8 passed
Notes: meter labels kept to one line on phones; the answer sits above the filters on phones with a sticky "Safest: …" bar.

## Launch kit
- Name and tagline: Safe Pick: the safest car your budget buys.
- One line: Enter your budget; see every crash-tested car that fits, ranked by Bharat NCAP's adult and child scores, and which popular cars were never tested.
- WhatsApp: Buying a car under ₹10 lakh? 13 crash-tested cars fit, and the scores differ more than "5 stars" suggests. 13 best-sellers in that range were never tested. Check yours:
- LinkedIn: "It has 5 stars" hides a lot: five-star cars under ₹10 lakh range from 29.4 to 31.2 adult points, and many best-sellers were never crash-tested. I built a free ranker on Bharat NCAP's data.
- X: Safest car under ₹10L by Bharat NCAP scores: Skoda Kylaq 30.88/32 + 45/49. Add ₹54k and it's the Punch EV. Full ranking:
- Where the users are: r/CarsIndia, Team-BHP safety threads, parenting groups, first-car WhatsApp groups.
- Search phrases: safest car under 10 lakh, Bharat NCAP ranking, safest 7 seater India, safest car for family India.

## Money check
- Who could pay: dealers and carmakers for test-drive leads; insurers for quotes.
- Models, ranked: 1) "Book a test drive" lead for the top three (₹300–800 a lead); 2) insurance quotes; 3) child-seat affiliate links on the child-score view.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 200 test-drive leads a month at ₹500. Needs search traffic; test the tap rate first.

## Next
- Count taps on a "Book a test drive" button.
- Show Global NCAP scores (2022+ protocol) for cars without a Bharat NCAP rating.
- Safety kit by version (ADAS, 360 camera) for the top picks.
- Alert when a car in the user's shortlist gets rated.

## Changelog
- 2026-12-15: v1 shipped. 38 rated rows (37 models, Baleno split by version), 24 untested models.
