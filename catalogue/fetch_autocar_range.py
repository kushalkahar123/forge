"""Real-world range for electric cars: Autocar India model range pages ("Autocar Tested Range" and "User Reported Range").

Usage: python3 -I catalogue/fetch_autocar_range.py <ac rawdir> <catalogue/india.json>
Writes <ac rawdir>/range/<brand>__<model>.html.gz and <ac rawdir>/range.json:
  {catalogue id: {url, title, rows: [[kWh, claimed km, tested km or null, owners km or null]]}}
A wrong slug lands on another page, so the title is kept for the caller to check against the model name.
"""
import concurrent.futures as cf, gzip, html, json, os, re, subprocess, sys, time
RAW, CAT = sys.argv[1], sys.argv[2]
os.makedirs(RAW + '/range', exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
BRAND = {'maruti': 'maruti-suzuki', 'force': 'force-motors'}
cat = json.load(open(CAT))
F = {k: i for i, k in enumerate(cat['meta']['fields'])}
jobs = [m for m in cat['models'] if any(v[F['fuel']] == 'E' for v in m['v'])]


def parse(h):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', h, flags=re.S)
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))
    a = t.find('ARAI Range')
    b = t.find('Range by Variants', a)
    if a < 0 or b < 0:
        return []
    blk = t[a:b]
    cols = [c for c in ('Autocar Tested Range', 'User Reported Range') if c in blk]
    rows = []
    for m in re.finditer(r'Electric-\w+ \(\w+\) ([\d.]+) kWh ([\d.]+) km((?: (?:[\d.]+ km|NA))*)', blk):
        extra = re.findall(r'([\d.]+) km|NA', m.group(3))
        vals = [float(x) if x else None for x in extra]
        got = dict(zip(cols, vals))
        rows.append([float(m.group(1)), float(m.group(2)), got.get('Autocar Tested Range'), got.get('User Reported Range')])
    return rows


def get(m):
    b, s = m['id'].split('/')
    url = 'https://www.autocarindia.com/cars/%s/%s/range' % (BRAND.get(b, b), s)
    fn = RAW + '/range/' + m['id'].replace('/', '__') + '.html.gz'
    if not os.path.exists(fn):
        r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '45', '-A', UA, '-w', '\n%{http_code}\n%{url_effective}', url],
                           capture_output=True, text=True, errors='replace')
        body, _, tail = r.stdout.rpartition('\n')
        body, _, code = body.rpartition('\n')
        if code.strip() != '200' or len(body) < 20000 or not tail.rstrip('/').endswith('/range'):
            return m['id'], None
        with gzip.open(fn, 'wt', encoding='utf-8') as f:
            f.write(body)
        time.sleep(0.3)
    h = gzip.open(fn, 'rt', encoding='utf-8', errors='replace').read()
    title = re.search(r'<title>(.*?)</title>', h, re.S)
    return m['id'], {'url': url, 'title': html.unescape(title.group(1).strip()) if title else '', 'rows': parse(h)}


with cf.ThreadPoolExecutor(3) as ex:
    res = dict(ex.map(get, jobs))
out = {k: v for k, v in res.items() if v}
json.dump(out, open(RAW + '/range.json', 'w'), ensure_ascii=False, indent=0)
print(len(jobs), 'electric models;', len(out), 'range pages;', sum(1 for v in out.values() if any(r[2] for r in v['rows'])), 'with a tested figure')
for k, v in sorted(out.items()):
    if any(r[2] or r[3] for r in v['rows']):
        print(k, '|', v['title'][:60], '|', v['rows'])
