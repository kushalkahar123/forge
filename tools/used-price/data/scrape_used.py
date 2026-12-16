"""Fetch used-car listings from CarWale (3 pages per model and city) and CarDekho (first page),
plus CarWale's own valuation for a sample of CarWale listings.

Usage: python3 scrape_used.py <outdir>
Writes <outdir>/cw.json, <outdir>/cd.json, <outdir>/val.json. Needs node (for CarDekho's state).
"""
import json, os, re, subprocess, sys, time, random, urllib.request
from concurrent.futures import ThreadPoolExecutor

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
HERE = os.path.dirname(os.path.abspath(__file__))

# key: (CarWale slug, CarDekho slug)
MODELS = {
    'swift': ('maruti-suzuki-swift', 'maruti-swift'),
    'baleno': ('maruti-suzuki-baleno', 'maruti-baleno'),
    'dzire': ('maruti-suzuki-dzire', 'maruti-dzire'),
    'wagon-r': ('maruti-suzuki-wagon-r', 'maruti-wagon-r'),
    'brezza': ('maruti-suzuki-vitara-brezza', 'maruti-vitara-brezza'),
    'ertiga': ('maruti-suzuki-ertiga', 'maruti-ertiga'),
    'i20': ('hyundai-i20', 'hyundai-i20'),
    'creta': ('hyundai-creta', 'hyundai-creta'),
    'venue': ('hyundai-venue', 'hyundai-venue'),
    'city': ('honda-city', 'honda-city'),
    'nexon': ('tata-nexon', 'tata-nexon'),
    'seltos': ('kia-seltos', 'kia-seltos'),
    'innova-crysta': ('toyota-innova-crysta', 'toyota-innova-crysta'),
    'xuv700': ('mahindra-xuv700', 'mahindra-xuv700'),
    'fortuner': ('toyota-fortuner', 'toyota-fortuner'),
}
# key: (CarWale city, CarDekho city)
CITIES = {'Mumbai': ('mumbai', 'mumbai'), 'Delhi': ('delhi', 'new-delhi'), 'Bengaluru': ('bangalore', 'bangalore'),
          'Hyderabad': ('hyderabad', 'hyderabad'), 'Pune': ('pune', 'pune'), 'Chennai': ('chennai', 'chennai')}
PAGES = 3


def get(url, accept='text/html'):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': accept, 'Accept-Language': 'en-IN,en;q=0.9'})
            with urllib.request.urlopen(req, timeout=45) as r:
                return r.status, r.read().decode('utf-8', 'replace'), r.geturl()
        except Exception as e:
            err = e
            time.sleep(1.5 * (attempt + 1))
    return 0, str(err), url


def cw_stocks(html):
    """CarWale embeds listings in the Next.js stream: self.__next_f.push([1,"..."])."""
    parts = []
    for m in re.finditer(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', html):
        try:
            parts.append(json.loads(m.group(1)))
        except Exception:
            pass
    s = ''.join(parts)
    out = []
    dec = json.JSONDecoder()
    for m in re.finditer(r'"stocks":\[', s):
        try:
            arr, _ = dec.raw_decode(s[m.end() - 1:])
            out.extend(a for a in arr if isinstance(a, dict) and 'profileId' in a)
        except Exception:
            pass
    seen, uniq = set(), []
    for a in out:
        if a['profileId'] not in seen:
            seen.add(a['profileId']); uniq.append(a)
    return uniq


KEEP_CW = ['profileId', 'carName', 'makeName', 'rootName', 'modelName', 'versionName', 'versionId', 'trimName', 'makeYear',
           'priceNumeric', 'kmNumeric', 'fuel', 'transmission', 'ownersId', 'cityId', 'cityName', 'sellerType', 'isNearbyCityListing',
           'isSimilarStockListing', 'valuationUrl']


def fetch_cw(task):
    key, city, page = task
    slug = MODELS[key][0]
    url = f'https://www.carwale.com/used/{CITIES[city][0]}/{slug}/' + (f'page-{page}/' if page > 1 else '')
    code, html, final = get(url)
    rows = []
    if code == 200:
        for a in cw_stocks(html):
            r = {k: a.get(k) for k in KEEP_CW}
            r['key'] = key; r['city'] = city; r['page'] = page
            rows.append(r)
    time.sleep(random.uniform(0.3, 0.8))
    return key, city, page, code, final, rows


def fetch_cd(task):
    key, city = task
    url = f'https://www.cardekho.com/used-{MODELS[key][1]}+cars+in+{CITIES[city][1]}'
    code, html, final = get(url)
    rows = []
    if code == 200:
        tmp = os.path.join(OUT, f'cd_{key}_{city}.html')
        open(tmp, 'w', encoding='utf-8').write(html)
        js = tmp[:-5] + '.json'
        p = subprocess.run(['node', os.path.join(HERE, 'cd_state.cjs'), tmp, js], capture_output=True, text=True)
        if p.returncode == 0:
            st = json.load(open(js))
            for c in st.get('cars') or []:
                rows.append({'usedCarId': c.get('usedCarId'), 'price': c.get('price'), 'myear': c.get('myear'), 'model': c.get('model'),
                             'modelName': c.get('modelName'), 'variantName': c.get('variantName'), 'km': c.get('km'), 'ft': c.get('ft'),
                             'tt': c.get('tt'), 'owner': c.get('owner'), 'oem': c.get('oem'), 'city': c.get('city'), 'utype': c.get('utype'),
                             'aiPriceBadge': c.get('aiPriceBadge'), 'key': key, 'qcity': city, 'total': st.get('totalCount')})
            os.remove(js)
        os.remove(tmp)
    time.sleep(random.uniform(0.3, 0.8))
    return key, city, code, final, rows


def main():
    cw_tasks = [(k, c, p) for k in MODELS for c in CITIES for p in range(1, PAGES + 1)]
    cd_tasks = [(k, c) for k in MODELS for c in CITIES]
    cw, cd, log = [], [], []
    with ThreadPoolExecutor(4) as ex:
        for key, city, page, code, final, rows in ex.map(fetch_cw, cw_tasks):
            cw.extend(rows); log.append(['cw', key, city, page, code, final, len(rows)])
        for key, city, code, final, rows in ex.map(fetch_cd, cd_tasks):
            cd.extend(rows); log.append(['cd', key, city, 1, code, final, len(rows)])
    # de-duplicate CarWale (nearby-city and similar-stock fillers can repeat)
    seen, cw_u = set(), []
    for r in cw:
        if r['profileId'] in seen:
            continue
        seen.add(r['profileId']); cw_u.append(r)
    json.dump(cw_u, open(os.path.join(OUT, 'cw.json'), 'w'))
    json.dump(cd, open(os.path.join(OUT, 'cd.json'), 'w'))
    json.dump(log, open(os.path.join(OUT, 'log.json'), 'w'))
    print('cw', len(cw), 'unique', len(cw_u), 'cd', len(cd))
    # CarWale's own valuation for a sample of its listings (same model, real city listings only)
    rnd = random.Random(15)
    sample = []
    for k in MODELS:
        pool = [r for r in cw_u if r['key'] == k and r.get('valuationUrl') and not r.get('isNearbyCityListing') and not r.get('isSimilarStockListing')]
        sample += rnd.sample(pool, min(14, len(pool)))

    def val(r):
        code, body, _ = get('https://www.carwale.com' + r['valuationUrl'], accept='application/json')
        time.sleep(random.uniform(0.2, 0.5))
        try:
            v = json.loads(body).get('valuation') or {}
        except Exception:
            v = {}
        return {'profileId': r['profileId'], 'key': r['key'], 'ask': r['priceNumeric'], 'fair': v.get('fairPrice'), 'good': v.get('goodPrice'), 'code': code}
    with ThreadPoolExecutor(3) as ex:
        vals = list(ex.map(val, sample))
    json.dump(vals, open(os.path.join(OUT, 'val.json'), 'w'))
    print('valuations', len(vals), sum(1 for v in vals if v['fair']))


if __name__ == '__main__':
    main()
