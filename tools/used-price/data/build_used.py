"""Used Price: fit an asking-price model for every car listed used in India, check it, and write the tool's data.

Usage:
  python3 -I build_used.py <scrape dir> <tool dir>    fit from a fresh scrape (cw.json, cd.json, log.json from scrape_used.py)
  python3 -I build_used.py --snapshot <tool dir>      refit from the trimmed copy kept in <tool dir>/data/snapshot

Writes, in <tool dir>/data:
  index.json       makes, models, cities and checks (inlined into index.html by inline_data.py)
  m/<make>.json    each make's price models and sample listings (fetched by the page when that make is picked)
  snapshot/*.gz    the listings used, trimmed, so the fit can be rerun (written from a fresh scrape only)

Model, per car (a model family as CarWale groups it, e.g. Hyundai Creta, every generation), on the log of the asking price:
  level + age slope + a deviation per model year + generation + trim name + version (generation and trim)
  + fuel + gearbox (manual, AMT, automatic) + km (per 10,000, capped at 200,000) + 2nd owner + 3rd owner or more
  + city (one national set of city effects, fitted jointly with every car)
Every term but the level is a ridge (Gaussian prior) term, so a car with few listings borrows strength from the rest:
year, generation, trim and version terms are pulled toward 0 (year terms toward the national curve), the age slope
toward that of cars at the same price level, and fuel, gearbox, km and owner terms toward the national values.
Listings more than 3.5 robust SDs off are dropped and the car refitted. The band is the middle half of listings like the
one asked about: +-0.6745 SD, widened by the model's own uncertainty for cars, years and versions with few listings.
Checks: 10% of CarWale listings held out of the fit; CarDekho's listings, a second site; CarWale's own valuation of
each listing.
"""
import gzip, json, math, os, random, re, sys, statistics as st
from collections import Counter, defaultdict
import numpy as np

NOW = 2026
MIN_FIT = 10        # listings a car needs before it gets a price
MIN_CITY = 50       # listings a city needs to be offered by name
K_CITY = 40         # a city's effect is its mean residual shrunk as n / (n + K_CITY)
K_SIG = 20          # a car's spread is shrunk toward the national spread with this many pseudo-listings
TRIM = 3.5
TAU = {'slope': .03, 'year': .06, 'gen': .20, 'trim': .15, 'ver': .07, 'fuel': .12, 'gear': .10, 'km': .008, 'own': .03}
WIDE = {'slope': .15, 'fuel': .5, 'gear': .5, 'km': .05, 'own': .2}   # first pass: national values not known yet
FUELS = ['Petrol', 'Diesel', 'CNG', 'Electric', 'Hybrid']
GEARS = ['Manual', 'AMT', 'Automatic']
Z50 = 0.6745
NCR = {'Delhi', 'New Delhi', 'Gurgaon', 'Noida', 'Greater Noida', 'Ghaziabad', 'Faridabad'}   # Delhi NCR: its own age pattern
AGE0 = 6            # cities' age slopes pivot on a 6-year-old car
K_KAPPA = 100       # a city's age slope is shrunk as if it had this many more listings at the usual spread of ages
AMAX = 20           # age, km and NCR tables stop here

# CarWale files a few renamed cars under the old name, and a few cars under another car; these put them where a buyer looks.
MOVE = {  # (make, CarWale root, generation name without years, lower case) -> model it belongs to
    ('Hyundai', 'Elite i20', 'i20'): 'i20',
    ('Maruti Suzuki', 'Alto', 'alto k10'): 'Alto K10',
    ('Mahindra', 'Bolero', 'bolero neo'): 'Bolero Neo',
    ('Tata', 'Tiago', 'tiago nrg'): 'Tiago NRG',
    ('Tata', 'B-class', 'indica'): 'Indica',
}
NAME = {  # (make, model) -> name shown, where CarWale's root name is not what the car is called
    ('Maruti Suzuki', 'Vitara Brezza'): 'Brezza / Vitara Brezza',
    ('Tata', 'Curvv ICE'): 'Curvv',
    ('Tata', 'Vista'): 'Indica Vista',
    ('Tata', 'Grande'): 'Sumo Grande',
    ('Toyota', 'Prado'): 'Land Cruiser Prado',
    ('Volvo', 'EX40'): 'EX40 / XC40 Recharge',
    ('Lexus', 'ES 500e'): 'ES',
    ('Jeep', 'Cherokee'): 'Grand Cherokee',
    ('Ford', 'Fiesta/Classic'): 'Fiesta / Fiesta Classic',
    ('Mahindra', 'Logan/Verito'): 'Verito / Logan',
    ('Mahindra-Renault', 'Verito/Logan'): 'Logan / Verito',
}
CITY_NAME = {  # CarWale's city name -> name shown
    'Bangalore': 'Bengaluru', 'Gurgaon': 'Gurugram', 'Mysore': 'Mysuru', 'Mangalore': 'Mangaluru', 'Belgaum': 'Belagavi',
    'Chhatrapati Sambhaji Nagar': 'Chhatrapati Sambhajinagar (Aurangabad)', 'Ahilya Nagar': 'Ahilyanagar (Ahmednagar)',
    'Prayagraj': 'Prayagraj (Allahabad)', 'Thiruvananthapuram': 'Thiruvananthapuram (Trivandrum)', 'Kochi': 'Kochi (Cochin)',
    'Tiruchirappalli': 'Tiruchirappalli (Trichy)', 'Visakhapatnam': 'Visakhapatnam (Vizag)', 'Vadodara': 'Vadodara (Baroda)',
    'Gulbarga': 'Kalaburagi (Gulbarga)', 'Hubli': 'Hubballi (Hubli)', 'Bokaro Steel City': 'Bokaro',
}
CD_CITY = {'New Delhi': 'Delhi', 'Bengaluru': 'Bangalore', 'Gurugram': 'Gurgaon', 'Ranga reddy': 'Hyderabad'}
CW_F = ['profileId', 'makeName', 'rootName', 'modelName', 'trimName', 'makeYear', 'priceNumeric', 'kmNumeric', 'fuel',
        'transmission', 'ownersId', 'cityName', 'sellerType', 'valuationPrice']
CD_F = ['usedCarId', 'price', 'myear', 'oem', 'model', 'modelName', 'variantName', 'km', 'ft', 'tt', 'owner', 'city', 'utype']
SOURCES = [
    {'name': 'CarWale, used cars for sale in India', 'url': 'https://www.carwale.com/used/', 'used_for': 'every listing, all India: the price model'},
    {'name': 'CarDekho, used cars for sale', 'url': 'https://www.cardekho.com/used-cars+in+india', 'used_for': 'a second site, 12 cities: the check'},
]


# ---------- reading ----------
def num(s):
    try:
        return int(re.sub(r'[^0-9]', '', str(s)))
    except ValueError:
        return None


def fuel_of(s):
    s = (s or '').strip().lower()
    if s.startswith('plug-in') or s.startswith('hybrid'):
        return 'Hybrid'          # strong and plug-in hybrids
    if 'diesel' in s:
        return 'Diesel'          # diesel and mild-hybrid diesel
    if 'petrol' in s:
        return 'Petrol'          # petrol and mild-hybrid petrol
    if s == 'cng':
        return 'CNG'
    if s == 'electric':
        return 'Electric'
    return None                  # LPG, not given


def gear_of(s):
    s = (s or '').strip().lower()
    if s in ('manual', 'clutchless manual (imt)'):
        return 'Manual'
    if 'amt' in s:
        return 'AMT'
    if s.startswith('automatic'):
        return 'Automatic'       # torque converter, DCT, CVT, e-CVT, EV
    return None


def gen_base(m):
    return re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', m or '')).strip()


def gen_years(m):
    b = re.findall(r'\[(\d{4})-(\d{4})\]', m or '')
    return (int(b[-1][0]), int(b[-1][1])) if b else None


def tkey(t):
    s = (t or '').strip().lower().replace('+', ' plus ')
    s = re.sub(r'\s*\(\s*', ' (', s)
    s = re.sub(r'\s*\)\s*', ') ', s)
    return re.sub(r'\s+', ' ', s).strip() or '-'


def alnum(s):
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', (s or '').lower()).strip('-')


def load(argv):
    if argv[1] == '--snapshot':
        tool = argv[2]
        snap = os.path.join(tool, 'data', 'snapshot')
        a = json.load(gzip.open(os.path.join(snap, 'cw.json.gz'), 'rt', encoding='utf-8'))
        b = json.load(gzip.open(os.path.join(snap, 'cd.json.gz'), 'rt', encoding='utf-8'))
        return [dict(zip(a['fields'], r)) for r in a['rows']], [dict(zip(b['fields'], r)) for r in b['rows']], a['date'], tool, False
    src, tool = argv[1], argv[2]
    cw = json.load(open(os.path.join(src, 'cw.json'), encoding='utf-8'))
    cd = json.load(open(os.path.join(src, 'cd.json'), encoding='utf-8'))
    log = json.load(open(os.path.join(src, 'log.json'), encoding='utf-8'))
    cw = [{k: r.get(k) for k in CW_F} for r in cw]
    for r in cw:
        r['priceNumeric'], r['kmNumeric'] = num(r['priceNumeric']), num(r['kmNumeric'])
    cd = [{k: r.get(k) for k in CD_F} for r in cd]
    # the snapshot's order (by listing id), so a build from it is byte-for-byte the same as one from the download
    cw = sorted(cw, key=lambda r: str(r[CW_F[0]]))
    cd = sorted(cd, key=lambda r: str(r[CD_F[0]]))
    return cw, cd, log['date'], tool, True


def write_snapshot(tool, cw, cd, date):
    snap = os.path.join(tool, 'data', 'snapshot')
    os.makedirs(snap, exist_ok=True)
    for name, rows, fields in (('cw', cw, CW_F), ('cd', cd, CD_F)):
        rows = sorted(rows, key=lambda r: str(r[fields[0]]))
        body = json.dumps({'date': date, 'fields': fields, 'rows': [[r[k] for k in fields] for r in rows]}, separators=(',', ':'))
        with gzip.GzipFile(os.path.join(snap, name + '.json.gz'), 'wb', mtime=0) as f:
            f.write(body.encode('utf-8'))


def clean(cw):
    rows, drop = [], Counter()
    for r in cw:
        y, p, km = r['makeYear'], r['priceNumeric'], r['kmNumeric']
        f, g = fuel_of(r['fuel']), gear_of(r['transmission'])
        if not y or y < 2000 or y > NOW:
            drop['built before 2000'] += 1; continue
        if not f:
            drop['fuel LPG or not given'] += 1; continue
        if not g:
            drop['gearbox not given'] += 1; continue
        if not p or p < 30000 or p > 100000000:
            drop['price under 30,000 or over 10 crore'] += 1; continue
        if km is None or km > 300000 or (km < 500 and y <= NOW - 2):
            drop['km over 3 lakh, missing, or under 500 on a car 2 or more years old'] += 1; continue
        make, root, gen = r['makeName'].strip(), r['rootName'].strip(), re.sub(r'\s+', ' ', (r['modelName'] or '').strip())
        fam = MOVE.get((make, root, gen_base(gen).lower()), root)
        rows.append({'id': r['profileId'], 'make': make, 'fam': fam, 'root': root, 'gen': gen, 'tk': tkey(r['trimName']),
                     'traw': (r['trimName'] or '').strip(), 'y': y, 'p': p, 'km': km, 'f': f, 'g': g,
                     'o': min(max(int(r['ownersId'] or 1), 1), 3), 'city': (r['cityName'] or '').strip(), 'val': r['valuationPrice'],
                     's': 1 if r['sellerType'] == 1 else 2})   # 1 dealer, 2 owner
    return rows, drop


def dedupe(rows, key):
    """One car listed more than once counts once: dealers often post the same car in several cities, or post it twice.
    Same make, model, version, year, price, km, fuel, gearbox, owners and seller = the same car. A car listed in up to
    three cities is kept in the one with the most listings; one listed in more keeps no city (its price is national)."""
    ccount = Counter(r['city'] for r in rows)
    grp = defaultdict(list)
    for r in rows:
        grp[key(r)].append(r)
    out = []
    for v in grp.values():
        cities = sorted({r['city'] for r in v}, key=lambda c: (-ccount[c], c))
        if len(cities) > 3:
            keep = dict(min(v, key=lambda r: str(r['id'])), city='')
        else:
            keep = min((r for r in v if r['city'] == cities[0]), key=lambda r: str(r['id']))
        out.append(keep)
    return out, len(rows) - len(out)


CW_SAME = lambda r: (r['make'], r['root'], r['gen'], r['traw'], r['y'], r['p'], r['km'], r['f'], r['g'], r['o'], r['s'])
CD_SAME = lambda r: (r['make'], r['fam'], r['variant'], r['y'], r['p'], r['km'], r['f'], r['g'], r['o'], r['s'])


# ---------- one car ----------
class Car:
    def __init__(self, make, fam, rows):
        self.make, self.fam, self.rows = make, fam, rows
        self.years = sorted({r['y'] for r in rows})
        self.gens = sorted({r['gen'] for r in rows})
        self.trims = sorted({r['tk'] for r in rows})
        self.vers = sorted({(r['gen'], r['tk']) for r in rows})
        self.fuels = [f for f in FUELS[1:] if any(r['f'] == f for r in rows)]
        self.gears = [g for g in GEARS[1:] if any(r['g'] == g for r in rows)]
        self.cols = ([('a', None), ('s', None)] + [('y', v) for v in self.years] + [('gen', v) for v in self.gens]
                     + [('trim', v) for v in self.trims] + [('ver', v) for v in self.vers] + [('fuel', v) for v in self.fuels]
                     + [('gear', v) for v in self.gears] + [('km', None), ('own', 2), ('own', 3)])
        self.ix = {c: i for i, c in enumerate(self.cols)}
        self.X = self.xmat(rows)
        self.y = np.log([r['p'] for r in rows])
        self.age = np.array([NOW - r['y'] for r in rows], float)

    def xrow(self, y, gen, tk, f, g, km, o, x=None):
        x = np.zeros(len(self.cols)) if x is None else x
        x[0] = 1; x[1] = NOW - y
        for key in (('y', y), ('gen', gen), ('trim', tk), ('ver', (gen, tk)), ('fuel', f), ('gear', g), ('own', o)):
            j = self.ix.get(key)
            if j is not None:
                x[j] = 1
        x[self.ix[('km', None)]] = min(km, 200000) / 1e4
        return x

    def xmat(self, rows):
        X = np.zeros((len(rows), len(self.cols)))
        for i, r in enumerate(rows):
            self.xrow(r['y'], r['gen'], r['tk'], r['f'], r['g'], r['km'], r['o'], X[i])
        return X

    def priors(self, P, sig2, wide):
        p = len(self.cols)
        m, lam = np.zeros(p), np.zeros(p)
        t = dict(TAU, **(WIDE if wide else {}))
        for j, (k, v) in enumerate(self.cols):
            if k == 'a':
                continue
            if k == 's':
                m[j] = P['slope'](self.level(P)); lam[j] = sig2 / t['slope'] ** 2
            elif k == 'y':
                m[j] = P['ydev'].get(NOW - v, 0.0); lam[j] = sig2 / t['year'] ** 2
            elif k in ('gen', 'trim', 'ver'):
                lam[j] = sig2 / t[k] ** 2
            elif k == 'fuel':
                m[j] = P['fuel'].get(v, 0.0); lam[j] = sig2 / t['fuel'] ** 2
            elif k == 'gear':
                m[j] = P['gear'].get(v, 0.0); lam[j] = sig2 / t['gear'] ** 2
            elif k == 'km':
                m[j] = P['km']; lam[j] = sig2 / t['km'] ** 2
            elif k == 'own':
                m[j] = P['own'][v]; lam[j] = sig2 / t['own'] ** 2
        return m, lam

    def level(self, P):
        """Rough price level: the mean log asking price brought to 3 years old with the national slope."""
        return float(np.mean(self.y + P['slope0'] * (self.age - 3)))

    def fit(self, P, C, sig2_g, wide=False):
        off = np.array([city_off(r, C) for r in self.rows])
        keep = np.ones(len(self.rows), bool)
        sig2 = sig2_g
        for it in range(4):
            m, lam = self.priors(P, sig2, wide)
            Xk = self.X[keep]
            A = Xk.T @ Xk + np.diag(lam)
            b = np.linalg.solve(A, Xk.T @ (self.y[keep] - off[keep]) + lam * m)
            res = self.y - off - self.X @ b
            mad = 1.4826 * float(np.median(np.abs(res - np.median(res[keep]))))
            sig2 = (len(res) * mad ** 2 + K_SIG * sig2_g) / (len(res) + K_SIG)
            if it < 3:
                keep = np.abs(res) <= TRIM * max(math.sqrt(sig2), 0.04)
        self.b, self.A, self.sig2, self.keep, self.res, self.off = b, A, sig2, keep, res, off
        self.cov = sig2 * np.linalg.inv(A)
        self.m_prior = m
        return self

    def coef(self, k, v=None):
        j = self.ix.get((k, v))
        return float(self.b[j]) if j is not None else 0.0


def prior_fns(slope0, a, b):
    return lambda lev: float(np.clip(a + b * lev, -0.30, -0.02))


def national(cars, P):
    """National values the cars are pulled toward, from the first, loosely tied pass."""
    big = [c for c in cars if c.keep.sum() >= 150 and max(c.years) - min(c.years) >= 4]
    lv = np.array([c.level(P) for c in big]); sl = np.array([c.coef('s') for c in big]); w = np.array([c.keep.sum() for c in big], float)
    W = np.sqrt(w)
    B = np.linalg.lstsq(np.c_[np.ones(len(lv)), lv] * W[:, None], sl * W, rcond=None)[0]
    out = {'slope0': float(np.average(sl, weights=w)), 'slope_ab': [float(B[0]), float(B[1])]}
    out['slope'] = prior_fns(out['slope0'], B[0], B[1])
    fuel, gear = {}, {}
    for f in FUELS[1:]:
        xs = [(c.coef('fuel', f), min(sum(1 for r, k in zip(c.rows, c.keep) if k and r['f'] == f), sum(1 for r, k in zip(c.rows, c.keep) if k and r['f'] == 'Petrol'))) for c in cars]
        xs = [(v, n) for v, n in xs if n >= 20]
        fuel[f] = float(np.average([v for v, _ in xs], weights=[n for _, n in xs])) if xs else 0.0
    for g in GEARS[1:]:
        xs = [(c.coef('gear', g), min(sum(1 for r, k in zip(c.rows, c.keep) if k and r['g'] == g), sum(1 for r, k in zip(c.rows, c.keep) if k and r['g'] == 'Manual'))) for c in cars]
        xs = [(v, n) for v, n in xs if n >= 20]
        gear[g] = float(np.average([v for v, _ in xs], weights=[n for _, n in xs])) if xs else 0.0
    mid = [c for c in cars if c.keep.sum() >= 100]
    wn = [c.keep.sum() for c in mid]
    out['fuel'], out['gear'] = fuel, gear
    out['km'] = float(np.average([c.coef('km') for c in mid], weights=wn))
    out['own'] = {2: float(np.average([c.coef('own', 2) for c in mid], weights=wn)), 3: float(np.average([c.coef('own', 3) for c in mid], weights=wn))}
    yd = defaultdict(list)
    for c in big:
        cnt = Counter(r['y'] for r, k in zip(c.rows, c.keep) if k)
        for y in c.years:
            if cnt[y] >= 10:
                yd[NOW - y].append((c.coef('y', y), cnt[y]))
    out['ydev'] = {a: float(np.average([v for v, _ in xs], weights=[n for _, n in xs])) for a, xs in yd.items() if sum(n for _, n in xs) >= 100}
    out['sig2'] = float(np.median([c.sig2 for c in big]))
    return out


def city_off(r, C):
    """A city's effect on a listing: its level, its own slope with age, and in Delhi NCR an age pattern by fuel."""
    a = NOW - r['y']
    v = C['c'].get(r['city'], 0.0) + C['k'].get(r['city'], 0.0) * (a - AGE0)
    if r['city'] in NCR:
        v += C['d']['D' if r['f'] == 'Diesel' else 'P'][min(a, AMAX)]
    return v


def update_city(cars, C):
    pts = []
    for c in cars:
        pr = c.y - c.X @ c.b
        for r, e, k in zip(c.rows, pr, c.keep):
            if k:
                pts.append((r['city'], NOW - r['y'], 'D' if r['f'] == 'Diesel' else 'P', float(e)))
    cc, kk, dd = dict(C['c']), dict(C['k']), {f: list(v) for f, v in C['d'].items()}
    for _ in range(4):
        s, n = defaultdict(float), Counter()
        for city, a, fc, e in pts:
            s[city] += e - kk.get(city, 0.0) * (a - AGE0) - (dd[fc][min(a, AMAX)] if city in NCR else 0.0)
            n[city] += 1
        cc = {k: s[k] / (n[k] + K_CITY) for k in s}
        sxy, sxx = defaultdict(float), defaultdict(float)
        for city, a, fc, e in pts:
            if city not in NCR:
                sxy[city] += (a - AGE0) * (e - cc[city]); sxx[city] += (a - AGE0) ** 2
        kk = {k: sxy[k] / (sxx[k] + K_KAPPA * 16) for k in sxy}
        s2, n2 = defaultdict(float), Counter()
        for city, a, fc, e in pts:
            if city in NCR:
                s2[(fc, min(a, AMAX))] += e - cc[city]; n2[(fc, min(a, AMAX))] += 1
        for fc in 'DP':
            raw = [s2[(fc, a)] / (n2[(fc, a)] + 30) if n2[(fc, a)] >= 5 else None for a in range(AMAX + 1)]
            last = 0.0
            for a in range(AMAX + 1):          # past the last age with listings, hold the last value
                raw[a] = last = raw[a] if raw[a] is not None else last
            first = next((v for v, a in zip(raw, range(AMAX + 1)) if n2[(fc, a)] >= 5), 0.0)
            for a in range(AMAX + 1):
                if n2[(fc, a)] >= 5:
                    break
                raw[a] = first
            w = [n2[(fc, a)] + 1 for a in range(AMAX + 1)]
            sm = [sum(raw[j] * w[j] for j in range(max(a - 1, 0), min(a + 2, AMAX + 1))) /
                  sum(w[j] for j in range(max(a - 1, 0), min(a + 2, AMAX + 1))) for a in range(AMAX + 1)]
            for a in range(1, AMAX + 1):      # an older car never gains from being in NCR: the few old listings there are noise
                sm[a] = min(sm[a], sm[a - 1])
            dd[fc] = sm
        tot = sum(n2.values())
        mean = sum(dd[fc][a] * k for (fc, a), k in n2.items()) / tot if tot else 0.0
        dd = {fc: [v - mean for v in dd[fc]] for fc in dd}
    N = sum(n.values())
    mc = sum(cc[k] * n[k] for k in cc) / N
    nk = sum(n[k] for k in kk)
    mk = sum(kk[k] * n[k] for k in kk) / nk if nk else 0.0
    return {'c': {k: v - mc for k, v in cc.items()}, 'k': {k: v - mk for k, v in kk.items()}, 'd': dd, 'n': dict(n)}


def spread(cars, sig2_g):
    """How the spread of asking prices grows with age, km, owners and seller (national multipliers), and each car's spread at 1."""
    H = {'age': [1.0] * (AMAX + 1), 'km': [1.0] * 9, 'own': [1.0] * 3, 'sel': [1.0] * 2}
    keyf = {'age': lambda r: min(NOW - r['y'], AMAX), 'km': lambda r: min(r['km'] // 25000, 8), 'own': lambda r: r['o'] - 1,
            'sel': lambda r: r['s'] - 1}
    hm = lambda r: H['age'][keyf['age'](r)] * H['km'][keyf['km'](r)] * H['own'][keyf['own'](r)] * H['sel'][keyf['sel'](r)]
    pts = []
    for c in cars:
        med = float(np.median(c.res[c.keep]))
        for r, e in zip(c.rows, c.res):
            pts.append((c, r, abs(float(e) - med)))
    for c in cars:
        c.sd_ref = math.sqrt(c.sig2)
    for _ in range(4):
        for name in ('age', 'km', 'own', 'sel'):
            z = defaultdict(list)
            for c, r, e in pts:
                z[keyf[name](r)].append(e / (c.sd_ref * hm(r) / H[name][keyf[name](r)]) / Z50)
            new = []
            for i in range(len(H[name])):
                v = float(np.median(z[i])) if z[i] else 1.0
                new.append((v * len(z[i]) + 1.0 * 50) / (len(z[i]) + 50))
            if name == 'age':
                new = [float(np.mean(new[max(i - 1, 0):i + 2])) for i in range(len(new))]
            allv = [new[keyf[name](r)] for _, r, _ in pts]
            g = float(np.median(allv))
            H[name] = [v / g for v in new]
        by = defaultdict(list)
        for c, r, e in pts:
            by[id(c)].append(e / hm(r) / Z50)
        for c in cars:
            v = by[id(c)]
            mad = float(np.median(v))
            c.sd_ref = math.sqrt((len(v) * mad ** 2 + K_SIG * sig2_g) / (len(v) + K_SIG))
    return {k: [round(x, 4) for x in v] for k, v in H.items()}


def fit_all(rows, log=print):
    by = defaultdict(list)
    for r in rows:
        by[(r['make'], r['fam'])].append(r)
    cars = [Car(mk, fam, rs) for (mk, fam), rs in sorted(by.items()) if len(rs) >= MIN_FIT]
    P0 = {'slope0': -0.09, 'slope': lambda lev: -0.09, 'ydev': {}, 'fuel': {}, 'gear': {}, 'km': -0.02, 'own': {2: -0.03, 3: -0.06}}
    C = {'c': {}, 'k': {}, 'd': {'D': [0.0] * (AMAX + 1), 'P': [0.0] * (AMAX + 1)}}
    for c in cars:
        c.fit(P0, C, 0.0144, wide=True)
    P = national(cars, P0)
    ccount = Counter(r['city'] for r in rows if r['city'])
    for it in range(5):
        for c in cars:
            c.fit(P, C, P['sig2'])
        C = update_city(cars, C)
        big = [k for k in C['c'] if ccount[k] >= MIN_CITY]
        log(f'  pass {it + 1}: city level sd {np.std([C["c"][k] for k in big]):.4f}, '
            f'age slope sd {np.std([C["k"].get(k, 0) for k in big]):.4f}, NCR 12-year-old petrol {C["d"]["P"][12]:+.3f}')
    for c in cars:
        c.fit(P, C, P['sig2'])
    P['H'] = spread(cars, P['sig2'])
    return cars, P, C, ccount


# ---------- what the page gets ----------
def gen_label(gen, fam, root):
    yrs = gen_years(gen)
    base = gen_base(gen)
    rest = base
    for name in sorted({fam, root}, key=len, reverse=True):
        rest = re.sub(re.escape(name), '', rest, flags=re.I)
    rest = re.sub(r'\s+', ' ', rest).strip(' -')
    yt = f'{yrs[0]}–{yrs[1]}' if yrs else ''
    return (rest + ' ' + yt).strip() or 'latest model'


def trim_name(t):
    s = (t.replace('-', ' ') if '--' in t else t).strip() or '-'      # '300d--amg-line' -> '300d AMG Line'
    s = re.sub(r'\s+', ' ', s)
    if s == s.lower() and re.search('[a-z]', s):       # CarWale has a few names in lower case only
        s = ' '.join(w.upper() if w.isalpha() and len(w) <= 3 else w.capitalize() if w.isalpha() else w for w in s.split())
    return s


def car_name(make, fam, rows):
    if (make, fam) in NAME:
        return NAME[(make, fam)]
    bases = Counter(gen_base(r['gen']) for r in rows)
    same = [(b, n) for b, n in bases.most_common() if alnum(b) == alnum(fam)]
    return same[0][0] if same else fam


def export(c, P):
    rows = c.rows
    kept = [r for r, k in zip(rows, c.keep) if k]
    cnt = Counter(r['y'] for r in kept)
    big = len(rows) >= 100
    offer = [y for y in c.years if cnt[y] >= (3 if big else 1)] or sorted(cnt)
    years = [y for y in range(min(offer), max(offer) + 1)   # gaps of up to 2 years are filled; longer ones are another car's years
             if y in offer or any(a < y < b and b - a <= 3 for a, b in zip(offer, offer[1:]))]
    vix = {v: i for i, v in enumerate(c.vers)}
    disp = defaultdict(Counter)
    for r in rows:
        disp[r['tk']][r['traw'] or '-'] += 1
    veff = {v: c.coef('gen', v[0]) + c.coef('trim', v[1]) + c.coef('ver', v) for v in c.vers}
    # a version's effect is known only relative to the others (the level absorbs any shift), so its uncertainty is that
    # of the version against the car's average mix of versions
    ubar = np.zeros(len(c.cols))
    for r in kept:
        for key in (('gen', r['gen']), ('trim', r['tk']), ('ver', (r['gen'], r['tk']))):
            ubar[c.ix[key]] += 1 / len(kept)
    vse = {}
    for v in c.vers:
        u = -ubar.copy()
        for key in (('gen', v[0]), ('trim', v[1]), ('ver', v)):
            u[c.ix[key]] += 1
        vse[v] = math.sqrt(max(float(u @ c.cov @ u), 0.0))
    vyears = defaultdict(set)
    vn = Counter()
    for r in kept:
        vyears[(r['gen'], r['tk'])].add(r['y']); vn[(r['gen'], r['tk'])] += 1
    fmode = {v: Counter(r['f'] for r in kept if (r['gen'], r['tk']) == v).most_common(1) for v in c.vers}
    gmode = {v: Counter(r['g'] for r in kept if (r['gen'], r['tk']) == v).most_common(1) for v in c.vers}
    gspan = {}                 # the years a generation was sold: its bracket, else where most of its listings sit
    for gen in c.gens:
        ys = sorted(r['y'] for r in kept if r['gen'] == gen) or sorted(r['y'] for r in rows if r['gen'] == gen)
        b = gen_years(gen)
        if b:
            gspan[gen] = (b[0] - 1, b[1] + 1)
        else:                  # the shortest run of years holding 90% of its listings (a few listings carry a wrong year)
            k = max(1, math.ceil(0.9 * len(ys)))
            i = min(range(len(ys) - k + 1), key=lambda i: (ys[i + k - 1] - ys[i], -i))
            gspan[gen] = (ys[i] - 1, ys[i + k - 1] + 1)
    a, s = c.coef('a'), c.coef('s')
    Y = {}
    for y in years:
        near = [r for r in kept if abs(r['y'] - y) <= 1]
        here = [r for r in kept if r['y'] == y]
        pool = here or near or kept
        ve = [veff[(r['gen'], r['tk'])] for r in pool]
        tavg = float(np.mean(ve))
        vvar = float(np.var(ve)) if len(ve) > 1 else TAU['ver'] ** 2 + TAU['trim'] ** 2
        # model uncertainty for a typical listing of that year, version not known
        x = np.zeros(len(c.cols))
        for r in pool:
            x += c.xrow(y, r['gen'], r['tk'], r['f'], r['g'], r['km'], 1)
        x /= len(pool)
        x[c.ix[('km', None)]] = 0; x[c.ix[('own', 2)]] = 0; x[c.ix[('own', 3)]] = 0
        j = c.ix.get(('y', y))
        var = max(float(x @ c.cov @ x), 0.0) + (0 if j is not None else TAU['year'] ** 2)
        d = c.coef('y', y) if j is not None else P['ydev'].get(NOW - y, 0.0)
        # fuels and gearboxes seen within a year either side, most common first
        fs = [f for f, _ in sorted(Counter(r['f'] for r in (near or kept)).items(), key=lambda x: (-x[1], FUELS.index(x[0])))]
        gs = [g for g, _ in sorted(Counter(r['g'] for r in (near or kept)).items(), key=lambda x: (-x[1], GEARS.index(x[0])))]
        vl = [vix[v] for v in c.vers if vn[v] and (y in vyears[v] or (y - 1 in vyears[v] and y + 1 in vyears[v]))
              and gspan[v[0]][0] <= y <= gspan[v[0]][1]]
        vl.sort(key=lambda i: veff[c.vers[i]])
        kms = [r['km'] for r in here] or [r['km'] for r in near]
        Y[str(y)] = [round(a + s * (NOW - y) + d, 4), len(here), round(tavg, 4), round(vvar, 5), round(math.sqrt(var), 4),
                     int(round(st.median(kms) / 1000) * 1000) if kms else int(min(10000 * max(NOW - y, 1), 150000)),
                     [FUELS.index(f) for f in fs], [GEARS.index(g) for g in gs], vl]
    V = []
    for v in c.vers:
        V.append([trim_name(disp[v[1]].most_common(1)[0][0]), gen_label(v[0], c.fam, c.rows[0]['root']), round(veff[v], 4), round(vse[v], 4), vn[v],
                  FUELS.index(fmode[v][0][0]) if fmode[v] else 0, GEARS.index(gmode[v][0][0]) if gmode[v] else 0])
    # sample listings for "similar cars": up to 4 per year, fuel and gearbox, then at most 150
    rnd = random.Random(f'{c.make}|{c.fam}')
    grp = defaultdict(list)
    for r in kept:
        grp[(r['y'], r['f'], r['g'])].append(r)
    pick = []
    for k in sorted(grp):
        lst = sorted(grp[k], key=lambda r: r['id'])
        rnd.shuffle(lst)
        pick += lst[:4]
    if len(pick) > 150:
        pick = sorted(rnd.sample(pick, 150), key=lambda r: r['id'])
    comps = [[r['y'], vix[(r['gen'], r['tk'])], FUELS.index(r['f']), GEARS.index(r['g']), round(r['km'] / 1000, 1), r['o'],
              r['city'], round(r['p'] / 1000)] for r in sorted(pick, key=lambda r: (r['y'], r['p']))]
    return {
        'name': car_name(c.make, c.fam, rows), 'fit': 1, 'n': len(kept), 'all': len(rows), 'sd': round(c.sd_ref, 4),
        'years': Y, 'vers': V,
        'fuels': {f: round(c.coef('fuel', f), 4) for f in FUELS if f == 'Petrol' or f in c.fuels},
        'gears': {g: round(c.coef('gear', g), 4) for g in GEARS if g == 'Manual' or g in c.gears},
        'km': round(c.coef('km'), 5), 'own': [0, round(c.coef('own', 2), 4), round(c.coef('own', 3), 4)],
        'comps': comps,
    }


THIN_OFF = math.log(3)   # a thin model's listing priced over 3 times above or below the others' (age-adjusted) is a typo


def export_thin(make, fam, rows, slope):
    allrows = rows
    if len(rows) >= 3:   # too few to fit, but a listing far off the others is still left out
        adj = [math.log(r['p']) - slope * (NOW - r['y']) for r in rows]
        mid = float(np.median(adj))
        rows = [r for r, a in zip(rows, adj) if abs(a - mid) <= THIN_OFF]
    rows = sorted(rows, key=lambda r: (r['y'], r['p']))
    vers = sorted({(r['gen'], r['tk']) for r in rows})
    vix = {v: i for i, v in enumerate(vers)}
    raw = {v: next(r['traw'] for r in rows if (r['gen'], r['tk']) == v) or '-' for v in vers}
    return {'name': car_name(make, fam, rows), 'fit': 0, 'n': len(rows), 'all': len(allrows),
            'vers': [[trim_name(raw[v]), gen_label(v[0], fam, rows[0]['root']), 0, 0, 0, 0, 0] for v in vers],
            'comps': [[r['y'], vix[(r['gen'], r['tk'])], FUELS.index(r['f']), GEARS.index(r['g']), round(r['km'] / 1000, 1), r['o'],
                       r['city'], round(r['p'] / 1000)] for r in rows]}


def predict(m, G, y, ver, f, g, km, o, city, sel):
    """The page's own sum (index.html typical()), in Python, so the checks test what the page shows."""
    Yr = m['years'].get(str(y))
    if not Yr or f not in m['fuels'] or g not in m['gears']:
        return None
    base, n, tavg, vvar, se = Yr[0], Yr[1], Yr[2], Yr[3], Yr[4]
    if ver is None:
        ve, var = tavg, vvar
    else:
        ve, var = m['vers'][ver][2], m['vers'][ver][3] ** 2
    a = NOW - y
    cty = G['cities'].get(city)
    if cty:
        ce = cty[0] + cty[1] * (a - AGE0) + (G['ncr']['D' if f == 'Diesel' else 'P'][min(a, AMAX)] if cty[2] else 0.0)
        cvar = 0.0
    else:                                   # another city: the national average, and the spread between cities
        ce = 0.0
        cvar = G['cvar'][0] + G['cvar'][1] * (a - AGE0) ** 2
    H = G['H']
    sd = m['sd'] * H['age'][min(a, AMAX)] * H['km'][min(km // 25000, 8)] * H['own'][o - 1] * H['sel'][sel - 1]
    mu = base + ve + m['fuels'][f] + m['gears'][g] + m['km'] * min(km, 200000) / 1e4 + m['own'][o - 1] + ce
    w = Z50 * math.sqrt(sd ** 2 + se ** 2 + var + cvar)
    return math.exp(mu), w


def page_ctx(C, P, ccount):
    """What the page holds for every car: the cities offered by name, Delhi NCR's age pattern, the spread multipliers."""
    ok = [k for k in C['c'] if k and ccount[k] >= MIN_CITY]
    cities = {k: [C['c'][k], C['k'].get(k, 0.0), 1 if k in NCR else 0] for k in ok}
    w = np.array([ccount[k] for k in ok], float)
    cv = float(np.average((np.array([C['c'][k] for k in ok]) - np.average([C['c'][k] for k in ok], weights=w)) ** 2, weights=w))
    ks = [k for k in ok if k not in NCR]
    wk = np.array([ccount[k] for k in ks], float)
    kv = float(np.average(np.array([C['k'].get(k, 0.0) for k in ks]) ** 2, weights=wk))
    return {'cities': cities, 'ncr': C['d'], 'H': P['H'], 'cvar': [cv, kv]}


# ---------- checks ----------
def check_rows(models, G, test, use_ver=True):
    out = []
    for r in test:
        m = models.get((r['make'], r['fam']))
        if not m or not m['fit']:
            continue
        ver = m['_vix'].get((r['gen'], r['tk'])) if use_ver else None
        if use_ver and ver is None:
            continue
        pr = predict(m, G, r['y'], ver, r['f'], r['g'], r['km'], r['o'], r['city'], r['s'])
        if not pr:
            continue
        typ, w = pr
        e = math.log(r['p'] / typ)
        out.append((e, abs(e) <= w, m['n'], r))
    return out


def summarise(res):
    if not res:
        return {}
    e = [x[0] for x in res]
    return {'n': len(res), 'in_band': round(sum(1 for x in res if x[1]) / len(res), 3),
            'median_ratio': round(math.exp(st.median(e)), 3), 'median_abs_pct': round((math.exp(st.median([abs(v) for v in e])) - 1) * 100, 1)}


def models_of(cars, P):
    out = {}
    for c in cars:
        m = export(c, P)
        m['_vix'] = {v: i for i, v in enumerate(c.vers)}
        out[(c.make, c.fam)] = m
    return out


def cd_map(cd, rows):
    """CarDekho's model and generation names to CarWale's models."""
    look = {}
    fams = Counter((r['make'], r['fam']) for r in rows)
    gb = defaultdict(Counter)
    for r in rows:
        gb[(r['make'], alnum(gen_base(r['gen'])))][r['fam']] += 1
    for (mk, fam) in fams:
        look.setdefault((mk, alnum(fam)), fam)
    for (mk, b), cnt in gb.items():
        look.setdefault((mk, b), cnt.most_common(1)[0][0])
    for (mk, fam) in NAME:
        look.setdefault((mk, alnum(NAME[(mk, fam)])), fam)
    extra = {('Maruti Suzuki', 'wagonrstingray'): 'Wagon R', ('Toyota', 'hyryder'): 'Urban Cruiser Hyryder',
             ('Mercedes-Benz', 'glaclass'): 'GLA', ('Honda', 'amaze2ndgen'): 'Amaze', ('Tata', 'curvv'): 'Curvv ICE',
             ('Hyundai', 'santroxing'): 'Santro', ('BMW', '3serieslongwheelbase'): '3-Series', ('BMW', '3seriesgranlimousine'): '3-Series'}
    look.update({k: v for k, v in extra.items() if (k[0], v) in fams})
    out = []
    for r in cd:
        mk = (r['oem'] or '').strip()
        mn = re.sub(r'\s*\d{4}-\d{4}$', '', (r['modelName'] or '').strip())
        model = (r['model'] or '').strip()
        short = model[len(mk):].strip() if model.lower().startswith(mk.lower()) else re.sub(r'^\S+\s+', '', model)
        fam = look.get((mk, alnum(mn))) or look.get((mk, alnum(short)))
        f, g = fuel_of(r['ft']), ('Automatic' if (r['tt'] or '').lower().startswith('auto') else 'Manual' if r['tt'] else None)
        km, p, y = num(r['km']), r['price'], r['myear']
        if not fam or not f or not g or km is None or not p or not y or y < 2000 or km > 300000 or p < 30000:
            continue
        city = (r['city'] or '').strip()
        out.append({'id': r['usedCarId'], 'make': mk, 'fam': fam, 'gen': None, 'tk': None, 'y': y, 'p': p, 'km': km, 'f': f, 'g': g,
                    'o': min(max(int(r['owner'] or 1), 1), 3), 'city': CD_CITY.get(city, city), 'variant': r['variantName'],
                    's': 1 if r['utype'] == 'Dealer' else 2})
    return out


def main(argv):
    cw, cd, date, tool, fresh = load(argv)
    if fresh:
        write_snapshot(tool, cw, cd, date)
    rows, drop = clean(cw)
    cities_all = len({r['city'] for r in rows if r['city']})
    rows, drop['the same car listed again'] = dedupe(rows, CW_SAME)
    print('listings', len(cw), 'kept', len(rows), dict(drop))

    # 1. hold-out check: fit on 90%, test the page's sums on the other 10%
    rnd = random.Random(2026)
    ids = sorted(r['id'] for r in rows)
    test_ids = set(rnd.sample(ids, len(ids) // 10))
    train = [r for r in rows if r['id'] not in test_ids]
    test = [r for r in rows if r['id'] in test_ids]
    print('hold-out fit')
    cars, P, C, ccount = fit_all(train)
    G = page_ctx(C, P, ccount)
    mods = models_of(cars, P)
    ho = check_rows(mods, G, test, True)
    ho_unsure = check_rows(mods, G, test, False)
    hold = {'version_known': summarise(ho), 'version_not_known': summarise(ho_unsure)}
    for lo, hi in ((0, 50), (50, 200), (200, 1000), (1000, 10 ** 6)):
        part = [x for x in ho if lo <= x[2] < hi]
        hold[f'cars_with_{lo}_to_{hi}_listings'] = summarise(part)
    for sv, nm in ((1, 'dealer'), (2, 'owner')):
        hold[f'sold_by_{nm}'] = summarise([x for x in ho if x[3]['s'] == sv])
    hold['built_2010_or_before'] = summarise([x for x in ho if x[3]['y'] <= 2010])
    hold['delhi_ncr'] = summarise([x for x in ho if x[3]['city'] in NCR])
    hold['another_city'] = summarise([x for x in ho if x[3]['city'] not in G['cities']])
    print('hold-out', json.dumps(hold))

    # 2. the fit used by the page, on every listing
    print('full fit')
    cars, P, C, ccount = fit_all(rows)
    G = page_ctx(C, P, ccount)
    mods = models_of(cars, P)

    # 3. CarDekho, a second site: the page's sum with the version not known (CarDekho names versions differently)
    cdr = cd_map(cd, rows)
    matched = len(cdr)
    cdr, cd_again = dedupe(cdr, CD_SAME)
    cdres = check_rows(mods, G, cdr, False)
    cdk = summarise(cdres)
    cdk['listings'] = len(cd); cdk['matched'] = matched; cdk['listed_again'] = cd_again
    cdk['dealer'] = summarise([x for x in cdres if x[3]['s'] == 1]); cdk['owner'] = summarise([x for x in cdres if x[3]['s'] == 2])
    print('cardekho', json.dumps(cdk))

    # 4. CarWale's own valuation of each listing, against the page's typical price for that listing
    vr, ar = [], []
    for c in cars:
        m = mods[(c.make, c.fam)]
        for r, k in zip(c.rows, c.keep):
            if not k or not r['val']:
                continue
            pr = predict(m, G, r['y'], m['_vix'][(r['gen'], r['tk'])], r['f'], r['g'], r['km'], r['o'], r['city'], r['s'])
            if pr:
                vr.append(r['val'] / pr[0]); ar.append(r['p'] / r['val'])
    q = lambda xs, p: float(np.quantile(xs, p))
    val = {'n': len(vr), 'median': round(q(vr, .5), 3), 'q1': round(q(vr, .25), 3), 'q3': round(q(vr, .75), 3),
           'ask_over_val': round(q(ar, .5), 3)}
    print('valuation', json.dumps(val))

    # 5. write the page's data
    makes = defaultdict(dict)
    for c in cars:
        m = mods[(c.make, c.fam)]
        m.pop('_vix', None)
        makes[c.make][slug(c.fam)] = m
    byf = defaultdict(list)
    for r in rows:
        byf[(r['make'], r['fam'])].append(r)
    fitted = {(c.make, c.fam) for c in cars}
    for (mk, fam), rs in byf.items():
        if (mk, fam) not in fitted:
            makes[mk][slug(fam)] = export_thin(mk, fam, rs, P['slope0'])
    out_dir = os.path.join(tool, 'data', 'm')
    os.makedirs(out_dir, exist_ok=True)
    for f in os.listdir(out_dir):
        if f.endswith('.json'):
            os.remove(os.path.join(out_dir, f))
    idx_makes = []
    for mk in sorted(makes, key=lambda s: s.lower()):
        ms = makes[mk]
        json.dump({'make': mk, 'date': date, 'models': dict(sorted(ms.items()))}, open(os.path.join(out_dir, slug(mk) + '.json'), 'w', encoding='utf-8'),
                  separators=(',', ':'), ensure_ascii=False)
        idx_makes.append([mk, slug(mk), sorted([[k, m['name'], m['n'], m['fit'],
                                                 min(map(int, m['years'])) if m['fit'] else min(x[0] for x in m['comps']),
                                                 max(map(int, m['years'])) if m['fit'] else max(x[0] for x in m['comps'])]
                                                for k, m in ms.items()], key=lambda x: x[1].lower())])
    cl = sorted([[k, CITY_NAME.get(k, k), round(v[0], 4), round(v[1], 5), ccount[k], v[2]] for k, v in G['cities'].items()],
                key=lambda x: x[1].lower())
    fit_n = sum(int(c.keep.sum()) for c in cars)
    meta = {
        'date': date, 'now': NOW, 'listings': len(cw), 'clean': len(rows), 'fit_n': fit_n, 'drop': dict(drop),
        'models': sum(len(v) for v in makes.values()), 'models_fit': len(cars), 'makes': len(makes),
        'cities_all': cities_all, 'cvar': [round(x, 6) for x in G['cvar']],
        'ncr': {k: [round(x, 4) for x in v] for k, v in G['ncr'].items()}, 'H': G['H'], 'age0': AGE0, 'amax': AMAX,
        'sd_median': round(float(np.median([c.sd_ref for c in cars if c.keep.sum() >= 100])), 4),
        'national': {'km': round(P['km'], 4), 'own2': round(P['own'][2], 4), 'own3': round(P['own'][3], 4),
                     'fuel': {k: round(v, 4) for k, v in P['fuel'].items()}, 'gear': {k: round(v, 4) for k, v in P['gear'].items()},
                     'slope0': round(P['slope0'], 4)},
        'holdout': hold, 'cardekho': cdk, 'valuation': val, 'sources': SOURCES,
        'fuels': FUELS, 'gears': GEARS, 'min_fit': MIN_FIT, 'min_city': MIN_CITY,
    }
    json.dump({'meta': meta, 'makes': idx_makes, 'cities': cl}, open(os.path.join(tool, 'data', 'index.json'), 'w', encoding='utf-8'),
              separators=(',', ':'), ensure_ascii=False)
    print(json.dumps({k: meta[k] for k in ('listings', 'clean', 'fit_n', 'models', 'models_fit', 'makes', 'cities_all', 'cvar', 'sd_median', 'national', 'H', 'ncr')}))
    print('cities offered', len(cl))
    return cars, P, C, ccount, mods, G, rows


if __name__ == '__main__':
    main(sys.argv)
