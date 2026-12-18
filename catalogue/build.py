"""Build catalogue/india.json: every car model on sale in India and every current version of it.

Usage: python3 -I catalogue/build.py <rawdir> <out.json>

Reads the CarDekho pages saved by fetch_brands.py, fetch_models.py, fetch_extra.py and fetch_specs.py:
  <rawdir>/models/<brand>__<model>.html.gz   model page: versions with ex-showroom and on-road price
                                             (New Delhi), fuel, gearbox, claimed mileage or battery and range
  <rawdir>/specs/<brand>__<model>.html.gz    specs page: length, seats, airbags, Bharat NCAP and Global NCAP stars as CarDekho lists them
A model is on sale when its page lists at least one version with status CURRENT and a price.

Output, one entry per model:
  {id, brand, name, body, seats, length, airbags, ncap: {adult, child} | null, url,
   v: [[name, fuel, gear, ex, orp, eff, eff_src, kwh, range, cc, bhp, seats, slug], ...]}
  fuel: P petrol, D diesel, C CNG, E electric, H strong or plug-in hybrid (runs on petrol)
  gear: M manual, A automatic (every EV is A)
  eff:  claimed kmpl (P, D, H), km/kg (C) or null; for E it is null and kwh/range carry the claim
  eff_src: claimed figures: 'v' the version's own (CarDekho), 'e' another CarDekho version of the model with the
           same fuel, gearbox and engine, 'm' CarDekho's model figure for that fuel, 'w' CarWale's ARAI figure,
           'a' Autocar India's ARAI-certified figure, 'g' the same engine's claim with the other gearbox,
           'f' a claim from before a facelift that kept the engine (FIX_MILEAGE). Real-world figures, used only when no claim is published:
           'u' CarWale owners' average, 'x' an expert road test (CarWale). null: no figure anywhere.
Optional second and third sources, merged when present:
  raw/cw/parsed.json (catalogue/parse_carwale.py) and raw/ac/parsed.json (catalogue/fetch_autocar.py)
"""
import glob, gzip, json, re, statistics, sys

RAW, OUT = sys.argv[1], sys.argv[2]
ROOT = RAW.rsplit('/', 1)[0] if '/' in RAW.rstrip('/') else '.'


def load_json(path):
    try:
        return json.load(open(path))
    except FileNotFoundError:
        return {}


CW = load_json(ROOT + '/cw/parsed.json')
AC = load_json(ROOT + '/ac/parsed.json')
# Facts CarDekho's pages lack, checked by hand (body style, seats).
FIX_BODY = {'ferrari/amalfi': 'Coupe', 'mini/cooper-se': 'Hatchback', 'porsche/macan-ev': 'SUV'}
FIX_SEATS = {'maserati/gt2-stradale': 2, 'maserati/grecale': 5, 'maserati/grecale-electric': 5,
             'mercedes-benz/amg-e-53': 5, 'mercedes-benz/s-class': 5}
# Claimed figures from before a facelift that kept the engine, for best-sellers whose maker has not published new ones.
# Source: Autocar India mileage pages, as recorded for Fuel Payback (Dec 2026).
FIX_MILEAGE = {('tata/tiago', 'P', 'M'): 19.01, ('tata/tiago', 'P', 'A'): 19.0, ('tata/tiago', 'C', 'M'): 26.49, ('tata/tiago', 'C', 'A'): 28.06,
               ('tata/punch', 'P', 'M'): 20.09, ('tata/punch', 'P', 'A'): 18.8, ('tata/punch', 'C', 'M'): 26.99, ('tata/punch', 'C', 'A'): 26.99}
# Claims checked by hand where CarDekho's figure is wrong. Nexon CNG: CarDekho repeats the petrol figure;
# 24 km/kg per Autocar India and Spinny (as recorded for Fuel Payback, Dec 2026).
OVERRIDE_MILEAGE = {('tata/nexon', 'C', 'M'): 24.0}
# Listed by CarDekho with prices, but not on sale in India (no Indian launch; the page shows placeholder versions).
NOT_ON_SALE = {'tesla/roadster'}
# Taxi and goods models: sold for commercial (yellow-plate or goods) registration, so tools for private buyers leave them out.
FLEET = {'hyundai/prime-hb', 'hyundai/prime-sd', 'maruti/alto-tour-h1', 'maruti/dzire-tour-s', 'maruti/eeco-tour-v', 'maruti/ertiga-tour',
         'maruti/wagon-r-tour', 'tata/xpres', 'tata/xpres-t-ev'}
COMMERCIAL = {'isuzu/d-max', 'isuzu/s-cab', 'mahindra/bolero-pik-up', 'mahindra/bolero-camper', 'tata/yodha-pickup', 'maruti/eeco-cargo'}
FLEET_VERSION = re.compile(r'\bfleets?\b', re.I)


def tidy_version(name, brand, model):
    """Drop a leading brand and model name that some listings repeat ('Toyota Hyryder S HYBRID' -> 'S HYBRID')."""
    words = name.split()
    if len(words) < 2 or words[0].lower() != brand.split()[0].lower():
        return name
    known = {w for w in re.split(r'[\s-]+', (brand + ' ' + model).lower()) if w}
    while len(words) > 1 and all(p in known for p in re.split(r'-', words[0].lower()) if p):
        words.pop(0)
    return ' '.join(words)


def cw_fuel(f):
    f = (f or '').lower()
    if 'plug-in' in f or ('hybrid' in f and 'mild' not in f and 'petrol' in f):
        return 'H'
    if 'diesel' in f:
        return 'D'
    if 'cng' in f:
        return 'C'
    if 'petrol' in f:
        return 'P'
    return None


def ac_rows(cid, name):
    """Autocar India ARAI-certified rows as (fuel, gear, value), only when the page is about this exact model."""
    a = AC.get(cid)
    if not a:
        return []
    words = set(re.findall(r'[a-z0-9]+', name.lower().replace('maruti', 'maruti suzuki'))) - {'suzuki'}
    title = set(re.findall(r'[a-z0-9]+', a['title'].lower().split(' mileage')[0]))
    if not words <= title or len(title - words - {'maruti', 'suzuki', 'benz'}) > 0:
        return []
    out = []
    for label, val, unit in a['rows']:
        if not label or '(ARAI certified)' not in label:
            continue
        l = label.lower()
        fuel = 'H' if 'petrol-electric hybrid' in l else 'D' if l.startswith('diesel') else 'C' if l.startswith('cng') else 'P' if l.startswith('petrol') else None
        gear = 'M' if ' manual' in l else 'A'
        if fuel:
            out.append((fuel, gear, val))
    return out

BODY = {'suv': 'SUV', 'sedan': 'Sedan', 'hatchback': 'Hatchback', 'muv': 'MUV', 'coupe': 'Coupe',
        'convertible': 'Convertible', 'pickup-truck': 'Pickup', 'minivan': 'Minivan', 'luxury': None,
        'sport utilities': 'SUV', 'sedans': 'Sedan', 'hatchbacks': 'Hatchback', 'convertibles': 'Convertible',
        'pickup trucks': 'Pickup', 'minivans': 'Minivan', 'coupes': 'Coupe'}
HYBRID = re.compile(r'\b(strong hybrid|plug-?in hybrid|hybrid|e:hev|phev|\d{3}h)\b', re.I)
MILD = re.compile(r'mild hybrid', re.I)
AUTO = re.compile(r'\b(AT|AMT|CVT|IVT|DCT|DCA|TC|AGS|EZ Shift|DSG|Automatic|e-CVT|eCVT|Tiptronic|Steptronic)\b', re.I)


def load(path):
    return gzip.open(path, 'rt', encoding='utf-8', errors='replace').read()


def jfield(seg, key, num=False):
    m = re.search(r'"%s":(%s)' % (re.escape(key), r'-?[0-9.]+' if num else r'"(?:[^"\\]|\\.)*"'), seg)
    if not m:
        return None
    return float(m.group(1)) if num else json.loads(m.group(1))


def spec_items(h):
    """Name -> value from the specs page's {"text":..,"value":..} items (first occurrence wins)."""
    out = {}
    for t, v in re.findall(r'\{"text":"((?:[^"\\]|\\.)*)","value":"((?:[^"\\]|\\.)*)"', h):
        t = json.loads('"%s"' % t)
        if t not in out:
            out[t] = json.loads('"%s"' % v).replace('&amp;', '&')
    return out


def num(s):
    m = re.search(r'[0-9]+(?:\.[0-9]+)?', s or '')
    return float(m.group(0)) if m else None


def display_name(h1, brand):
    n = re.sub(r'\s+', ' ', h1).strip()
    n = re.sub(r'^Maruti Suzuki ', 'Maruti ', n)
    if brand == 'Land Rover' and not n.startswith('Land Rover') and not n.startswith('Range Rover'):
        n = 'Land Rover ' + n
    return n


def stars(v):
    m = re.match(r'\s*([0-5])\s*Star', v or '')
    return int(m.group(1)) if m else None


models, skipped = [], []
for path in sorted(glob.glob(RAW + '/models/*.html.gz')):
    key = path.split('/')[-1][:-8]
    h = load(path)
    vers = {}
    for m in re.finditer(r'\{"url":"(/overview/[A-Za-z0-9_-]+/[^"]+\.htm)".*?"dcbDtoOverrides"', h, re.S):
        seg = m.group(0)
        if jfield(seg, 'variantStatus') != 'CURRENT':
            continue
        name = jfield(seg, 'name')
        ex = jfield(seg, 'exShowRoomPrice', True)
        if not name or name in vers or not ex or ex <= 0:
            continue
        vers[name] = (m.group(1), seg)
    if not vers or key.replace('__', '/') in NOT_ON_SALE:
        skipped.append(key)
        continue
    ld = re.search(r'"@type":\["Car","ProductGroup"\](.*?)"color"', h, re.S)
    ld = ld.group(1) if ld else ''
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    h1 = re.sub(r'<[^>]+>', '', h1.group(1)) if h1 else key
    brand = (re.search(r'"brand":\{"@type":"Brand","name":"([^"]+)"', ld) or re.search(r'"brandName":"([^"]+)"', h)).group(1)
    first = next(iter(vers.values()))[1]
    slug = (jfield(first, 'brandSlug') or key.split('__')[0]) + '/' + (jfield(first, 'modelSlug') or key.split('__')[1])
    lfuels = re.search(r'"fuelType":(\[[^\]]*\]|"[^"]*")', ld)
    lfuels = json.loads(lfuels.group(1)) if lfuels else []
    lfuels = [lfuels] if isinstance(lfuels, str) else lfuels
    hybrid_only = lfuels == ['Hybrid']
    model_eff = {q['name']: float(q['value']) for q in
                 (json.loads(x) for x in re.findall(r'\{"@type":"QuantitativeValue","name":"[^"]+","value":"[0-9.]+","unitText":"[^"]+"\}', ld))}
    body = jfield(ld, 'bodyType') or jfield(h, 'bodyType') or ''
    body = BODY.get(body.lower(), None)
    seats = num(jfield(ld, 'vehicleSeatingCapacity'))
    airbags = num(jfield(ld, 'numberOfAirbags'))
    sp = {}
    try:
        sp = spec_items(load(RAW + '/specs/' + key + '.html.gz'))
    except FileNotFoundError:
        pass
    body = FIX_BODY.get(slug, body)
    if not body and sp.get('Body Type'):
        body = BODY.get(sp['Body Type'].lower(), sp['Body Type'])
    seats = seats or num(sp.get('Seating Capacity')) or FIX_SEATS.get(slug)
    length = num(sp.get('Length'))
    airbags = airbags or num(sp.get('No. of Airbags'))
    ad, ch = stars(sp.get('Bharat NCAP Safety Rating')), stars(sp.get('Bharat NCAP Child Safety Rating'))
    gad, gch = stars(sp.get('Global NCAP Safety Rating')), stars(sp.get('Global NCAP Child Safety Rating'))
    rows = []
    for name, (ourl, seg) in vers.items():
        f = jfield(seg, 'fuelName')
        sub = jfield(seg, 'subText') or ''
        fuel = {'Petrol': 'P', 'Diesel': 'D', 'CNG': 'C', 'Electric': 'E'}.get(f)
        if fuel is None:
            continue
        if fuel == 'P' and (hybrid_only or HYBRID.search(name)) and not MILD.search(name):
            fuel = 'H'
        if fuel == 'E':
            gear = 'A'
        elif re.search(r'\bAutomatic\b', sub):
            gear = 'A'
        elif re.search(r'\bManual\b', sub):
            gear = 'M'
        else:
            gear = 'A' if AUTO.search(name) or fuel == 'H' else 'M'
        orp = jfield(seg, 'onRoadPrice', True)
        mil = jfield(seg, 'araiMileage', True) or None
        kwh = re.search(r'([0-9.]+)\s*kWh', sub)
        rng = re.search(r'([0-9.]+)(?:\s*-\s*[0-9.]+)?\s*km\b(?!/)', sub)
        cc = re.search(r'([0-9]+)\s*cc', sub)
        bhp = None
        for s in jfield(seg, 'specsInfo') or []:
            mb = re.match(r'\s*([0-9.]+)\s*bhp', s, re.I)
            if mb:
                bhp = float(mb.group(1))
        vseats = re.search(r'\b([2-9])\s*-?\s*(?:seater|str|s)\b', name, re.I)
        short = jfield(seg, 'variantShortName') or name
        rows.append({'name': short.strip(), 'full': name, 'fuel': fuel, 'gear': gear, 'ex': int(round(jfield(seg, 'exShowRoomPrice', True))),
                     'orp': int(round(orp)) if orp and orp > 0 else None, 'eff': mil if fuel != 'E' else None,
                     'kwh': float(kwh.group(1)) if kwh and fuel == 'E' else None,
                     'range': float(rng.group(1)) if rng and fuel == 'E' else None,
                     'cc': int(cc.group(1)) if cc else None, 'bhp': bhp,
                     'seats': int(vseats.group(1)) if vseats else None, 'url': ourl})
    if not rows:
        skipped.append(key)
        continue
    # Fill a missing claimed figure from the same model: same fuel, gearbox and engine first, then the model's figure.
    for r in rows:
        r['src'] = 'v' if r['eff'] else None
    # Figures that cannot be right: a CNG figure that repeats the petrol one (km per kg runs well above km per litre),
    # and plug-in hybrid figures (over 35 kmpl) that count battery-only driving. Treat them as missing.
    petrol = {r['eff'] for r in rows if r['fuel'] == 'P' and r['eff']}
    for r in rows:
        if r['eff'] and ((r['fuel'] == 'C' and r['eff'] in petrol) or (r['fuel'] in 'PDH' and r['eff'] > 35)):
            r['eff'], r['src'] = None, None
        fx = OVERRIDE_MILEAGE.get((slug, r['fuel'], r['gear']))
        if fx:
            r['eff'], r['src'] = fx, 'f'
    cwrows = [(cw_fuel(x[0]), 'M' if (x[1] or '').startswith('Manual') else 'A', x[2], x[3], x[4], x[5]) for x in CW.get(slug, {}).get('mileage', [])]
    acrows = ac_rows(slug, display_name(h1, brand))

    def pick(cands, cc):
        """Same engine size if listed, else the lowest figure for that fuel and gearbox (cautious)."""
        same = [v for c, v in cands if c == cc and v]
        vals = same or [v for c, v in cands if v]
        return min(vals) if vals else None

    for r in rows:
        if r['fuel'] == 'E' or r['eff']:
            continue
        same = [x['eff'] for x in rows if x['src'] == 'v' and x['fuel'] == r['fuel'] and x['gear'] == r['gear'] and x['cc'] == r['cc']]
        if same:
            r['eff'], r['src'] = statistics.median(same), 'e'
            continue
        lname = {'P': 'Petrol', 'D': 'Diesel', 'C': 'CNG', 'H': 'Hybrid'}[r['fuel']]
        if model_eff.get(lname):
            r['eff'], r['src'] = model_eff[lname], 'm'
            continue
        fg = [x for x in cwrows if x[0] == r['fuel'] and x[1] == r['gear']]
        v = pick([(x[2], x[3]) for x in fg], r['cc'])
        if v:
            r['eff'], r['src'] = v, 'w'
            continue
        v = min([x[2] for x in acrows if x[0] == r['fuel'] and x[1] == r['gear']], default=None)
        if v:
            r['eff'], r['src'] = v, 'a'
    # A CNG figure from the second or third source that repeats a petrol figure is the same copying error: drop it.
    for r in rows:
        if r['fuel'] == 'C' and r['src'] in ('w', 'a') and r['eff'] in petrol:
            r['eff'], r['src'] = None, None
    # Still none: the same engine's claim with the other gearbox, then hand-checked claims, then real-world figures.
    for r in rows:
        if r['fuel'] == 'E' or r['eff']:
            continue
        other = [x['eff'] for x in rows if x['src'] in ('v', 'e', 'm', 'w', 'a') and x['fuel'] == r['fuel'] and x['cc'] == r['cc']]
        if other:
            r['eff'], r['src'] = min(other), 'g'
            continue
        fx = FIX_MILEAGE.get((slug, r['fuel'], r['gear']))
        if fx:
            r['eff'], r['src'] = fx, 'f'
            continue
        f_all = [x for x in cwrows if x[0] == r['fuel']]
        for col, tag in ((4, 'u'), (5, 'x')):
            v = pick([(x[2], x[col]) for x in f_all if x[1] == r['gear']], r['cc']) or pick([(x[2], x[col]) for x in f_all], r['cc'])
            if v:
                r['eff'], r['src'] = v, tag
                break
    rows.sort(key=lambda r: (r['ex'], r['name']))
    use = 'fleet' if slug in FLEET else 'commercial' if slug in COMMERCIAL else 'private'
    mname = display_name(h1, brand)
    for r in rows:
        r['name'] = tidy_version(r['name'], brand, mname)
        r['fleet'] = 1 if use != 'private' or FLEET_VERSION.search(r['name']) else 0
    models.append({
        'id': slug, 'brand': brand, 'name': mname, 'body': body, 'use': use,
        'seats': int(seats) if seats else None, 'length': int(length) if length else None,
        'airbags': int(airbags) if airbags else None,
        'ncap': {'adult': ad, 'child': ch} if ad else None,
        'gncap': {'adult': gad, 'child': gch} if gad is not None else None,
        'url': 'https://www.cardekho.com/' + slug,
        'v': [[r['name'], r['fuel'], r['gear'], r['ex'], r['orp'], r['eff'], r['src'], r['kwh'], r['range'], r['cc'], r['bhp'], r['seats'], r['url'], r['fleet']] for r in rows],
    })

models.sort(key=lambda m: (m['brand'], m['name']))
ids = [m['id'] for m in models]
assert len(ids) == len(set(ids)), 'duplicate model ids'
out = {
    'meta': {
        'as_of': '2026-12-16',
        'source': 'CarDekho model and specs pages, read on 16 Dec 2026',
        'basis': 'Ex-showroom and on-road prices in New Delhi; claimed (ARAI or maker) mileage, battery and range',
        'fields': ['name', 'fuel', 'gear', 'ex', 'orp', 'eff', 'eff_src', 'kwh', 'range', 'cc', 'bhp', 'seats', 'overview_url', 'fleet'],
        'models': len(models), 'versions': sum(len(m['v']) for m in models),
    },
    'models': models,
}
json.dump(out, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print(f"{len(models)} models, {out['meta']['versions']} versions; skipped {len(skipped)} pages with nothing on sale")
