"""Download the overview page of every version on sale (its full spec and feature list).

Usage: python3 -I catalogue/fetch_variants.py <catalogue.json> <rawdir>
Writes <rawdir>/variants/<page name>.html.gz; pages already saved are skipped, so a rerun resumes.
"""
import concurrent.futures as cf, gzip, json, os, subprocess, sys, time
CAT, RAW = sys.argv[1], sys.argv[2]
os.makedirs(RAW + '/variants', exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
d = json.load(open(CAT))
i_url = d['meta']['fields'].index('overview_url')
jobs = sorted({v[i_url] for m in d['models'] for v in m['v'] if v[i_url]})

def get(url):
    path = RAW + '/variants/' + url.strip('/').replace('/', '__') + '.gz'
    if os.path.exists(path):
        return url, 'cached'
    code = ''
    for i in range(3):
        r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '45', '-A', UA, '-w', '\n%{http_code}', 'https://www.cardekho.com' + url],
                           capture_output=True, text=True, errors='replace')
        body, _, code = r.stdout.rpartition('\n')
        if code.strip() == '200' and len(body) > 10000:
            with gzip.open(path, 'wt', encoding='utf-8') as f:
                f.write(body)
            time.sleep(0.3)
            return url, 'ok'
        time.sleep(2 * (i + 1))
    return url, 'FAIL ' + code.strip()

with cf.ThreadPoolExecutor(3) as ex:
    res = list(ex.map(get, jobs))
print(len(jobs), 'pages;', sum(1 for _, s in res if s in ('ok', 'cached')), 'saved')
for u, s in res:
    if s.startswith('FAIL'):
        print(u, s)
