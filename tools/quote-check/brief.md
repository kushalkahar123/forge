# Quote Check: Forge brief

Status: Live · Link: https://claude.ai/artifact/7nPTyWoKp4o9omrStDGLLL · Artifact: 36ed256d-a9b2-43b4-8066-094e1759c8c5
Built: 2026-12-15 · Updated: 2026-12-18 · Data as of: 2026-12-16

## Raw idea
> Is my dealer's on-road price quote fair? (queued in hq/loop.md)

## Problem card
```
PROBLEM  New-car buyers in India get an on-road quote that bundles road tax, insurance, TCS and a string of dealer charges, and can't tell which lines are set by law, which are padded, which aren't allowed and which they can refuse.
PROMISE  Pick the car and your state and type in each line of the quote; see which lines to push back on and by how much, which are optional, a fair on-road price, and a message to send the dealer.
USER     A car buyer in India holding a dealer's quote.      MOMENT  Between the quote and paying the booking amount.
TODAY    Asking friends or forums, or comparing with the on-road price on CarDekho or CarWale  (fails because those sites leave out dealer charges and don't say which lines are padded, and forums disagree).
ASSUMED  Road tax: the higher of CarDekho's and CarWale's figures for the state is fair; insurance: 25% above a standard policy covers add-ons; one city stands for each state.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 5 | 4 | 4 | 4 | 4 | 25/30 | BUILD |

Every new-car buyer gets an on-road quote, and padding (handling charges, inflated insurance, bundled accessories) commonly adds ₹20,000 to ₹80,000. The two price sites publish the road tax and insurance they assume for every car in every city, so each line can be checked against two sources.

## Blueprint
- Question: Which lines of my dealer's quote are fair, and what should I push back on?
- Archetype: Checker (line-by-line audit with a verdict per line)
- Personas (become the QA scenarios):
  1. Hyundai Creta EX (O), ₹13.19 lakh ex-showroom, in Maharashtra, padded quote: push back on ₹32,200 (₹15,500 of dealer charges, road tax ₹8,900 above both sites, insurance ₹7,800 above a policy with add-ons); ₹52,200 optional; fair ₹15.61 lakh.
  2. A clean ₹8 lakh quote in Karnataka: looks fair.
  3. TCS charged on a ₹9.5 lakh car: ₹9,500 not due.
  4. A ₹40,000 discount takes a ₹10.3 lakh car's invoice under ₹10 lakh: no TCS if it's on the invoice.
  5. Electric car in Delhi: road tax ₹4,600–₹13,500; the two sites disagree, ask which rate.
  6. Lakshadweep, where neither site has figures: road tax not checked, the rest still is. Chandigarh, with one site's figures: the tool asks rather than cuts.
  9. Picking a car fills the price, fuel and engine and checks the ex-showroom line against CarDekho's listed New Delhi price (₹30,800 above is flagged; far below asks to check the version).
  7. Over 1,500 cc with a ₹2,000 FASTag and ₹3,500 loan charge.
  8. Buying insurance yourself: the third-party part alone costs ₹12,555.
- Inputs: the car (288 models, 2,103 versions, optional), state (all 36 states and union territories), fuel, engine size, and 12 quote lines (ex-showroom, TCS, RTO, insurance, handling, other dealer charges, FASTag, hypothecation, accessories, extended warranty, packages, discount).
- Logic: the ex-showroom line is checked against the listed New Delhi price of the version picked. RTO range from each site's band fit (rate × price + fee) for the state and fuel; flagged when above the higher by more than ₹2,000 or 0.5%; with one site's figures, "Check" rather than a cut; with none, not checked. TCS 1% above ₹10 lakh. Insurance range = third-party (IRDAI, by engine size; electric cars by motor kW) + own damage at each site's rate for the price class (3.45–3.87% of ex-showroom); flagged above 125% of the higher. Handling and other charges count in full. FASTag above ₹1,000 and loan charge above ₹2,000 flagged against ₹800 and ₹1,500. Accessories, warranty and packs are optional.
- Output: verdict and amount to push back on, quoted / push back / optional tiles, a fair on-road price, a verdict tag per line with what it should be, a message to the dealer, the insurance breakdown, and the state's road-tax table from both sites.
- Aha: the two price sites' own figures become a yardstick for the dealer's RTO and insurance lines; TCS comes back; a discount on the invoice can remove TCS.
- MVP: one city per state, every state · Not now: district-level tax, hybrid tax breaks, BH-series registration, company registration.
- Trust: every "should be" names its source; ranges where the sites disagree; single-source figures (online insurance) labelled.
- Share: "My dealer added ₹33,000 that shouldn't be there" with the copyable message.
- Money hook: insurance comparison leads; dealer-quote audit for car-buying communities.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| CarDekho on-road prices, 18 models from ₹3.7 lakh to ₹1.13 crore, one city in each of 34 states and union territories | road tax and registration, insurance, TCS | 2026-12-16 |
| CarWale on-road prices, the same models in 32 states and union territories | road tax and registration, insurance, TCS, FASTag, loan charge, optional packs, online insurance quotes (Policybazaar) | 2026-12-16 |
| CarDekho, ex-showroom prices of every version (Right Variant's data) | the listed New Delhi price, fuel and engine size of the car picked | 2026-12-16 |
| Autocar India, car prices: breaking down the numbers | handling charges, TCS, inflated road tax, optional extras | 2018-07-14 |
| Car Blog India (Delhi transport department) and Rushlane (consumer court) | handling charges: second sources | undated |
| Autocar India, can dealers force you to buy insurance from them? | any insurer; delivery can't be refused | 2026-08-24 |
| CarDekho, freedom of insurance (IRDAI circular of 31 Aug 2017) | second source on insurer choice | 2017-09-15 |
| HDFC ERGO, third-party premium | 3-year third-party ₹6,521 / ₹10,640 / ₹24,596 by engine size, and ₹5,543 / ₹9,044 / ₹20,907 for electric cars by motor kW, before GST | 2026 |
| Income Tax Department, TCS | 1% on cars over ₹10 lakh | 2026 |
| Autocar India, Maharashtra tax amendment | cross-check of 11/12/13% and 13/14/15% slabs | 2025 |

Conflicts and how they were resolved:
- The two sites' road-tax figures differ by state: close in Maharashtra, Kerala, MP and UP; CarWale higher in Telangana; CarDekho higher in Karnataka, Gujarat, Punjab and Rajasthan. The tool shows both as a range and flags only above the higher.
- CarWale's figures for Gujarat and Punjab vary between versions at the same price; its band fit clamps the fixed fee at ₹15,000. CarDekho's fit its own rows exactly (median error 0.00% of price; CarWale 0.07%).
- Electric cars: Gujarat's sites disagree (CarDekho charges 8.75–10%, CarWale about 1%); flagged in the line as "ask which rate". CarDekho had no EV pages for Maharashtra and Haryana, so those use CarWale alone.
- Online insurance quotes on CarWale are the same in every city and far below both sites' on-road figures, so they appear only as "from about", labelled one site's figure, never in the push-back total.
- Zero-dep prices on CarWale range from 1% to 7.6% of the price; the tool's 25% add-on allowance is a judgement, stated on the page.

Refresh: `python3 -I data/scrape_onroad.py <outdir>` (fetches both sites), then `python3 -I data/build_qc.py <outdir> data/quote.json` and inline with `inline_data.py`. `data/snapshot/` holds the 16 Dec 2026 scrape (15,743 rows); `build_qc.py data/snapshot data/quote.json` reproduces `quote.json` from it. The car list: `python3 -I data/build_cars.py ../right-variant/data/variants.json data/cars.json` after Right Variant's refresh; cars.json is fetched by the page, so publish it with index.html.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 18/18 passed
Notes: an RTO line far below both sites is flagged "Check" (road tax missing or moved); "an electric car"; "no discount" when there is none; the fair price adds "plus the insurance you buy" when insurance is 0.

## Launch kit
- Name and tagline: Quote Check: every line of your car quote, checked.
- One line: Type in your dealer's on-road quote; see what to push back on, what's optional, and a message to send them.
- WhatsApp: Got an on-road quote for a new car? Type it in line by line. It checks road tax against your state's rates, TCS, insurance and the usual dealer add-ons, and tells you what to push back on:
- LinkedIn: On-road quotes for new cars in India bundle road tax, insurance, TCS and dealer charges into one number. I built a free checker that tests each line against two price sites' figures for 16 states and writes the message to send the dealer.
- X: An example ₹16.45L on-road quote: ₹33,100 to push back on (handling charges, road tax above both price sites, padded insurance) and ₹52,200 of optional extras. Check yours line by line:
- Where the users are: r/CarsIndia, Team-BHP dealer-experience and on-road price threads, model owner WhatsApp groups.
- Search phrases: on road price breakup, handling charges car legal, is dealer insurance compulsory, TCS on car purchase, RTO charges calculator.

## Money check
- Who could pay: insurers and brokers (insurance is the line most often padded); car-buying services.
- Models, ranked: 1) insurance quote lead when the insurance line is flagged; 2) a paid "we negotiate for you" service; 3) accessory partners.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 400 insurance quote leads a month at ₹250 (an assumed rate to test).

## Next
- District-level road tax where a state's differs.
- Hybrid and BH-series registration rules.
- Count copies of the dealer message.

## Changelog
- 2026-12-15: v1 shipped. 16 states, 64 state-fuel road-tax tables from 4,612 on-road breakdowns.
- 2026-12-18: v2. All 36 states and union territories (34 with road-tax figures, 32 from both sites; was 16), from 18 models priced ₹3.7 lakh to ₹1.13 crore; a car picker over 288 models and 2,103 versions that fills the price, fuel and engine and checks the ex-showroom line against CarDekho's listed price; insurance rates by price class; electric third-party premium by motor kW; states with one site's figures asked to check rather than cut. Snapshot of the scrape kept in data/snapshot/. QA 18/18.
