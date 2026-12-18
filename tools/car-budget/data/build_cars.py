"""Build cars.json for Car Budget from the all-India catalogue plus budgeting rules.

usage: python3 -I build_cars.py <catalogue/india.json> <fuel-payback/data/fuel.json> <out cars.json>

Every version on sale to private buyers with an on-road price (taxi and goods versions are left out). Mileage is the catalogue's figure; `src` says what kind:
claimed figures (v e m w a g f, and the EV's claimed range per kWh, 'c') get the real-world factor in the tool,
owner-reported ('u') and expert-tested ('x') figures are used as they are, and a version with no figure ('')
gets the typical figure of cars at its price, labelled as an estimate.
"""
import json
import sys

cat_path, fuel_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
cat = json.load(open(cat_path))
fp = json.load(open(fuel_path))
F = {k: i for i, k in enumerate(cat["meta"]["fields"])}
models = []
n = 0
for m in cat["models"]:
    vs = []
    for v in m["v"]:
        orp = v[F["orp"]]
        if not orp or v[F["fleet"]]:
            continue
        fuel = v[F["fuel"]]
        if fuel == "E":
            kwh, rng = v[F["kwh"]], v[F["range"]]
            eff, src = (round(rng / kwh, 2), "c") if kwh and rng else (None, "")
        else:
            eff, src = v[F["eff"]], v[F["eff_src"]] or ""
        vs.append([v[F["name"]], fuel, v[F["gear"]], orp, eff, src])
    if vs:
        vs.sort(key=lambda x: x[3])
        models.append([m["name"], m["body"], vs])
        n += len(vs)
meta = {
    "as_of": cat["meta"]["as_of"],
    "energy": fp["meta"]["energy"],
    "energy_note": fp["meta"]["energy_note"],
    "real_world": 75,
    "band": 25,
    "rate": 9.0,
    "rate_note": "Advertised new-car loan rates start around 7.85 to 8.8% in December 2026, after the RBI's 50 bps repo increase; most borrowers are offered more",
    "foir": 50,
    "insurance_pct": 1.5,
    "service_base": 4000,
    "service_pct": 0.8,
    "ev_service_factor": 0.6,
    "levels": [[10, "Careful", "the 20/4/10 rule"], [20, "Moderate", ""], [30, "Stretched", ""]],
    "sources": [
        {"name": "CarDekho model pages", "url": "https://www.cardekho.com/newcars", "used_for": f"on-road prices in New Delhi for every version on sale ({n} versions of {len(models)} models) and the maker's claimed mileage, battery and range"},
        {"name": "CarWale model pages", "url": "https://www.carwale.com/new-cars/", "used_for": "ARAI mileage where CarDekho lists none, and owners' average mileage where no claim is published"},
        {"name": "Autocar India mileage pages", "url": "https://www.autocarindia.com/cars", "used_for": "ARAI-certified mileage where neither CarDekho nor CarWale lists one"},
        {"name": "Upstox, car loan rates in December 2026", "url": "https://upstox.com/news/personal-finance/loans-and-credit/lowest-car-loan-rates-in-december-2026-what-major-banks-are-offering-after-50-bps-rate-hike/article-204497/", "used_for": "bank rates after the December repo increase"},
        {"name": "BankBazaar, car loan interest rates", "url": "https://www.bankbazaar.com/car-loan-interest-rate.html", "used_for": "second source for rates: SBI, HDFC, ICICI, Bank of Baroda"},
        {"name": "Tata Capital, car loan eligibility", "url": "https://www.tatacapital.com/blog/loan-for-vehicle/employment-and-car-loan-eligibility/", "used_for": "lenders cap all EMIs at roughly 40 to 65% of take-home"},
        {"name": "SMFG India Credit, how much EMI is safe", "url": "https://www.smfgindiacredit.com/knowledge-center/how-much-emi-can-i-afford.aspx", "used_for": "second source for the EMI-to-income limit"},
        {"name": "Cars24, the 20/4/10 rule", "url": "https://cars24.com/blog/20-4-10-rule-for-car-buying", "used_for": "20% down, 4-year loan, 10% of income"},
        {"name": "IDFC FIRST Bank, the 20/4/10 rule", "url": "https://www.idfcfirst.bank.in/finfirst-blogs/finance/what-is-20-4-10-rule", "used_for": "second source; 10% applied to all car costs"},
        {"name": "Zurich Kotak, yearly car insurance cost", "url": "https://www.zurichkotak.com/knowledge-center/car-insurance/yearly-car-insurance-cost-india", "used_for": "renewal ranges behind the 1.5%-of-price estimate"},
        {"name": "Spinny, Swift 5-year service cost", "url": "https://www.spinny.com/blog/maruti-suzuki-swift-running-cost/", "used_for": "servicing estimate (₹26,960 over 5 years)"},
        {"name": "Cars24, Nexon running cost", "url": "https://www.cars24.com/article/tata-nexon-running-cost/", "used_for": "second servicing point (₹28,500 over 5 years)"},
    ],
}
json.dump({"meta": meta, "models": models}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
print(f"wrote {out}: {len(models)} models, {n} versions")
