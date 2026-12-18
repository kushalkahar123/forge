# Forge workspace

This repo is the Forge workspace: raw ideas in, live micro-SaaS tools out.

- The forge skill is in `.claude/skills/forge/`. Use it for any raw idea or problem, for "forge my next idea", and for "update <tool>".
- Each tool lives in `tools/<slug>/`. `hq/` mirrors the private "Forge HQ" artifact (`registry.json`, `briefs/`); keep the two in step, and copy each `tools/<slug>/brief.md` to `hq/briefs/<slug>.md`.
- `catalogue/india.json` lists every car model and version on sale in India; Car Budget, EV Fit, Fuel Payback, Safe Pick and Right Variant build from it (`catalogue/README.md`).
- The shared kit blocks in each tool page (`kit:css`, `kit:more`, `kit:js`) are written by `scripts/kit.py` from `hq/registry.json`: edit them there, run it, and check with `python3 scripts/kit.py --check`.
- After changing anything in `.claude/skills/forge/`, run `scripts/package-skill.sh` so `dist/forge.skill` matches.
- QA screenshots and reports (`qa/*.png`, `qa/report.json`) and raw downloads (`raw/`) are not committed.
