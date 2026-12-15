"""Build quote.json for Quote Check from CarDekho + CarWale on-road price breakdowns.

Usage: python3 build_qc.py <rows.json> <out.json>

rows.json: one row per (site, city, version): {src, state, city, model, variant, fuel, ex, rto, ins, oth}
           (scraped 15 Dec 2026 from cardekho.com/<model>/price-in-<city> and carwale.com/<model>/price-in-<city>/).

For each state and fuel, CarDekho's RTO figures (which follow each state's slab table closely) set the
price bands: a new band starts where the RTO share of the ex-showroom price jumps by more than 0.35
points, and the band edge is put at the roundest price between the two cars either side of the jump.
Within each band, each site's RTO is fitted as rate x price + fee (least squares, fee kept between
0 and Rs 15,000), or as a plain share when the band has one price. The page shows the two sites'
figures as a range and flags a quote only above the higher one.
"""
import json, statistics as S, sys
from collections import defaultdict

rows = json.load(open(sys.argv[1]))
CITY = {}
for r in rows:
    CITY[r['state']] = r['city']

ROUND = [10, 20, 5, 15, 25, 30, 40, 50, 6, 7, 8, 12, 4, 3, 60, 75, 100]  # lakh, roundest first


def edge(lo, hi):
    for c in ROUND:
        if lo < c * 1e5 <= hi:
            return int(c * 1e5)
    return int(round((lo + hi) / 2 / 5e4) * 5e4)


def fit(pts):
    """pts: [(ex, rto)] -> (rate, fee)."""
    pts = sorted(set(pts))
    xs = [p[0] for p in pts]
    if len(pts) >= 2 and max(xs) / min(xs) >= 1.15:
        mx, my = S.mean(xs), S.mean(p[1] for p in pts)
        sxx = sum((x - mx) ** 2 for x in xs)
        rate = sum((x - mx) * (y - my) for x, y in pts) / sxx
        fee = my - rate * mx
        if 0 <= fee <= 15000 and rate >= 0:
            return round(rate, 5), int(round(fee))
        fee = min(max(fee, 0), 15000)
        rate = max(0.0, S.median((y - fee) / x for x, y in pts))
        return round(rate, 5), int(round(fee))
    return round(S.median(y / x for x, y in pts), 5), 0


def bands_for(cd, cw):
    cd = sorted(cd)
    if not cd:
        return None
    cuts = []
    for (x0, y0), (x1, y1) in zip(cd, cd[1:]):
        if x1 > x0 and abs(y1 / x1 - y0 / x0) > 0.0035:
            cuts.append(edge(x0, x1))
    cuts = sorted(set(cuts))
    out, lo = [], 0
    for hi in cuts + [None]:
        inb = lambda x: x > lo and (hi is None or x <= hi)
        a = [p for p in cd if inb(p[0])]
        b = [p for p in cw if inb(p[0])]
        if not a:
            lo = hi
            continue
        band = {'to': hi, 'cd': fit(a), 'n_cd': len(set(a))}
        if b:
            band['cw'] = fit(b)
            band['n_cw'] = len(set(b))
        out.append(band)
        lo = hi
    # merge neighbours whose CarDekho fit is the same rate (a cut caused by a one-off)
    merged = []
    for b in out:
        if merged and abs(merged[-1]['cd'][0] - b['cd'][0]) < 0.002 and abs(merged[-1]['cd'][1] - b['cd'][1]) < 3000:
            merged[-1]['to'] = b['to']
            continue
        merged.append(b)
    return merged


pts = defaultdict(lambda: defaultdict(list))
for r in rows:
    pts[(r['state'], r['fuel'])][r['src']].append((r['ex'], r['rto']))

states = {}
for (st, fuel), d in sorted(pts.items()):
    b = bands_for(d.get('cardekho', []), d.get('carwale', []))
    if b is None and d.get('carwale'):  # CarDekho had no page for this fuel here: CarWale alone
        b = [{'to': None, 'cw': fit(d['carwale']), 'n_cw': len(set(d['carwale']))}]
    if b:
        states.setdefault(st, {'city': CITY[st], 'fuels': {}})['fuels'][fuel] = b


def est(band, src, p):
    if src not in band:
        return None
    rate, fee = band[src]
    return rate * p + fee


# check: how far each site's own rows sit from its fitted line
err = defaultdict(list)
for r in rows:
    bs = states.get(r['state'], {}).get('fuels', {}).get(r['fuel'])
    if not bs:
        continue
    band = next(b for b in bs if b['to'] is None or r['ex'] <= b['to'])
    k = 'cd' if r['src'] == 'cardekho' else 'cw'
    e = est(band, k, r['ex'])
    if e:
        err[k].append(abs(e - r['rto']) / r['ex'] * 100)
for k, v in err.items():
    v.sort()
    print(k, 'rows', len(v), 'median err %.2f%% of price, 90th %.2f%%' % (v[len(v) // 2], v[int(len(v) * .9)]))

meta = {
    'date': '2026-12-15',
    'tcs': {'rate': 0.01, 'above': 1000000},
    'tp': {'small': 7695, 'mid': 12555, 'big': 29023, 'ev': 10672, 'ev_lo': 6541, 'ev_hi': 24670},
    'ins': {'cd': 0.036, 'cw': 0.038, 'addons': 0.25, 'online': 0.0075},
    'fastag': 800,
    'hyp': 1500,
    'rto_tol': {'min': 2000, 'pct': 0.005},
    'sources': [
        {'name': 'CarDekho, on-road prices in 16 cities (15 Dec 2026)', 'url': 'https://www.cardekho.com/hyundai/creta/price-in-mumbai',
         'used_for': 'road tax and registration, insurance and TCS for 9 models in each city'},
        {'name': 'CarWale, on-road prices in 16 cities (15 Dec 2026)', 'url': 'https://www.carwale.com/hyundai-cars/creta/price-in-mumbai/',
         'used_for': 'road tax and registration, insurance, TCS, FASTag, loan charge and optional packs; online insurance quotes from Policybazaar'},
        {'name': 'Autocar India, car prices: breaking down the numbers (14 Jul 2018)', 'url': 'https://www.autocarindia.com/auto-features/car-prices-breaking-down-the-numbers-409028',
         'used_for': 'handling charges, TCS, inflated road tax, optional extras'},
        {'name': 'Car Blog India, Delhi transport department on handling charges', 'url': 'https://www.carblogindia.com/govt-take-action-car-dealers-handling-charges/',
         'used_for': 'second source: buyers told to pay only taxes and registration fees, no handling charges'},
        {'name': 'Rushlane, consumer court fines a Maruti dealer for handling charges', 'url': 'https://rushlane.com/consumer-court-fines-maruti-handling-charges-12256387.html',
         'used_for': 'refund ordered for handling charges'},
        {'name': 'Autocar India, can car dealers force you to buy insurance from them? (24 Aug 2026)', 'url': 'https://www.autocarindia.com/advice/can-car-dealers-force-you-to-buy-insurance-from-them-451300',
         'used_for': 'any insurer; dealer cannot refuse delivery; complaint routes'},
        {'name': 'CarDekho, freedom of insurance (15 Sep 2017)', 'url': 'https://www.cardekho.com/india-car-news/freedom-of-insurance-car-buyers-can-now-choose-their-own-car-insurer-20716.htm',
         'used_for': "second source: IRDAI's 31 Aug 2017 circular"},
        {'name': 'HDFC ERGO, third-party insurance premium', 'url': 'https://www.hdfcergo.com/blogs/car-insurance/third-party-insurance-premium-unlimited-liability',
         'used_for': 'three-year third-party premiums before GST (Rs 6,521 and Rs 10,640)'},
        {'name': 'Income Tax Department, tax collected at source (2026)', 'url': 'https://www.incometaxindia.gov.in/w/tcs-rates',
         'used_for': '1% TCS on cars over Rs 10 lakh'},
        {'name': 'Autocar India, Maharashtra motor vehicle tax amendment (2025)', 'url': 'https://www.autocarindia.com/industry/new-car-prices-in-maharashtra-to-increase-with-amendments-to-motor-vehicles-tax-act-435960',
         'used_for': "cross-check of Maharashtra's 11/12/13% petrol and 13/14/15% diesel slabs"},
    ],
}
json.dump({'meta': meta, 'states': states}, open(sys.argv[2], 'w'), separators=(',', ':'))
print(len(states), 'states;', sum(len(s['fuels']) for s in states.values()), 'state-fuel tables')
