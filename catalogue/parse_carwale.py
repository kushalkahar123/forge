"""Parse the saved CarWale model pages into raw/cw/parsed.json.

Usage: python3 -I catalogue/parse_carwale.py <cw rawdir>
Per catalogue model id: {url, versions: [[name, price, fuel, gear, arai, cc]], mileage: [[fuel, gear, cc, arai, owners, tested, unit]]}
price is CarWale's average ex-showroom price; arai 0 means none published.
"""
import glob, gzip, json, re, sys
RAW = sys.argv[1]
match = json.load(open(RAW + '/match.json'))
dec = json.JSONDecoder()
out = {}
for cid, path in match.items():
    fn = RAW + '/models/' + cid.replace('/', '__') + '.html.gz'
    try:
        h = gzip.open(fn, 'rt', encoding='utf-8', errors='replace').read()
    except FileNotFoundError:
        continue
    vers, mil = [], []
    i = h.find('"versions":[')
    if i >= 0:
        try:
            arr, _ = dec.raw_decode(h[i + len('"versions":'):])
        except ValueError:
            arr = []
        for v in arr:
            spec = {s['itemName']: s.get('value') for s in v.get('specsSummary', [])}
            po = v.get('priceOverview') or {}
            price = po.get('exShowRoomPrice') or po.get('averageExShowRoomPrice') or po.get('price') or 0
            fuel = spec.get('Fuel Type') or ''
            gear = spec.get('Transmission Type') or ''
            arai = spec.get('Mileage (ARAI)') or ''
            try:
                arai = float(arai) if arai else 0.0
            except ValueError:
                arai = 0.0
            cc = spec.get('Displacement')
            vers.append([v.get('versionName', '').strip(), int(price or 0), fuel, gear, arai, int(cc) if cc and str(cc).isdigit() else None])
    j = h.find('"mileage":[{"fuelType"')
    if j >= 0:
        try:
            arr, _ = dec.raw_decode(h[j + len('"mileage":'):])
        except ValueError:
            arr = []
        for m in arr:
            cc = m.get('displacement')
            mil.append([m.get('fuelType'), m.get('transmission'), int(cc) if cc and str(cc).isdigit() else None,
                        m.get('arai') or 0, m.get('userReportedArai') or 0, m.get('expertTested') or 0, m.get('mileageUnit')])
    out[cid] = {'url': 'https://www.carwale.com' + path, 'versions': vers, 'mileage': mil}
json.dump(out, open(RAW + '/parsed.json', 'w'), ensure_ascii=False, indent=0)
print(len(out), 'models;', sum(len(v['versions']) for v in out.values()), 'versions;',
      sum(1 for v in out.values() if v['mileage']), 'with a mileage table')
