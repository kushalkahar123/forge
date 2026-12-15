"""Build cars.json for Car Budget from Fuel Payback's fuel.json plus budgeting rules.

usage: python3 -I build_cars.py <fuel-payback/data/fuel.json> <out cars.json>
"""
import json
import sys

src, out = sys.argv[1], sys.argv[2]
fp = json.load(open(src))
cars = []
for f in fp["families"]:
    model = f["name"]
    for name, fuel, gear, orp, eff, _key, spec in f["v"]:
        if fuel == "H":
            fuel_out = "H"
        else:
            fuel_out = fuel
        shown_model = f.get("ev", model) if fuel == "E" else model
        cars.append([shown_model, name, fuel_out, gear, orp, eff])
meta = {
    "as_of": "2026-12-15",
    "energy": fp["meta"]["energy"],
    "energy_note": fp["meta"]["energy_note"],
    "real_world": 75,
    "rate": 9.0,
    "rate_note": "Advertised new-car loan rates start around 7.85 to 8.8% in December 2026, after the RBI's 50 bps repo increase; most borrowers are offered more",
    "foir": 50,
    "insurance_pct": 1.5,
    "service_base": 4000,
    "service_pct": 0.8,
    "ev_service_factor": 0.6,
    "levels": [[10, "Careful", "the 20/4/10 rule"], [20, "Moderate", ""], [30, "Stretched", ""]],
    "sources": [
        {"name": "CarDekho model pages (via Fuel Payback)", "url": "https://www.cardekho.com/tata/nexon", "used_for": "on-road prices in New Delhi and claimed mileage for 16 models"},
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
json.dump({"meta": meta, "cars": cars}, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
print(f"wrote {out}: {len(cars)} versions")
