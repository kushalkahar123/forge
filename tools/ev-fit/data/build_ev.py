#!/usr/bin/env python3
"""Build ev.json for EV Fit from the all-India catalogue.

usage: python3 -I build_ev.py <catalogue/india.json> <out.json>

Every electric car on sale to private buyers (catalogue/india.json: CarDekho on-road prices in New Delhi,
battery kWh, claimed range). Real-world range comes from the tests below. A battery that was tested uses its
own result (the lower one where two tests exist); another battery of a tested model gets the tested km per kWh
(the lower one) times its size; a model nobody has tested gets its claimed range times the lower-quartile
tested/claimed ratio of the Autocar India tests (cautious), labelled as an estimate.
"""
import json, re, statistics, sys

AC, CD = 'Autocar India', 'CarDekho'
# catalogue id -> [(source, battery kWh tested, claimed km, tested km)], note
TESTS = {
    'tata/tiago-ev': ([(AC, 24, 275, 187)], ''),
    'tata/tigor-ev': ([(AC, 26, 315, 190)], ''),
    'mg/comet-ev': ([(AC, 17.3, 230, 193)], ''),
    'citroen/ec3': ([(AC, 29.2, 246, 228)], 'Tested on the earlier eC3 (246 km claimed); the e-C3 X claims 330 km on the same battery.'),
    'mg/windsor-ev': ([(AC, 38, 332, 308), (CD, 38, 332, 260.2)], ''),
    'mg/zs-ev': ([(AC, 50.3, 461, 339)], ''),
    'tata/punch-ev': ([(AC, 35, 365, 229), (CD, 35, 365, 258.6)], 'Tested on the earlier 35 kWh Punch EV; the current 30 and 40 kWh batteries get its km per kWh.'),
    'tata/nexon-ev': ([(AC, 45, 489, 350), (AC, 30, 275, 208)], ''),
    'kia/carens-clavis-ev': ([(AC, 51.4, 490, 364)], ''),
    'tata/curvv-ev': ([(AC, 55, 502, 365)], ''),
    'tata/harrier-ev': ([(AC, 75, 622, 401)], 'Tested with all-wheel drive; rear-drive versions should go a little further.'),
    'hyundai/creta-electric': ([(AC, 51.4, 473, 432), (AC, 51.4, 510, 406.1)], ''),
    'mahindra/be-6-sporteq': ([(AC, 79, 682, 449), (CD, 79, 683, 506)], 'Tested as the BE 6, before the SPORTEQ name.'),
    'mahindra/xev-9s': ([(AC, 79, 679, 478)], ''),
    'mahindra/xev-9e-stiluxe': ([(CD, 79, 656, 499)], 'Tested as the XEV 9e, before the STILUXE name.'),
    'vinfast/vf7': ([(AC, 70.8, 510, 391)], 'Tested with all-wheel drive.'),
    'byd/sealion-7': ([(AC, 82.56, 567, 371)], ''),
    'kia/ev6': ([(AC, 84, 663, 497.7)], ''),
    'hyundai/ioniq-5': ([(AC, 84, 690, 501)], ''),
    'mg/m9': ([(AC, 90, 548, 302.9)], ''),
}


def short(model_name, name):
    """Version name without the brand and model words."""
    words = set(re.split(r'[\s-]+', model_name.lower())) | {'ev', 'mg', 'e', 'c3', 'x'}
    out = name.split()
    while out and all(w in words for w in re.split(r'-', out[0].lower()) if w):
        out.pop(0)
    return ' '.join(out) or name


def main():
    a = sys.argv[1:]
    if len(a) != 2:
        sys.exit(__doc__)
    cat = json.load(open(a[0]))
    out = a[1]
    F = {k: i for i, k in enumerate(cat['meta']['fields'])}
    ratios = [t[3] / t[2] for tests, _ in TESTS.values() for t in tests if t[0] == AC]
    median = round(statistics.median(ratios), 3)
    est = round(statistics.quantiles(ratios, n=4)[0], 3)
    models = []
    seen = set()
    for m in cat['models']:
        vs = [v for v in m['v'] if v[F['fuel']] == 'E' and not v[F['fleet']] and v[F['orp']] and v[F['range']]]
        if not vs:
            continue
        seen.add(m['id'])
        tests, note = TESTS.get(m['id'], ([], ''))
        packs = {}
        for v in vs:
            k = round(v[F['kwh']]) if v[F['kwh']] else None  # 17.3 and 17.4 kWh are the same pack
            if k not in packs or v[F['orp']] < packs[k][F['orp']]:
                packs[k] = v
        opts = []
        for k in sorted(packs, key=lambda x: x or 0):
            v = packs[k]
            kwh = round(v[F['kwh']], 1) if v[F['kwh']] else None
            claimed = int(v[F['range']])
            own = [t for t in tests if kwh and abs(t[1] - kwh) <= 1]
            if own:
                real = round(min(t[3] / t[1] for t in own) * kwh)
                basis = 'two tests, the lower used' if len(own) > 1 else own[0][0] + ' test'
            elif tests and kwh:
                t = min(tests, key=lambda t: t[3] / t[1])
                real = round(t[3] / t[1] * kwh)
                basis = 'scaled from the %g kWh test' % t[1]
            else:
                real = round(claimed * est)
                basis = ''
            opts.append([short(m['name'], v[F['name']]), kwh, claimed, real, int(v[F['orp']]), basis])
        # drop a pack that costs more and goes less far than another pack of the same model
        opts = [o for o in opts if not any(p is not o and p[3] >= o[3] and p[4] <= o[4] for p in opts)]
        models.append({'n': m['name'], 'seats': m['seats'] or 5, 'note': note,
                       'tests': [[t[0], t[1], t[2], t[3]] for t in tests], 'v': opts})
    missing = set(TESTS) - seen
    assert not missing, 'tests for models not in the catalogue: %s' % missing
    meta = {
        'as_of': cat['meta']['as_of'],
        'median_ratio': median,
        'est_ratio': est,
        'tested_ratio_range': [round(min(ratios), 2), round(max(ratios), 2)],
        'highway': 0.94,
        'plan': {'daily_from': 0.9, 'daily_to': 0.2, 'trip_from': 1.0, 'trip_to': 0.15, 'fast_from': 0.15, 'fast_to': 0.8},
        'prices': 'On-road prices in New Delhi from CarDekho on %s, the cheapest version for each battery size. Taxi-only versions are left out.' % cat['meta']['as_of'],
        'sources': [
            {'name': 'Autocar India, every mass-market EV real-world range tested (28 Apr 2026)', 'url': 'https://www.autocarindia.com/auto-features/real-world-range-tested-evs-under-rs-25-lakh-434105', 'used_for': 'tested range for 15 models'},
            {'name': 'Autocar India model range pages ("Autocar Tested Range")', 'url': 'https://www.autocarindia.com/cars/kia/ev6/range', 'used_for': 'tested range for the Kia EV6, BYD Sealion 7, MG M9, Nexon EV 30 kWh and a second Creta Electric test (read 16 Dec 2026)'},
            {'name': 'Autocar India, 2026 Hyundai Ioniq 5 real-world range tested (2 Sep 2026)', 'url': 'https://www.autocarindia.com/auto-features/2026-hyundai-ioniq-5-real-world-range-tested-explained-440980', 'used_for': 'Ioniq 5 tested range: 5.96 km per kWh, about 501 km'},
            {'name': 'Autocar India, MG Windsor vs Tata Nexon EV real-world range', 'url': 'https://www.autocarindia.com/auto-features/mg-windsor-vs-tata-nexon-ev-real-world-range-comparison-437890', 'used_for': 'city and highway range (highway is 94% of the overall figure for the Windsor)'},
            {'name': 'Autocar India, Tata Punch EV real-world range test', 'url': 'https://www.autocarindia.com/auto-features/tata-punch-ev-price-punch-ev-lr-range-real-world-range-test-431307', 'used_for': 'Punch EV tested range'},
            {'name': 'CarDekho, MG Windsor EV vs Tata Punch EV real-world range', 'url': 'https://www.cardekho.com/india-car-news/mg-windsor-ev-vs-tata-punch-ev-real-world-range-comparison-34147.htm', 'used_for': 'second test for the Windsor and Punch EV'},
            {'name': 'CarDekho, Mahindra BE 6 vs XEV 9e real-world range (Aug 2025)', 'url': 'https://www.cardekho.com/india-car-news/mahindra-be-6-vs-xev-9e-real-world-range-compared-34842.htm', 'used_for': 'second test for the BE 6, and the XEV 9e test (499 km from 79 kWh)'},
            {'name': 'CarDekho model pages', 'url': 'https://www.cardekho.com/electric-cars', 'used_for': 'on-road prices in New Delhi, battery sizes and claimed ranges for every electric car on sale'},
        ],
    }
    json.dump({'meta': meta, 'models': models}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(models), 'models,', sum(len(m['v']) for m in models), 'battery options;', sum(1 for m in models if m['tests']), 'tested; median ratio', median, 'estimate ratio', est, 'range', meta['tested_ratio_range'])


if __name__ == '__main__':
    main()
