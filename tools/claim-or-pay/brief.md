# Claim or Pay: Forge brief

Status: Live · Link: https://claude.ai/artifact/KKScTX5kHvPCq5F1dii7nj · Artifact: 9457aad3-182b-4dcd-8a88-0484ce42eeac
Built: 2026-12-15 · Updated: 2026-12-18 · Data as of: 2026-12-18

## Raw idea
> Should I claim insurance for this repair, or pay myself and keep my no-claim bonus? (queued in hq/loop.md)

## Problem card
```
PROBLEM  After a dent or a crack, car owners can't tell whether claiming costs them more than paying the garage, because the lost no-claim bonus shows up spread over five renewals.
PROMISE  Enter the garage's estimate and your policy basics; see what the insurer pays, the bonus you'd lose, and the bill above which a claim is worth it.
USER     A private car owner in India with a comprehensive policy.      MOMENT  At the workshop, holding the estimate.
TODAY    The advisor's or agent's gut call, or "always claim, that's what insurance is for"  (fails because nobody adds up depreciation, the deductible and five years of lost bonus).
ASSUMED  Standard IRDAI-style rules apply; the own-damage premium falls with insured value; one claim this year.
```

## Filter
| Pain | Reach | Decision | Data | Build | Money | Total | Verdict |
|---|---|---|---|---|---|---|---|
| 4 | 4 | 5 | 4 | 5 | 3 | 25/30 | BUILD |

A yes/no money decision people face often, with public rules and no data to scrape. Reshaped from "is it worth claiming" to "worth claiming above ₹X", so the answer survives a revised estimate.

## Blueprint
- Question: For this estimate, does claiming or paying leave me better off once the lost bonus is counted?
- Archetype: Calculator + Verdict
- Personas (become the QA scenarios):
  1. ₹23,000 bumper job, 4-year-old car, 45% bonus, ₹10,000 own-damage premium: pay yourself, saves ₹9,610; claim only above ₹37,500.
  2. ₹1.75 lakh metal repair on a 1-year-old car: claim; ₹1.40 lakh better off.
  3. Zero-dep plus bonus protector: claim; nothing to lose but the deductible.
  4. ₹800 scratch: the deductible swallows it; pay.
  5. Windscreen on an older SUV with a 50% bonus: pay; a claim costs ₹33,620 more.
  6. A second claim in the same policy year: claim; the bonus is already lost.
- Inputs: parts, paint and labour from the estimate; what the parts are made of; car's age; engine size (electric cars by motor kW); bonus now; net own-damage premium; zero-dep and bonus protector add-ons; an earlier claim this policy year; voluntary deductible.
- Logic: payout = bill − parts depreciation (plastic 50%, fibreglass 30%, glass 0, metal 0–50% by age; a mix taken as half metal, half plastic) − paint depreciation (50% of material, material = 25% of the paint bill) − deductible (₹1,000 up to 1,500 cc or 65 kW electric, ₹2,000 above); bonus loss = Σ renewals (premium before bonus × gap between the no-claim and claim ladders) × 1.18, premium projected with the IDV schedule to 5 years and 7% a year after; no loss with a protector or after an earlier claim this policy year; claim if payout − loss > max(₹1,000, 5% of the bill), pay if below minus that, else close call.
- Output: verdict, three tiles (insurer pays, bonus you'd lose, worth claiming above), a two-bar comparison (now vs later), the payout steps and the year-by-year bonus table.
- Aha: a small claim with a high bonus costs more than the repair; the break-even bill is usually far above what people guess.
- MVP: one claim, one year, a second claim in the same year · Not now: claim loading, the protector's or zero-dep's claim limits, consumables cover, insurer-specific schedules.
- Trust: every rule linked to two sources, the working shown line by line, "your policy wording decides".
- Share: "Claim only above ₹37,500" is a sentence people forward.
- Money hook: renewal comparison leads at the next policy date; zero-dep and protector add-on referrals.

## Data and sources
| Source | Used for | As of |
|---|---|---|
| Tata AIG; ACKO | bonus ladder 20/25/35/45/50%, reset after a claim, protector | 2026-12-15 |
| Tata AIG; HDFC ERGO | compulsory deductible ₹1,000 up to 1,500 cc, ₹2,000 above | 2026-12-15 |
| Magma General; ICICI Lombard (customer information sheets) | electric cars: ₹1,000 up to 65 kW, ₹2,000 above | 2026-12-18 |
| Shriram General; Zurich Kotak; Tata AIG; Digit | parts depreciation by material and age | 2026-12-15 |
| PayBima; CarWale | paint depreciation (50% of material, material 25% of bill; stricter 35% reading) | 2026-12-15 |
| Royal Sundaram; ICICI Lombard policy wording | IDV schedule for projecting the premium; after 5 years the IDV is agreed with the insurer | 2026-12-18 |
| Used Price (CarWale and CarDekho listings) | after 5 years: asking prices fall a median 7% a year (709 model-years), used for the IDV | 2026-12-18 |
| HDFC ERGO; ICICI Lombard | 18% GST on motor premiums, unchanged by the September 2025 GST reform | 2026-12-18 |
| HDFC ERGO; ICICI Lombard; Policybazaar | bonus protector covers up to 3 claims a year at some insurers, fewer at others; zero-dep often 2 | 2026-12-18 |

Conflicts and how they were resolved:
- Metal depreciation at 4–5 years: Tata AIG and Digit say 35%; Zurich Kotak says 40%. Used 35% (the standard schedule, two sources).
- Paint: some insurers treat material as up to 35% of the bill; used the common 25%, noted in sources.
- Bonus protector: wording varies (keep vs keep growing). Modelled as no loss and said so beside the table. Its claim limit varies (HDFC ERGO and ICICI Lombard: up to 3 a year; Digit: as the schedule says), so with an earlier claim it is taken to cover this one, and the note says to check.
- IDV after 5 years: the tariff leaves it to agreement. Used 7% a year, the median yearly fall in asking prices of 5- to 10-year-old cars in the Used Price listings (it was an unsourced 10% before).
- Electric cars: the deductible goes by motor power. Two insurer information sheets give ₹1,000 up to 65 kW and ₹2,000 above; neither says which side exactly 65 kW falls on.

Refresh: rules change rarely. Check the facts against two insurer pages every quarter and after any IRDAI motor circular or GST Council change; edit `data/rules.json`, then `python3 ../../.claude/skills/forge/scripts/inline_data.py index.html data/rules.json`.

## QA
2026-12-18 · phone, pane and desktop, light and dark · console errors: 0 · scenarios 16/16 passed
Notes: on phones the verdict sits above the form and a bar keeps it in view while editing; the bonus table stays a compact table at 390 px.

## Launch kit
- Name and tagline: Claim or Pay: is this repair worth an insurance claim?
- One line: Enter the garage's estimate; see what the insurer pays, the no-claim bonus you'd lose, and the bill above which a claim is worth it.
- WhatsApp: Before you claim that bumper: with a 45% no-claim bonus a ₹23,000 job costs you ₹9,600 more to claim than to pay. Check yours in 30 seconds:
- LinkedIn: Most people claim small repairs and quietly pay more over five renewals. I built a free calculator that shows the break-even bill for your policy, with the IRDAI rules linked.
- X: A ₹23k bumper claim with a 45% NCB costs you ₹33k. Paying costs ₹23k. The break-even is ₹37.5k. Check your own:
- Where the users are: Team-BHP insurance threads, r/CarsIndia, owner WhatsApp groups, service-centre waiting rooms.
- Search phrases: should I claim insurance for minor damage, NCB loss calculator, claim or pay car insurance India, is it worth claiming bumper.

## Money check
- Who could pay: insurers and brokers for renewal leads; garages for cash-repair bookings.
- Models, ranked: 1) "Compare renewal quotes" lead at the bonus table (₹200–500 a lead); 2) add-on referrals (zero-dep, protector); 3) a garage listing.
- Arithmetic: against a ₹1,00,000 a month yardstick, about 300 renewal leads a month at ₹350. Needs search traffic; test the tap rate first.

## Next
- Count taps on a "Compare renewal quotes" button.
- The protector's and zero-dep's own claim limits, as an input.
- Insurer-specific schedules where they differ (paint share, metal at 4–5 years).
- Hindi labels.

## Changelog
- 2026-12-15: v1 shipped.
- 2026-12-15: v1.1. Expand arrow on the deductible section.
- 2026-12-18: v2. Electric cars: the deductible goes by motor kW (₹1,000 up to 65 kW). A second claim in the same policy year costs no more bonus. Premium after 5 years now falls 7% a year (from the Used Price listings) instead of an unsourced 10%. "A mix" of parts says it is taken as half metal, half plastic; zero-dep wording fixed when the deductible swallows the bill. 20 sources. QA: 16 scenarios, all pass.
