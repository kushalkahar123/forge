"""Build fuel.json for Fuel Payback from the all-India catalogue.

usage: python3 -I build_fuel.py <catalogue/india.json> <out fuel.json>

A family is one model sold with two or more fuels (petrol, diesel, CNG, strong hybrid), or a model and its
electric twin (Nexon and Nexon EV). The first fuel in the order petrol, diesel, CNG, hybrid is the base the
others are measured against. Versions without a mileage figure are left out; a fuel left with no versions is
dropped, and so is a fuel whose figures only repeat the base fuel's (a placeholder, not a claim). Taxi versions
are left out. Paint and edition versions keep only the cheapest of each trim.
"""
import json
import re
import sys

# Electric twins the "-ev" / "-electric" naming does not reveal: ICE model id -> EV model id.
TWINS = {'citroen/c3': 'citroen/ec3', 'mini/cooper-s': 'mini/cooper-se', 'mg/astor': 'mg/zs-ev', 'bmw/x1-lwb': 'bmw/ix1'}
# Where a figure is a hand-checked claim rather than the listing's own ('f' in the catalogue).
FIX_NOTES = {
    'tata/nexon': 'Nexon CNG: 24 km/kg per Autocar India and Spinny; CarDekho repeats the petrol figure',
    'tata/punch': "Punch: claims from before the facelift (same engines); Tata has not published new ones",
    'tata/tiago': 'Tiago: claims from before the facelift listed by Autocar India (same engines)',
}
EDITION = re.compile(r"\b(DT|Dual Tone|Knight|Dark|Red Dark|Camo|Aero Black Edition|Black Edition|Lounge Edition|Edition)\b", re.I)
DROP_TOKENS = {"cng", "icng", "zng", "diesel", "petrol", "hybrid", "turbo", "mt", "amt", "at", "dca", "dct",
               "cvt", "ivt", "awd", "duo", "strong", "s-cng", "tc", "dt"}
UNIT = {'P': 'kmpl', 'D': 'kmpl', 'H': 'kmpl', 'C': 'km/kg'}
REAL = {'u': "owners' average, no claim published", 'x': 'expert-tested, no claim published'}


def base_name(name):
    return re.sub(r"\s+", " ", EDITION.sub("", name.replace("(O)", " Opt "))).strip().lower()


def trim_key(name):
    return " ".join(t for t in re.split(r"[\s/]+", base_name(name)) if t and t not in DROP_TOKENS)


def main(cpath, out):
    cat = json.load(open(cpath))
    F = {k: i for i, k in enumerate(cat['meta']['fields'])}
    ids = {m['id']: m for m in cat['models']}
    twins = dict(TWINS)
    for m in cat['models']:
        b = re.sub(r'-(ev|electric)$', '', m['id'])
        if b != m['id'] and b in ids:
            twins[b] = m['id']
    fams, notes, dropped_fuels = [], [], []
    for m in cat['models']:
        if m['use'] != 'private' or all(v[F['fuel']] == 'E' for v in m['v']):
            continue
        rows = [(v, False) for v in m['v'] if v[F['fuel']] != 'E']
        ev = ids.get(twins.get(m['id'], ''))
        if ev:
            rows += [(v, True) for v in ev['v'] if v[F['fuel']] == 'E']
        vs = []
        for v, _ in rows:
            fc, orp = v[F['fuel']], v[F['orp']]
            if v[F['fleet']] or not orp:
                continue
            if fc == 'E':
                kwh, rng = v[F['kwh']], v[F['range']]
                if not (kwh and rng):
                    continue
                vs.append([v[F['name']], 'E', 'A', orp, round(rng / kwh, 3), '', f'{kwh:g} kWh, {rng:g} km claimed', 0])
                continue
            eff, src = v[F['eff']], v[F['eff_src']]
            if not eff:
                continue
            real = src in REAL
            spec = f'{eff:g} {UNIT[fc]} ' + (REAL[src] if real else 'claimed')
            vs.append([v[F['name']], fc, v[F['gear']], orp, eff, trim_key(v[F['name']]), spec, 1 if real else 0])
        # Paint and edition versions cost more for the same running costs: keep the cheapest of each trim.
        best = {}
        for v in vs:
            k = (base_name(v[0]), v[1], v[2])
            rank = (bool(EDITION.search(v[0])), v[3])
            if k not in best or rank < best[k][0]:
                best[k] = (rank, v)
        vs = [v for _, v in best.values()]
        fuels = sorted({v[1] for v in vs}, key="PDCHE".index)
        if not fuels or fuels[0] == 'E':
            continue
        base = fuels[0]
        figs = lambda f: {v[4] for v in vs if v[1] == f}
        for f in fuels[1:]:
            if f != 'E' and figs(f) <= figs(base):
                dropped_fuels.append(f'{m["name"]} {f}')
                vs = [v for v in vs if v[1] != f]
        fuels = sorted({v[1] for v in vs}, key="PDCHE".index)
        if len(fuels) < 2:
            continue
        vs.sort(key=lambda v: ("PDCHE".index(v[1]), v[3]))
        fam = {'id': m['id'], 'name': m['name'], 'brand': m['brand'], 'fuels': ''.join(fuels), 'v': vs}
        if 'E' in fuels:
            fam['ev'] = re.sub(r'^' + re.escape(ev['brand'].split()[0]) + r'\s+', '', ev['name'])
        if m['id'] in FIX_NOTES and any(x[F['eff_src']] == 'f' for x in m['v']):
            notes.append(FIX_NOTES[m['id']])
        fams.append(fam)
    fams.sort(key=lambda f: (f['brand'], f['name']))
    data = {
        "meta": {
            "as_of": cat['meta']['as_of'],
            "basis": "Ex-showroom plus registration and insurance (on-road) in New Delhi, from CarDekho. Mileage and range are the makers' claimed (ARAI and MIDC) figures; where none is published, owners' or testers' real-world figures, used as they are",
            "energy": {"P": 102.12, "D": 95.20, "C": 86.98, "E": 8.0},
            "energy_note": "Delhi pump prices on 11 Dec 2026 (petrol, diesel) and IGL's CNG price from 29 Aug 2026",
            "elec_presets": [["Home", 8.0], ["EV meter", 4.5], ["Public AC", 15.0], ["Fast DC", 22.0]],
            "fixes": notes,
            "sources": [
                {"name": "CarDekho model pages", "url": "https://www.cardekho.com/newcars", "used_for": "on-road prices in New Delhi, claimed mileage and EV range for every version on sale"},
                {"name": "CarWale model pages", "url": "https://www.carwale.com/new-cars/", "used_for": "ARAI mileage where CarDekho lists none, and owners' or tested figures where no claim is published"},
                {"name": "Autocar India mileage pages", "url": "https://www.autocarindia.com/cars/tata/nexon/mileage", "used_for": "ARAI-certified mileage where the others list none, and the Nexon CNG, Punch and Tiago claims"},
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
    print(f"wrote {out}: {len(fams)} families, {sum(len(x['v']) for x in fams)} versions; placeholder fuels dropped: {dropped_fuels}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
