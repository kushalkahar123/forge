"""Download every CarDekho brand page and list the models each one sells now.

Usage: python3 -I catalogue/fetch_brands.py <rawdir>
Writes <rawdir>/brands/<Brand>.html and <rawdir>/models.json:
  [{id, brand, brand_slug, name, slug, url, min, max, body, fuel, gear, seats, engine, mileage, upcoming}]
"""
import json, os, re, subprocess, sys, time
RAW = sys.argv[1]
os.makedirs(RAW + '/brands', exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'

def fetch(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 5000:
        return open(path, encoding='utf-8', errors='replace').read()
    for i in range(3):
        r = subprocess.run(['curl', '-sL', '--max-time', '40', '-A', UA, '-w', '\n%{http_code}', url],
                           capture_output=True, text=True, errors='replace')
        body, _, code = r.stdout.rpartition('\n')
        if code.strip() == '200':
            open(path, 'w', encoding='utf-8').write(body)
            return body
        time.sleep(2 * (i + 1))
    print('FAIL', url, code.strip(), file=sys.stderr)
    return ''

home = fetch('https://www.cardekho.com/newcars', RAW + '/newcars.html')
# Brands are linked two ways: /cars/<Brand> and, for some big brands, /<brand>-cars.
brands = [('/cars/' + b, b) for b in sorted(set(re.findall(r'href="/cars/([A-Za-z_-]+)"', home)))]
brands += [('/' + b + '-cars', b) for b in sorted(set(re.findall(r'href="/([a-z0-9-]+)-cars"', home))) if b not in ('compare', 'electric')]
models = {}
for path, b in brands:
    h = fetch('https://www.cardekho.com' + path, RAW + '/brands/' + b + '.html')
    time.sleep(0.4)
    # model cards: {"id":3391,"brandName":"Maruti","brandSlug":"maruti","name":"Suzuki Invicto","slug":"invicto",...,"modelUrl":"/maruti/invicto",...}
    for m in re.finditer(r'\{"id":(\d+),"brandName":"([^"]+)","brandSlug":"([^"]+)","name":"([^"]+)","slug":"([^"]+)"', h):
        seg = h[m.start(): m.start() + 6000]
        def f(k, num=False):
            r = re.search(r'"%s":(%s)' % (k, r'-?[0-9.]+' if num else r'"(?:[^"\\]|\\.)*"'), seg)
            return None if not r else (float(r.group(1)) if num else json.loads(r.group(1)))
        url = f('modelUrl')
        if not url or not url.startswith('/' + m.group(3) + '/'):
            continue
        key = url
        if key in models:
            continue
        status = f('modelStatus')
        models[key] = {'id': int(m.group(1)), 'brand': m.group(2), 'brand_slug': m.group(3), 'name': f('modelName') or (m.group(2) + ' ' + m.group(4)),
                       'slug': m.group(5), 'url': url, 'min': f('minComparePrice', True), 'max': f('maxComparePrice', True),
                       'price_text': f('priceRange'), 'body': f('bodyType'), 'fuel': f('fuelType'), 'gear': f('transmissionType'),
                       'seats': f('seatingCapacity'), 'engine': f('engine'), 'mileage': f('mileage'),
                       'status': status, 'launch': f('launchedAt') or f('launchDate'), 'page': b}
out = sorted(models.values(), key=lambda r: (r['brand'], r['name']))
json.dump(out, open(RAW + '/models.json', 'w'), ensure_ascii=False, indent=1)
print(len(brands), 'brand pages;', len(out), 'model cards')
