"""Download the CarDekho page of every model listed on the brand pages.

Usage: python3 -I catalogue/fetch_models.py <rawdir>
Reads <rawdir>/brands/*.html, writes <rawdir>/models/<brand>__<model>.html.gz and <rawdir>/model_urls.json.
Polite: 3 workers, a short pause between requests, pages already on disk are skipped.
"""
import concurrent.futures as cf, glob, gzip, json, os, re, subprocess, sys, time
RAW = sys.argv[1]
os.makedirs(RAW + '/models', exist_ok=True)
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
urls = set()
for p in glob.glob(RAW + '/brands/*.html'):
    h = open(p, encoding='utf-8', errors='replace').read()
    urls.update(re.findall(r'"modelUrl":"(/[a-z0-9-]+/[a-z0-9-]+)"', h))
urls = sorted(u for u in urls if not re.search(r'/(news|reviews|videos|compare|offers|price|upcoming)', u))
json.dump(urls, open(RAW + '/model_urls.json', 'w'), indent=0)
print(len(urls), 'model urls', flush=True)

def get(u):
    path = RAW + '/models/' + u.strip('/').replace('/', '__') + '.html.gz'
    if os.path.exists(path):
        return u, 'cached'
    for i in range(3):
        r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '45', '-A', UA, '-w', '\n%{http_code}', 'https://www.cardekho.com' + u],
                           capture_output=True, text=True, errors='replace')
        body, _, code = r.stdout.rpartition('\n')
        if code.strip() == '200' and len(body) > 20000:
            with gzip.open(path, 'wt', encoding='utf-8') as f:
                f.write(body)
            time.sleep(0.3)
            return u, 'ok'
        time.sleep(2 * (i + 1))
    return u, 'FAIL ' + code.strip()

done = 0
with cf.ThreadPoolExecutor(3) as ex:
    for u, st in ex.map(get, urls):
        done += 1
        if st.startswith('FAIL'):
            print(u, st, flush=True)
        if done % 50 == 0:
            print(done, 'done', flush=True)
print('finished', done, flush=True)
