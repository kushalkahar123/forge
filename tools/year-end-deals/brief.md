# Year-End Deals: Forge brief

Status: Live · Link: https://claude.ai/artifact/4WcUsXQzqnSo2PR163SUT6 · Artifact: 1c6dd9d8-fffc-4d1b-8b01-e3bcafd978dd
Built: 2026-12-15 · Updated: 2026-12-18 · Data as of: 2026-12-18

## Raw idea
> Which car has the best discount this month, and is a year-end deal worth it? (queued in hq/loop.md)

## Problem card
```
PROBLEM  Buyers in India offered a big December discount can't tell whether it beats waiting for January, because the discount is weighed against a resale hit (the car counts as a year older) and a January price rise that nobody puts in rupees, and "up to" offers mix cash with bonuses most buyers don't get.
PROMISE  Enter the price, the discount you'll actually get, the brand and how long you'll keep the car; see whether December or January comes out ahead, by how much, and the discount December needs to win.
USER     A car buyer in India with a December quote in hand.      MOMENT  In the last two weeks of December, before signing.
TODAY    The dealer says "prices go up in January"; a relative says "a December car loses resale"  (fails because neither puts the two in rupees for the buyer's car and holding period).
ASSUMED  Value at sale follows the Autocar India–Spinny curve; a car one model year older resells for 5% less (3–7% range); the January rise applies to the on-road price; Delhi-style "up to" offers.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 3 | 4 | 5 | 3 | 5 | 3 | 23/30 | RESHAPE → BUILD |

Reshaped from "which car has the best discount" (a list that goes stale in weeks, and outlets disagree by up to ₹50,000 on the same car) to "is this December deal worth it?", a calculator that stays useful every December, with the offers kept as a two-outlet reference.

## Blueprint
- Question: Should I take this December discount or wait for a January-built car?
- Archetype: Calculator + Verdict
- Personas (become the QA scenarios):
  1. ₹10 lakh car, ₹50,000 off, Mahindra (1.5% rise), kept 5 years: December ahead by ₹35,500 (₹65,000 saved now, ₹29,500 resale hit); December needs ₹14,500 off.
  2. Toyota (no January rise announced), ₹20,000 off, kept 3 years: January ahead by ₹13,500; December needs ₹33,500.
  3. Toyota, ₹30,000 off, kept 5 years: close call (₹500 apart).
  4. Kept till it's scrapped: the build year stops mattering; December by the full ₹20,000.
  5. 2024-built stock: three model years behind, 14.3% resale hit; January by ₹19,100.
  6. MG (5% rise), no discount: December still wins by ₹20,500.
  7. A ₹50,000 January offer tips it to January by ₹14,500.
  8. Smaller resale gap (3%): December by ₹47,300.
  9. Tata's rise of up to ₹35,000 (a rupee ceiling): December ahead by ₹55,500.
- Inputs: on-road price, December discount you'll get, brand (25 brands plus "another brand"; fills the January rise, editable in % or ₹), January discount, years kept, build year of the December car, resale gap (3/5/7%).
- Logic: saved now = December discount − January discount + the rise (price × % or the rupee amount). Value at sale = price × (1 − share lost after N years). Resale hit = value at sale × (1 − (1 − gap)^k), with k = 2027 − build year. Net = saved now − resale hit; a close call within ₹5,000 or 0.5% of the price. December's break-even discount = January discount − rise + resale hit.
- Output: verdict, three tiles (saved now, resale hit, net), break-even line, old-stock flag, December-vs-January table (built, pay, worth, cost), the same verdict for every holding period, 76 December offers from three outlets (Autocar India, CarDekho, CarWale) for the chosen brand first, the rest under "Offers on other brands", January rises for 25 brands.
- Aha: the longer you keep the car, the less the build year matters; old stock (2024–25) needs a far bigger discount.
- MVP: one car, rupee verdict · Not now: model picker with live offers, city-wise offers, loan interest on the extra month.
- Trust: every January rise checked against two sources; the outlets' figures shown side by side, not merged; assumptions editable.
- Share: "₹50,000 off in December beats waiting by ₹35,500 if you keep the car 5 years" is a sentence people forward.
- Money hook: "get a written quote with the build month" lead for dealers; finance offers in January.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| Autocar India and Spinny, used-car study 2026; Axis Bank (cross-check) | value lost after 1, 3 and 5 years | 2026 |
| CarToq | 3–7% resale gap for a December car (2–4% for SUVs) | 2026-12 |
| Business Today; Autocar Pro; Autocar India; CarWale | Maruti Suzuki and Hyundai up to ₹30,000; Tata up to ₹35,000 (with Top Car News); Skoda 1% average (up to ₹30,000 or 3%, with Nation Press) | 2026-12-15 to 12-17 |
| Autocar India; CarWale; Business Today | Mahindra 1.5% average (up to 3.5%), Kia up to 2% | 2026-12-04 to 12-08 |
| Autocar India; Autocar Pro; CarWale | BMW and MINI up to 3%, Audi up to 2%, BYD Sealion 7 Dynamic up to 5% | 2026-12-01 to 12-10 |
| Spinny | Mercedes-Benz: a rise announced with no figure | 2026-12 |
| Autocar India; CarWale | MG up to 5% | 2026-12 |
| Business Today; Times Drive | Renault 1.5% average (up to 3.5%) | 2026-12-08 |
| Autocar India; Autocar Pro | Citroen up to 3%, Jeep up to 2% | 2026-12 |
| Maxabout; Spinny | Nissan 1–3% | 2026-12 |
| Autocar India; CarWale | Hyundai and Tata rose on 1 Dec, Maruti on 22 Nov | 2026-11-22 to 12-01 |
| AutoPunditz | no January rise announced by Toyota, Honda, Volkswagen, Volvo, Lexus, Jaguar Land Rover, Force Motors, Isuzu or VinFast (re-checked 18 Dec) | 2026-12-09 |
| Autocar India (brand and segment roundups), CarDekho, CarWale | 76 offers with totals and cash parts | 2026-12-06 to 12-18 |

Conflicts and how they were resolved:
- Outlets disagree on the same offers (Nexon: Autocar India up to ₹95,000 with ₹10,000 consumer offer; CarDekho up to ₹45,000 with up to ₹25,000 cash). Shown side by side, never averaged.
- GoodReturns' "5–10% resale gap" could not be found again; CarToq's 3–7% is used, with 5% as the default and 3% and 7% as options.
- Where a carmaker gave only a ceiling (Maruti Suzuki, Hyundai, Tata, Kia, MG, Citroen, Jeep, Nissan, BMW, MINI, Audi), the ceiling is used and labelled "your model may rise less"; where it gave an average (Mahindra, Renault, Skoda), the average.
- Offers that conflict are flagged in their notes: the Elevate (none at Autocar India and CarWale, ₹1.04 lakh at CarDekho), the Victoris booking discount that ended on 17 Dec, and Kia's Clavis and Carnival text against the heading.
- A single-step "one model year of depreciation" gave 6–10% of resale value, above CarToq's range, so the gap is applied as a share of value at sale instead.

Refresh: each December, replace `offers` and `brands` in `data/deals.json` (two outlets for offers, two sources for each rise), set `next_year`, then inline with `inline_data.py`. Within December, re-check the rises and offers weekly: carmakers announce through the month.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 21/21 passed
Notes: the years table splits "better buy" and "by" into two columns so it fits a phone; `[hidden]` forced to `display:none` because `.block` sets grid.

## Launch kit
- Name and tagline: Year-End Deals: buy now or wait for January?
- One line: Put the December discount, the January price rise and the resale hit in rupees for your car, and see which month wins.
- WhatsApp: Dealer offering a big December discount? A 2026-built car resells for less than a 2027 one, and some brands raise prices in January. This puts both in rupees for your car:
- LinkedIn: Every December, car buyers in India face the same call: take the year-end discount on a 2026-built car, or wait for a 2027 build at January's higher price. I built a free calculator that puts both sides in rupees.
- X: ₹50k off in December on a ₹10L Mahindra kept 5 years: December wins by ₹35,500. A Toyota with ₹20k off kept 3 years: January wins. Check yours:
- Where the users are: r/CarsIndia, Team-BHP year-end discount threads, model owner WhatsApp groups.
- Search phrases: year end car discount worth it, buy car in December or January, MY2026 vs MY2027 resale, January car price hike 2027.

## Money check
- Who could pay: dealers for buyers ready to book; lenders with January finance offers.
- Models, ranked: 1) "Get a written quote with the build month" lead; 2) finance offers; 3) insurance quotes.
- Arithmetic: seasonal (December, and March for financial-year-end deals). Against a ₹1,00,000 a month yardstick, about 200 leads in each of those months at ₹500 (an assumed rate to test).

## Next
- Pick a model to fill the price and its offers.
- City-wise offers from CarDekho's offer pages.
- Count taps on "Ask the dealer for the build month" as a lead.
- Reuse each March for financial-year-end deals.

## Changelog
- 2026-12-15: v1 shipped. 14 brands' January rises, 13 offers from two outlets.
- 2026-12-18: v2. 25 brands plus "Another brand" (was 13), January rises re-checked on 18 Dec with two sources each, including rupee ceilings (Maruti Suzuki and Hyundai up to ₹30,000, Tata up to ₹35,000) and brands with none announced; a rise can be a % or a rupee amount, and switching units keeps the same rupee rise. 76 offers from Autocar India, CarDekho and CarWale (was 13), the chosen brand's first; "no offer" and "no cash discount" told apart from "not given". Saved inputs take the brand's current rise; a saved brand that no longer exists falls back to "Another brand". QA 21/21.
