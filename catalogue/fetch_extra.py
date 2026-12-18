"""Fetch model pages the brand-page links missed (named in the brand price tables only).

Usage: python3 -I catalogue/fetch_extra.py <rawdir>
"""
import gzip, os, subprocess, sys, time
RAW = sys.argv[1]
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
EXTRA = ['/audi/a6', '/bmw/x6', '/bentley/continental', '/bentley/flying-spur', '/force/gurkha', '/land-rover/discovery-sport',
         '/maruti/celerio', '/maruti/eeco', '/maruti/ertiga', '/maruti/grand-vitara', '/maserati/grancabrio', '/maserati/granturismo',
         '/maserati/quattroporte', '/mercedes-benz/c-class', '/mini/cooper-convertible', '/nissan/x-trail', '/porsche/911',
         '/porsche/macan', '/renault/kwid', '/rolls-royce/phantom', '/tata/safari', '/tata/sierra', '/tata/sierra-ev',
         '/toyota/fortuner', '/toyota/rumion']
for u in EXTRA:
    path = RAW + '/models/' + u.strip('/').replace('/', '__') + '.html.gz'
    if os.path.exists(path):
        continue
    r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '45', '-A', UA, '-w', '\n%{http_code} %{url_effective}', 'https://www.cardekho.com' + u],
                       capture_output=True, text=True, errors='replace')
    body, _, tail = r.stdout.rpartition('\n')
    code, eff = (tail.split(' ', 1) + [''])[:2]
    print(u, code, eff)
    if code == '200' and len(body) > 20000:
        with gzip.open(path, 'wt', encoding='utf-8') as f:
            f.write(body)
    time.sleep(0.5)
