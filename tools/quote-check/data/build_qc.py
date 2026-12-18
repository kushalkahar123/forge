"""Build quote.json for Quote Check from CarDekho + CarWale on-road price breakdowns.

Usage: python3 -I build_qc.py <scrape dir> <out.json>
(data/snapshot holds the 16 Dec 2026 scrape, gzipped: python3 -I build_qc.py data/snapshot data/quote.json rebuilds quote.json.)

<scrape dir>/rows.json comes from scrape_onroad.py: one row per (site, city, version), read 16 Dec 2026 from
cardekho.com/<model>/price-in-<city> and carwale.com/<model>/price-in-<city>/ for 18 models in one city in each
state and union territory. <scrape dir>/cw_detail.json holds CarWale's itemised charges.

Cleaning, each found by checking the rows (see the brief):
- Strong hybrids count as petrol: both sites charge them the same road tax as petrol cars in every state.
- Andaman and Nicobar Islands: CarDekho shows a flat Rs 7,000 at every price (fees, no road tax) and CarWale has
  no page, so the territory gets no figures.
- Dadra and Nagar Haveli and Daman and Diu: CarWale's figures are Himachal Pradesh's (195 of 231 versions
  identical), and CarDekho's Scorpio N and Fortuner pages carry Maharashtra's figures; both are dropped.
- Chandigarh: CarWale's figures are Punjab's (204 of 231 identical) while CarDekho's differ; CarWale's are dropped.
- Lakshadweep: neither site has a page. Ladakh: CarDekho sends Leh to Srinagar, so CarWale is the one source.

Road tax: for each state and fuel, CarDekho's figures set the price bands: a new band starts where the road-tax
share of the ex-showroom price jumps by more than 0.35 points, with the edge at the roundest price between the two
cars either side. Within each band, each site's figures are fitted as rate x price + fee (least squares, fee kept
between 0 and Rs 15,000). The page shows the two sites as a range and flags a quote only above the higher one;
where one site alone has figures, it asks the buyer to check rather than calling the charge too high.

Insurance: each site's first-year comprehensive premium is fitted as the three-year third-party premium for the
engine size plus a share of the ex-showroom price, per engine-size class, from petrol, diesel and CNG cars.
"""
import gzip, json, os, statistics as S, sys
from collections import Counter, defaultdict

DIR, OUT = sys.argv[1], sys.argv[2]


def load(name):  # <name> from a fresh scrape, or <name>.gz from the snapshot kept in data/snapshot/
    f = f'{DIR}/{name}'
    return json.load(open(f) if os.path.exists(f) else gzip.open(f + '.gz', 'rt'))


raw = load('rows.json')
detail = load('cw_detail.json')
AS_OF = '2026-12-16'

STATES = {  # every state and union territory -> the city the figures come from (None: no page on either site)
    'Andaman and Nicobar Islands': 'Port Blair', 'Andhra Pradesh': 'Vijayawada', 'Arunachal Pradesh': 'Itanagar',
    'Assam': 'Guwahati', 'Bihar': 'Patna', 'Chandigarh': 'Chandigarh', 'Chhattisgarh': 'Raipur',
    'Dadra and Nagar Haveli and Daman and Diu': 'Silvassa', 'Delhi': 'New Delhi', 'Goa': 'Panaji',
    'Gujarat': 'Ahmedabad', 'Haryana': 'Gurugram', 'Himachal Pradesh': 'Shimla', 'Jammu and Kashmir': 'Jammu',
    'Jharkhand': 'Ranchi', 'Karnataka': 'Bengaluru', 'Kerala': 'Kochi', 'Ladakh': 'Leh', 'Lakshadweep': None,
    'Madhya Pradesh': 'Bhopal', 'Maharashtra': 'Mumbai', 'Manipur': 'Imphal', 'Meghalaya': 'Shillong',
    'Mizoram': 'Aizawl', 'Nagaland': 'Dimapur', 'Odisha': 'Bhubaneswar', 'Puducherry': 'Puducherry',
    'Punjab': 'Ludhiana', 'Rajasthan': 'Jaipur', 'Sikkim': 'Gangtok', 'Tamil Nadu': 'Chennai',
    'Telangana': 'Hyderabad', 'Tripura': 'Agartala', 'Uttar Pradesh': 'Lucknow', 'Uttarakhand': 'Dehradun',
    'West Bengal': 'Kolkata',
}
NOTES = {  # shown when road tax can't be checked for the state
    'Andaman and Nicobar Islands': "CarDekho lists the same Rs 7,000 for Port Blair whatever the car costs, which looks like fees without the road tax, and CarWale has no page, so road tax isn't checked here.",
    'Lakshadweep': "Neither CarDekho nor CarWale lists on-road prices for Lakshadweep, so road tax isn't checked here.",
}
DROP = {  # (site, state) -> why its figures are left out
    ('cardekho', 'Andaman and Nicobar Islands'): 'flat Rs 7,000 at every price: fees, no road tax',
    ('carwale', 'Dadra and Nagar Haveli and Daman and Diu'): "copy of CarWale's Himachal Pradesh figures",
    ('carwale', 'Chandigarh'): "copy of CarWale's Punjab figures; CarDekho's differ",
}

# drop CarDekho Silvassa rows that repeat Maharashtra's figure for the same version (Scorpio N, Fortuner)
mh = {(r['model'], r['variant']): r['rto'] for r in raw if r['src'] == 'cardekho' and r['state'] == 'Maharashtra'}
rows, dropped = [], Counter()
for r in raw:
    if r['fuel'] == '?':
        dropped['fuel unknown'] += 1
        continue
    if (r['src'], r['state']) in DROP:
        dropped[DROP[(r['src'], r['state'])]] += 1
        continue
    if r['src'] == 'cardekho' and r['state'] == 'Dadra and Nagar Haveli and Daman and Diu' and mh.get((r['model'], r['variant'])) == r['rto']:
        dropped["Silvassa page with Maharashtra's figures"] += 1
        continue
    r = dict(r, fuel='petrol' if r['fuel'] == 'hybrid' else r['fuel'])
    rows.append(r)


def share(r):
    return r['rto'] / r['ex'] * 100


def outliers(rows):
    """Rows whose road tax is a site's slip, not the state's rule. Two kinds, each on one site:
    - a version more than 1.5 points of price away from the nearest other models priced just below and just
      above it (within 15%), where those two agree within 0.35 points (CarDekho's XUV 3XO in Kolkata: 5.6%
      between other cars at 10.2%, where CarWale's XUV 3XO also pays 10.2%);
    - a run of one or two prices more than 1 point away from the prices on both sides, which agree with each
      other within 0.35 points.
    Neither fires at a slab edge, where the prices either side differ.
    """
    bad = set()
    grp = defaultdict(list)
    for i, r in enumerate(rows):
        grp[(r['state'], r['fuel'], r['src'])].append(i)
    for (st, fuel, src), idx in grp.items():
        by_ex = sorted(idx, key=lambda i: rows[i]['ex'])
        for i in by_ex:
            r = rows[i]
            below = [j for j in by_ex if rows[j]['model'] != r['model'] and r['ex'] * 0.85 <= rows[j]['ex'] <= r['ex']]
            above = [j for j in by_ex if rows[j]['model'] != r['model'] and r['ex'] <= rows[j]['ex'] <= r['ex'] * 1.15]
            if not below or not above:
                continue
            lo, hi = share(rows[below[-1]]), share(rows[above[0]])
            if abs(lo - hi) <= 0.35 and abs(share(r) - lo) > 1.5 and abs(share(r) - hi) > 1.5:
                bad.add(i)
        # isolated runs, on what is left
        pts = sorted({(rows[i]['ex'], round(share(rows[i]), 2)) for i in idx if i not in bad})
        drop_pts = set()
        for k in range(1, len(pts) - 1):
            for run in (1, 2):
                if k + run >= len(pts):
                    continue
                left, right = pts[k - 1][1], pts[k + run][1]
                inner = [p[1] for p in pts[k:k + run]]
                if abs(left - right) <= 0.35 and all(abs(x - left) > 1 and abs(x - right) > 1 for x in inner) \
                        and max(inner) - min(inner) <= 0.35:
                    drop_pts.update(pts[k:k + run])
        for i in idx:
            if (rows[i]['ex'], round(share(rows[i]), 2)) in drop_pts:
                bad.add(i)
    return bad


bad = outliers(rows)
print('outliers:', len(bad), dict(Counter((rows[i]['src'], rows[i]['state'], rows[i]['model']) for i in bad).most_common(25)))
rows = [r for i, r in enumerate(rows) if i not in bad]
print('rows', len(raw), '-> kept', len(rows), '; dropped:', dict(dropped), '; outliers', len(bad))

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
    lead = sorted(cd) or sorted(cw)  # the site that sets the bands: CarDekho, or CarWale where it is alone
    if not lead:
        return None
    cuts = []
    for (x0, y0), (x1, y1) in zip(lead, lead[1:]):
        if x1 > x0 and abs(y1 / x1 - y0 / x0) > 0.0035:
            cuts.append(edge(x0, x1))
    cuts = sorted(set(cuts))
    out, lo = [], 0
    for hi in cuts + [None]:
        inb = lambda x: x > lo and (hi is None or x <= hi)
        a = [p for p in cd if inb(p[0])]
        b = [p for p in cw if inb(p[0])]
        if not a and not b:
            lo = hi
            continue
        band = {'to': hi}
        if a:
            band['cd'] = fit(a)
            band['n_cd'] = len(set(a))
        if b:
            band['cw'] = fit(b)
            band['n_cw'] = len(set(b))
        out.append(band)
        lo = hi
    # merge neighbours whose leading fit is the same rate (a cut caused by a one-off)
    k = 'cd' if cd else 'cw'
    merged = []
    for b in out:
        p = merged[-1] if merged else None
        if p and k in p and k in b and abs(p[k][0] - b[k][0]) < 0.002 and abs(p[k][1] - b[k][1]) < 3000:
            p['to'] = b['to']
            continue
        merged.append(b)
    # refit merged bands on all their points
    lo = 0
    for b in merged:
        inb = lambda x: x > lo and (b['to'] is None or x <= b['to'])
        for key, src in (('cd', cd), ('cw', cw)):
            pts = [p for p in src if inb(p[0])]
            if pts:
                b[key], b['n_' + key] = fit(pts), len(set(pts))
        lo = b['to']
    return merged


pts = defaultdict(lambda: defaultdict(list))
for r in rows:
    pts[(r['state'], r['fuel'])][r['src']].append((r['ex'], r['rto']))

states = {st: {'city': city, 'fuels': {}} for st, city in STATES.items()}
for st, note in NOTES.items():
    states[st]['note'] = note
for (st, fuel), d in sorted(pts.items()):
    b = bands_for(d.get('cardekho', []), d.get('carwale', []))
    if b:
        states[st]['fuels'][fuel] = b


def est(band, src, p):
    if src not in band:
        return None
    rate, fee = band[src]
    return rate * p + fee


# check: how far each site's own rows sit from its fitted line
err = defaultdict(list)
for r in rows:
    bs = states[r['state']]['fuels'].get(r['fuel'])
    if not bs:
        continue
    band = next(b for b in bs if b['to'] is None or r['ex'] <= b['to'])
    k = 'cd' if r['src'] == 'cardekho' else 'cw'
    e = est(band, k, r['ex'])
    if e is not None:
        err[k].append(abs(e - r['rto']) / r['ex'] * 100)
for k, v in err.items():
    v.sort()
    print(k, 'rows', len(v), 'median err %.2f%% of price, 90th %.2f%%, 98th %.2f%%' % (v[len(v) // 2], v[int(len(v) * .9)], v[int(len(v) * .98)]))

# insurance: three-year third-party premium (IRDAI, with 18% GST) + share of ex-showroom, per engine-size class
TP = {'small': 7695, 'mid': 12555, 'big': 29023, 'ev_lo': 6541, 'ev': 10672, 'ev_hi': 24670}
CLASS = {'alto-k10': 'small', 'scorpio-n': 'big', 'innova-hycross': 'big', 'fortuner': 'big', 'x5': 'big'}  # the rest: 1,001-1,500 cc
EVS = {'comet-ev', 'tiago-ev', 'nexon-ev', 'be-6', 'xev-9e', 'sealion-7'}
share = defaultdict(list)
for r in rows:
    if r.get('ins') and r['model'] not in EVS:
        c = CLASS.get(r['model'], 'mid')
        share[(r['src'], c)].append((r['ins'] - TP[c]) / r['ex'])
ins = {'cd': {}, 'cw': {}}
for (src, c), v in sorted(share.items()):
    ins['cd' if src == 'cardekho' else 'cw'][c] = round(S.median(v), 4)
    print('insurance', src, c, len(v), 'median share %.4f' % S.median(v))

# FASTag and loan charge in CarWale's itemised dealer charges
fast = sorted(it['value'] for p in detail for it in p['items'] if it['name'] == 'FASTag' and it['value'])
hyp = Counter(it['value'] for p in detail for it in p['items'] if it['name'] == 'Hypothecation Charges' and it['value'])
fast_cap = 800
print('FASTag', len(fast), 'share up to', fast_cap, round(sum(x <= fast_cap for x in fast) / len(fast), 3), '; loan charge', hyp.most_common(3))

n_states = sum(1 for s in states.values() if s['fuels'])
two = sorted(st for st, s in states.items() if s['fuels'] and any('cd' in b and 'cw' in b for bs in s['fuels'].values() for b in bs))
meta = {
    'date': AS_OF,
    'tcs': {'rate': 0.01, 'above': 1000000},
    'tp': TP,
    'ins': {**ins, 'addons': 0.25, 'online': 0.0075},
    'fastag': fast_cap,
    'hyp': hyp.most_common(1)[0][0],
    'rto_tol': {'min': 2000, 'pct': 0.005},
    'count': {'states': len(states), 'with_figures': n_states, 'two_sites': len(two), 'models': len({r['model'] for r in rows}),
              'rows': len(rows)},
    'sources': [
        {'name': f'CarDekho, on-road prices in {sum(1 for s in states.values() if any("cd" in b for bs in s["fuels"].values() for b in bs))} states and union territories (16 Dec 2026)',
         'url': 'https://www.cardekho.com/hyundai/creta/price-in-mumbai',
         'used_for': 'road tax and registration, and insurance, for 18 models from Rs 3.7 lakh to Rs 1.13 crore in one city per state'},
        {'name': f'CarWale, on-road prices in {sum(1 for s in states.values() if any("cw" in b for bs in s["fuels"].values() for b in bs))} states and union territories (16 Dec 2026)',
         'url': 'https://www.carwale.com/hyundai-cars/creta/price-in-mumbai/',
         'used_for': 'road tax and registration, insurance, FASTag, loan charge and optional packs; online insurance quotes from Policybazaar'},
        {'name': 'CarDekho, ex-showroom prices of every version (16 Dec 2026)', 'url': 'https://www.cardekho.com/newcars',
         'used_for': 'the listed New Delhi ex-showroom price, fuel and engine size of the car you pick'},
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
         'used_for': 'three-year third-party premiums before GST: Rs 6,521, Rs 10,640 and Rs 24,596 by engine size; Rs 5,543, Rs 9,044 and Rs 20,907 for electric cars by motor kW'},
        {'name': 'Income Tax Department, tax collected at source (2026)', 'url': 'https://www.incometaxindia.gov.in/w/tcs-rates',
         'used_for': '1% TCS on cars over Rs 10 lakh'},
        {'name': 'Autocar India, Maharashtra motor vehicle tax amendment (2025)', 'url': 'https://www.autocarindia.com/industry/new-car-prices-in-maharashtra-to-increase-with-amendments-to-motor-vehicles-tax-act-435960',
         'used_for': "cross-check of Maharashtra's 11/12/13% petrol and 13/14/15% diesel slabs"},
    ],
}
json.dump({'meta': meta, 'states': states}, open(OUT, 'w'), separators=(',', ':'))
print(len(states), 'states and UTs;', n_states, 'with figures;', len(two), 'with both sites;',
      sum(len(s['fuels']) for s in states.values()), 'state-fuel tables')
print('one site only:', sorted(st for st, s in states.items() if s['fuels'] and st not in two))
