# Fuel Payback: Forge brief

Status: Live · Link: https://claude.ai/artifact/QDjhtZAXj1hKgJ1XuJGyBN · Artifact: bc096eab-276d-402e-b5cb-04df73c5b7a1
Built: 2026-12-15 · Updated: 2026-12-18 · Data as of: 2026-12-16

## Raw idea
> Which fuel version of a car (petrol, diesel, CNG, hybrid, electric) pays back its extra price for how far I drive? (queued in hq/loop.md as the follow-on to Right Variant)

## Problem card
```
PROBLEM  Buyers can't tell whether the CNG, diesel, hybrid or electric version of a car earns back its higher price at the distance they actually drive.
PROMISE  Pick a car and your monthly km; see which fuel costs least over the years you keep it, when the extra pays back, and the km a month it needs.
USER     A first or second car buyer in India choosing between fuel versions of one model.      MOMENT  At the shortlist stage, before the test drive and quote.
TODAY    Dealer talk ("CNG pays back in a year"), forum threads and generic EMI calculators  (fails because none use the exact variant price gap, current fuel prices and their own km together).
ASSUMED  Claimed mileage times one real-world share is a fair basis (owners' or testers' figures, where no claim exists, are used as they are); on-road price in Delhi is close enough to start; maintenance and resale are left out and said so.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 5 | 4 | 4 | 3 | 25/30 | BUILD |

Every multi-fuel car purchase asks this; the answer flips with distance, so a calculator beats an article. Reshaped from "which fuel is cheapest" to "payback for your distance, same trim" so the comparison is like for like.

## Blueprint
- Question: At my km a month, which fuel version of this car costs least over the years I keep it, and when does the extra pay back?
- Archetype: Calculator + Comparator
- Personas (become the QA scenarios):
  1. Nexon buyer, 1,000 km a month, 5 years: CNG saves about ₹59,000; pays back in 3 years 4 months; worth it above 700 km a month.
  2. Highway commuter, 2,500 km a month: the Nexon EV saves ₹5.70 lakh and pays back in about 2 years.
  3. City runabout, Swift at 500 km a month: petrol stays cheapest; CNG needs about 900 km a month.
  4. Hybrid buyer, Grand Vitara automatic, 1,500 km, 7 years: the strong hybrid needs 2,500 km a month; petrol is cheapest.
  5. No petrol version: the Harrier EV is measured against the Harrier diesel (₹6.21 lakh more; needs 1,700 km a month).
  6. A cheaper CNG trim that costs more a km: "cheaper overall below 1,350 km a month".
- Inputs: car (63 models: every private car sold with two or more fuels, and electric twins), gearbox, years kept (3/5/7/10), km a month, fuel prices, where you charge (4 presets), real-world share of claimed mileage (default 75%).
- Logic: cost a km = price ÷ (claimed × real-world share), +10% charging loss for EVs; total = on-road + cost a km × km × 12 × years; payback = extra price ÷ monthly saving against the base fuel (the first of petrol, diesel, CNG, hybrid the car has); four outcomes: pays back, free (cheaper to buy and to run), never, or cheaper only below a distance; versions matched by trim name, else by the same point in each fuel's price range; a gearbox the car doesn't offer follows the car.
- Output: verdict headline, payback / monthly saving / break-even km tiles, stacked cost bars per fuel with a version picker each, the working table.
- Aha: the answer flips with distance; at 2,500 km a month the EV is cheapest even with a ₹4 lakh premium, at 500 km the CNG never pays back.
- MVP: every multi-fuel model, Delhi prices, one real-world share · Not now: city prices, maintenance and resale, loan interest.
- Trust: as-of dates next to the prices, sources linked, mileage fixes listed, independence line.
- Share: the headline reads as a sentence ("CNG saves ₹59,100 over 5 years").
- Money hook: "Get on-road quotes for the winning version" lead button; later, city price packs.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| CarDekho model pages (63 models, 1,019 versions, via catalogue/india.json) | on-road prices in New Delhi, claimed mileage, EV battery and range | 2026-12-16 |
| CarWale model pages | ARAI mileage where CarDekho lists none; owners' or tested figures where no claim exists | 2026-12-16 |
| Autocar India mileage pages | ARAI mileage where the others list none; Nexon CNG, Punch, Tiago claims | 2026-12-16 |
| HDFC Sky and The Hans India | petrol ₹102.12 a litre, diesel ₹95.20 a litre in Delhi | 2026-12-11 |
| Business Today and All India Radio News | CNG ₹86.98 a kg in Delhi (IGL); no later change found on 18 Dec | 2026-08-29 |
| CEEW, MeraEV | electricity presets: home ₹8, EV meter ₹4.5, public AC ₹15, fast DC ₹22 a kWh | 2026 |

Conflicts and how they were resolved:
- Nexon CNG: CarDekho and 91wheels list 17.44 km/kg, the petrol figure; Autocar India and Spinny give 24 km/kg. Used 24.
- Punch and Tiago (2026 facelifts): makers have not published new figures; used the pre-facelift claims (Punch 20.09/18.8 kmpl, 26.99 km/kg; Tiago 19.01/19.0 kmpl, 26.49/28.06 km/kg). Punch turbo dropped (no claim).
- Exter: CarDekho blank; Autocar India gives 19.4/19.2 kmpl and 27.1 km/kg.
- XUV 3XO diesel AMT: per-variant blank; used CarDekho's mileage table, 21.2 kmpl.
- Paint and edition versions (dual-tone, Dark, Knight, CAMO): kept the cheapest version of each trim.
- Placeholder fuels whose figures copy another fuel's were dropped (BMW X5 diesel, Flying Spur hybrid, Velar diesel, four Maserati diesels).

Refresh: monthly, or when fuel prices move. Rebuild the catalogue (catalogue/README.md), update the energy prices in `data/build_fuel.py`, then from the repo root `python3 -I tools/fuel-payback/data/build_fuel.py catalogue/india.json tools/fuel-payback/data/fuel.json` and `python3 .claude/skills/forge/scripts/inline_data.py tools/fuel-payback/index.html tools/fuel-payback/data/fuel.json`. Car Budget reads fuel.json too: rebuild it after.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 15/15 passed
Notes: gearbox and years stack on phones; the Brezza automatic case says only the petrol has one; fast-DC charging flips the 2,500 km winner from EV to CNG.

## Launch kit
- Name and tagline: Fuel Payback: does the CNG, diesel or EV version pay for itself?
- One line: Pick a car and your monthly km; see which fuel version costs least and when its extra price pays back.
- WhatsApp: Thinking CNG or EV? This shows for your exact km a month whether the extra price pays back before you sell. Nexon at 1,000 km: CNG pays back in 3 years 4 months.
- LinkedIn: Most fuel-type advice ignores the one number that decides it: how far you drive. I built a free calculator for every car sold in India with more than one fuel that does the payback maths per variant with December 2026 fuel prices.
- X: CNG vs petrol vs EV is a distance question. Nexon at 500 km/month: petrol. At 2,500: the EV saves ₹5.7 lakh. Check your car:
- Where the users are: Team-BHP buying threads, r/CarsIndia, model owner WhatsApp groups, YouTube comment threads on CNG and EV reviews.
- Search phrases: CNG vs petrol which is better, Nexon CNG vs petrol cost, EV vs petrol running cost calculator India, hybrid worth it, diesel break even km.

## Money check
- Who could pay: dealers and lead aggregators for buyers who have chosen a fuel and trim; fleet and cab owners for a per-km cost sheet.
- Models, ranked: 1) lead referral on "get quotes for this version" (₹150-400 a qualified lead); 2) sponsored EV charger or CNG kit partners; 3) a paid fleet sheet.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 400 qualified leads a month at ₹250. Reachable only with steady search traffic; treat as a test, not a plan.

## Next
- Add a "Get on-road quotes for this version" tap counter to test the lead hook.
- City presets for fuel prices and on-road prices (Mumbai, Bengaluru, Pune, Hyderabad).
- Optional servicing and resale line per fuel, off by default.
- State presets for fuel prices, so the default matches your city.

## Changelog
- 2026-12-15: v1 shipped. 16 models, 327 versions, 5 fuels.
- 2026-12-15: v1.1. Dropped a duplicate dual-tone version (edition names now matched in any case): 326 versions. Expand arrows on the cost settings.
- 2026-12-18: v2. Every private model sold with two or more fuels, plus electric twins: 63 models, 1,019 versions (was 16 and 326), built from the all-India catalogue; goods vans left out. Diesel-vs-hybrid and diesel-vs-EV cars measured against their base fuel; placeholder fuels dropped; real-world figures used as they are; four payback outcomes with matching wording. QA 15/15.
