# Loan Check: Forge brief

Status: Live · Link: https://claude.ai/artifact/Fb9bYSANhZEa9MWGD2VPLT · Artifact: 762486d0-5533-4579-9a9c-5655bb2c90b0
Built: 2026-12-15 · Updated: 2026-12-18 · Data as of: 2026-12-09 (lender rates), checked 2026-12-18

## Raw idea
> Is this car loan a good deal? (flat-rate quotes, fees, true yearly rate, against bank rates) (queued in hq/loop.md)

## Problem card
```
PROBLEM  Car buyers in India are offered dealer or in-house finance quoted as a low "flat" rate or "0%", with processing fees, advance EMIs and a lost cash discount on the side, and can't tell what it really costs a year or whether a bank loan is cheaper.
PROMISE  Enter the loan, tenure, quoted rate and how it's charged, plus the fees; see the true yearly rate, what it costs against a bank loan, and the EMI to ask for.
USER     A car buyer in India holding a finance offer.      MOMENT  Between the finance offer and signing the loan papers.
TODAY    Comparing the quoted rate with a bank's, or an EMI calculator  (fails because a flat rate looks about half its true cost, and calculators ignore fees, advance EMIs and a lost discount).
ASSUMED  The bank loan is on monthly reducing balance; fees and advance EMIs are paid at the start; a discount given up counts as a cost at the start.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 4 | 5 | 4 | 5 | 4 | 26/30 | BUILD |

Flat-rate quotes and "0% finance" are still how dealers sell car loans, and a "7% flat" over 5 years is about 12.5% a year before fees. The maths is exact and needs no scraped data; only the bank benchmark needs sources, and the user picks it.

## Blueprint
- Question: What does this car loan really cost a year, and is a bank loan cheaper?
- Archetype: Calculator (turns an offer into one true rate, with a verdict against a benchmark)
- Personas (become the QA scenarios):
  1. ₹8 lakh over 5 years at 7% flat with ₹5,000 fees: really 12.8% a year; EMI ₹18,000; ₹83,600 more than a bank loan at 9%; ask for an EMI of ₹16,600 or less.
  2. Reducing 9.5% with ₹10,000 fees: 10.0%; ₹16,700 more.
  3. 0% over 3 years on ₹5 lakh that costs a ₹40,000 cash discount and ₹2,000 fees: 5.8%; ₹35,400 less than the bank, a good offer.
  4. Two advance EMIs on the 7% flat loan: 13.8%.
  5. A quoted EMI of ₹19,000 on 7% flat: it works out to 8.5% flat; 15.2% a year.
  6. Bank at 8% over 7 years.
  7. 9% reducing with the bank's fee: about the same as the bank.
  8. No loan amount; fees bigger than the loan.
- Inputs: loan amount, tenure (1 to 8 years), rate quoted, flat or reducing, EMI on the quote (optional), fees, advance EMIs (0 to 3), discount given up; the bank loan to compare with: a lender's published starting rate (10 lenders) or any rate from 5 to 20%, and bank fees.
- Logic: flat EMI = (loan + loan × rate × years) / months; reducing EMI by the standard formula; a quoted EMI replaces the computed one. True yearly rate = 12 × the monthly rate at which the EMIs still to pay are worth what you actually get (loan − fees − discount given up − advance EMIs), found by bisection, the way a Key Facts Statement's APR is worked out. Verdict by the true yearly rates: what this offer costs in today's money at the bank loan's true rate, less the loan; within the larger of ₹1,000 or 0.2% of the loan it is "about the same". The rupee gap shown is the gap in total paid when it agrees with the verdict; when timing turns it round (more paid upfront, less later), the page says so and gives the gap in today's money. EMI to ask for = the EMI at which this offer's true yearly rate equals the bank loan's: (loan − fees − discount given up) / (annuity at the bank's true monthly rate over the EMIs still to pay + advance EMIs). A quoted EMI is flagged when its rate is more than 0.25 points off the quoted rate; one whose EMIs add up to less than the money you get is refused.
- Output: the true yearly rate, why, EMI / interest and fees / against-the-bank tiles, the EMI to ask for, a side-by-side table with the bank, a flat-to-true table for the tenure, and tips (Key Facts Statement, prepayment charges, bank fees).
- Aha: "7% flat" is about 12.5% a year; "0% finance" that costs the cash discount is a loan at about 6%.
- MVP: Not now: floating rates, balloon and step-up loans, insurance bundled into the loan, prepayment scenarios, NBFC and used-car loan rates (rarely published).
- Trust: the method is shown; the bank rate is the user's pick or a lender's sourced starting rate, with the source beside it; totals labelled as ignoring timing, the verdict accounts for it.
- Share: "The dealer's 7% is really 12.8% a year" is a sentence people forward.
- Money hook: bank loan leads when the offer costs more.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| RBI, Key Facts Statement for loans and advances (circular of 15 Apr 2024) | APR and repayment schedule must be shown before signing, from 1 Oct 2024 | 2024-04-15 |
| Vinod Kothari Consultants, RBI mandates KFS for retail and MSME loans | second source: KFS covers car loans; APR includes all charges | 2024-04 |
| RBI, monetary policy statement | repo rate raised to 6.00% | 2026-12-04 |
| Moneylife, RBI raises repo rate by 50 bps to 6% | second source for the repo rate | 2026-12-04 |
| Upstox, lowest car loan rates in December 2026 | ten banks' starting rates on 4 Dec, before they passed on the repo rise | 2026-12-04 |
| Goodreturns, car loan interest rates Dec 2026 (Paisabazaar's table) | starting rates and processing fees after the rise | 2026-12-09 |
| Zee Business, car loan interest rates December 2026 | second source: public-sector starting rates and fees | 2026-12-09 |
| CarWale, car loans | new-car loans from 8%, on monthly reducing balance | 2026-12-15 |
| HDFC Bank, car loan fees and charges | processing fee 0.5%, ₹3,500 to ₹8,000 | 2026-09 |
| ICICI Bank, car loan service charges | processing fee up to ₹8,500; foreclosure 2% between 13 and 24 months | 2026-12-15 |
| Business Standard, two rates for loan against same car? | dealers quote flat rates; banks reducing | 2014-06-30 |
| Kotak Mahindra Bank, flat rate vs reducing balance | second source: how flat-rate interest is charged | undated |

Conflicts and how they were resolved:
- Bank starting rates moved after the 4 December repo rise. Upstox's table (4 Dec) and Paisabazaar's (9 Dec, reported by Goodreturns and Zee Business) agree on HDFC Bank and ICICI Bank (8.40%, fixed) and Axis Bank (8.85%); the public-sector banks' floating rates are exactly 0.50 points higher on 9 Dec (UCO and Bank of Maharashtra 7.70% to 8.20%, Indian Bank 7.75% to 8.25%, Bank of Baroda 7.85% to 8.35%), which is the rise passed on. The lender list uses the 9 Dec rates. SBI conflicts: 8.45% (Paisabazaar, 9 Dec) or 8.55% (Upstox, 4 Dec, fixed); the tool uses 8.55% and shows both. Canara Bank, Union Bank of India, Punjab National Bank and Bank of India raised their repo-linked rates by 0.50 points on 4 and 5 December, but no new car-loan rate was published by 9 Dec, so they are left out rather than guessed. Starting rates go to the best credit scores, so the default stays a rate the user picks (9%).
- Processing fees, plus GST: none at Bank of Maharashtra and Indian Bank (and Central Bank of India until 31 Dec), ₹2,500 at IDBI Bank, 0.5% up to ₹5,000 at UCO Bank (Paisabazaar via Goodreturns and Zee Business); 0.5%, ₹3,500 to ₹8,000 at HDFC Bank and up to ₹8,500 at ICICI Bank (their own pages); up to 2% at Axis Bank. The default ₹5,000 stays editable. The earlier SBI fee figure had no source on file and is dropped.
- CarDekho's loan pages carry no rates in the page and its loan site was blocked here, so no CarDekho figure is used.

Refresh: edit `data/loan.json` (lenders with their starting rate, the rate used and sources; bank and fee notes; repo rate; sources) and inline it with `inline_data.py`. Nothing is scraped; the maths needs no data.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 19/19 passed
Notes: the verdict now goes by the true yearly rates (a 0% offer that costs a ₹65,000 discount was "₹10,400 less: a good offer" by totals; it is 9.6% against the bank's 9.7%, about the same); "An 8% flat rate" (was "A 8%"); an EMI that repays less than the loan is refused; v1's saved inputs still load.

## Launch kit
- Name and tagline: Loan Check: what your car loan really costs.
- One line: Enter the dealer's loan offer; see the true yearly rate, fees and all, and whether a bank loan is cheaper.
- WhatsApp: Dealer offering car finance at "7%"? If it's flat, it's really about 12.5% a year, more with fees. This shows the true rate and the EMI to ask for:
- LinkedIn: Car finance in India is still sold on flat rates that look about half their real cost. I built a free checker that turns any offer, fees, advance EMIs and lost discounts included, into a true yearly rate and compares it with a bank loan.
- X: "7% flat" on a 5-year car loan = 12.5% a year. "0% finance" that costs you the cash discount ≈ 6%. Check your offer:
- Where the users are: r/CarsIndia, r/IndiaInvestments, Team-BHP finance threads, first-car WhatsApp groups.
- Search phrases: flat rate vs reducing rate car loan, car loan APR calculator India, 0% car finance catch, advance EMI meaning, car loan processing fee.

## Money check
- Who could pay: banks and NBFCs for car-loan leads; loan aggregators.
- Models, ranked: 1) "Get a bank offer" button when the offer costs more (a referral per funded loan); 2) credit-score check referral; 3) sponsored lender rates, clearly labelled.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 100 funded loans a month at ₹1,000 a referral (an assumed rate to test).

## Next
- Count taps on "Get a bank offer" when the dealer's loan costs more.
- Prepayment: what closing at 2 or 3 years costs with each lender's foreclosure charge.
- Insurance or extended warranty bundled into the loan.
- Floating-rate, balloon and step-up loans.

## Changelog
- 2026-12-15: v1 shipped.
- 2026-12-18: verdict and "EMI to ask for" by true yearly rate; any bank rate (5 to 20%) or one of 10 lenders' published December starting rates; tenure 1 to 8 years; EMI guard; rates updated for the 4 Dec repo rise. QA 19/19.
