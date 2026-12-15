# Forge workspace

This repo is the Forge workspace: raw ideas in, live micro-SaaS tools out.

- The forge skill is in `.claude/skills/forge/`. Use it for any raw idea or problem, for "forge my next idea", and for "update <tool>".
- Each tool lives in `tools/<slug>/`. `hq/` mirrors the private "Forge HQ" artifact (`registry.json`, `briefs/`); keep the two in step.
- After changing anything in `.claude/skills/forge/`, run `scripts/package-skill.sh` so `dist/forge.skill` matches.
- QA screenshots and reports (`qa/*.png`, `qa/report.json`) and raw downloads (`raw/`) are not committed.
