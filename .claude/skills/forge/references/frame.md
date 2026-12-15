# Frame and Filter

1. Extract
2. Problem card
3. Filter: scores and verdict
4. Reshape moves
5. Worked example: the right car variant

## 1 Extract

Read the raw input twice, then pull out six things in the user's own world:

- **Who**: one specific person in one specific situation, not a market. "First-time buyer who has already shortlisted the Creta", not "car buyers".
- **Moment**: when the problem bites. Tools get opened at moments: in the showroom, before signing, at month end.
- **Decision or job**: the question they need answered, or the thing they need done. If you can't phrase it as a question, it may be content or a service, not a tool.
- **Cost**: what the problem costs in money, time, risk or embarrassment. Put a number on it only if you honestly can.
- **Today's workaround**: brochure PDFs, YouTube explainers, a dealer, a spreadsheet, a WhatsApp group, an uncle.
- **Why the workaround fails**: scattered, biased, slow, generic, out of date, or it lists without deciding.

Fill gaps with the most likely answer and mark it as assumed.

## 2 Problem card

Problem statement, in one or two sentences:

> **[Who]** needs to **[decide or do X]** when **[moment]**, but **[why it's hard today]**, so they **[cost]**.

Promise, in one testable sentence:

> In under **[N] seconds**, **[who]** gets **[specific output]** from **[three inputs or fewer]**.

The card:

```
PROBLEM  …
PROMISE  …
USER     …            MOMENT  …
TODAY    …  (fails because …)
ASSUMED  …
```

The bar: a stranger could read the card and sketch the tool. If the promise needs "and" twice, it is two tools; build the first and list the second under Next.

## 3 Filter

Score each dimension from 1 to 5:

| Dimension | 1 | 3 | 5 |
|---|---|---|---|
| Pain | mild annoyance | costs time or some money | costs real money, safety or a big decision |
| Reach | a niche of a niche | a sizeable group, now and then | millions, or everyone who buys X |
| Decision clarity | a vague wish ("be healthier") | a question with fuzzy answers | a concrete question with a checkable answer |
| Data | private, paid or unavailable | public but scattered; real work | public, structured, stable |
| Buildability | needs accounts, payments or live integrations | one page with real effort | one page, clear logic |
| Money | nobody would pay or sponsor | indirect (ads, affiliate) | a clear payer (user, dealer, brand, employer) |

Verdict:

- **BUILD** when decision ≥ 4, data ≥ 3, buildability ≥ 3 and the total is 20 or more.
- **RESHAPE** when the pain is real but a gate fails. Apply one move from section 4, re-score, and build the reshaped version. Say what changed in one line.
- **KILL** only when no reshape passes the gates, or the idea is harmful, deceptive or illegal, or needs data that can't be had lawfully. Give the reason in one line and offer the two nearest buildable ideas. This is the one point where Forge stops and lets the user choose.

Money is not a gate. A free tool that people use can be the hook for something paid later. The score shapes the money check in Ship.

Be honest with the scores. A 5 everywhere means you didn't look. The point of the filter is to cut noise: a weak idea built fast is still noise.

## 4 Reshape moves

- **Narrow the user**: one segment, one city, one model, one exam.
- **Narrow the decision**: from "plan my finances" to "how much SIP do I need for this goal".
- **Swap the archetype**: a tracker that needs accounts becomes a calculator that needs none.
- **Bring your own data**: the user types or pastes their numbers instead of the tool fetching them.
- **Top N first**: start with the three items most people ask about, and add more in later runs.
- **Turn advice into rules**: a checklist or checker with sources, instead of open-ended guidance.

## 5 Worked example: the right car variant

Raw input: "finding the right variant of the car"

```
PROBLEM  Indian car buyers who have picked a model can't tell which of its
         20 to 40 variants gives them their must-have features at the lowest
         price, so they overpay for kit they don't use or miss something
         they wanted.
PROMISE  In under 30 seconds, a buyer gets the cheapest variant with all their
         must-haves, what they skip, and the one step up worth paying for,
         from fuel and gearbox, budget and a few feature taps.
USER     Buyer with one model shortlisted   MOMENT  before booking, comparing
         variants on a phone or in the showroom
TODAY    Brochure tables, aggregator variant lists, YouTube explainers, the
         dealer (fails because they list everything, don't start from the
         buyer's needs, and a dealer gains from an upsell)
ASSUMED  India, ex-showroom prices, one model per tool to start (the most
         confusing best-seller), petrol and diesel, manual and automatic
```

Filter: pain 4 (₹1–4 lakh at stake), reach 5 (every buyer of a multi-variant model), decision 5 (cheapest variant that meets a set is checkable), data 3 (public but scattered; needs care), build 4 (filter, rank and explain on one page), money 3 (dealer leads, insurance and loan referrals later). Total 24. BUILD, scoped to one model first: the Hyundai Creta, 7 trims and 38 variants.
