"""Fit a used-car asking-price model per car from CarWale listings, check it against CarDekho
listings and CarWale's own valuations, and write the tool's data file.

Usage: python3 build_used.py <scrape outdir> <out.json>

Model, per car (log of asking price), fitted on both sites' listings together:
  year (one value per model year) + trim + fuel + automatic + km (per 10,000) + owners (2nd, 3rd+) + city + site
CarDekho variants are matched to CarWale's trim names. CarWale's own valuations of a sample of its listings are
the independent check.
Fitted by least squares, refitted once without listings more than 3.5 robust SDs off.
"""
import json, math, re, sys, statistics as st, random
from collections import Counter, defaultdict
import numpy as np

SRC, OUT = sys.argv[1], sys.argv[2]
DATE = '2026-12-15'
CITIES = ['Mumbai', 'Delhi', 'Bengaluru', 'Hyderabad', 'Pune', 'Chennai']
CW_CITY = {'Mumbai': 'Mumbai', 'Delhi': 'Delhi', 'New Delhi': 'Delhi', 'Bangalore': 'Bengaluru', 'Bengaluru': 'Bengaluru',
           'Hyderabad': 'Hyderabad', 'Pune': 'Pune', 'Chennai': 'Chennai'}
# key: (display name, CarWale rootName(s), CarDekho model name(s))
CARS = {
    'swift': ('Maruti Suzuki Swift', {'Swift'}, {'Maruti Swift', 'Maruti Suzuki Swift'}),
    'baleno': ('Maruti Suzuki Baleno', {'Baleno'}, {'Maruti Baleno', 'Maruti Suzuki Baleno'}),
    'dzire': ('Maruti Suzuki Dzire', {'Dzire', 'Swift Dzire'}, {'Maruti Dzire', 'Maruti Swift Dzire'}),
    'wagon-r': ('Maruti Suzuki Wagon R', {'Wagon R'}, {'Maruti Wagon R', 'Maruti Suzuki Wagon R'}),
    'brezza': ('Maruti Suzuki Brezza', {'Vitara Brezza', 'Brezza'}, {'Maruti Vitara Brezza', 'Maruti Brezza', 'Maruti Suzuki Vitara Brezza', 'Maruti Suzuki Brezza'}),
    'ertiga': ('Maruti Suzuki Ertiga', {'Ertiga'}, {'Maruti Ertiga', 'Maruti Suzuki Ertiga'}),
    'i20': ('Hyundai i20', {'i20', 'Elite i20', 'i20 Active'}, {'Hyundai i20', 'Hyundai Elite i20'}),
    'creta': ('Hyundai Creta', {'Creta'}, {'Hyundai Creta'}),
    'venue': ('Hyundai Venue', {'Venue'}, {'Hyundai Venue'}),
    'city': ('Honda City', {'City'}, {'Honda City'}),
    'nexon': ('Tata Nexon', {'Nexon'}, {'Tata Nexon'}),
    'seltos': ('Kia Seltos', {'Seltos'}, {'Kia Seltos'}),
    'innova-crysta': ('Toyota Innova Crysta', {'Innova Crysta'}, {'Toyota Innova Crysta'}),
    'xuv700': ('Mahindra XUV700', {'XUV700', 'XUV 7XO'}, {'Mahindra XUV700'}),
    'fortuner': ('Toyota Fortuner', {'Fortuner'}, {'Toyota Fortuner'}),
}
NOISE = set('bsiv bsvi bs4 bs6 bs3 obd2 obd 2 ii diesel petrol cng at mt amt ivt cvt dct tc automatic manual turbo vtvt crdi kappa '
            'dualjet dual tone dt ddis vvt ecvt e-hev hybrid 4x2 4x4 2wd 4wd awd mhev smart revotron revotorq mpi gdi tgdi i-vtec '
            'ivtec i-dtec idtec ag gt line'.split())


def fuel_of(s):
    s = (s or '').lower()
    if 'electric' in s:
        return None
    if 'cng' in s:
        return 'CNG'
    if 'hybrid' in s:
        return 'Hybrid'
    if 'diesel' in s:
        return 'Diesel'
    if 'petrol' in s:
        return 'Petrol'
    return None


def auto_of(s):
    return 0 if (s or '').lower().startswith('manual') else 1


def tkey(name):
    s = (name or '').lower().replace('(o)', ' o ').replace('(opt)', ' o ')
    s = re.sub(r'\boption(al)?\b|\bopt\b', ' o ', s)
    return re.sub(r'[^a-z0-9+]', '', s)


def num(s):
    try:
        return int(re.sub(r'[^0-9]', '', str(s)))
    except ValueError:
        return None


def load():
    cw = json.load(open(f'{SRC}/cw.json'))
    cd = json.load(open(f'{SRC}/cd.json'))
    val = json.load(open(f'{SRC}/val.json'))
    return cw, cd, val


def clean_cw(cw):
    rows, drop = defaultdict(list), Counter()
    for r in cw:
        key = r['key']
        if r.get('rootName') not in CARS[key][1]:
            drop['other model'] += 1; continue
        city = CW_CITY.get(r.get('cityName'))
        if not city or r.get('isNearbyCityListing'):
            drop['nearby city'] += 1; continue
        f = fuel_of(r.get('fuel'))
        p, km, y = num(r.get('priceNumeric')), num(r.get('kmNumeric')), r.get('makeYear')
        if not f or not p or km is None or not y:
            drop['missing'] += 1; continue
        if p < 50000 or km > 250000 or y < 2010 or y > 2026:
            drop['out of range'] += 1; continue
        rows[key].append({'id': r['profileId'], 'p': p, 'y': y, 'trim': (r.get('trimName') or '').strip() or 'Other', 'f': f,
                          'a': auto_of(r.get('transmission')), 'km': km, 'o': min(int(r.get('ownersId') or 1), 3), 'c': city,
                          'gen': r.get('modelName'), 'ver': r.get('versionName'), 'seller': r.get('sellerType')})
    return rows, drop


def fit(rows):
    years = sorted({r['y'] for r in rows})
    yc = Counter(r['y'] for r in rows)
    years = [y for y in years if yc[y] >= 5]
    rows = [r for r in rows if r['y'] in years]
    # trims: merge rare ones (under 4 listings) into "Other"
    tc = Counter(tkey(r['trim']) for r in rows)
    disp = defaultdict(Counter)
    for r in rows:
        disp[tkey(r['trim'])][r['trim']] += 1
    for r in rows:
        k = tkey(r['trim'])
        r['t'] = k if tc[k] >= 4 and k != 'other' else '_other'
    trims = sorted({r['t'] for r in rows}, key=lambda k: (-sum(1 for r in rows if r['t'] == k), k))
    fuels = [f for f, _ in Counter(r['f'] for r in rows).most_common() if sum(1 for r in rows if r['f'] == f) >= 5]
    rows = [r for r in rows if r['f'] in fuels]
    yref, tref, fref = Counter(r['y'] for r in rows).most_common(1)[0][0], trims[0], fuels[0]
    cols = ['mu'] + [f'y{y}' for y in years if y != yref] + [f't{t}' for t in trims if t != tref] + \
           [f'f{f}' for f in fuels if f != fref] + ['auto', 'km', 'o2', 'o3', 'cd'] + [f'c{c}' for c in CITIES if c != 'Mumbai']
    ix = {c: i for i, c in enumerate(cols)}

    def xrow(r):
        x = np.zeros(len(cols)); x[0] = 1
        for name in (f'y{r["y"]}', f't{r["t"]}', f'f{r["f"]}', f'c{r["c"]}'):
            if name in ix:
                x[ix[name]] = 1
        x[ix['auto']] = r['a']; x[ix['km']] = min(r['km'], 200000) / 10000
        if r['o'] == 2: x[ix['o2']] = 1
        if r['o'] >= 3: x[ix['o3']] = 1
        x[ix['cd']] = r.get('s', 0)
        return x
    X = np.array([xrow(r) for r in rows]); y = np.log([r['p'] for r in rows])
    keep = np.ones(len(rows), bool)
    for _ in range(2):
        b, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
        res = y - X @ b
        sig = 1.4826 * float(np.median(np.abs(res[keep] - np.median(res[keep]))))
        keep = np.abs(res) <= 3.5 * sig
    b, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
    res = y - X @ b
    sig = 1.4826 * float(np.median(np.abs(res[keep] - np.median(res[keep]))))
    coef = dict(zip(cols, b.tolist()))
    for r, e, k in zip(rows, res, keep):
        r['res'] = float(e); r['kept'] = bool(k)
    m = {
        'mu': coef['mu'], 'sigma': sig, 'n': int(keep.sum()), 'dropped': int((~keep).sum()),
        'years': {str(yy): (0.0 if yy == yref else coef[f'y{yy}']) for yy in years},
        'fuels': {f: (0.0 if f == fref else coef[f'f{f}']) for f in fuels},
        'auto': coef['auto'], 'km': coef['km'], 'own': [0.0, coef['o2'], coef['o3']], 'site': coef['cd'],
        'n_cw': int(sum(1 for r, k in zip(rows, keep) if k and not r.get('s'))), 'n_cd': int(sum(1 for r, k in zip(rows, keep) if k and r.get('s'))),
        'city': {c: (0.0 if c == 'Mumbai' else coef[f'c{c}']) for c in CITIES},
        'trims': [], 'tdisp': {}, 'combos': {},
    }
    for t in trims:
        rt = [r for r in rows if r['t'] == t]
        name = 'Other trims' if t == '_other' else disp[t].most_common(1)[0][0]
        m['trims'].append({'k': t, 'name': name, 'c': 0.0 if t == tref else coef[f't{t}'], 'n': len(rt),
                           'y0': min(r['y'] for r in rt), 'y1': max(r['y'] for r in rt)})
    # per year: average trim effect of that year's listings (for "not sure"), and fuels / gearboxes seen
    tc_ = {t['k']: t['c'] for t in m['trims']}
    for yy in years:
        ry = [r for r in rows if abs(r['y'] - yy) <= 0 and r['kept']]
        m['combos'][str(yy)] = {'tavg': sum(tc_[r['t']] for r in ry) / len(ry) if ry else 0.0,
                                'fuels': sorted({r['f'] for r in ry}), 'auto': sorted({r['a'] for r in ry}), 'n': len(ry),
                                'km': int(st.median([r['km'] for r in ry])) if ry else 0}
    m['cityavg'] = sum(m['city'].values()) / len(CITIES)
    return m, rows


def predict(m, y, t, f, a, km, o, c):
    yy = m['years'].get(str(y))
    if yy is None or f not in m['fuels']:
        return None
    tc = {x['k']: x['c'] for x in m['trims']}
    tv = tc.get(t, m['combos'][str(y)]['tavg'])
    cv = m['city'].get(c, m['cityavg'])
    return math.exp(m['mu'] + yy + tv + m['fuels'][f] + m['auto'] * a + m['km'] * min(km, 200000) / 10000 + m['own'][min(o, 3) - 1] + cv)


def match_trim(m, variant):
    s = (variant or '').lower().replace('(o)', ' o ')
    s = re.sub(r'\boption(al)?\b|\bopt\b', ' o ', s)
    toks = [t for t in re.split(r'[\s/]+', s) if t and t not in NOISE and not re.fullmatch(r'\d+(\.\d+)?l?|\d+(\.\d+)?\s*kw', t)]
    cand = re.sub(r'[^a-z0-9+]', '', ''.join(toks))
    best = None
    for t in m['trims']:
        k = t['k']
        if k != '_other' and cand.startswith(k) and (best is None or len(k) > len(best)):
            best = k
    return best


def main():
    cw, cd, val = load()
    rows, drop = clean_cw(cw)
    models, out_cars, checks = {}, [], {}
    cd_by = defaultdict(list)
    for r in cd:
        cd_by[r['key']].append(r)
    val_by = {v['profileId']: v for v in val}
    rnd = random.Random(7)
    tot_cd, tot_val = [], []
    tot_ask = []
    for key, (name, _, cdnames) in CARS.items():
        rs = rows.get(key, [])
        if len(rs) < 80:
            print('skip', key, len(rs)); continue
        m0, _ = fit([dict(r) for r in rs])          # CarWale alone: gives the trim names to match against
        disp = {t['k']: t['name'] for t in m0['trims']}
        cdrows = []
        for r in cd_by.get(key, []):
            if r.get('model') not in cdnames:
                continue
            f = fuel_of(r.get('ft')); km = num(r.get('km')); p = r.get('price'); y = r.get('myear')
            if not f or km is None or not p or km > 250000 or p < 50000 or not y or y < 2010:
                continue
            t = match_trim(m0, r.get('variantName'))
            cdrows.append({'id': 'cd%s' % r.get('usedCarId'), 'p': p, 'y': y, 'trim': disp.get(t, 'Other') if t else 'Other', 'f': f,
                           'a': auto_of(r.get('tt')), 'km': km, 'o': min(int(r.get('owner') or 1), 3), 'c': r['qcity'], 's': 1,
                           'var': re.sub(r'\s*BS-?(IV|VI)\b', '', r.get('variantName') or '').strip()})
        m, rs = fit(rs + cdrows)
        # how CarDekho's asking prices sit against CarWale's for the same car (the site term), and the fit on each site
        ratios = [math.exp(r['res']) for r in rs if r.get('s') and r['kept']]
        inband = sum(1 for r in rs if r.get('s') and r['kept'] and abs(r['res']) <= 0.6745 * m['sigma'])
        comps_cd = [[1, r['y'], r['var'], r['f'], r['a'], round(r['km'] / 1000, 1), r['o'], r['c'], round(r['p'] / 1000), r['t']]
                    for r in rs if r.get('s') and r['kept']]
        tot_cd += ratios
        # CarWale valuation check
        vr = []
        for r in rs:
            v = val_by.get(r['id']) if not r.get('s') else None
            if v and v.get('fair'):
                pr = predict(m, r['y'], r['t'], r['f'], r['a'], r['km'], r['o'], r['c'])
                if pr:
                    vr.append((v['fair'] / pr, v['good'] / pr if v.get('good') else None, r['p'] / v['fair'], r['p'] / pr))
        tot_val += vr
        tot_ask += [math.exp(r['res']) for r in rs if r['kept']]
        checks[key] = {'cd_n': len(ratios), 'cd_median': st.median(ratios) if ratios else None,
                       'cd_inband': inband / len(ratios) if ratios else None,
                       'val_n': len(vr), 'val_fair_median': st.median([a for a, _, _, _ in vr]) if vr else None,
                       'val_good_median': st.median([b for _, b, _, _ in vr if b]) if vr else None}
        # comparables: CarWale rows sampled per year, plus all CarDekho rows
        kept = [r for r in rs if r['kept'] and not r.get('s')]
        by_y = defaultdict(list)
        for r in kept:
            by_y[r['y']].append(r)
        pick = []
        for yy, lst in by_y.items():
            rnd.shuffle(lst); pick += lst[:max(6, round(140 * len(lst) / len(kept)))]
        comps = [[0, r['y'], r['trim'], r['f'], r['a'], round(r['km'] / 1000, 1), r['o'], r['c'], round(r['p'] / 1000), r['t']] for r in pick]
        m.update({'key': key, 'name': name, 'comps': comps + comps_cd, 'listings': len(rs), 'check': checks[key]})
        out_cars.append(m)
        print(f"{key:14s} n={m['n']:4d} sigma={m['sigma']:.3f} km={m['km']:+.3f} o2={m['own'][1]:+.3f} o3={m['own'][2]:+.3f} auto={m['auto']:+.3f} "
              f"cd={checks[key]['cd_n']} med={checks[key]['cd_median'] or 0:.3f} inband={checks[key]['cd_inband'] or 0:.2f} "
              f"val={checks[key]['val_n']} fair={checks[key]['val_fair_median'] or 0:.3f} good={checks[key]['val_good_median'] or 0:.3f}")
    meta = {'date': DATE, 'cities': CITIES, 'drop': dict(drop),
            'listings': sum(c['listings'] for c in out_cars), 'fit_n': sum(c['n'] for c in out_cars),
            'cw_n': sum(c['n_cw'] for c in out_cars), 'cd_fit_n': sum(c['n_cd'] for c in out_cars),
            'cd_n': len(tot_cd), 'cd_median': st.median(tot_cd) if tot_cd else None,
            'site_median_cd_over_cw': st.median([c['site'] for c in out_cars]),
            'val_n': len(tot_val), 'val_fair_median': st.median([a for a, _, _, _ in tot_val]) if tot_val else None,
            'val_good_median': st.median([b for _, b, _, _ in tot_val if b]) if tot_val else None,
            'val_ask_over_fair': st.median([c for _, _, c, _ in tot_val]) if tot_val else None,
            'val_ask_over_pred': st.median([d for _, _, _, d in tot_val]) if tot_val else None,
            'sigma_median': st.median([c['sigma'] for c in out_cars]), 'cd_fit': sum(c['n_cd'] for c in out_cars)}
    json.dump({'meta': meta, 'cars': out_cars}, open(OUT, 'w'), separators=(',', ':'))
    print(json.dumps(meta))


if __name__ == '__main__':
    main()
