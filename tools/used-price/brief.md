# Used Price: Forge brief

Status: Live · Link: https://claude.ai/artifact/Qnm5oJ1uJmjKMJw8CYiMzr · Artifact: c0a5d366-056d-4889-b813-52037c7b1ae3
Built: 2026-12-16 · Updated: 2026-12-16 · Data as of: 2026-12-15

## Raw idea
> Is this used car's asking price fair? (queued in hq/loop.md)

## Problem card
```
PROBLEM  Used-car buyers in India see an asking price on a listing or at a dealer and can't tell whether it's fair for the car's year, trim, kilometres, owners and city, because listings for the same car vary by lakhs and the sites' valuation tools don't show their working.
PROMISE  Pick the car, year, trim, fuel, gearbox, km, owners and city, and type the asking price; see the typical price of cars like it listed now, where this one sits, what to offer, and similar cars for sale.
USER     A used-car buyer in India with a listing in hand.      MOMENT  Before calling the seller or making an offer.
TODAY    Scrolling listings or a site's valuation form  (fails because listings aren't comparable at a glance, and valuation forms ask for a phone number and give one number with no range).
ASSUMED  Asking prices on CarWale and CarDekho reflect the market; condition, accidents and papers are not in the model and are checked separately.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 5 | 4 | 4 | 5 | 27/30 | BUILD |

Used cars outsell new ones in India, and every buyer faces the same question at the same moment. Both big listing sites publish thousands of asking prices with year, km, owners and trim, so a fair range can be measured, not guessed.

## Blueprint
- Question: Is this used car's asking price fair, and what should I offer?
- Archetype: Checker (one asking price against a measured range, with evidence)
- Personas (become the QA scenarios):
  1. 2021 Hyundai Creta SX (O) diesel automatic, 45,000 km, first owner, Mumbai, asking ₹16.5 lakh: ₹2.10 lakh above the typical ₹14.40 lakh (middle half ₹13.55–15.31 lakh); offer about ₹13.55 lakh.
  2. The same at ₹14 lakh: fair (−3%).
  3. The same at ₹11 lakh: ₹3.40 lakh below typical, check why.
  4. No asking price yet: the typical price alone.
  5. Switching to a Swift resets fuel, gearbox and price.
  6. Delhi: typical about ₹12 lakh (Delhi listings ask about 14% less than Mumbai's for a Creta).
  7. Another city: the six-city average, flagged.
  8. Third owner with 1,20,000 km.
  9. Not sure of the trim: that year's average trim.
- Inputs: car (14), year, trim (or not sure), fuel, gearbox, km, owners (1, 2, 3+), city (6 + another), asking price.
- Logic: per car, least squares on the log of asking price: one value per model year + trim + fuel + automatic + km per 10,000 + 2nd owner + 3rd owner or more + city + site; refitted once without listings more than 3.5 robust SDs off. Typical = the model's price, centred between the two sites. Middle half = typical × e^(±0.6745σ). Above the middle half: "above the usual range"; below: "check why".
- Output: verdict tag, headline in rupees, the typical price and middle half, a range bar with this car on it, what to offer, the 8 most similar listings with each one's own "vs typical", what moves the price for that car, tips.
- Aha: the same car asks ₹1–2 lakh apart; this shows where a listing sits and how much km, owners and city are worth.
- MVP: 14 cars, 6 cities, one snapshot · Not now: more cars, condition grading, dealer vs individual sellers, sold prices, alerts on new listings.
- Trust: every figure comes from listings shown in the table; CarWale's own valuations as an independent check; thin cells flagged.
- Share: "This Creta asks ₹2.1 lakh more than similar ones" with the link.
- Money hook: inspection and RC-check partners; financing for used cars.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| CarWale, used cars for sale (14 cars × 6 cities, first page each) | 2,005 listings in the model: price, year, trim, fuel, gearbox, km, owners, city | 2026-12-15 |
| CarDekho, used cars (14 cars × 6 cities, first page each) | 1,587 listings in the model; versions matched to CarWale's trims | 2026-12-15 |
| CarWale, used-car valuation for 177 of its listings | independent check: fair- and good-condition prices | 2026-12-15 |

Conflicts and how they were resolved:
- CarDekho asks about 2% less than CarWale for the same car (median site term −2.2%). The typical price sits halfway between the two sites.
- CarWale's valuation puts fair condition 9% below the typical asking price and good condition 11% above (median over 177 listings; Fortuner −18%/0%, Nexon 0%/+22%). Asking prices sit between the two, as expected; the tips quote the gap as what condition is worth.
- CarWale's pages 2 and 3 returned the first page's listings again, so each car and city has about 24 CarWale listings. The Dzire is left out: CarWale's Dzire page returned other models.
- CarDekho names versions, not trims ("SX Opt Diesel AT"); they are matched to CarWale's trim names where the name allows, otherwise counted as "Other trims".
- The i20 has the widest spread (±8.7% middle half) because it mixes generations and the i20 Active; most cars sit near ±5%.

Refresh: `python3 data/scrape_used.py <outdir>` (needs node for `data/cd_state.cjs`), then `python3 data/build_used.py <outdir> data/used.json`, add the `sources` list back into `meta`, and inline with `inline_data.py`. `data/listings.json.gz` holds the 15 Dec 2026 listings (cw, cd, val); written out as cw.json, cd.json and val.json, the build reproduces `used.json` exactly.

## QA
2026-12-16 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 9/9 passed
Notes: the bar's range block clashed with the page's `.band` class (renamed); on phones the similar-cars table drops the site and city columns; switching car resets fuel, gearbox and price.

## Launch kit
- Name and tagline: Used Price: is that used car priced right?
- One line: Enter the car and its asking price; see the typical price of cars like it listed now, where this one sits and what to offer.
- WhatsApp: Looking at a used car? Enter it and the asking price. It compares with thousands of similar listings and says if it's high, fair or suspiciously low:
- LinkedIn: The same used Creta can be listed ₹2 lakh apart. I built a free checker that fits 3,600 December 2026 listings from CarWale and CarDekho and shows where any asking price sits, with the similar cars as evidence.
- X: Used 2021 Creta SX(O) diesel AT, 45k km, Mumbai: typical ask ₹14.4L. Delhi: 14% less. Each 10k km: −1.5%. Check any listing:
- Where the users are: r/CarsIndia, Team-BHP used-car threads, OLX and Facebook Marketplace buyers, first-car WhatsApp groups.
- Search phrases: used car price check India, second hand Creta price, is this used car overpriced, used car valuation without phone number.

## Money check
- Who could pay: inspection services, used-car lenders, insurers, certified-used dealers.
- Models, ranked: 1) "Book an inspection" referral on every check (highest intent); 2) used-car loan leads; 3) RC and challan check partners.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 500 inspection bookings a month at ₹200 a referral (an assumed rate to test).

## Next
- Fetch more pages per city (CarWale's stock API) and add the Dzire, Thar, Scorpio and Kwid.
- Show dealer and individual sellers separately.
- Count taps on "Book an inspection".
- Refresh monthly; show how the typical price moved.

## Changelog
- 2026-12-16: v1 shipped. 14 cars, 6 cities, 3,592 listings in the model.
