"""Third source for mileage: Autocar India model mileage pages, for models the first two leave without a figure.

Usage: python3 -I catalogue/fetch_autocar.py <ac rawdir> <catalogue/india.json> <cw parsed.json>
Writes <ac rawdir>/<brand>__<model>.html.gz and <ac rawdir>/parsed.json:
  {catalogue id: {url, title, rows: [[label, value, unit]]}}  label like "Petrol Manual (ARAI certified)"
"""
import concurrent.futures as cf, gzip, json, os, re, subprocess, sys, time
RAW, CAT, CW = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(RAW, exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
BRAND = {'maruti': 'maruti-suzuki', 'mercedes-benz': 'mercedes-benz', 'land-rover': 'land-rover', 'rolls-royce': 'rolls-royce',
         'aston-martin': 'aston-martin', 'mini': 'mini', 'force': 'force-motors'}
cat = json.load(open(CAT))['models']
cw = json.load(open(CW))


def needs(m):
    """True when some non-electric version has no claimed figure on CarDekho or CarWale."""
    rows = cw.get(m['id'], {}).get('mileage', [])
    for v in m['v']:
        if v[1] == 'E' or v[5]:
            continue
        if not any(r[3] for r in rows):
            return True
    return False


jobs = [m for m in cat if needs(m)]


def get(m):
    b, s = m['id'].split('/')
    url = 'https://www.autocarindia.com/cars/%s/%s/mileage' % (BRAND.get(b, b), s)
    fn = RAW + '/' + m['id'].replace('/', '__') + '.html.gz'
    if not os.path.exists(fn):
        r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '45', '-A', UA, '-w', '\n%{http_code}', url],
                           capture_output=True, text=True, errors='replace')
        body, _, code = r.stdout.rpartition('\n')
        if code.strip() != '200' or len(body) < 20000:
            return m['id'], None
        with gzip.open(fn, 'wt', encoding='utf-8') as f:
            f.write(body)
        time.sleep(0.3)
    h = gzip.open(fn, 'rt', encoding='utf-8', errors='replace').read()
    title = re.search(r'<title>(.*?)</title>', h, re.S)
    rows = []
    for blk in re.findall(r'"fuelEfficiency":(\[.*?\])', h):
        try:
            for q in json.loads(blk):
                rows.append([q.get('name'), float(q.get('value')), q.get('unitText')])
        except (ValueError, TypeError):
            pass
    return m['id'], {'url': url, 'title': title.group(1).strip() if title else '', 'rows': rows}


with cf.ThreadPoolExecutor(3) as ex:
    res = dict(ex.map(get, jobs))
out = {k: v for k, v in res.items() if v}
json.dump(out, open(RAW + '/parsed.json', 'w'), ensure_ascii=False, indent=0)
print(len(jobs), 'models needed a third source;', len(out), 'Autocar India pages;',
      sum(1 for v in out.values() if v['rows']), 'with mileage figures')
