# Loan Check: Forge brief

Status: Live · Link: https://claude.ai/artifact/Fb9bYSANhZEa9MWGD2VPLT · Artifact: 762486d0-5533-4579-9a9c-5655bb2c90b0
Built: 2026-12-15 · Updated: 2026-12-15 · Data as of: 2026-12-15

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
- Inputs: loan amount, tenure (3 to 7 years), rate quoted, flat or reducing, EMI on the quote (optional), fees, advance EMIs (0 to 3), discount given up; bank rate (8 to 10%) and bank fees.
- Logic: flat EMI = (loan + loan × rate × years) / months; reducing EMI by the standard formula; a quoted EMI replaces the computed one. True yearly rate = 12 × the monthly rate at which the EMIs still to pay are worth what you actually get (loan − fees − discount given up − advance EMIs), found by bisection, the way a Key Facts Statement's APR is worked out. Verdict on total paid against the bank, "about the same" within the larger of ₹1,000 or 0.2% of the loan. EMI to ask for = (bank total − fees − discount given up) / months. A quoted EMI is flagged when its rate is more than 0.25 points off the quoted rate.
- Output: the true yearly rate, why, EMI / interest and fees / against-the-bank tiles, the EMI to ask for, a side-by-side table with the bank, a flat-to-true table for the tenure, and tips (Key Facts Statement, prepayment charges, bank fees).
- Aha: "7% flat" is about 12.5% a year; "0% finance" that costs the cash discount is a loan at about 6%.
- MVP: Not now: floating rates, balloon and step-up loans, insurance bundled into the loan, prepayment scenarios, lender-by-lender rate lists.
- Trust: the method is shown; the bank rate is the user's pick, with sourced ranges beside it; totals labelled as ignoring timing.
- Share: "The dealer's 7% is really 12.8% a year" is a sentence people forward.
- Money hook: bank loan leads when the offer costs more.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| RBI, Key Facts Statement for loans and advances (circular of 15 Apr 2024) | APR and repayment schedule must be shown before signing, from 1 Oct 2024 | 2024-04-15 |
| Vinod Kothari Consultants, RBI mandates KFS for retail and MSME loans | second source: KFS covers car loans; APR includes all charges | 2024-04 |
| RBI, monetary policy statement | repo rate raised to 6.00% | 2026-12-04 |
| Moneylife, RBI raises repo rate by 50 bps to 6% | second source for the repo rate | 2026-12-04 |
| Upstox, lowest car loan rates in December 2026 | bank starting rates after the hike | 2026-12 |
| Daily Financial, lowest car loan rates in December 2026 | second source: public banks from 7.70% | 2026-12 |
| CarWale, car loans | new-car loans from 8%, on monthly reducing balance | 2026-12-15 |
| HDFC Bank, car loan fees and charges | processing fee 0.5%, ₹3,500 to ₹8,000 | 2026-09 |
| ICICI Bank, car loan service charges | processing fee up to ₹8,500; foreclosure 2% between 13 and 24 months | 2026-12-15 |
| Business Standard, two rates for loan against same car? | dealers quote flat rates; banks reducing | 2014-06-30 |
| Kotak Mahindra Bank, flat rate vs reducing balance | second source: how flat-rate interest is charged | undated |

Conflicts and how they were resolved:
- Bank starting rates: Upstox and Daily Financial put public-sector banks at about 7.7% and the big private banks at 8.4–8.9% after the 4 December hike; CarWale says 8% onwards. Starting rates go to the best credit scores, so the tool doesn't pick one: the user picks 8 to 10%, default 9%, with the sourced range beside it.
- Bank processing fees run from about ₹750 (SBI, as reported) to 0.5% of the loan (₹3,500 to ₹8,500 at HDFC Bank and ICICI Bank). The default ₹5,000 sits in the middle and is editable.
- CarDekho's loan pages carry no rates in the page and its loan site was blocked here, so no CarDekho figure is used.

Refresh: edit `data/loan.json` (bank note, repo rate, fees, sources) and inline it with `inline_data.py`. Nothing is scraped; the maths needs no data.

## QA
2026-12-15 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 9/9 passed
Notes: on phones the rate and flat/reducing sit on one row (label shortened to "Rate quoted"); the ask reads "with the same fees and terms"; advance EMIs and a lost discount on a flat loan add "pushes it higher still".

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
