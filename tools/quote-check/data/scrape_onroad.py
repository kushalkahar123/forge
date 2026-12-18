"""Fetch on-road price breakdowns (CarDekho + CarWale) for a set of models in one city per state or union territory.

Usage: python3 -I scrape_onroad.py <outdir>   (then: python3 -I build_qc.py <outdir> quote.json)
Writes:
  <outdir>/html/*.html.gz   every page fetched
  <outdir>/rows.json        [{src, url, state, city, model, variant, fuel, ex, rto, ins, oth, opt, orp}]
  <outdir>/pages.json       each page: the final URL after redirects, the city the page says it is for,
                            and whether it was used
  <outdir>/cw_detail.json   CarWale's structured charge items for each page's default variant

A page is used only when it is for the city asked for, or for a listed alias in the same state or union
territory: CarDekho quietly redirects some cities elsewhere (Kavaratti, in Lakshadweep, goes to Margao in Goa).
"""
import concurrent.futures as cf, gzip, html as H, json, os, re, subprocess, sys
from collections import Counter

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'

MODELS = [  # (key, cardekho path, carwale path, ev)
    ('alto-k10', 'maruti/alto-k10', 'maruti-suzuki-cars/alto-k10', False),
    ('swift', 'maruti/swift', 'maruti-suzuki-cars/swift', False),
    ('punch', 'tata/punch', 'tata-cars/punch', False),
    ('altroz', 'tata/altroz', 'tata-cars/altroz', False),
    ('bolero', 'mahindra/bolero', 'mahindra-cars/bolero', False),
    ('xuv-3xo', 'mahindra/xuv-3xo', 'mahindra-cars/xuv-3xo', False),
    ('creta', 'hyundai/creta', 'hyundai-cars/creta', False),
    ('hyryder', 'toyota/hyryder', 'toyota-cars/hyryder', False),
    ('scorpio-n', 'mahindra/scorpio-n', 'mahindra-cars/scorpio-n', False),
    ('innova-hycross', 'toyota/innova-hycross', 'toyota-cars/innova-hycross', False),
    ('fortuner', 'toyota/fortuner', 'toyota-cars/fortuner', False),
    ('x5', 'bmw/x5', 'bmw-cars/x5', False),
    ('comet-ev', 'mg/comet-ev', 'mg-cars/comet-ev', True),
    ('tiago-ev', 'tata/tiago-ev', 'tata-cars/tiago-ev', True),
    ('nexon-ev', 'tata/nexon-ev', 'tata-cars/nexon-ev', True),
    ('be-6', 'mahindra/be-6-sporteq', 'mahindra-cars/be-6-sporteq', True),
    ('xev-9e', 'mahindra/xev-9e-stiluxe', 'mahindra-cars/xev-9e', True),
    ('sealion-7', 'byd/sealion-7', 'byd-cars/sealion-7', True),
]
CITIES = [  # (state or union territory, city, cardekho slug, carwale slug or None, other names the page may use)
    ('Andaman and Nicobar Islands', 'Port Blair', 'port-blair', None, ['Nicobar Islands']),
    ('Andhra Pradesh', 'Vijayawada', 'vijayawada', 'vijayawada', []),
    ('Arunachal Pradesh', 'Itanagar', 'itanagar', 'itanagar', ['Naharlagun']),
    ('Assam', 'Guwahati', 'guwahati', 'guwahati', []),
    ('Bihar', 'Patna', 'patna', 'patna', []),
    ('Chandigarh', 'Chandigarh', 'chandigarh', 'chandigarh', []),
    ('Chhattisgarh', 'Raipur', 'raipur', 'raipur', []),
    ('Dadra and Nagar Haveli and Daman and Diu', 'Silvassa', 'silvassa', 'silvassa', []),
    ('Delhi', 'New Delhi', 'new-delhi', 'delhi', ['Delhi']),
    ('Goa', 'Panaji', 'panaji', 'panaji', ['Panjim', 'Verna', 'Porvorim', 'Nuvem', 'Margao', 'Mapusa', 'Vasco']),  # CarDekho sends some Panaji pages to towns nearby
    ('Gujarat', 'Ahmedabad', 'ahmedabad', 'ahmedabad', []),
    ('Haryana', 'Gurugram', 'gurgaon', 'gurgaon', ['Gurgaon']),
    ('Himachal Pradesh', 'Shimla', 'shimla', 'shimla', []),
    ('Jammu and Kashmir', 'Jammu', 'jammu', 'jammu', []),
    ('Jharkhand', 'Ranchi', 'ranchi', 'ranchi', []),
    ('Karnataka', 'Bengaluru', 'bangalore', 'bangalore', ['Bangalore']),
    ('Kerala', 'Kochi', 'kochi', 'kochi', ['Cochin']),
    ('Ladakh', 'Leh', 'leh', 'leh', []),
    ('Madhya Pradesh', 'Bhopal', 'bhopal', 'bhopal', []),
    ('Maharashtra', 'Mumbai', 'mumbai', 'mumbai', []),
    ('Manipur', 'Imphal', 'imphal', 'imphal', []),
    ('Meghalaya', 'Shillong', 'shillong', 'shillong', []),
    ('Mizoram', 'Aizawl', 'aizawl', 'aizawl', []),
    ('Nagaland', 'Dimapur', 'dimapur', 'dimapur', []),
    ('Odisha', 'Bhubaneswar', 'bhubaneswar', 'bhubaneswar', []),
    ('Puducherry', 'Puducherry', 'pondicherry', 'pondicherry', ['Pondicherry']),
    ('Punjab', 'Ludhiana', 'ludhiana', 'ludhiana', []),
    ('Rajasthan', 'Jaipur', 'jaipur', 'jaipur', []),
    ('Sikkim', 'Gangtok', 'gangtok', 'gangtok', []),
    ('Tamil Nadu', 'Chennai', 'chennai', 'chennai', []),
    ('Telangana', 'Hyderabad', 'hyderabad', 'hyderabad', []),
    ('Tripura', 'Agartala', 'agartala', 'agartala', []),
    ('Uttar Pradesh', 'Lucknow', 'lucknow', 'lucknow', []),
    ('Uttarakhand', 'Dehradun', 'dehradun', 'dehradun', []),
    ('West Bengal', 'Kolkata', 'kolkata', 'kolkata', []),
]
# Lakshadweep is left out: CarWale has no Kavaratti page and CarDekho's redirects to Margao, in Goa.


def norm(s):
    return re.sub(r'[^a-z]', '', (s or '').lower())


def fetch(url, path):
    """-> (body or None, final url). Cached pages keep their final URL in a .url file beside them."""
    if os.path.exists(path):
        final = open(path + '.url').read() if os.path.exists(path + '.url') else url
        return gzip.open(path, 'rt', encoding='utf-8').read(), final
    r = subprocess.run(['curl', '-sL', '--max-time', '40', '-A', UA, '-w', '\n%{http_code} %{url_effective}', url],
                       capture_output=True, text=True, errors='replace')
    body, _, tail = r.stdout.rpartition('\n')
    code, _, final = tail.partition(' ')
    if code.strip() != '200':
        return None, final or url
    with gzip.open(path, 'wt', encoding='utf-8') as f:
        f.write(body)
    open(path + '.url', 'w').write(final)
    return body, final


def page_city(src, s):
    """The city a price page is for, as the page itself says."""
    if src == 'cardekho':
        m = re.search(r'<title>[^<]*?(?:On Road )?Price in ([^<]+?)(?: starts| -|\||</title>)', s)
        return H.unescape(m.group(1)).strip() if m else None
    c = Counter(re.findall(r'"cityName":"([^"]+)"', s))
    return c.most_common(1)[0][0] if c else None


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
    """Fuel from a version name. Strong hybrids are 'hybrid'; mild ('Smart Hybrid', 'Mild Hybrid') count as petrol."""
    if ev:
        return 'electric'
    n = name.lower()
    if 'hybrid' in n and not re.search(r'smart hybrid|mild hybrid|mhev', n):
        return 'hybrid'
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
        if fuel == 'petrol' and fuel_of(name, False) == 'hybrid':
            fuel = 'hybrid'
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
        if 'rto' not in vals and all(k in vals for k in ('ex', 'ins', 'orp')):
            # no registration line (CarDekho leaves it out for electric cars in Mumbai, Gurugram and elsewhere):
            # the on-road price is the rest added up, so road tax and registration are what's left, usually 0
            left = vals['orp'] - vals['ex'] - vals['ins'] - vals.get('oth', 0)
            if 0 <= left <= 0.3 * vals['ex']:
                vals['rto'] = left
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
        i = None
    if i is None:  # some pages show only the default version's breakdown, not a table of every version
        for j, l in enumerate(L[:-9]):
            if l == 'Ex-Showroom Price' and L[j + 2] == 'Individual Registration' and L[j + 4] == 'Insurance':
                name = next((x[len('Variant:'):].strip() for x in reversed(L[max(0, j - 6):j]) if x.startswith('Variant:')), None)
                ex, rto, ins = rs(L[j + 1]), rs(L[j + 3]), rs(L[j + 5])
                oth = rs(L[j + 7]) if L[j + 6] == 'Other Charges' else None
                if name and ex and rto is not None:
                    rows.append(dict(variant=name, fuel=fuel_of(name, ev), ex=ex, rto=rto, ins=ins, oth=oth, orp=None, single=True))
                break
        i = len(L)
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
    out_dir, (st, city, cds, cws, alias), (key, cdp, cwp, ev) = args
    ok_names = {norm(city), norm(cds), norm(cws)} | {norm(a) for a in alias}
    out, pages, det = [], [], None
    for src, url, path in (('cardekho', f'https://www.cardekho.com/{cdp}/price-in-{cds}', f'{out_dir}/html/cd_{key}_{cds}.html.gz'),
                           ('carwale', cws and f'https://www.carwale.com/{cwp}/price-in-{cws}/', cws and f'{out_dir}/html/cw_{key}_{cws}.html.gz')):
        if not url:
            continue
        s, final = fetch(url, path)
        pc = page_city(src, s) if s else None
        used = bool(s) and norm(pc) in ok_names
        pages.append(dict(src=src, state=st, model=key, url=url, final=final, page_city=pc, used=used, fetched=bool(s)))
        if not used:
            continue
        if src == 'cardekho':
            got = parse_cd(s, ev)
        else:
            got, det = parse_cw(s, ev)
        for r in got:
            out.append(dict(src=src, url=url, state=st, city=city, model=key, **r))
    return out, pages, (st, key, det)


if __name__ == '__main__':
    OUT = sys.argv[1]
    os.makedirs(OUT + '/html', exist_ok=True)
    jobs = [(OUT, c, m) for c in CITIES for m in MODELS]
    rows, pages, details = [], [], []
    with cf.ThreadPoolExecutor(4) as ex:
        for out, pg, det in ex.map(job, jobs):
            rows += out
            pages += pg
            if det[2]:
                details.append(dict(state=det[0], model=det[1], items=det[2]))
    # a CarWale version name without a fuel ("xDrive40i xLine") takes the fuel of CarDekho's version at the same price
    cdf = {(r['state'], r['model'], r['ex']): r['fuel'] for r in rows if r['src'] == 'cardekho'}
    for r in rows:
        if r['fuel'] == '?':
            r['fuel'] = cdf.get((r['state'], r['model'], r['ex']), '?')
    print('fuel unknown:', Counter((r['src'], r['model']) for r in rows if r['fuel'] == '?'))
    json.dump(rows, open(OUT + '/rows.json', 'w'), indent=0)
    json.dump(pages, open(OUT + '/pages.json', 'w'), indent=0)
    json.dump(details, open(OUT + '/cw_detail.json', 'w'), indent=0)
    print(len(rows), 'rows from', sum(p['used'] for p in pages), 'pages;', sum(p['fetched'] and not p['used'] for p in pages), 'pages for another city;',
          sum(not p['fetched'] for p in pages), 'not found')
    for p in pages:
        if p['fetched'] and not p['used']:
            print('  other city:', p['src'], p['state'], p['model'], '->', p['page_city'], p['final'])
    print(Counter((r['src'], r['state']) for r in rows))
