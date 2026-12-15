# Design: the blueprint

1. Pick the archetype
2. Fill the blueprint
3. Interaction patterns
4. Capabilities: only when the tool needs them

## 1 Pick the archetype from the user's question

| The user asks | Archetype | Core interaction | Examples |
|---|---|---|---|
| "Which one fits me?" | Finder | constraints and preferences → ranked picks with reasons | right car variant, phone under ₹20k, term plan |
| "A or B?" | Comparator | pick two or three → differences highlighted, verdict per need | variant vs variant, EV vs petrol |
| "How much? How long?" | Calculator | inputs → a number, its breakdown, what-ifs | on-road price, EMI, SIP, fuel cost |
| "Am I OK? Am I eligible?" | Checker | answers → verdict, reasons, fixes | loan eligibility, passport documents |
| "What should I do, and when?" | Planner | goal and constraints → schedule or checklist | service schedule, exam plan |
| "What's out there?" | Explorer | search and filters over a catalogue | schemes, colleges, lost nameplates |
| "Keep track of it" | Tracker | entries → totals and trends (needs saved data) | fuel log, habit |
| "Write it for me" | Generator | inputs → a draft (asks Claude) | listing text, complaint letter |
| "What does this mean?" | Decoder | paste a code or label → plain meaning | tyre size, VIN, payslip line |

Good tools are usually one primary archetype plus one secondary. Finder plus Comparator is common.

## 2 Blueprint

Fill every line. An empty line means the design isn't done.

- **Question**: the one question the tool answers, in the user's words.
- **Archetype**: primary, plus a secondary if needed.
- **Personas**: three realistic users, each with inputs and the answer they should get. These become the QA scenarios.
- **Inputs**: seven or fewer, each with a sensible default. The three that decide most of the answer sit on top; the rest go under "More".
- **Logic**: rules or a formula a person could check by hand. Separate hard filters from soft preferences. State tie-breaks, and what happens when nothing matches. The empty state is a design surface: show the nearest miss and what to relax.
- **Output**: the answer card. Verdict first, then why, then trade-offs, then alternatives.
- **Aha**: the one line that makes people say "oh, nice", for example "₹3.1 lakh less than the top variant, and you only skip the 360° camera and ADAS".
- **MVP**: five features or fewer. **Not now**: what you deliberately left out.
- **Data**: entities, fields, sources, how often it changes.
- **Trust**: sources and as-of date visible next to the numbers; the method in three lines; a disclaimer where money, health or law is involved; independence from brands stated.
- **Share**: what someone would screenshot or send. Offer a "Copy summary" button.
- **Money hook**: where revenue could attach later (lead form, affiliate link, sponsor slot, premium report). Don't build it in v1 unless asked.

## 3 Interaction patterns that work

- Chips for multi-select must-haves; segmented controls for two to four options; a range slider only when the number shows beside it. Avoid dropdown chains.
- Results update live on every change. No Submit button unless the computation is slow.
- On a phone, the answer sits right under the first inputs and stays in view while inputs change. Don't push it below a long form.
- Every result has a "Why this?" disclosure.
- Show a comparison or a sequence as bars or steps, not as prose or a big table.
- Remember the last inputs in localStorage as a convenience, wrapped in try/catch; the tool must work without it.
- Use hash routes only for real views (`#compare`), never for state.

## 4 Capabilities: only when the tool needs them

The core must work for an anonymous visitor on a phone with no capabilities at all. Capabilities are extras that switch on when they're available (`claude.use()` resolves to null otherwise).

| Need | Capability | Note |
|---|---|---|
| The tool owns its header (always, for tools) | `ui: {claims: "all"}` | Use `<claude-header>` as the header; Share, Comment and People join it |
| Saved data across devices, or shared rows | `db` | Signed-in claude.ai viewers only; public visitors get null |
| Ask Claude (Generator, Decoder, natural-language input) | `sample` | Needs a signed-in viewer and their consent; always keep a non-AI path; `webSearch` only for answers that need fresh facts |
| Voice input | `dictation` | |
| A file for the user to download | `downloads` | The frame blocks normal downloads |
| Install as a desktop app | `desktop` | |

Call `describe_capabilities` with the capability name before writing code that uses it; the API changes. A new page declares capabilities after its first publish.
