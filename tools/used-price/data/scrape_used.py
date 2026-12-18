"""Fetch used-car listings for Used Price.

CarWale: every listing in India, make by make, through the JSON API its listing pages use for "load more"
(/api/stocks/?car=<makeId>&pn=<page>); each listing carries CarWale's own valuation of that car.
CarDekho: a second source, sampled: the first page (about 20 listings) for each model with 10 or more listings
in each of 12 big cities, read from the page's embedded state.

Usage: python3 -I scrape_used.py <outdir>
Writes <outdir>/cw.json, <outdir>/cd.json and <outdir>/log.json. Pages are cached in <outdir>/cache, so a rerun
only fetches what is missing.
"""
import hashlib, json, os, random, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
CW = 'https://www.carwale.com'
CD = 'https://www.cardekho.com'
MAX_PAGES = 1400  # the API returns nothing past about 1,450 pages of 24
CD_CITIES = ['new-delhi', 'mumbai', 'bangalore', 'hyderabad', 'pune', 'chennai', 'ahmedabad', 'kolkata', 'jaipur',
             'chandigarh', 'lucknow', 'kochi']
KEEP_CW = ['profileId', 'carName', 'makeName', 'makeId', 'rootName', 'rootId', 'modelName', 'modelId', 'trimName',
           'trimMasterId', 'makeYear', 'priceNumeric', 'kmNumeric', 'fuel', 'transmission', 'ownersId', 'cityId',
           'cityName', 'sellerType', 'isNearbyCityListing', 'isSimilarStockListing', 'valuationPrice', 'url']
KEEP_CD = ['usedCarId', 'price', 'myear', 'model', 'modelName', 'variantName', 'km', 'ft', 'tt', 'owner', 'oem', 'city',
           'cityId', 'utype', 'vlink']


def get(url, cache_dir, accept='text/html'):
    """GET with retries; bodies are cached by URL so reruns are cheap."""
    f = os.path.join(cache_dir, hashlib.sha1(url.encode()).hexdigest())
    if os.path.exists(f):
        return 200, open(f, encoding='utf-8').read()
    err = ''
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': accept, 'Accept-Language': 'en-IN,en;q=0.9'})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read().decode('utf-8', 'replace')
            open(f, 'w', encoding='utf-8').write(body)
            time.sleep(random.uniform(0.15, 0.4))
            return 200, body
        except Exception as e:
            err = str(e)
            time.sleep(2 * (attempt + 1))
    return 0, err


def next_text(html):
    """CarWale's pages stream their data as self.__next_f.push([1,"..."]) chunks."""
    parts = []
    for m in re.finditer(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', html):
        try:
            parts.append(json.loads(m.group(1)))
        except ValueError:
            pass
    return ''.join(parts)


def js_string(src, i):
    """Decode a single-quoted JavaScript string literal whose body starts at src[i] (no eval)."""
    out, j = [], i
    simple = {'n': '\n', 'r': '\r', 't': '\t', 'b': '\b', 'f': '\f', 'v': '\v', '0': '\0'}
    while j < len(src):
        ch = src[j]
        if ch == "'":
            break
        if ch != '\\':
            out.append(ch); j += 1; continue
        nx = src[j + 1]
        if nx in simple:
            out.append(simple[nx]); j += 2
        elif nx == 'x':
            out.append(chr(int(src[j + 2:j + 4], 16))); j += 4
        elif nx == 'u' and src[j + 2] == '{':
            e = src.index('}', j); out.append(chr(int(src[j + 3:e], 16))); j = e + 1
        elif nx == 'u':
            out.append(chr(int(src[j + 2:j + 6], 16))); j += 6
        elif nx in '\r\n':
            j += 2
        else:
            out.append(nx); j += 2
    return ''.join(out).encode('utf-16', 'surrogatepass').decode('utf-16', 'replace')


def cd_state(html):
    mark = "window.__INITIAL_STATE__ = JSON.parse('"
    k = html.find(mark)
    if k < 0:
        return None
    try:
        return json.loads(js_string(html, k + len(mark)))
    except ValueError:
        return None


def cw_makes(cache):
    """Every make on CarWale's used-car home page, with its id from its own page."""
    _, html = get(CW + '/used/', cache)
    masks = []
    for m in re.finditer(r'\{"makeName":"([^"]+)","makeMaskingName":"([a-z0-9-]+)"', next_text(html)):
        if m.group(2) not in [x[1] for x in masks]:
            masks.append((m.group(1), m.group(2)))
    makes = []
    for name, mask in masks:
        _, page = get(f'{CW}/used/{mask}/', cache)
        t = next_text(page)
        ids = re.findall(r'primaryMakeId=(\d+)', t)
        total = re.search(r'"totalCount":(\d+)', t)
        if ids:
            makes.append({'name': name, 'mask': mask, 'id': int(max(set(ids), key=ids.count)), 'total': int(total.group(1)) if total else None})
    return makes


def cw_make_listings(make, cache):
    rows, seen, url, pages = [], set(), f'{CW}/api/stocks/?pn=1&car={make["id"]}&ps=24&sc=-1&so=-1&shouldfetchnearbycars=False', 0
    total = None
    while url and pages < MAX_PAGES:
        code, body = get(url, cache, 'application/json')
        pages += 1
        try:
            d = json.loads(body) if code == 200 else {}
        except ValueError:
            d = {}
        st = d.get('stocks') or []
        if total is None:
            total = d.get('totalCount')
        if not st:
            break
        for a in st:
            if a.get('profileId') in seen:
                continue
            seen.add(a.get('profileId'))
            rows.append({k: a.get(k) for k in KEEP_CW})
        nxt = d.get('nextPageUrl')
        url = CW + nxt if nxt else None
        if total and len(seen) >= total:
            break
    return make, rows, pages, total


def cd_city_models(city, cache):
    _, html = get(f'{CD}/used-cars+in+{city}', cache)
    st = cd_state(html) or {}
    out = []
    brand = ((st.get('filters') or {}).get('brand') or {}).get('data') or {}
    for grp in ('popular', 'luxury', 'others'):
        for br in brand.get(grp) or []:
            for ch in br.get('childs') or []:
                out.append((ch.get('v'), ch.get('l'), ch.get('c') or 0))
    return city, out, st.get('totalCount')


def cd_page(task, cache):
    slug, city = task
    url = f'{CD}/used-{slug}+cars+in+{city}'
    _, html = get(url, cache)
    st = cd_state(html) or {}
    rows = []
    for c in st.get('cars') or []:
        r = {k: c.get(k) for k in KEEP_CD}
        r['qslug'] = slug; r['qcity'] = city
        rows.append(r)
    return slug, city, url, rows, st.get('totalCount')


def main():
    out = sys.argv[1]
    cache = os.path.join(out, 'cache')
    os.makedirs(cache, exist_ok=True)
    log = {'date': time.strftime('%Y-%m-%d'), 'cw': [], 'cd': []}

    makes = cw_makes(cache)
    print('makes', len(makes), sum(m['total'] or 0 for m in makes))
    cw = []
    with ThreadPoolExecutor(4) as ex:
        for make, rows, pages, total in ex.map(lambda m: cw_make_listings(m, cache), sorted(makes, key=lambda m: -(m['total'] or 0))):
            cw.extend(rows)
            log['cw'].append({'make': make['name'], 'id': make['id'], 'total': total, 'pages': pages, 'got': len(rows)})
            print('cw', make['name'], total, len(rows), pages, flush=True)
    json.dump(cw, open(os.path.join(out, 'cw.json'), 'w'))

    with ThreadPoolExecutor(4) as ex:
        cities = list(ex.map(lambda c: cd_city_models(c, cache), CD_CITIES))
    tasks = []
    for city, models, total in cities:
        log['cd'].append({'city': city, 'total': total, 'models': len(models)})
        tasks += [(slug, city) for slug, _, n in sorted(models, key=lambda x: -x[2]) if slug and n >= 10]
    print('cd pages', len(tasks), flush=True)
    cd = []
    with ThreadPoolExecutor(4) as ex:
        for slug, city, url, rows, total in ex.map(lambda t: cd_page(t, cache), tasks):
            cd.extend(rows)
            log['cd'].append({'slug': slug, 'city': city, 'total': total, 'got': len(rows)})
    json.dump(cd, open(os.path.join(out, 'cd.json'), 'w'))
    json.dump(log, open(os.path.join(out, 'log.json'), 'w'), indent=0)
    print('cw', len(cw), 'cd', len(cd))


if __name__ == '__main__':
    main()
