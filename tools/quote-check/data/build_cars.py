"""Build cars.json for Quote Check's car picker: every version of every car on sale to private buyers, with its
New Delhi ex-showroom price, fuel, engine size and (for electric cars) motor power.

Usage: python3 -I build_cars.py <right-variant/data/variants.json> <out.json>

variants.json is Right Variant's dataset, built from the all-India catalogue (catalogue/india.json) and each
version's CarDekho specs page, read on 16 Dec 2026. Taxi and fleet versions are already left out there.

Fields per version: name, fuel (P petrol, D diesel, C CNG, H strong hybrid, E electric), ex (ex-showroom,
New Delhi), cc (engine size, null for electric cars), kw (electric cars only: motor power in kW from the listed
bhp, or null when CarDekho lists none for the version or any version of the model). Makers rate motors in round
kW while CarDekho lists bhp, so a figure within 1 kW above a third-party premium band edge (30 or 65 kW) is
taken as on the edge: the MG Comet EV's 41 bhp (30.6 kW) is MG's 30 kW motor.
"""
import json, sys

src, out = sys.argv[1], sys.argv[2]
V = json.load(open(src, encoding='utf-8'))
F = {k: i for i, k in enumerate(V['meta']['fields'])}


def kw_of(bhp):
    if not bhp:
        return None
    k = bhp * 0.7457
    for edge in (30, 65):
        if edge < k <= edge + 1:
            return float(edge)
    return round(k, 1)


models, n, no_kw = [], 0, []
for mid, brand, name, body, vers in V['models']:
    kws = {kw_of(v[F['bhp']]) for v in vers if v[F['fuel']] == 'E' and v[F['bhp']]}
    band = {('lo' if k <= 30 else 'mid' if k <= 65 else 'hi') for k in kws}
    rows = []
    for v in vers:
        fuel = v[F['fuel']]
        kw = None
        if fuel == 'E':
            kw = kw_of(v[F['bhp']])
            if kw is None and len(band) == 1:  # no figure for this version; every other version is in one band
                kw = min(kws)
            if kw is None:
                no_kw.append(f'{name} {v[F["name"]]}')
        rows.append([v[F['name']], fuel, v[F['ex']], None if fuel == 'E' else v[F['cc']], kw])
        n += 1
    short = name[len(brand) + 1:] if name.startswith(brand + ' ') else ' '.join(name.split(' ')[1:]) if name.split(' ')[0] == brand.split(' ')[0] else name
    models.append([mid, brand, short, name, rows])

meta = {
    'as_of': V['meta']['as_of'],
    'basis': 'Ex-showroom prices in New Delhi from CarDekho; engine size and power from each version\'s CarDekho specs page',
    'model_fields': ['id', 'brand', 'short name', 'name', 'versions'],
    'fields': ['name', 'fuel', 'ex', 'cc', 'kw'],
    'count': {'models': len(models), 'versions': n},
}
json.dump({'meta': meta, 'models': models}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(models), 'models,', n, 'versions;', len(no_kw), 'electric versions without a power figure:', no_kw)
