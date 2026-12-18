# Used Price: Forge brief

Status: Live · Link: https://claude.ai/artifact/Qnm5oJ1uJmjKMJw8CYiMzr · Artifact: c0a5d366-056d-4889-b813-52037c7b1ae3
Built: 2026-12-16 · Updated: 2026-12-18 · Data as of: 2026-12-18

## Raw idea
> Is this used car's asking price fair? (queued in hq/loop.md)

## Problem card
```
PROBLEM  Used-car buyers in India see an asking price on a listing or at a dealer and can't tell whether it's fair for the car's year, version, kilometres, owners and city, because listings for the same car vary by lakhs and the sites' valuation tools don't show their working.
PROMISE  Pick any used car (make, model, year, version), its fuel, gearbox, km, owners, seller and city, and type the asking price; see the typical price of cars like it listed now, where this one sits, what to offer, and similar cars for sale.
USER     A used-car buyer anywhere in India with a listing in hand.      MOMENT  Before calling the seller or making an offer.
TODAY    Scrolling listings or a site's valuation form  (fails because listings aren't comparable at a glance, and valuation forms ask for a phone number and give one number with no range).
ASSUMED  Asking prices on CarWale reflect the market (CarDekho as the check); condition, accidents and papers are not in the model and are checked separately.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 5 | 5 | 4 | 5 | 28/30 | BUILD |

Used cars outsell new ones in India, and every buyer faces the same question at the same moment. CarWale publishes every listing with year, version, km, owners, seller and city, so a fair range can be measured for any car in any city, not guessed.

## Blueprint
- Question: Is this used car's asking price fair, and what should I offer?
- Archetype: Checker (one asking price against a measured range, with evidence)
- Personas (become the QA scenarios):
  1. 2021 Hyundai Creta SX (O) diesel automatic, 45,000 km, first owner, dealer, Mumbai, asking ₹15.25 lakh: ₹1.59 lakh above the typical ₹13.66 lakh (middle half ₹12.99–14.36 lakh); offer about ₹12.99 lakh.
  2. The same at ₹14 lakh: fair (+3%). At ₹11 lakh: ₹2.66 lakh below typical, check why. No price yet: the typical price alone.
  3. Maruti Suzuki: the Swift loads, fuel, gearbox, km and price reset.
  4. Delhi: typical ₹12.06 lakh (Delhi asks 12% below the all-India average for a 5-year-old diesel).
  5. Another city: the all-India average with a wider range, flagged.
  6. Third owner, 1,50,000 km, sold by the owner: typical ₹10.61 lakh, range ₹9.63–11.68 lakh.
  7. A Mercedes-Benz G-Class reads in crore; a Ferrari Portofino (3 listings) shows its listings and no price; a make whose file fails to load offers "Try again".
- Inputs: make (52), model (522), year, version (or not sure), fuel, gearbox, km, owners (1, 2, 3+), sold by (dealer or owner), city (159 by name, or another city), asking price.
- Logic (data/build_used.py): per model family, a ridge regression on the log of asking price: level, age slope (prior from the car's price level), year deviations (prior: the national curve), generation, trim and version (pulled toward 0), fuel, gearbox, km per 10,000 (to 2 lakh km) and owners (pulled toward national values). City effects are national and backfitted: each city's level and age slope (shrunk toward 0 below a few hundred listings), plus a Delhi NCR age pattern by fuel (diesel or other), made non-increasing. Listings over 3.5 robust SDs off are left out. Spread varies by age, km band, owners and seller (national multipliers on each car's own spread). Typical = e^(sum); middle half = typical × e^(±0.6745·√(spread² + year SE² + version variance + city variance for another city)). Above the middle half: "above the usual range"; below: "check why". The page's sum is the same as `predict()` in the build, which the checks test.
- Output: verdict tag, headline in rupees, typical price and middle half, a range bar with this car on it, what to offer, the 8 most similar listings with each one's own "vs typical", what moves the price for that car, tips.
- Aha: the same car asks lakhs apart across cities and sellers; this shows where a listing sits and what km, owners, version and city are worth.
- MVP: every model listed on CarWale, every city (159 by name), one snapshot · Not now: condition grading, sold prices, alerts on new listings, month-on-month moves.
- Trust: every price comes from listings; similar listings shown; a hold-out check, a second site and CarWale's own valuations quoted on the page; thin models show listings only.
- Share: "This Creta asks ₹1.6 lakh more than similar ones" with the link.
- Money hook: inspection and RC-check partners; financing for used cars.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| CarWale, used cars for sale (stock API, every make, all India) | 95,128 listings: make, model, generation, version, year, price, km, fuel, gearbox, owners, city, seller type, CarWale's valuation | 2026-12-18 |
| CarDekho, used cars (first page per model with 10+ listings, 12 cities) | 15,087 listings: the second-site check | 2026-12-18 |

Cleaning: built before 2000 (35), LPG or no fuel (224), km over 3 lakh, missing or under 500 on a car 2+ years old (1,009), price under ₹30,000 or over ₹10 crore (4), and the same car listed again (2,590: same model, version, year, price, km, fuel, gearbox, owners and seller; dealers post one car in up to 18 cities) are dropped, leaving 91,266 cars; 88,862 are in the price model (319 models with 10+ listings, after the 3.5-SD trim). Mild hybrids count as petrol or diesel, IMT as manual. Generations filed under another model are moved to their own (i20 generations filed under the Elite i20, the Alto K10, Bolero Neo, Tiago NRG and Indica). In thin models, a listing priced over 3 times above or below the others after allowing for age is left out (11, e.g. a 2026 Golf GTI at ₹10 lakh).

Checks (in meta, quoted on the page):
- Hold-out: fit on 90%, test on the other 10% (8,980 listings): 51.7% in the middle half with the version known (should be 50%), 50.3% without; median error 8.3%. Dealer 52.1%, owner 51.2%, Delhi NCR 54.0%, another city 50.8%; cars built 2010 or before 45.5% (median error 21.8%: old cars are the least certain).
- CarDekho (13,876 listings matched, repeats dropped): 49.0% in the middle half; CarDekho asks about 2.4% less than CarWale for the same car.
- CarWale's valuation of each listing: a median 6% above the typical price here (quartiles −1% to +14%, 83,449 listings); listings ask a median 5% below CarWale's valuation.

Conflicts and how they were resolved:
- City gaps are large and real: a 2018–20 Swift asks a median ₹4.0 lakh in Delhi and ₹5.85 lakh in Bengaluru (raw listings), so city effects carry an age slope and Delhi NCR its own age pattern (older NCR cars ask much less, by fuel).
- Owner-sold cars ask about the same as dealers' on average but spread 60% wider, so "Sold by" widens the range rather than moving the price.

Refresh: `python3 -I data/scrape_used.py <outdir>` (CarWale stock API by make, then the CarDekho sample; download into raw/, which is not committed), then `python3 -I data/build_used.py <outdir> .` from the tool folder (about 20 s): it writes data/index.json, data/m/<make>.json and data/snapshot/ (the listing fields used, no seller names), and prints the checks. `python3 -I data/build_used.py --snapshot .` rebuilds from the snapshot alone. Inline data/index.json with `inline_data.py`; publish index.html with every data/m/*.json file.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 17/17 passed
Notes: the page's typical price and range match the build's Python sums exactly on 4 cars (Creta, Swift in another city, G-Class, Elite i20); a failed make download now waits for "Try again" (it looped before the fix); saved inputs from v1 carry over.

## Launch kit
- Name and tagline: Used Price: is that used car priced right?
- One line: Enter the car and its asking price; see the typical price of cars like it listed now, where this one sits and what to offer.
- WhatsApp: Looking at a used car? Enter it and the asking price. It compares with thousands of similar listings and says if it's high, fair or suspiciously low:
- LinkedIn: The same used car can be listed lakhs apart. I built a free checker that fits all 95,000 used-car listings on CarWale in December 2026, any make, model and city in India, and shows where any asking price sits, with the similar cars as evidence.
- X: Used 2021 Creta SX(O) diesel AT, 45k km, Mumbai: typical ask ₹13.7L. Delhi: ₹12.1L. Each 10k km: −1%. Check any listing:
- Where the users are: r/CarsIndia, Team-BHP used-car threads, OLX and Facebook Marketplace buyers, first-car WhatsApp groups.
- Search phrases: used car price check India, second hand Creta price, is this used car overpriced, used car valuation without phone number.

## Money check
- Who could pay: inspection services, used-car lenders, insurers, certified-used dealers.
- Models, ranked: 1) "Book an inspection" referral on every check (highest intent); 2) used-car loan leads; 3) RC and challan check partners.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 500 inspection bookings a month at ₹200 a referral (an assumed rate to test).

## Next
- Refresh monthly from the stock API and show how each model's typical price moved.
- Count taps on "Book an inspection".
- Widen the CarDekho check beyond the first page per model.

## Changelog
- 2026-12-16: v1 shipped. 14 cars, 6 cities, 3,592 listings in the model.
- 2026-12-18: whole-market update. Every CarWale listing (95,128, all India, 52 makes, 522 models, 159 cities by name), make → model → year → version pickers, a seller input, per-make data files, repeats counted once, hold-out, CarDekho and valuation checks on the page. QA 17/17.
