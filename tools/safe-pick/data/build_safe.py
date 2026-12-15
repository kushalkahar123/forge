# usage: python3 -I build_safe.py <variants.json> <out.json>
# variants.json comes from ../../fuel-payback/data/extract_cardekho.py run over CarDekho model pages
# (the rated models below plus the untested ones). Ratings are typed in from the sources in META,
# each score checked against two of them.
import json, re, sys

# key in variants.json, name shown, body, adult /32, child /49, adult stars, child stars, tested,
# standard airbags, note, variant filter
RATED = [
    ("Kia_Sorento", "Kia Sorento", "7", 30.29, 45, 5, 5, "Nov 2026", 10, "", None),
    ("Tata_Sierra_EV", "Tata Sierra EV", "mid", 30.62, 45, 5, 5, "Nov 2026", 6, "", None),
    ("Hyundai_Verna", "Hyundai Verna", "sedan", 28.22, 44, 5, 5, "Nov 2026", 6, "", None),
    ("Mahindra_XEV_9S", "Mahindra XEV 9S", "7", 31.15, 45, 5, 5, "Nov 2026", 6, "", None),
    ("Mahindra_XUV_3XO", "Mahindra XUV 3XO", "small", 29.36, 43, 5, 5, "Nov 2024", None,
     "Cars built after a 2026 update score 45/49 for children.", None),
    ("Mahindra_XUV_7XO", "Mahindra XUV 7XO", "7", 30.76, 44.97, 5, 5, "Sep 2026", 6, "", None),
    ("Tata_Punch_EV", "Tata Punch EV", "small", 31.09, 45, 5, 5, "Jul 2026", 6, "", None),
    ("Maruti_Brezza", "Maruti Brezza", "small", 30.41, 43, 5, 5, "Jun 2026", 6, "", None),
    ("Nissan_Tekton", "Nissan Tekton", "mid", 30.49, 45, 5, 5, "Jun 2026", 6, "", None),
    ("Renault_Duster", "Renault Duster", "mid", 30.49, 45, 5, 5, "Apr 2026", 6, "", None),
    ("Hyundai_Venue", "Hyundai Venue", "small", 31.15, 44.46, 5, 5, "Mar 2026", 6, "", None),
    ("Kia_Seltos", "Kia Seltos", "mid", 31.70, 45, 5, 5, "Mar 2026", 6, "", None),
    ("Tata_Sierra", "Tata Sierra", "mid", 31.14, 44.73, 5, 5, "Mar 2026", 6, "", None),
    ("VinFast_VF7", "VinFast VF7", "mid", 28.54, 45.25, 5, 5, "Jan 2026", 7, "", None),
    ("VinFast_VF6", "VinFast VF6", "mid", 27.13, 44.41, 5, 5, "Jan 2026", 7, "", None),
    ("Tata_Punch", "Tata Punch", "small", 30.58, 45, 5, 5, "Jan 2026", 6, "", None),
    ("Maruti_e_Vitara", "Maruti e Vitara", "mid", 31.49, 43, 5, 5, "Dec 2025", 7, "", None),
    ("Honda_Amaze", "Honda Amaze", "sedan", 28.33, 40.81, 5, 4, "Nov 2025", 6, "", None),
    ("Citroen_Aircross", "Citroen Aircross", "mid", 27.05, 40, 5, 4, "Sep 2025", 6,
     "Rated for the 5-seat versions only; 7-seat versions are left out here.", lambda n: "7 Seater" not in n),
    ("Maruti_Invicto", "Maruti Invicto", "7", 30.43, 45, 5, 5, "Sep 2025", 6, "", None),
    ("Tata_Altroz", "Tata Altroz", "hatch", 29.65, 44.90, 5, 5, "Sep 2025", 6, "", None),
    ("Maruti_Victoris", "Maruti Victoris", "mid", 31.66, 43, 5, 5, "Sep 2025", 6, "", None),
    ("Toyota_Innova_Hycross", "Toyota Innova Hycross", "7", 30.47, 45, 5, 5, "Jun 2025", 6, "", None),
    ("Tata_Harrier_EV", "Tata Harrier EV", "mid", 32, 45, 5, 5, "Jun 2025", 6, "", None),
    ("Maruti_Dzire", "Maruti Dzire", "sedan", 29.46, 41.57, 5, 5, "Jun 2025", 6, "", None),
    ("Maruti_Baleno", "Maruti Baleno Zeta and Alpha", "hatch", 26.52, 34.81, 4, 3, "Jun 2025", 6,
     "Zeta and Alpha were tested with 6 airbags; Sigma and Delta, with 2, scored 24.04.",
     lambda n: re.search(r"\b(Zeta|Alpha)\b", n) is not None),
    ("Maruti_Baleno", "Maruti Baleno Sigma and Delta", "hatch", 24.04, 34.81, 4, 3, "Jun 2025", 2,
     "Tested with 2 airbags; Zeta and Alpha, with 6, scored 26.52.",
     lambda n: re.search(r"\b(Sigma|Delta)\b", n) is not None),
    ("Tata_Nexon_EV", "Tata Nexon EV", "small", 29.86, 44.95, 5, 5, "Apr 2025", 6, "", None),
    ("Kia_Syros", "Kia Syros", "small", 30.21, 44.42, 5, 5, "Apr 2025", 6,
     "Rated for the petrol versions; diesel versions are left out here.", lambda n: True),
    ("Skoda_Kylaq", "Skoda Kylaq", "small", 30.88, 45, 5, 5, "Jan 2025", 6, "", None),
    ("Mahindra_BE_6_SPORTEQ", "Mahindra BE 6", "mid", 31.97, 45, 5, 5, "Jan 2025", 6,
     "Now sold as the BE 6 SPORTEQ; the rating was earned by the BE 6.", None),
    ("Mahindra_Thar_ROXX", "Mahindra Thar Roxx", "mid", 31.09, 45, 5, 5, "Nov 2024", 6, "", None),
    ("Tata_Nexon", "Tata Nexon", "small", 29.41, 43.83, 5, 5, "Oct 2024", 6, "", None),
    ("Tata_Curvv", "Tata Curvv", "mid", 29.50, 43.66, 5, 5, "Oct 2024", 6, "", None),
    ("Tata_Curvv_EV", "Tata Curvv EV", "mid", 30.81, 44.83, 5, 5, "Oct 2024", 6, "", None),
    ("Citroen_Basalt", "Citroen Basalt", "mid", 26.19, 35.90, 4, 4, "Oct 2024", 6, "", None),
    ("Tata_Harrier", "Tata Harrier", "mid", 30.08, 44.54, 5, 5, "Dec 2023", 6, "", None),
    ("Tata_Safari", "Tata Safari", "7", 30.08, 44.54, 5, 5, "Dec 2023", 6, "", None),
]
PETROL_ONLY = {"Kia_Syros"}

# popular models with no Bharat NCAP rating; Global NCAP stars where CarDekho's model page shows them
UNTESTED = [
    ("Maruti_Alto_K10", "Maruti Alto K10", "hatch", None), ("Maruti_Celerio", "Maruti Celerio", "hatch", 3),
    ("Maruti_Wagon_R", "Maruti Wagon R", "hatch", 1), ("Tata_Tiago", "Tata Tiago", "hatch", None),
    ("Hyundai_Grand_i10_Nios", "Hyundai Grand i10 Nios", "hatch", None), ("Maruti_Swift", "Maruti Swift", "hatch", None),
    ("Tata_Tiago_EV", "Tata Tiago EV", "hatch", None), ("Hyundai_i20", "Hyundai i20", "hatch", 3),
    ("Hyundai_Exter", "Hyundai Exter", "small", None), ("Renault_Kiger", "Renault Kiger", "small", None),
    ("Nissan_Magnite", "Nissan Magnite", "small", 5), ("Maruti_FRONX", "Maruti Fronx", "small", None),
    ("Kia_Sonet", "Kia Sonet", "small", None), ("Maruti_Ertiga", "Maruti Ertiga", "7", 1),
    ("Kia_Carens", "Kia Carens", "7", 3), ("Volkswagen_Virtus", "Volkswagen Virtus", "sedan", 5),
    ("Skoda_Kushaq", "Skoda Kushaq", "mid", 5), ("Hyundai_Creta", "Hyundai Creta", "mid", None),
    ("Honda_City", "Honda City", "sedan", None), ("Maruti_Grand_Vitara", "Maruti Grand Vitara", "mid", None),
    ("Honda_Elevate", "Honda Elevate", "mid", None), ("Toyota_Hyryder", "Toyota Hyryder", "mid", None),
    ("Mahindra_Scorpio_N", "Mahindra Scorpio N", "7", None), ("Hyundai_Creta_Electric", "Hyundai Creta Electric", "mid", None),
]

FUEL = {"Petrol": "P", "Diesel": "D", "CNG": "C", "Electric": "E"}


def short(model_name, name):
    words = set(w.lower() for w in re.split(r"[\s,]+", model_name)) | {"maruti", "suzuki", "tata", "mahindra", "hyundai", "kia",
                                                                      "toyota", "honda", "citroen", "skoda", "nissan", "renault",
                                                                      "vinfast", "volkswagen", "sporteq"}
    parts = name.split()
    while parts and parts[0].lower() in words:
        parts.pop(0)
    out = re.sub(r"\s+", " ", re.sub(r"\b(Petrol|Diesel|S-CNG|CNG)\b", " ", " ".join(parts), flags=re.I)).strip()
    return out or " ".join(parts) or name


def cheapest(rows, model_name):
    """Cheapest version for each fuel and gearbox: [[short name, fuel, gear, on-road ₹]]."""
    best = {}
    for r in rows:
        f = FUEL.get(r["fuel"])
        if not f or not r["orp"]:
            continue
        g = "A" if (r["gear"] == "Automatic" or f == "E") else "M"
        k = f + g
        if k not in best or r["orp"] < best[k][3]:
            best[k] = [short(model_name, r["name"]), f, g, int(round(r["orp"], -2))]
    return sorted(best.values(), key=lambda v: v[3])


def main(src, out):
    rows = json.load(open(src, encoding="utf-8"))
    by = {}
    for r in rows:
        by.setdefault(r["model"], []).append(r)
    cars = []
    for key, name, body, a, c, ast, cst, tested, bags, note, flt in RATED:
        vs = [r for r in by.get(key, []) if (flt is None or flt(r["name"])) and (key not in PETROL_ONLY or r["fuel"] == "Petrol")]
        v = cheapest(vs, name.split(" Zeta")[0].split(" Sigma")[0])
        assert v, f"no versions for {key}"
        cars.append({"n": name, "b": body, "a": a, "c": c, "as": ast, "cs": cst, "t": tested, "bag": bags, "note": note, "v": v})
    untested = []
    for key, name, body, g in UNTESTED:
        v = cheapest(by.get(key, []), name)
        assert v, f"no versions for {key}"
        untested.append({"n": name, "b": body, "g": g, "v": v})
    meta = {
        "as_of": "2026-12-15",
        "prices": "On-road prices in New Delhi from CarDekho on 15 Dec 2026; the cheapest version for each fuel and gearbox.",
        "stars": {"adult": [4, 10, 16, 22, 27], "child": [9, 18, 27, 35, 41]},
        "count_note": "Autocar India counted 38 Bharat NCAP-rated cars on sale on 10 Dec 2026. The Mahindra XEV 9e (32/32) is left out: CarDekho lists it as no longer on sale.",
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
            {"name": "CarDekho model pages", "url": "https://www.cardekho.com/tata/punch", "used_for": "on-road prices in New Delhi; Global NCAP stars for untested models"},
        ],
    }
    json.dump({"meta": meta, "cars": cars, "untested": untested}, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {out}: {len(cars)} rated rows, {len(untested)} untested models")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
