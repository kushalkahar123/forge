# usage: python3 -I extract_cardekho.py <out.json> <page.html>...
# Pulls every current variant (name, fuel, gearbox, ex-showroom and on-road price, claimed mileage,
# battery and range for EVs) from the JSON embedded in CarDekho model or variants pages.
import re, sys, json
out = {}
for path in sys.argv[2:]:
    h = open(path, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'\{"url":"/overview/([A-Za-z0-9_]+)/[^"]+\.htm".*?"dcbDtoOverrides"', h, re.S):
        seg = m.group(0)
        def f(k, num=False):
            r = re.search(r'"%s":(%s)' % (k, r'-?[0-9.]+' if num else r'"(?:[^"\\]|\\.)*"'), seg)
            return None if not r else (float(r.group(1)) if num else json.loads(r.group(1)))
        name = f('name')
        if not name or name in out or f('variantStatus') != 'CURRENT':
            continue
        sub = f('subText') or ''
        gear = 'Automatic' if re.search(r'\bAutomatic\b', sub) else 'Manual' if re.search(r'\bManual\b', sub) else None
        kwh = re.search(r'([0-9.]+)\s*kWh', sub)
        rng = re.search(r'([0-9.]+)\s*km\b', sub)
        cc = re.search(r'([0-9]+)\s*cc', sub)
        out[name] = {'model': m.group(1), 'name': name, 'sub': sub, 'fuel': f('fuelName'), 'gear': gear,
                     'cc': int(cc.group(1)) if cc else None, 'ex': f('exShowRoomPrice', True), 'orp': f('onRoadPrice', True),
                     'mileage': f('araiMileage', True) or None,
                     'kwh': float(kwh.group(1)) if kwh else None, 'range_km': float(rng.group(1)) if rng and kwh else None}
rows = sorted(out.values(), key=lambda r: (r['model'], r['ex'] or 0))
json.dump(rows, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
print(len(rows), 'variants from', len(sys.argv) - 2, 'pages')
