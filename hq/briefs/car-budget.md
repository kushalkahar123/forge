# Car Budget: Forge brief

Status: Live · Link: https://claude.ai/artifact/31fDs2mKMdkynUwJWX2CTr · Artifact: 1049d513-0d44-40ea-a71f-c9b1bfbfb209
Built: 2026-12-15 · Updated: 2026-12-18 · Data as of: 2026-12-16

## Raw idea
> How much car can I actually afford on my salary? (queued in hq/loop.md)

## Problem card
```
PROBLEM  First-time buyers in India set their car budget from the EMI a dealer or bank quotes, so fuel, insurance and servicing come as a surprise and the car eats far more of their pay than planned.
PROMISE  Enter your take-home pay, the cash you have and how far you drive; see the on-road price you can carry, the full monthly cost, and the cars that fit.
USER     A salaried buyer in India choosing their first or next car.      MOMENT  Before visiting showrooms, when deciding the budget.
TODAY    "What EMI can I pay?" or the bank's eligibility number  (fails because the bank lends up to half your pay and the EMI is only half the monthly cost).
ASSUMED  A new car bought on a loan from cash for the down payment; Delhi on-road prices and fuel prices; typical servicing and insurance.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 5 | 4 | 4 | 3 | 25/30 | BUILD |

Everyone buying a car asks this, and today's answers (EMI calculators, bank eligibility) count only the loan. Reshaped from "can I afford this car" to "what price can I carry, all costs in", so the answer works before a model is picked.

## Blueprint
- Question: What on-road price can my pay carry once fuel, insurance and servicing are counted, and which cars fit?
- Archetype: Calculator + Shortlist
- Personas (become the QA scenarios):
  1. ₹75,000 take-home, ₹2 lakh down, 800 km a month, petrol, 20% of pay: up to ₹5.9 lakh on-road, EMI ₹8,300, running costs ₹6,700; 7 of 180 petrol models fit.
  2. Same, CNG: up to ₹6.7 lakh; 8 of 34 CNG models fit.
  3. Same at 30% of pay: up to ₹9.1 lakh; 31 of 180 petrol models fit.
  4. Same at 10% of pay (the 20/4/10 rule): no new petrol car fits.
  5. ₹40,000 take-home driving 2,000 km: running costs alone break a 20% budget.
  6. ₹30,000 of other EMIs: the bank cap (all EMIs within half of pay) takes over.
  7. Electric at 2,000 km a month; a strong hybrid on ₹2.5 lakh take-home.
- Inputs: take-home pay; EMIs already paid; cash for the down payment; share of pay (10, 20, 30%); km a month; fuel (petrol, diesel, CNG, strong hybrid, electric); loan years; rate; parking; insurance %.
- Logic: monthly cost = EMI on (price − down payment) + fuel (km ÷ (claimed mileage × 75%) × Delhi price; owners' or testers' figures, used where no claim exists, are not cut; EVs × 1.1 for charging losses) + insurance (1.5% of price a year) + servicing (₹4,000 + 0.8% of price a year; EVs × 0.6) + parking. The highest price that fits is found by bisection, then capped by a 50% FOIR bank limit. Each car is checked with its own price and mileage (a version with no published mileage uses the typical cost a km of same-fuel cars within 25% of its price, and says so); the dearest version of each model that fits is listed. When nothing fits, the page says why: the bank limit, other EMIs or running costs.
- Output: headline price, three tiles (loan, EMI, interest), running-cost bars, a bank line, the 20/4/10 checks, and the list of cars that fit (or the nearest four with how far over they run).
- Aha: the bank would lend for a ₹20 lakh car that eats 63% of pay; the comfortable answer is under ₹6 lakh.
- MVP: every new car on sale, one loan, Delhi prices · Not now: used cars, resale value, city price switch, leases.
- Trust: every assumption shown under the form, sources linked, "your lender's offer and the dealer's quote decide".
- Share: "On ₹75k take-home, a car up to ₹5.9 lakh" is a sentence people forward.
- Money hook: loan pre-approval leads from the result; insurance quotes at the running-cost bars.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| CarDekho model pages (via catalogue/india.json) | on-road prices in New Delhi and claimed mileage: 288 models, 2,103 versions (taxi and goods models left out) | 2026-12-16 |
| CarWale; Autocar India | mileage where CarDekho lists none (ARAI, then owners' figures) | 2026-12-16 |
| Goodreturns; Zee Business (Paisabazaar's table of 9 Dec) | new-car loan rates: ten big banks from 8.00 to 8.85% after the December repo increase; 9% default (the same figures as Loan Check) | 2026-12-09 |
| Tata Capital; SMFG India Credit | lenders cap all EMIs at about 40–65% of take-home (50% used) | 2026-12-15 |
| Cars24; IDFC FIRST Bank | the 20/4/10 rule | 2026-12-15 |
| Zurich Kotak | insurance renewal ranges (1.5% of price a year) | 2026-12-15 |
| Spinny; Cars24 | 5-year servicing for a Swift (₹26,960) and a Nexon (₹28,500) | 2026-12-15 |

Conflicts and how they were resolved:
- Bank limits vary from 40% to 65% of pay. Used 50% and said "about half"; the bank line is shown separately from the comfortable answer.
- 20/4/10 says 10% of income on the car; sources differ on whether fuel counts. The tool counts all car costs and offers 10/20/30% so users choose.
- Advertised loan rates start lower than most buyers get; the default 9% sits above the advertised floor, editable.

Refresh: rebuild the catalogue (catalogue/README.md) and Fuel Payback's fuel.json (energy prices), then from the repo root `python3 -I tools/car-budget/data/build_cars.py catalogue/india.json tools/fuel-payback/data/fuel.json tools/car-budget/data/cars.json` and `python3 .claude/skills/forge/scripts/inline_data.py tools/car-budget/index.html tools/car-budget/data/cars.json`. Check loan rates monthly (with Loan Check's) and fuel prices when they move.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 16/16 passed
Notes: on phones the answer sits above the form with a sticky bar; the headline keeps "on-road" on one line; the km unit stays inside its box when the quick picks wrap.

## Launch kit
- Name and tagline: Car Budget: how much car your pay supports.
- One line: Enter your take-home pay and the cash you have; see the on-road price you can carry with fuel, insurance and servicing counted, and the cars that fit.
- WhatsApp: The bank will lend you enough for a ₹20 lakh car on ₹75k take-home. It would eat 63% of your pay. The comfortable answer is under ₹6 lakh. Check yours:
- LinkedIn: EMI calculators answer the wrong question. I built a free tool that counts fuel, insurance and servicing too, and lists the cars that actually fit your pay.
- X: ₹75k take-home, ₹2L saved, 800 km a month: the car you can comfortably run is ₹5.9L on-road, not the ₹20L the bank offers. Check yours:
- Where the users are: r/CarsIndia, r/IndiaInvestments, Team-BHP "which car for my budget" threads, first-job WhatsApp groups.
- Search phrases: how much car can I afford India, car budget calculator salary, 20/4/10 rule calculator, car affordability calculator.

## Money check
- Who could pay: banks and NBFCs for loan leads; dealers for showroom visits; insurers for quotes.
- Models, ranked: 1) "Get loan offers" lead at the result (₹300–800 a lead); 2) insurance quote referrals; 3) dealer test-drive bookings for the listed cars.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 200 loan leads a month at ₹500. Needs search traffic; test the tap rate on a "Get loan offers" button first.

## Next
- Count taps on a "Get loan offers" button.
- City switch for on-road and fuel prices.
- Used cars and resale value.
- Fuel prices by state, so the running costs match the buyer's city.

## Changelog
- 2026-12-15: v1 shipped.
- 2026-12-18: v2. Every car on sale to private buyers: 288 models, 2,103 versions (was 16 models), from the all-India catalogue; strong hybrids as a fuel; real-world mileage figures not cut twice; versions with no published mileage priced at the typical cost a km for their fuel and price. Highest price found by bisection; "nothing fits" names the cause; the near list separates over-budget from over-the-bank-limit; a saved 0% rate stays 0%; Show all. Loan-rate note aligned with Loan Check (8.00 to 8.85%). Goods vans (Eeco Cargo) left out. QA 16/16.
