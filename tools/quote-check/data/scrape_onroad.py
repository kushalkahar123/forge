"""Fetch on-road price breakdowns (CarDekho + CarWale) for a set of models in one city per state.

Usage: python3 scrape_onroad.py <outdir>   (then: python3 build_qc.py <outdir>/rows.json quote.json)
Writes <outdir>/html/*.html.gz and <outdir>/rows.json:
  [{src, state, city, model, variant, fuel, ex, rto, ins, oth, opt, orp}]
plus <outdir>/cw_detail.json with CarWale's structured charge items for each page's default variant.
"""
import concurrent.futures as cf, gzip, html as H, json, os, re, subprocess, sys, time

OUT = sys.argv[1]
os.makedirs(OUT + '/html', exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'

MODELS = [  # (key, cardekho path, carwale path, ev)
    ('alto-k10', 'maruti/alto-k10', 'maruti-suzuki-cars/alto-k10', False),
    ('swift', 'maruti/swift', 'maruti-suzuki-cars/swift', False),
    ('punch', 'tata/punch', 'tata-cars/punch', False),
    ('creta', 'hyundai/creta', 'hyundai-cars/creta', False),
    ('scorpio-n', 'mahindra/scorpio-n', 'mahindra-cars/scorpio-n', False),
    ('fortuner', 'toyota/fortuner', 'toyota-cars/fortuner', False),
    ('tiago-ev', 'tata/tiago-ev', 'tata-cars/tiago-ev', True),
    ('nexon-ev', 'tata/nexon-ev', 'tata-cars/nexon-ev', True),
    ('be-6', 'mahindra/be-6', 'mahindra-cars/be-6', True),
]
CITIES = [  # (state, city, cardekho slug, carwale slug)
    ('Delhi', 'New Delhi', 'new-delhi', 'delhi'),
    ('Maharashtra', 'Mumbai', 'mumbai', 'mumbai'),
    ('Karnataka', 'Bengaluru', 'bangalore', 'bangalore'),
    ('Tamil Nadu', 'Chennai', 'chennai', 'chennai'),
    ('Telangana', 'Hyderabad', 'hyderabad', 'hyderabad'),
    ('West Bengal', 'Kolkata', 'kolkata', 'kolkata'),
    ('Uttar Pradesh', 'Lucknow', 'lucknow', 'lucknow'),
    ('Gujarat', 'Ahmedabad', 'ahmedabad', 'ahmedabad'),
    ('Haryana', 'Gurugram', 'gurgaon', 'gurgaon'),
    ('Rajasthan', 'Jaipur', 'jaipur', 'jaipur'),
    ('Kerala', 'Kochi', 'kochi', 'kochi'),
    ('Madhya Pradesh', 'Bhopal', 'bhopal', 'bhopal'),
    ('Punjab', 'Ludhiana', 'ludhiana', 'ludhiana'),
    ('Andhra Pradesh', 'Vijayawada', 'vijayawada', 'vijayawada'),
    ('Bihar', 'Patna', 'patna', 'patna'),
    ('Odisha', 'Bhubaneswar', 'bhubaneswar', 'bhubaneswar'),
]


def fetch(url, path):
    if os.path.exists(path):
        return gzip.open(path, 'rt', encoding='utf-8').read()
    r = subprocess.run(['curl', '-sL', '--max-time', '40', '-A', UA, '-w', '\n%{http_code}', url],
                       capture_output=True, text=True, errors='replace')
    body, _, code = r.stdout.rpartition('\n')
    if code.strip() != '200':
        return None
    with gzip.open(path, 'wt', encoding='utf-8') as f:
        f.write(body)
    return body


def text_lines(s):
    t = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>|<noscript[\s\S]*?</noscript>', ' ', s)
    t = re.sub(r'<(br|/p|/li|/h\d|/tr|/td|/div)[^>]*>', '\n', t)
    t = H.unescape(re.sub(r'<[^>]+>', ' ', t))
    return [l for l in (re.sub(r'\s+', ' ', x).strip() for x in t.split('\n')) if l]


def rs(s):
    m = re.match(r'^Rs\.\s*([\d,]+)\s*\*?$', s)
    return int(m.group(1).replace(',', '')) if m else None


def lakh(s):
    m = re.match(r'^Rs\.\s*([\d.]+)\s*(Lakh|Crore)', s)
    if not m:
        return None
    v = float(m.group(1))
    return round(v * (1e5 if m.group(2) == 'Lakh' else 1e7))


def fuel_of(name, ev):
    if ev:
        return 'electric'
    n = name.lower()
    for k in ('cng', 'diesel', 'petrol', 'electric'):
        if k in n:
            return k
    return '?'


def parse_cd(s, ev):
    L = text_lines(s)
    rows, seen = [], set()
    for i, l in enumerate(L):
        if l != 'Ex-Showroom Price' or i < 1:
            continue
        head = L[i - 1]
        m = re.match(r'^(.*?) \((Petrol|Diesel|CNG|Electric|Electric\(Battery\)|Hybrid)\)', head)
        if not m:
            continue
        name, fuel = m.group(1), m.group(2).lower()
        fuel = 'electric' if 'electric' in fuel or ev else fuel
        vals, j = {}, i + 1
        cur = 'ex'
        while j < min(len(L), i + 16):
            x = L[j]
            v = rs(x)
            if v is not None and cur:
                vals[cur] = v
                cur = None
            elif x.startswith('Registration Charges'):
                cur = 'rto'
            elif x.startswith('Insurance'):
                cur = 'ins'
            elif x == 'Others':
                cur = 'oth'
            elif x == 'Optional':
                cur = 'opt'
            elif x.startswith('On-Road Price'):
                cur = 'orp'
            if 'orp' in vals:
                break
            j += 1
        if 'ex' in vals and 'rto' in vals and (name, fuel) not in seen:
            seen.add((name, fuel))
            rows.append(dict(variant=name, fuel=fuel, **vals))
    return rows


def parse_cw(s, ev):
    L = text_lines(s)
    rows = []
    try:
        i = next(k for k, l in enumerate(L) if l.startswith('Variant Ex-Showroom Price RTO'))
    except StopIteration:
        return rows, None
    k = i + 1
    while k + 5 < len(L):
        name, a, b, c, d, e = L[k:k + 6]
        ex, rto, ins, oth, orp = lakh(a), rs(b), rs(c), rs(d), lakh(e)
        if ex is None or rto is None:
            break
        rows.append(dict(variant=name, fuel=fuel_of(name, ev), ex=ex, rto=rto, ins=ins, oth=oth, orp=orp))
        k += 6
    detail = []
    for o in re.findall(r'\{"chargeGroupId":\d+[^{}]*\}', s):
        try:
            d = json.loads(o)
        except Exception:
            continue
        detail.append({k2: d.get(k2) for k2 in ('chargeGroupName', 'name', 'value', 'chargeType', 'explanation')})
    return rows, detail


def job(args):
    st, city, cds, cws, key, cdp, cwp, ev = args
    out = []
    u1 = f'https://www.cardekho.com/{cdp}/price-in-{cds}'
    s = fetch(u1, f'{OUT}/html/cd_{key}_{cds}.html.gz')
    if s:
        for r in parse_cd(s, ev):
            out.append(dict(src='cardekho', url=u1, state=st, city=city, model=key, **r))
    u2 = f'https://www.carwale.com/{cwp}/price-in-{cws}/'
    s = fetch(u2, f'{OUT}/html/cw_{key}_{cws}.html.gz')
    det = None
    if s:
        rows, det = parse_cw(s, ev)
        for r in rows:
            out.append(dict(src='carwale', url=u2, state=st, city=city, model=key, **r))
    return out, (st, key, det)


jobs = [(st, city, cds, cws, key, cdp, cwp, ev) for (st, city, cds, cws) in CITIES for (key, cdp, cwp, ev) in MODELS]
rows, details = [], []
with cf.ThreadPoolExecutor(4) as ex:
    for out, det in ex.map(job, jobs):
        rows += out
        if det[2]:
            details.append(dict(state=det[0], model=det[1], items=det[2]))
json.dump(rows, open(OUT + '/rows.json', 'w'), indent=0)
json.dump(details, open(OUT + '/cw_detail.json', 'w'), indent=0)
from collections import Counter
print(len(rows), 'rows')
print(Counter((r['src'], r['state']) for r in rows))
