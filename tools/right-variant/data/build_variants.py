"""Build variants.json for Right Variant: every version of every car on sale to private buyers, with its prices,
powertrain, mileage and a fixed list of features read from its CarDekho variant page.

usage: python3 -I build_variants.py <catalogue/india.json> <raw/cd/variants dir> <out.json>

Feature values per version are a string, one character per feature in meta.features order:
"1" has it, "0" CarDekho lists it as not available, "." CarDekho does not say (the tool never guesses these).
"""
import gzip, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from features import FEATURES, spec_items, extract  # noqa: E402

DT = re.compile(r"\b(DT|Dual[ -]?Tone)\b", re.I)


def auto_type(name, items, brand=""):
    """AMT, CVT, DCT or AT from the version name or the gearbox spec; '' if it can't be told.

    An explicit type in the name wins, then the gearbox spec, then a bare "AT" in the name: Maruti calls its
    AMTs "AT" in some names (S-Presso VXi (O) AT has a 5-speed AMT), so a bare "AT" can't overrule the spec.
    Every 5-speed Maruti automatic is an AGS AMT (its torque-converter automatics have 4 or 6 speeds).
    An "AMT" with more than 6 speeds is a mislabelled automatic (CarDekho lists the DB12's ZF 8-speed so), so it
    is left untyped.
    """
    n = " " + name.upper().replace("-", " ") + " "
    for pat, t in ((r" (AMT|AGS|EASY R) ", "AMT"), (r" (CVT|IVT|E CVT|ECVT) ", "CVT"), (r" (DCT|DCA|DSG|DDCT) ", "DCT")):
        if re.search(pat, n):
            return t
    g = (items.get("Gearbox") or "").upper()
    sp = re.match(r"\s*(\d+)\s*-?\s*SPEED", g)
    speeds = int(sp.group(1)) if sp else None
    if "AMT" in g:
        return "AMT" if not speeds or speeds <= 6 else ""
    if "CVT" in g or "IVT" in g:
        return "CVT"
    if any(k in g for k in ("DCT", "DCA", "DUAL CLUTCH", "DSG", "DOPPELKUPPLUNG", "S TRONIC", "STRONIC")):
        return "DCT"
    if brand.startswith("Maruti") and speeds == 5:
        return "AMT"
    if re.search(r" (AT|TC|TORQUE CONVERTER) ", n):
        return "AT"
    return ""


def page_file(url):
    return url.strip("/").replace("/", "__") + ".gz"


def main(cat_path, pages, out):
    cat = json.load(open(cat_path, encoding="utf-8"))
    F = {k: i for i, k in enumerate(cat["meta"]["fields"])}
    models, missing, nver = [], 0, 0
    unknown = [0] * len(FEATURES)
    for m in cat["models"]:
        if m["use"] != "private":
            continue
        rows = []
        for v in m["v"]:
            if v[F["fleet"]] or not v[F["ex"]]:
                continue
            p = os.path.join(pages, page_file(v[F["overview_url"]] or ""))
            items = {}
            if v[F["overview_url"]] and os.path.exists(p):
                items = spec_items(gzip.open(p, "rt", encoding="utf-8", errors="replace").read())
            else:
                missing += 1
            vals = extract(items) if items else [None] * len(FEATURES)
            for i, x in enumerate(vals):
                if x is None:
                    unknown[i] += 1
            fs = "".join("." if x is None else str(x) for x in vals)
            gear = v[F["gear"]]
            at = auto_type(v[F["name"]], items, m["brand"]) if gear == "A" and v[F["fuel"]] != "E" else ""
            bhp = v[F["bhp"]]
            if not bhp:
                mp = re.match(r"\s*(\d+(?:\.\d+)?)\s*bhp", items.get("Max Power", ""), re.I)
                bhp = round(float(mp.group(1))) if mp else None
            rows.append([v[F["name"]], v[F["fuel"]], gear, int(v[F["ex"]]), int(v[F["orp"]]) if v[F["orp"]] else None,
                         v[F["eff"]], v[F["eff_src"]], v[F["cc"]], bhp, v[F["kwh"]], v[F["range"]],
                         at, 1 if DT.search(v[F["name"]]) else 0, fs])
        if not rows:
            continue
        rows.sort(key=lambda r: (r[3], r[0]))
        nver += len(rows)
        models.append([m["id"], m["brand"], m["name"], m["body"], rows])
    models.sort(key=lambda x: (x[1], x[2]))
    meta = {
        "as_of": cat["meta"]["as_of"],
        "price_basis": "Ex-showroom prices in New Delhi from CarDekho",
        "onroad_basis": "On-road prices in New Delhi from CarDekho (registration, insurance and other charges)",
        "fields": ["name", "fuel", "gear", "ex", "orp", "eff", "eff_src", "cc", "bhp", "kwh", "range", "auto", "dt", "f"],
        "features": [[fid, label, group, popular] for fid, label, group, popular, _ in FEATURES],
        "sources": [
            {"name": "CarDekho variant pages (specifications and features of every version)", "url": "https://www.cardekho.com/newcars",
             "used_for": "every version on sale, its ex-showroom and New Delhi on-road price, engine and the features it lists"},
            {"name": "CarWale model pages", "url": "https://www.carwale.com/new-cars/", "used_for": "mileage where CarDekho gives none (claimed, owners' and expert-tested figures)"},
            {"name": "Autocar India model pages", "url": "https://www.autocarindia.com/cars", "used_for": "ARAI mileage where CarDekho and CarWale give none"},
        ],
    }
    json.dump({"meta": meta, "models": models}, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"wrote {out}: {len(models)} models, {nver} versions, {missing} without a variant page; "
          f"{os.path.getsize(out) // 1024} KB")
    for (fid, *_), u in zip(FEATURES, unknown):
        print(f"  {fid:12s} not listed for {u} versions")


if __name__ == "__main__":
    main(*sys.argv[1:4])
