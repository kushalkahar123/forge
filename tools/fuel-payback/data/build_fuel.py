"""Build fuel.json for Fuel Payback from CarDekho extracts plus checked mileage fixes.

usage: python3 -I build_fuel.py <variants.json> <creta.json> <out fuel.json>

variants.json and creta.json come from extract_cardekho.py run on saved CarDekho
model pages (prices are CarDekho's default city, New Delhi). Mileage that CarDekho
leaves blank or gets wrong is filled from the FIX table below, each with its source.
"""
import json
import re
import sys

FAMILIES = [
    ("nexon", "Tata Nexon", ["Tata_Nexon", "Tata_Nexon_EV"]),
    ("punch", "Tata Punch", ["Tata_Punch", "Tata_Punch_EV"]),
    ("tiago", "Tata Tiago", ["Tata_Tiago", "Tata_Tiago_EV"]),
    ("creta", "Hyundai Creta", ["Hyundai_Creta", "Hyundai_Creta_Electric"]),
    ("venue", "Hyundai Venue", ["Hyundai_Venue"]),
    ("exter", "Hyundai Exter", ["Hyundai_Exter"]),
    ("sonet", "Kia Sonet", ["Kia_Sonet"]),
    ("xuv3xo", "Mahindra XUV 3XO", ["Mahindra_XUV_3XO"]),
    ("brezza", "Maruti Brezza", ["Maruti_Brezza"]),
    ("dzire", "Maruti Dzire", ["Maruti_Dzire"]),
    ("ertiga", "Maruti Ertiga", ["Maruti_Ertiga"]),
    ("fronx", "Maruti Fronx", ["Maruti_FRONX"]),
    ("grandvitara", "Maruti Grand Vitara", ["Maruti_Grand_Vitara"]),
    ("swift", "Maruti Swift", ["Maruti_Swift"]),
    ("wagonr", "Maruti Wagon R", ["Maruti_Wagon_R"]),
    ("hyryder", "Toyota Hyryder", ["Toyota_Hyryder"]),
]

EV_NAMES = {"nexon": "Nexon EV", "punch": "Punch EV", "tiago": "Tiago EV", "creta": "Creta Electric"}
MODEL_WORDS = ["Grand Vitara", "Hyryder", "Nexon EV", "Nexon", "Punch EV", "Punch", "Tiago EV",
               "Tiago", "Creta Electric", "Creta", "Venue", "Sonet", "XUV 3XO", "Brezza", "Dzire",
               "Ertiga", "FRONX", "Fronx", "Swift", "Wagon R", "Exter"]

# Claimed figures CarDekho lacks or gets wrong: (model, fuel, gear) -> (value, note)
FIX = {
    ("Tata_Nexon", "CNG", "M"): (24.0, "Nexon CNG: 24 km/kg per Autocar India and Spinny; CarDekho repeats the petrol figure"),
    ("Tata_Punch", "Petrol", "M"): (20.09, "Punch: pre-facelift claims; Tata has not published new ones"),
    ("Tata_Punch", "Petrol", "A"): (18.8, None),
    ("Tata_Punch", "CNG", "M"): (26.99, None),
    ("Tata_Punch", "CNG", "A"): (26.99, None),
    ("Tata_Tiago", "Petrol", "M"): (19.01, "Tiago: pre-facelift claims listed by Autocar India"),
    ("Tata_Tiago", "Petrol", "A"): (19.0, None),
    ("Tata_Tiago", "CNG", "M"): (26.49, None),
    ("Tata_Tiago", "CNG", "A"): (28.06, None),
    ("Hyundai_Exter", "Petrol", "M"): (19.4, "Exter: claims per Autocar India"),
    ("Hyundai_Exter", "Petrol", "A"): (19.2, None),
    ("Hyundai_Exter", "CNG", "M"): (27.1, None),
    ("Mahindra_XUV_3XO", "Diesel", "A"): (21.2, None),
}
ALWAYS_FIX = {("Tata_Nexon", "CNG", "M")}

EDITION = re.compile(r"\b(DT|Dual Tone|Knight|Dark|Red Dark|Camo|Aero Black Edition|Black Edition|Lounge Edition|Edition)\b", re.I)
DROP_TOKENS = {"cng", "icng", "zng", "diesel", "petrol", "hybrid", "turbo", "mt", "amt", "at", "dca", "dct",
               "cvt", "ivt", "awd", "duo"}


def short_name(name):
    """The name without the model words CarDekho sometimes leaves on and sometimes cuts."""
    for w in MODEL_WORDS:
        if name.startswith(w + " "):
            return name[len(w) + 1:]
    return name


def base_name(name):
    return re.sub(r"\s+", " ", EDITION.sub("", short_name(name).replace("(O)", " Opt "))).strip().lower()


def trim_key(name):
    return " ".join(t for t in base_name(name).split() if t not in DROP_TOKENS)


def fuel_code(r):
    f = r["fuel"]
    if f == "Electric":
        return "E"
    if f == "Petrol" and "hybrid" in r["name"].lower():
        return "H"
    return {"Petrol": "P", "Diesel": "D", "CNG": "C"}[f]


def main(vpath, cpath, out):
    rows = json.load(open(vpath)) + json.load(open(cpath))
    notes, fams, dropped = [], [], []
    for fid, fname, models in FAMILIES:
        seen, vs = set(), []
        for r in rows:
            if r["model"] not in models or r["name"] in seen:
                continue
            seen.add(r["name"])
            fc = fuel_code(r)
            gear = "A" if fc == "E" else ("A" if r["gear"] == "Automatic" else "M")
            orp = int(round(r["orp"]))
            if fc == "E":
                if not (r.get("kwh") and r.get("range_km")):
                    dropped.append(r["name"]); continue
                eff = round(r["range_km"] / r["kwh"], 3)
                spec = f'{r["kwh"]:g} kWh, {r["range_km"]:g} km claimed'
            else:
                key = (r["model"], r["fuel"], gear)
                mil = r["mileage"]
                if key in FIX and (mil is None or key in ALWAYS_FIX):
                    mil, note = FIX[key]
                    if note and note not in notes:
                        notes.append(note)
                if mil is None or "Turbo" in r["name"] and r["model"] == "Tata_Punch":
                    dropped.append(r["name"]); continue
                unit = "km/kg" if fc == "C" else "kmpl"
                eff = float(mil)
                spec = f"{mil:g} {unit} claimed"
            vs.append([r["name"], fc, gear, orp, eff, trim_key(r["name"]) if fc != "E" else "", spec])
        # Paint and edition versions (DT, Dark, Knight...) cost more for the same running costs:
        # keep the cheapest version of each base name, so a trim sold only as an edition stays in.
        best = {}
        for v in vs:
            k = (base_name(v[0]), v[1], v[2])
            rank = (bool(EDITION.search(v[0])), v[3])
            if k not in best or rank < best[k][0]:
                best[k] = (rank, v)
        vs = [v for _, v in best.values()]
        for v in vs:
            v[0] = short_name(v[0])
        vs.sort(key=lambda v: ("PDCHE".index(v[1]), v[3]))
        fuels = sorted({v[1] for v in vs}, key="PDCHE".index)
        assert "P" in fuels and len(fuels) > 1, (fid, fuels)
        fam = {"id": fid, "name": fname, "fuels": "".join(fuels), "v": vs}
        if "E" in fuels:
            fam["ev"] = EV_NAMES[fid]
        fams.append(fam)
    data = {
        "meta": {
            "as_of": "2026-12-15",
            "basis": "Ex-showroom plus registration and insurance (on-road) in New Delhi, from CarDekho. Mileage and range are the makers' claimed (ARAI and MIDC) figures",
            "energy": {"P": 102.12, "D": 95.20, "C": 86.98, "E": 8.0},
            "energy_note": "Delhi pump prices on 11 Dec 2026 (petrol, diesel) and IGL's CNG price from 29 Aug 2026",
            "elec_presets": [["Home", 8.0], ["EV meter", 4.5], ["Public AC", 15.0], ["Fast DC", 22.0]],
            "fixes": notes,
            "sources": [
                {"name": "CarDekho model pages", "url": "https://www.cardekho.com/tata/nexon", "used_for": "on-road prices in New Delhi, claimed mileage and EV range"},
                {"name": "Autocar India mileage pages", "url": "https://www.autocarindia.com/cars/tata/nexon/mileage", "used_for": "Nexon CNG, Punch, Tiago and Exter claimed mileage"},
                {"name": "HDFC Sky, fuel prices on 11 Dec 2026", "url": "https://hdfcsky.com/news/petrol-and-diesel-prices-today-december-11-2026-check-fuel-rates-in-delhi-mumbai-chennai-bengaluru-hyderabad-kolkata-noida", "used_for": "petrol and diesel in Delhi"},
                {"name": "The Hans India, fuel prices on 10 Dec 2026", "url": "https://www.thehansindia.com/business/market-compass/petrol-and-diesel-prices-today-in-hyderabad-delhi-chennai-and-mumbai-on-10-dec-2026-1150088", "used_for": "second source for petrol and diesel"},
                {"name": "Business Today, Delhi CNG hike of 29 Aug 2026", "url": "https://www.businesstoday.in/india/story/west-asia-conflict-delhi-cng-price-to-rise-by-rs3-89-per-kg-check-latest-cng-rates-here-552015-2026-08-29", "used_for": "CNG at ₹86.98 a kg"},
                {"name": "All India Radio News, CNG hike", "url": "https://newsonair.gov.in/cng-price-hiked-by-rs-3-89-kg-in-delhi-ncr/", "used_for": "second source for CNG"},
                {"name": "CEEW, cost of charging an EV", "url": "https://www.ceew.in/cef/masterclass/explains/what-is-the-cost-of-charging-electric-vehicles", "used_for": "home and EV-meter tariffs"},
                {"name": "MeraEV, EV charging cost in India", "url": "https://www.meraev.com/blog/ev-charging-cost-in-india-full-guide", "used_for": "public AC and fast DC charging rates"},
            ],
        },
        "families": fams,
    }
    with open(out, "w") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {out}: {len(fams)} families, {sum(len(x['v']) for x in fams)} variants; dropped {len(dropped)}: {dropped}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
