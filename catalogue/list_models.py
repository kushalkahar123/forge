"""List every model each brand sells now, from the brand pages' structured product list (JSON-LD).

Usage: python3 -I catalogue/list_models.py <rawdir>
Reads <rawdir>/brands/*.html, writes <rawdir>/current.json: [{brand, name, url, low, high, versions}]
A model is "current" when its brand page lists it with a price (lowPrice) in the ItemList.
"""
import glob, json, re, sys
RAW = sys.argv[1]
out = {}
for p in sorted(glob.glob(RAW + '/brands/*.html')):
    h = open(p, encoding='utf-8', errors='replace').read()
    for m in re.finditer(r'\{"Item":\{"offers":\{"@type":"AggregateOffer","priceCurrency":"INR","lowPrice":"(\d+)","highPrice":"(\d+)","offerCount":(\d+)\}.*?"@type":"Product","name":"((?:[^"\\]|\\.)*)".*?"brand":\{"@type":"Brand","name":"((?:[^"\\]|\\.)*)"\},"url":"([^"]+)"\}', h):
        low, high, cnt, name, brand, url = m.groups()
        url = url.replace('https://www.cardekho.com', '')
        key = name
        if key not in out:
            out[key] = {'brand': brand, 'name': json.loads('"%s"' % name), 'url': url, 'low': int(low), 'high': int(high), 'versions': int(cnt), 'page': p.split('/')[-1]}
rows = sorted(out.values(), key=lambda r: (r['brand'], r['name']))
json.dump(rows, open(RAW + '/current.json', 'w'), ensure_ascii=False, indent=1)
print(len(rows), 'current models from', len(glob.glob(RAW + '/brands/*.html')), 'brand pages')
