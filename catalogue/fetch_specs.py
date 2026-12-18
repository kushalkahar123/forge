"""Download the specs page of every model on sale (dimensions, crash-test ratings, top-variant features).

Usage: python3 -I catalogue/fetch_specs.py <rawdir>
Reads <rawdir>/models/*.html.gz (only models with a current version), writes <rawdir>/specs/<brand>__<model>.html.gz
"""
import concurrent.futures as cf, glob, gzip, os, re, subprocess, sys, time
RAW = sys.argv[1]
os.makedirs(RAW + '/specs', exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
jobs = []
for p in sorted(glob.glob(RAW + '/models/*.html.gz')):
    h = gzip.open(p, 'rt', encoding='utf-8', errors='replace').read()
    if '"variantStatus":"CURRENT"' not in h:
        continue
    m = re.search(r'"modelSlug":"([^"]+)","brandSlug":"([^"]+)"', h)
    key = p.split('/')[-1][:-8]
    url = '/' + m.group(2) + '/' + m.group(1) + '/specs' if m else '/' + key.replace('__', '/') + '/specs'
    jobs.append((key, url))

def get(job):
    key, url = job
    path = RAW + '/specs/' + key + '.html.gz'
    if os.path.exists(path):
        return key, 'cached'
    for i in range(3):
        r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '45', '-A', UA, '-w', '\n%{http_code}', 'https://www.cardekho.com' + url],
                           capture_output=True, text=True, errors='replace')
        body, _, code = r.stdout.rpartition('\n')
        if code.strip() == '200' and len(body) > 10000:
            with gzip.open(path, 'wt', encoding='utf-8') as f:
                f.write(body)
            time.sleep(0.3)
            return key, 'ok'
        time.sleep(2 * (i + 1))
    return key, 'FAIL ' + code.strip() + ' ' + url

with cf.ThreadPoolExecutor(3) as ex:
    res = list(ex.map(get, jobs))
print(len(jobs), 'models;', sum(1 for _, s in res if s in ('ok', 'cached')), 'specs pages')
for k, s in res:
    if s.startswith('FAIL'):
        print(k, s)
