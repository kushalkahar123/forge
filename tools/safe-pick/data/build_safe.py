"""Build safe.json for Safe Pick from the all-India catalogue plus Bharat NCAP results.

usage: python3 -I build_safe.py <catalogue/india.json> <out.json>

Ratings are typed in from the sources in META, each score checked against two of them. Every other model on sale
to private buyers (taxi and goods models left out) is listed as not rated by Bharat NCAP, with its Global NCAP stars
where Global NCAP tested it under the rules it has used since July 2022 (GNCAP below; CarDekho's own NCAP field is
not used, as it mixes in overseas and older ratings). Prices are CarDekho's on-road prices in New Delhi: the
cheapest version for each fuel and gearbox.
"""
import json, re, sys

# catalogue id, name shown, body, adult /32, child /49, adult stars, child stars, tested,
# standard airbags, note, variant filter
RATED = [
    ("kia/sorento", "Kia Sorento", "7", 30.29, 45, 5, 5, "Nov 2026", 10, "", None),
    ("tata/sierra-ev", "Tata Sierra EV", "mid", 30.62, 45, 5, 5, "Nov 2026", 6, "", None),
    ("hyundai/verna", "Hyundai Verna", "sedan", 28.22, 44, 5, 5, "Nov 2026", 6, "", None),
    ("mahindra/xev-9s", "Mahindra XEV 9S", "7", 31.15, 45, 5, 5, "Nov 2026", 6, "", None),
    ("mahindra/xuv-3xo", "Mahindra XUV 3XO", "small", 29.36, 43, 5, 5, "Nov 2024", None,
     "Cars built after a 2026 update score 45/49 for children.", None),
    ("mahindra/xuv-7xo", "Mahindra XUV 7XO", "7", 30.76, 44.97, 5, 5, "Sep 2026", 6, "", None),
    ("tata/punch-ev", "Tata Punch EV", "small", 31.09, 45, 5, 5, "Jul 2026", 6, "", None),
    ("maruti/brezza", "Maruti Brezza", "small", 30.41, 43, 5, 5, "Jun 2026", 6, "", None),
    ("nissan/tekton", "Nissan Tekton", "mid", 30.49, 45, 5, 5, "Jun 2026", 6, "", None),
    ("renault/duster", "Renault Duster", "mid", 30.49, 45, 5, 5, "Apr 2026", 6, "", None),
    ("hyundai/venue", "Hyundai Venue", "small", 31.15, 44.46, 5, 5, "Mar 2026", 6, "", None),
    ("kia/seltos", "Kia Seltos", "mid", 31.70, 45, 5, 5, "Mar 2026", 6, "", None),
    ("tata/sierra", "Tata Sierra", "mid", 31.14, 44.73, 5, 5, "Mar 2026", 6, "", None),
    ("vinfast/vf7", "VinFast VF7", "mid", 28.54, 45.25, 5, 5, "Jan 2026", 7, "", None),
    ("vinfast/vf6", "VinFast VF6", "mid", 27.13, 44.41, 5, 5, "Jan 2026", 7, "", None),
    ("tata/punch", "Tata Punch", "small", 30.58, 45, 5, 5, "Jan 2026", 6, "", None),
    ("maruti/e-vitara", "Maruti e Vitara", "mid", 31.49, 43, 5, 5, "Dec 2025", 7, "", None),
    ("honda/amaze", "Honda Amaze", "sedan", 28.33, 40.81, 5, 4, "Nov 2025", 6, "", None),
    ("citroen/aircross", "Citroen Aircross", "mid", 27.05, 40, 5, 4, "Sep 2025", 6,
     "Rated for the 5-seat versions only; 7-seat versions are left out here.", lambda n: "7 Seater" not in n),
    ("maruti/invicto", "Maruti Invicto", "7", 30.43, 45, 5, 5, "Sep 2025", 6, "", None),
    ("tata/altroz", "Tata Altroz", "hatch", 29.65, 44.90, 5, 5, "Sep 2025", 6, "", None),
    ("maruti/victoris", "Maruti Victoris", "mid", 31.66, 43, 5, 5, "Sep 2025", 6, "", None),
    ("toyota/innova-hycross", "Toyota Innova Hycross", "7", 30.47, 45, 5, 5, "Jun 2025", 6, "", None),
    ("tata/harrier-ev", "Tata Harrier EV", "mid", 32, 45, 5, 5, "Jun 2025", 6, "", None),
    ("maruti/dzire", "Maruti Dzire", "sedan", 29.46, 41.57, 5, 5, "Jun 2025", 6, "", None),
    ("maruti/baleno", "Maruti Baleno Zeta and Alpha", "hatch", 26.52, 34.81, 4, 3, "Jun 2025", 6,
     "Zeta and Alpha were tested with 6 airbags; Sigma and Delta, with 2, scored 24.04.",
     lambda n: re.search(r"\b(Zeta|Alpha)\b", n) is not None),
    ("maruti/baleno", "Maruti Baleno Sigma and Delta", "hatch", 24.04, 34.81, 4, 3, "Jun 2025", 2,
     "Tested with 2 airbags; Zeta and Alpha, with 6, scored 26.52.",
     lambda n: re.search(r"\b(Sigma|Delta)\b", n) is not None),
    ("tata/nexon-ev", "Tata Nexon EV", "small", 29.86, 44.95, 5, 5, "Apr 2025", 6, "", None),
    ("kia/syros", "Kia Syros", "small", 30.21, 44.42, 5, 5, "Apr 2025", 6,
     "Rated for the petrol versions; diesel versions are left out here.", lambda n: True),
    ("skoda/kylaq", "Skoda Kylaq", "small", 30.88, 45, 5, 5, "Jan 2025", 6, "", None),
    ("mahindra/be-6-sporteq", "Mahindra BE 6", "mid", 31.97, 45, 5, 5, "Jan 2025", 6,
     "Now sold as the BE 6 SPORTEQ; the rating was earned by the BE 6.", None),
    ("mahindra/xev-9e-stiluxe", "Mahindra XEV 9e", "mid", 32, 45, 5, 5, "Jan 2025", 6,
     "Now sold as the XEV 9e STILUXE; the rating was earned by the XEV 9e.", None),
    ("mahindra/thar-roxx", "Mahindra Thar Roxx", "mid", 31.09, 45, 5, 5, "Nov 2024", 6, "", None),
    ("tata/nexon", "Tata Nexon", "small", 29.41, 43.83, 5, 5, "Oct 2024", 6, "", None),
    ("tata/curvv", "Tata Curvv", "mid", 29.50, 43.66, 5, 5, "Oct 2024", 6, "", None),
    ("tata/curvv-ev", "Tata Curvv EV", "mid", 30.81, 44.83, 5, 5, "Oct 2024", 6, "", None),
    ("citroen/basalt", "Citroen Basalt", "mid", 26.19, 35.90, 4, 4, "Oct 2024", 6, "", None),
    ("tata/harrier", "Tata Harrier", "mid", 30.08, 44.54, 5, 5, "Dec 2023", 6, "", None),
    ("tata/safari", "Tata Safari", "7", 30.08, 44.54, 5, 5, "Dec 2023", 6, "", None),
]
PETROL_ONLY = {"kia/syros"}

# Global NCAP results under its July 2022 rules, for models Bharat NCAP has not rated:
# catalogue id: (adult stars, child stars, results announced, note). Autocar India's list of every Indian car
# Global NCAP has tested under these rules, checked against CarDekho's NCAP field where it has one.
# "africa": Global NCAP tested the India-made car sold in Africa; Autocar India says it does not apply to the India car.
GNCAP = {
    "skoda/kushaq": (5, 5, "Oct 2022", ""),
    "volkswagen/taigun": (5, 5, "Oct 2022", ""),
    "maruti/s-presso": (1, 0, "Dec 2022", ""),
    "maruti/wagon-r": (1, 0, "Apr 2023", "Tested with two airbags; six are standard since April 2025."),
    "maruti/alto-k10": (2, 0, "Apr 2023", "Tested with two airbags; six airbags and ESP are standard since February 2025."),
    "volkswagen/virtus": (5, 5, "Apr 2023", ""),
    "skoda/slavia": (5, 5, "Apr 2023", ""),
    "mahindra/scorpio-n": (5, 3, "Dec 2023", ""),
    "citroen/ec3": (0, 1, "Mar 2024", "Tested as the eC3, before it was renamed the e-C3 X."),
    "mahindra/bolero-neo": (1, 1, "Apr 2024", ""),
    "honda/amaze-2nd-gen": (2, 0, "Apr 2024", ""),
    "kia/carens": (3, 5, "Apr 2024", ""),
    "maruti/ertiga": (1, 2, "Jul 2024", "africa"),
    "renault/triber": (2, 2, "Jul 2024", "africa"),
    "nissan/magnite": (5, 3, "Jul 2025", ""),
    "maruti/celerio": (3, 2, "Dec 2025", ""),
}
BODY_OTHER = {"Coupe", "Convertible", "Pickup"}
# CarDekho's body type, corrected where it files a car under the wrong shape for this filter
BODY_FIX = {
    "hyundai/exter": "small",                       # listed as a hatchback; sold as a small SUV
    "bmw/3-series-long-wheelbase": "sedan",          # listed as a coupe; four-door saloon
    "bmw/2-series-gran-coupe": "sedan",
    "lexus/es-electric": "sedan",
    "mercedes-benz/amg-gt-4-door-coupe": "sedan",
    "porsche/panamera": "sedan",
    "lotus/emeya": "sedan",
    "mercedes-benz/amg-gle-53": "mid",               # coupe-roofed SUVs
    "porsche/cayenne-coupe": "mid",
    "lexus/lm": "other",                             # four-seat luxury van
}


def body_class(m):
    """hatch, sedan, small (SUV under 4 m), mid (larger SUV), 7 (six or more seats), other (coupe, convertible, pickup, van)."""
    if m["id"] in BODY_FIX:
        return BODY_FIX[m["id"]]
    b, seats, length = m["body"], m["seats"] or 5, m["length"] or 0
    if b in BODY_OTHER:
        return "other"
    if b == "Hatchback":
        return "hatch"
    if b == "Sedan":
        return "sedan"
    if seats >= 6:
        return "7"
    if b == "Minivan":
        return "other"
    return "small" if length and length < 4000 else "mid"


def cheapest(m, F, keep=lambda v: True):
    """Cheapest version for each fuel and gearbox: [[name, fuel, gear, on-road ₹]]."""
    best = {}
    for v in m["v"]:
        if v[F["fleet"]] or not v[F["orp"]] or not keep(v):
            continue
        k = v[F["fuel"]] + v[F["gear"]]
        if k not in best or v[F["orp"]] < best[k][3]:
            best[k] = [v[F["name"]], v[F["fuel"]], v[F["gear"]], int(round(v[F["orp"]], -2))]
    return sorted(best.values(), key=lambda x: x[3])


def main(src, out):
    cat = json.load(open(src, encoding="utf-8"))
    F = {k: i for i, k in enumerate(cat["meta"]["fields"])}
    by = {m["id"]: m for m in cat["models"]}
    cars, rated_ids = [], set()
    for key, name, body, a, c, ast, cst, tested, bags, note, flt in RATED:
        m = by[key]
        keep = lambda v: (flt is None or flt(v[F["name"]])) and (key not in PETROL_ONLY or v[F["fuel"]] == "P")
        v = cheapest(m, F, keep)
        assert v, f"no versions for {key}"
        rated_ids.add(key)
        cars.append({"n": name, "b": body, "a": a, "c": c, "as": ast, "cs": cst, "t": tested, "bag": bags, "note": note, "v": v})
    untested = []
    for m in cat["models"]:
        if m["id"] in rated_ids or m["use"] != "private":
            continue
        v = cheapest(m, F)
        if not v:
            continue
        g = GNCAP.get(m["id"])
        untested.append({"n": m["name"], "b": body_class(m), "g": list(g) if g else None, "v": v})
    untested.sort(key=lambda u: u["v"][0][3])
    missing = set(GNCAP) - {m["id"] for m in cat["models"]}
    assert not missing, f"Global NCAP models not in the catalogue: {missing}"
    meta = {
        "as_of": cat["meta"]["as_of"],
        "prices": f"On-road prices in New Delhi from CarDekho on {cat['meta']['as_of']}; the cheapest version for each fuel and gearbox. Taxi and goods models are left out.",
        "stars": {"adult": [4, 10, 16, 22, 27], "child": [9, 18, 27, 35, 41]},
        "count_note": "Autocar India counted 38 Bharat NCAP-rated cars on sale on 10 Dec 2026, and all 38 are here (the XEV 9e is now sold as the XEV 9e STILUXE). Every other model on sale is listed as not rated by Bharat NCAP; 16 of them carry a Global NCAP rating under its July 2022 rules, shown for reference only.",
        "sources": [
            {"name": "Autocar India, every car crash-tested by Bharat NCAP so far (10 Dec 2026)", "url": "https://www.autocarindia.com/auto-features/every-car-tested-by-bharat-ncap-so-far-431936", "used_for": "all 38 ratings, test dates and standard airbags"},
            {"name": "CarDekho, all 5-star Bharat NCAP cars (2 Nov 2026)", "url": "https://www.cardekho.com/news/general/want-to-buy-a-safe-car-this-diwali-heres-a-list-of-all-5starrated-bharat-ncap-cars-that-you-can-bring-home-36899.htm", "used_for": "second source for 30 scores"},
            {"name": "Autocar India, Tata Sierra Bharat NCAP results", "url": "https://www.autocarindia.com/car-news/tata-sierra-bharat-ncap-results-revealed-439240", "used_for": "Sierra child score 44.73 (Autocar's list says 44.43)"},
            {"name": "Autocar India, Maruti Invicto Bharat NCAP rating", "url": "https://www.autocarindia.com/car-news/maruti-invicto-receives-5star-bharat-ncap-safety-rating-437418", "used_for": "Invicto child score 45 (Autocar's list says 44.90)"},
            {"name": "CarWale, Tata Sierra EV scores 5 stars", "url": "https://www.carwale.com/news/tata-sierra-ev-scores-5-stars-in-bharat-ncap-crash-test/", "used_for": "second source for the Sierra EV"},
            {"name": "CarLelo, Sierra EV, XEV 9S and Verna scores", "url": "https://www.carlelo.com/news/tata-sierra-ev-mahindra-xev-9s-and-hyundai-verna-score-5-stars-in-bharat-ncap", "used_for": "second source for the XEV 9S and the 2026 Verna"},
            {"name": "V3Cars, Kia Sorento Bharat NCAP scores", "url": "https://www.v3cars.com/news/kia-sorento-5-star-bharat-ncap-safety-rating", "used_for": "second source for the Sorento"},
            {"name": "Autocar India, Baleno scores 4 stars", "url": "https://www.autocarindia.com/car-news/maruti-baleno-scores-4-stars-in-bncap-crash-test-435681", "used_for": "Baleno scores by variant"},
            {"name": "CarWale, Baleno scores 4 stars", "url": "https://www.carwale.com/news/maruti-suzuki-baleno-scores-4-stars-in-bharat-ncap-crash-test/", "used_for": "second source for the Baleno"},
            {"name": "CarDekho, cars crash-tested by Bharat NCAP in the first half of 2025", "url": "https://www.cardekho.com/india-car-news/here-are-all-the-cars-crash-tested-by-bharat-ncap-in-the-first-half-of-2025-34714.htm", "used_for": "second source for the Syros"},
            {"name": "Autocar India, XUV 3XO CNG rating", "url": "https://www.autocarindia.com/car-news/mahindra-xuv-3xo-cng-secures-5-star-bncap-crash-safety-rating-441271", "used_for": "the XUV 3XO's later child score of 45"},
            {"name": "CarWale, Bharat NCAP explained", "url": "https://www.carwale.com/expert-reviews/bharat-ncap-indian-safety-ratings-for-cars-explained-179409/", "used_for": "points needed for each star"},
            {"name": "Autocar India, every Indian car tested by Global NCAP under its new protocols (updated Dec 2025)", "url": "https://www.autocarindia.com/auto-features/every-indian-car-tested-by-global-ncap-under-new-protocols-431384", "used_for": "Global NCAP stars and dates for cars Bharat NCAP has not rated"},
            {"name": "Autocar India, Africa-spec Ertiga and Triber Global NCAP results (31 Jul 2024)", "url": "https://www.autocarindia.com/car-news/africa-spec-maruti-ertiga-renault-triber-score-poorly-in-gncap-crash-tests-432408", "used_for": "the Ertiga and Triber results, which do not apply to the cars sold in India"},
            {"name": "CarDekho model and specs pages", "url": "https://www.cardekho.com/newcars", "used_for": "every model on sale, on-road prices in New Delhi, body, length and seats; second source for 10 Global NCAP results"},
        ],
    }
    json.dump({"meta": meta, "cars": cars, "untested": untested}, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {out}: {len(cars)} rated rows, {len(untested)} models not rated")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
