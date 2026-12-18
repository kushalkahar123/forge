# catalogue/

Every car model on sale in India and every current version of it, built from CarDekho, with mileage gaps filled from CarWale and Autocar India. Car Budget, EV Fit, Fuel Payback, Safe Pick and Right Variant build their data from it; Quote Check's car picker builds from Right Variant's.

`india.json`: 303 models, 2,156 versions, as of 16 Dec 2026. The fields are described at the top of `build.py`.

## Rebuild

Run from the repo root. Downloads go under `raw/`, which isn't committed; run every script with `python3 -I`. Each fetch script skips pages already on disk, so a rerun resumes. Start from an empty `raw/cd`, `raw/cw` and `raw/ac` for a fresh month.

1. `python3 -I catalogue/fetch_brands.py raw/cd`: brand pages and `models.json`.
2. `python3 -I catalogue/fetch_models.py raw/cd`: one page per model.
3. `python3 -I catalogue/fetch_extra.py raw/cd`: models named only in the brand price tables.
4. `python3 -I catalogue/list_models.py raw/cd`: `current.json`, a check list of the models each brand prices now.
5. `python3 -I catalogue/fetch_specs.py raw/cd`: specs pages (size, seats, airbags).
6. `python3 -I catalogue/build.py raw/cd catalogue/india.json`: first pass.
7. `python3 -I catalogue/fetch_carwale.py raw/cw catalogue/india.json`, then `python3 -I catalogue/parse_carwale.py raw/cw`.
8. `python3 -I catalogue/fetch_autocar.py raw/ac catalogue/india.json raw/cw/parsed.json`.
9. `python3 -I catalogue/build.py raw/cd catalogue/india.json` again: it merges `raw/cw/parsed.json` and `raw/ac/parsed.json`.
10. Right Variant only: `python3 -I catalogue/fetch_variants.py catalogue/india.json raw/cd` (one page per version).
11. EV Fit only: `python3 -I catalogue/fetch_autocar_range.py raw/ac catalogue/india.json` (tested ranges to check against the figures typed into `build_ev.py`).

Then rebuild each tool's data:

```
python3 -I tools/fuel-payback/data/build_fuel.py catalogue/india.json tools/fuel-payback/data/fuel.json
python3 -I tools/car-budget/data/build_cars.py catalogue/india.json tools/fuel-payback/data/fuel.json tools/car-budget/data/cars.json
python3 -I tools/ev-fit/data/build_ev.py catalogue/india.json tools/ev-fit/data/ev.json
python3 -I tools/safe-pick/data/build_safe.py catalogue/india.json tools/safe-pick/data/safe.json
python3 -I tools/right-variant/data/build_variants.py catalogue/india.json raw/cd/variants tools/right-variant/data/variants.json
python3 -I tools/quote-check/data/build_cars.py tools/right-variant/data/variants.json tools/quote-check/data/cars.json
```

Inline the first four into their pages with `python3 .claude/skills/forge/scripts/inline_data.py tools/<slug>/index.html tools/<slug>/data/<file>.json`. Right Variant's `variants.json` and Quote Check's `cars.json` are fetched by the page, so publish them as files. Re-run each tool's QA (prices in the scenarios will move), then republish.

Crash-test ratings (Safe Pick) and real-world ranges (EV Fit) are typed into their build scripts from the sources named there, each checked against two sources; update them when Bharat NCAP or Autocar India publish new results.
