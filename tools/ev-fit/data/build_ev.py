#!/usr/bin/env python3
"""Build ev.json for EV Fit.

usage: python3 build_ev.py <out.json> <variants.json> [<variants.json> ...]

Variants come from tools/fuel-payback/data/extract_cardekho.py run on CarDekho model pages
(on-road prices in New Delhi, battery kWh, claimed range). Real-world range comes from the
tests below: efficiency (km per kWh) = tested km / tested battery, the lower test where two
exist, applied to every battery size of that model. Models nobody has tested get their claimed
range times the lower-quartile tested/claimed ratio of the tested models (cautious), labelled
as an estimate.
"""
import json, re, statistics, sys

# model key -> display name, seats (5 unless noted)
NAMES = {
    'Tata_Tiago_EV': ('Tata Tiago EV', 5), 'Tata_Tigor_EV': ('Tata Tigor EV', 5),
    'MG_Comet_EV': ('MG Comet EV', 4), 'Citroen_eC3': ('Citroen e-C3 X', 5),
    'MG_Windsor_EV': ('MG Windsor EV', 5), 'MG_ZS_EV': ('MG ZS EV', 5),
    'Tata_Punch_EV': ('Tata Punch EV', 5), 'Tata_Nexon_EV': ('Tata Nexon EV', 5),
    'Kia_Carens_Clavis_EV': ('Kia Carens Clavis EV', 7), 'Tata_Curvv_EV': ('Tata Curvv EV', 5),
    'Tata_Harrier_EV': ('Tata Harrier EV', 5), 'Hyundai_Creta_Electric': ('Hyundai Creta Electric', 5),
    'Mahindra_BE_6_SPORTEQ': ('Mahindra BE 6 SPORTEQ', 5), 'Mahindra_XEV_9S': ('Mahindra XEV 9S', 7),
    'VinFast_VF7': ('VinFast VF7', 5), 'VinFast_VF6': ('VinFast VF6', 5),
    'Maruti_e_Vitara': ('Maruti e Vitara', 5), 'Tata_Sierra_EV': ('Tata Sierra EV', 5),
    'Kia_Syros_EV': ('Kia Syros EV', 5), 'Mahindra_XUV_3XO_EV': ('Mahindra XUV 3XO EV', 5),
    'BYD_Atto_3': ('BYD Atto 3', 5), 'BYD_eMAX_7': ('BYD eMAX 7', 7), 'Honda_Alpha': ('Honda Alpha', 5),
}

AC, CD = 'Autocar India', 'CarDekho'
# model -> [(source, battery kWh tested, claimed km, tested km)], note
TESTS = {
    'Tata_Tiago_EV': ([(AC, 24, 275, 187)], ''),
    'Tata_Tigor_EV': ([(AC, 26, 315, 190)], ''),
    'MG_Comet_EV': ([(AC, 17.3, 230, 193)], ''),
    'Citroen_eC3': ([(AC, 29.2, 246, 228)], 'Tested on the earlier eC3 (246 km claimed); the e-C3 X claims 330 km on the same battery.'),
    'MG_Windsor_EV': ([(AC, 38, 332, 308), (CD, 38, 332, 260.2)], ''),
    'MG_ZS_EV': ([(AC, 50.3, 461, 339)], ''),
    'Tata_Punch_EV': ([(AC, 35, 365, 229), (CD, 35, 365, 258.6)], 'Tested on the earlier 35 kWh Punch EV.'),
    'Tata_Nexon_EV': ([(AC, 45, 489, 350)], ''),
    'Kia_Carens_Clavis_EV': ([(AC, 51.4, 490, 364)], ''),
    'Tata_Curvv_EV': ([(AC, 55, 502, 365)], ''),
    'Tata_Harrier_EV': ([(AC, 75, 622, 401)], 'Tested with all-wheel drive; rear-drive versions should go a little further.'),
    'Hyundai_Creta_Electric': ([(AC, 51.4, 473, 432)], ''),
    'Mahindra_BE_6_SPORTEQ': ([(AC, 79, 682, 449), (CD, 79, 683, 506)], 'Tested as the BE 6, before the SPORTEQ name.'),
    'Mahindra_XEV_9S': ([(AC, 79, 679, 478)], ''),
    'VinFast_VF7': ([(AC, 70.8, 510, 391)], 'Tested with all-wheel drive.'),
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
    if len(a) < 2:
        sys.exit(__doc__)
    out, srcs = a[0], a[1:]
    variants = [v for f in srcs for v in json.load(open(f)) if v.get('kwh') and v.get('orp')]
    ratios = [t[3] / t[2] for tests, _ in TESTS.values() for t in tests if t[0] == AC]
    median = round(statistics.median(ratios), 3)
    est = round(statistics.quantiles(ratios, n=4)[0], 3)
    models = []
    for key, (name, seats) in NAMES.items():
        vs = [v for v in variants if v['model'] == key]
        if not vs:
            print('missing', key, file=sys.stderr)
            continue
        tests, note = TESTS.get(key, ([], ''))
        eff = min(t[3] / t[1] for t in tests) if tests else None
        packs = {}
        for v in vs:
            k = round(v['kwh'])  # 17.3 and 17.4 kWh are the same pack
            if k not in packs or v['orp'] < packs[k]['orp']:
                packs[k] = v
        opts = []
        for k in sorted(packs):
            v = packs[k]
            kwh = round(v['kwh'], 1)
            claimed = int(v['range_km'] or 0)
            real = round(eff * kwh) if eff else round(claimed * est)
            opts.append([short(name, v['name']), kwh, claimed, real, int(v['orp'])])
        # drop a pack that costs more and goes less far than another pack of the same model
        opts = [o for o in opts if not any(p is not o and p[3] >= o[3] and p[4] <= o[4] for p in opts)]
        models.append({
            'n': name, 'seats': seats, 'note': note,
            'tests': [[t[0], t[1], t[2], t[3]] for t in tests],
            'v': opts,
        })
    meta = {
        'as_of': '2026-12-15',
        'median_ratio': median,
        'est_ratio': est,
        'tested_ratio_range': [round(min(ratios), 2), round(max(ratios), 2)],
        'highway': 0.94,
        'plan': {'daily_from': 0.9, 'daily_to': 0.2, 'trip_from': 1.0, 'trip_to': 0.15, 'fast_from': 0.15, 'fast_to': 0.8},
        'prices': 'On-road prices in New Delhi from CarDekho on 15 Dec 2026, the cheapest version for each battery size.',
        'sources': [
            {'name': 'Autocar India, every mass-market EV real-world range tested (28 Apr 2026)', 'url': 'https://www.autocarindia.com/auto-features/real-world-range-tested-evs-under-rs-25-lakh-434105', 'used_for': 'tested range for 15 models'},
            {'name': 'Autocar India, MG Windsor vs Tata Nexon EV real-world range', 'url': 'https://www.autocarindia.com/auto-features/mg-windsor-vs-tata-nexon-ev-real-world-range-comparison-437890', 'used_for': 'city and highway range (highway is 94% of the overall figure for the Windsor)'},
            {'name': 'Autocar India, Tata Punch EV real-world range test', 'url': 'https://www.autocarindia.com/auto-features/tata-punch-ev-price-punch-ev-lr-range-real-world-range-test-431307', 'used_for': 'Punch EV tested range'},
            {'name': 'CarDekho, MG Windsor EV vs Tata Punch EV real-world range', 'url': 'https://www.cardekho.com/india-car-news/mg-windsor-ev-vs-tata-punch-ev-real-world-range-comparison-34147.htm', 'used_for': 'second test for the Windsor and Punch EV'},
            {'name': 'CarDekho, Mahindra BE 6 vs XEV 9e real-world range', 'url': 'https://www.cardekho.com/india-car-news/mahindra-be-6-vs-xev-9e-real-world-range-compared-34842.htm', 'used_for': 'second test for the BE 6'},
            {'name': 'CarDekho model pages', 'url': 'https://www.cardekho.com/mg/windsor-ev', 'used_for': 'on-road prices in New Delhi, battery sizes and claimed ranges'},
        ],
    }
    json.dump({'meta': meta, 'models': models}, open(out, 'w'), ensure_ascii=False, indent=1)
    print(len(models), 'models,', sum(len(m['v']) for m in models), 'battery options; median ratio', median, 'estimate ratio', est, 'range', meta['tested_ratio_range'])


if __name__ == '__main__':
    main()
