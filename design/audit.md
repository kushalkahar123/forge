# UX audit: Forge tools, 16 Dec 2026

What the ten tools and Forge HQ looked like before the redesign, checked against the
most-used UI/UX skills on GitHub. Screenshots were taken at 390 × 844 (phone) and
1280 × 900 (desktop), light theme.

## Skills used

| Skill | Repo | What it contributed |
|---|---|---|
| frontend-design | anthropics/skills | Spend boldness in one place; cut template tells (eyebrows, middots, card kits); copy in plain verbs |
| UI UX Pro Max | nextlevelbuilder/ui-ux-pro-max-skill | 141-rule checklist: 44 px targets, press feedback within 100 ms, exit faster than enter, Liquid Glass only on chrome |
| Taste | Leonxlnx/taste-skill | One system: one button pair, one card style, one radius scale, one link look |
| Impeccable | pbakaus/impeccable | Operate mode: earned familiarity, one family, restrained colour, every control state; refuse accent bars, nested cards, glyph icons |
| apple-design, emil-design-eng | emilkowalski/skills | Springs, interruptible motion, press scale 0.97, sheets with velocity dismissal, translucent chrome, size-specific tracking |
| web-design-guidelines | vercel-labs/agent-skills | touch-action, tabular numbers, aria-live, theme-color, reduced motion, "…" not "..." |
| Apple HIG skills | raintree-technology/apple-hig-skills | Content over chrome, system colours, progressive disclosure, minimal modality |

## What was wrong

1. **Ten tools, ten brands.** Each tool has its own header colour and typeface (Barlow, IBM Plex,
   a serif in two of them). Nothing says these come from one maker; nothing links one tool to the next.
2. **Cause and effect are split on a phone.** The answer sits above a long form (or below it).
   Change the fuel or budget and the answer changes off screen. The old fixed "View ↑" bar only
   pointed back up.
3. **The answer is a paragraph.** Verdicts carry 40 to 60 words of run-on text ("You skip: 360°
   camera, level-2 ADAS, ventilated front seats … and 9 more"). The key number competes with prose.
4. **Web-form controls.** Pills for everything, native number boxes, a bare range input. No sliding
   segmented control, no stepper, no sheet. Values snap without transition.
5. **No feedback.** No press states beyond colour, no motion when a result changes, no confirmation
   when "Copy summary" works beyond a text swap.
6. **Template tells.** Coloured bars down the side of cards, cards inside cards, identical stat
   tiles, ★★★★★ glyphs as icons, "Example: …" lines repeated in two places.
7. **Trust buried.** Sources and "How it works" are full sections the user has to scroll past;
   the as-of date is in small grey text far from the price it qualifies.
8. **Chrome without purpose.** A coloured header bar restates the title and promise, then an H1
   restates it again.

## What changes, whatever the direction

- One family: one type system (SF Pro on Apple devices, Inter elsewhere), one set of controls,
  one radius scale, one motion system, a tint colour per tool.
- The answer leads and stays in view while inputs change: a sticky pane on desktop, a floating
  result on a phone that updates in place.
- Verdict, then three facts; the rest one tap deeper (sheets and disclosure rows).
- Controls that feel native: sliding segmented controls, a slider with its value, checkmark lists.
- Motion that answers the user: press scale, numbers that roll when they change, sheets that
  follow the finger and spring back. All of it off under reduced motion.
- Sources as numbered footnotes beside the figures they qualify.
