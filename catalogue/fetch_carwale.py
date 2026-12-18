"""Second source: CarWale brand and model pages, matched to the CarDekho catalogue by name.

Usage: python3 -I catalogue/fetch_carwale.py <cw rawdir> <catalogue/india.json>
Writes <cw rawdir>/brands/<make>.html.gz, <cw rawdir>/models/<make>__<model>.html.gz and <cw rawdir>/match.json:
  {catalogue id: carwale model url}
CarWale model pages carry each version's average ex-showroom price, ARAI mileage and features, and the model's
claimed (arai), owner-reported and expert-tested mileage by fuel and gearbox.
"""
import concurrent.futures as cf, gzip, json, os, re, subprocess, sys, time
RAW, CAT = sys.argv[1], sys.argv[2]
os.makedirs(RAW + '/brands', exist_ok=True)
os.makedirs(RAW + '/models', exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'


def fetch(url, path, minlen=20000):
    if os.path.exists(path):
        return gzip.open(path, 'rt', encoding='utf-8', errors='replace').read()
    for i in range(3):
        r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '45', '-A', UA, '-w', '\n%{http_code}', url],
                           capture_output=True, text=True, errors='replace')
        body, _, code = r.stdout.rpartition('\n')
        if code.strip() == '200' and len(body) > minlen:
            with gzip.open(path, 'wt', encoding='utf-8') as f:
                f.write(body)
            time.sleep(0.3)
            return body
        if code.strip() == '404':
            return ''
        time.sleep(2 * (i + 1))
    return ''


def norm(s):
    s = s.lower().replace('maruti suzuki', 'maruti').replace('mercedes-benz', 'mercedes').replace('force motors', 'force')
    s = re.sub(r'[^a-z0-9]+', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


cat = json.load(open(CAT))['models']
new = fetch('https://www.carwale.com/new-cars/', RAW + '/new.html.gz', 5000)
makes = sorted(set(re.findall(r'href="(?:https://www.carwale.com)?/([a-z0-9-]+)-cars/"', new)) - {'new', 'compare'})
cw_models = {}  # normalised name -> url path
for mk in makes:
    h = fetch('https://www.carwale.com/%s-cars/' % mk, RAW + '/brands/%s.html.gz' % mk, 5000)
    for mm, name in re.findall(r'"modelMaskingName":"([a-z0-9-]+)"[^{}]*?"modelName":"([^"]+)"', h) + \
            [(b, a) for a, b in re.findall(r'"modelName":"([^"]+)"[^{}]*?"modelMaskingName":"([a-z0-9-]+)"', h)]:
        make_name = re.search(r'"makeName":"([^"]+)"', h)
        full = norm((make_name.group(1) if make_name else mk) + ' ' + name)
        cw_models.setdefault(full, '/%s-cars/%s/' % (mk, mm))
    for path in re.findall(r'href="(?:https://www.carwale.com)?(/%s-cars/[a-z0-9-]+/)"' % mk, h):
        tail = path.split('/')[2]
        cw_models.setdefault(norm(mk.replace('-', ' ') + ' ' + tail.replace('-', ' ')), path)

# CarWale names some models differently; checked by hand against both sites' model lists.
MANUAL = {
    'bmw/5-series': '/bmw-cars/5-series-lwb/', 'bmw/m4-competition': '/bmw-cars/m4/', 'bmw/m8-coupe-competition': '/bmw-cars/m8/',
    'bmw/3-series-long-wheelbase': '/bmw-cars/3-series-gran-limousine/', 'mahindra/xuv400-ev': '/mahindra-cars/xuv400/',
    'vinfast/vf6': '/vinfast-cars/vf-6/', 'vinfast/vf7': '/vinfast-cars/vf-7/', 'citroen/ec3': '/citroen-cars/ec3-x/',
    'mini/cooper-s': '/mini-cars/cooper/', 'mini/cooper-se': '/mini-cars/cooper-ev/', 'porsche/macan-ev': '/porsche-cars/macan-electric/',
    'mercedes-benz/cla-electric': '/mercedes-benz-cars/cla-ev/', 'lexus/es-electric': '/lexus-cars/es-500e/',
    'toyota/land-cruiser-300': '/toyota-cars/land-cruiser/', 'lamborghini/urus': '/lamborghini-cars/urus-se/',
    'maserati/grecale-electric': '/maserati-cars/grecale-folgore-ev/', 'audi/rs-q8': '/audi-cars/rs-q8-performance/',
    'force/gurkha-5-door': '/force-motors-cars/five-door-gurkha/', 'mercedes-benz/amg-c43': '/mercedes-benz-cars/amg-c-43/',
    'mercedes-benz/amg-a-45-s': '/mercedes-benz-cars/amg-a45-s/', 'mercedes-benz/amg-c-63': '/mercedes-benz-cars/amg-c-63-s-e-performance/',
    'mercedes-benz/amg-cle-53': '/mercedes-benz-cars/amg-cle/', 'mercedes-benz/amg-e-53': '/mercedes-benz-cars/amg-e53/',
    'mercedes-benz/amg-glc-43': '/mercedes-benz-cars/amg-glc43-coupe/', 'mercedes-benz/amg-gle-53': '/mercedes-benz-cars/amg-gle-coupe/',
    'mercedes-benz/amg-s-63': '/mercedes-benz-cars/amg-s-63-e-performance/', 'mercedes-benz/amg-sl': '/mercedes-benz-cars/amg-sl55-roadster/',
}
match = {}
for m in cat:
    if m['id'] in MANUAL:
        match[m['id']] = MANUAL[m['id']]
        continue
    k = norm(m['name'])
    if k in cw_models:
        match[m['id']] = cw_models[k]
        continue
    brand, model = m['id'].split('/')
    guesses = [norm(m['brand'] + ' ' + model.replace('-', ' '))]
    hit = next((cw_models[g] for g in guesses if g in cw_models), None)
    if hit:
        match[m['id']] = hit
print(len(cw_models), 'CarWale models listed;', len(match), 'of', len(cat), 'catalogue models matched', flush=True)


def get(item):
    cid, path = item
    fn = RAW + '/models/' + cid.replace('/', '__') + '.html.gz'
    body = fetch('https://www.carwale.com' + path, fn)
    return cid, bool(body)

with cf.ThreadPoolExecutor(3) as ex:
    res = list(ex.map(get, sorted(match.items())))
json.dump(match, open(RAW + '/match.json', 'w'), indent=0, sort_keys=True)
print(sum(ok for _, ok in res), 'model pages saved; unmatched:', [m['name'] for m in cat if m['id'] not in match])
