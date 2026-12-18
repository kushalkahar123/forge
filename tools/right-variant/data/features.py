"""Turn the spec items on a CarDekho variant overview page into a fixed list of features.

Each feature reads one or more spec items and returns 1 (has it), 0 (CarDekho lists it as not available) or
None (CarDekho does not say, or says something this code cannot read with confidence). The tool shows None as
"not listed: check with the dealer" and never treats it as a yes or a no.

usage (as a library): from features import FEATURES, spec_items, extract
"""
import re

ITEM = re.compile(r'\{"text":"([^"]{1,80})","value":("[^"]{0,200}"|true|false|null|[\d.]+)')
NO = {"not available", "no", "na", "n/a", "-", "none", "0"}


def spec_items(page):
    """First value of each spec item on the page, HTML entities decoded, quotes stripped."""
    out = {}
    for t, v in ITEM.findall(page):
        if t in out:
            continue
        v = v.strip('"').replace("&amp;", "&").replace("\\u0026", "&").strip()
        out[t] = v
    return out


def yn(s, *keys):
    """1 for a yes-like value, 0 for not available, None if absent or unclear ("Optional" is unclear)."""
    for k in keys:
        v = s.get(k)
        if v is None or v == "":
            continue
        low = v.lower()
        if low in NO:
            return 0
        if low.startswith("optional"):
            return None
        return 1
    return None


def any_of(*vals):
    """1 if any is 1; 0 if all known values are 0 and at least one is known; else None."""
    if 1 in vals:
        return 1
    if 0 in vals:
        return 0
    return None


def num(v):
    m = re.search(r"\d+(\.\d+)?", v or "")
    return float(m.group()) if m else None


def f_sunroof(s):
    v = (s.get("Sunroof") or "").lower()
    if v:
        if v in NO:
            return 0
        if any(w in v for w in ("panoramic", "single", "dual", "yes", "electric", "sunroof")):
            return 1
        return None
    return yn(s, "Sun Roof")


def f_pano(s):
    v = (s.get("Sunroof") or "").lower()
    if not v:
        sr = yn(s, "Sun Roof")
        return 0 if sr == 0 else None
    if v in NO or "single" in v:
        return 0
    if "panoramic" in v or "dual pane" in v:
        return 1
    return None


def f_cam360(s):
    a = yn(s, "360 View Camera")
    e = (s.get("Exterior Camera") or "").lower()
    if any(w in e for w in ("360", "540", "surround")):
        return 1
    return a


def f_rearcam(s):
    if f_cam360(s) == 1:
        return 1
    v = (s.get("Rear Camera") or "").lower()
    if v:
        return 0 if v in NO else 1
    e = (s.get("Exterior Camera") or "").lower()
    if "rear" in e:
        return 1
    return None


def f_vent(s):
    return yn(s, "Ventilated Seats")


def f_powerseat(s):
    return yn(s, "Electric Adjustable Seats")


def f_wcharge(s):
    return yn(s, "Wireless Phone Charging", "Wireless Charging")


def f_carplay(s):
    return any_of(yn(s, "Android Auto"), yn(s, "Apple CarPlay"))


def f_wcarplay(s):
    vals = [(s.get(k) or "").lower() for k in ("Android Auto", "Apple CarPlay")]
    extra = (s.get("Additional Features") or "").lower()
    if any("wireless" in v for v in vals) or re.search(r"wireless (android auto|apple carplay)", extra):
        return 1
    known = [v for v in vals if v]
    if known and all(v in NO or v == "wired" for v in known):
        return 0
    return None


def f_alloys(s):
    a = yn(s, "Alloy Wheels")
    w = (s.get("Wheels Type") or "").lower()
    if "alloy" in w or s.get("Alloy Wheel Size"):
        return 1
    if a is not None:
        return a
    if "steel" in w:
        return 0
    return None


def f_frontsensors(s):
    v = (s.get("Parking Sensors") or "").lower()
    if not v:
        return None
    if "front" in v:
        return 1
    if v in NO or v == "rear":
        return 0
    return None


def f_rearsensors(s):
    v = (s.get("Parking Sensors") or "").lower()
    if not v:
        return None
    return 0 if v in NO else 1


def f_leather(s):
    u = (s.get("Upholstery") or "").lower()
    if "semi" in u:             # part fabric, part leatherette
        return 0
    if "leather" in u:          # leather, leatherette
        return 1
    if u in ("fabric", "vinyl") or "fabric" in u:
        return 0 if yn(s, "Leather Seats") != 1 else 1
    return yn(s, "Leather Seats")


def f_ambient(s):
    v = (s.get("Lighting") or "").lower()
    n = s.get("Ambient  Light Colour (numbers)")
    if "ambient" in v or (n and (num(n) or 0) > 0):
        return 1
    return None


def f_connected(s):
    return any_of(*(yn(s, k) for k in ("Live Location", "Remote Door Lock/Unlock", "In Car Remote Control App",
                                         "Remote AC On/Off", "Remote Vehicle Status Check", "Real-Time Vehicle Tracking")))


def f_powerboot(s):
    v = (s.get("Boot Opening") or "").lower()
    if any(w in v for w in ("powered", "hands-free", "hands free", "automatic")):
        return 1
    if yn(s, "Power Boot") == 1:
        return 1
    if v in ("manual", "electronic"):
        return 0
    return None


def f_foldmirror(s):
    v = (s.get("Outside Rear View Mirror (ORVM)") or "").lower()
    if not v:
        return None
    return 1 if "fold" in v else 0


def f_fog(s):
    v = (s.get("Fog Lights") or "").lower()
    if "front" in v or yn(s, "LED Fog Lamps") == 1 or yn(s, "Fog Lights - Front") == 1:
        return 1
    if v in NO:
        return 0
    return None


def f_rearpw(s):
    v = (s.get("Power Windows") or "").lower()
    if not v:
        return None
    if "rear" in v or v in ("all", "yes"):
        return 1 if "rear" in v or v == "all" else None
    return 0


def f_airbags6(s):
    n = num(s.get("No. of Airbags"))
    return None if n is None else int(n >= 6)


def f_drivemodes(s):
    v = (s.get("Drive Modes") or "").lower()
    if not v:
        return None
    if v in NO:
        return 0
    n = num(v)
    return 1 if (n is None or n >= 2) else 0


def f_bigscreen(s):
    if yn(s, "Touchscreen") == 0:
        return 0
    n = num(s.get("Touchscreen Size"))
    if n is None:
        return None
    return int(n >= 10)


def f_acc(s):
    return yn(s, "Adaptive Cruise Control")


def f_cruise(s):
    return any_of(yn(s, "Cruise Control"), f_acc(s))


def f_aeb(s):
    # CarDekho lists forward collision warning and automatic emergency braking together: on every page that
    # gives both, they agree, so either one answers for the pair.
    return any_of(yn(s, "Automatic Emergency Braking"), yn(s, "Forward Collision Warning"))


def f_lka(s):
    return yn(s, "Lane Keep Assist")


def f_bsm(s):
    return any_of(yn(s, "Blind Spot Monitor"), yn(s, "Blind Spot Camera"), yn(s, "Blind Spot Collision Avoidance Assist"))


# id, label, group, popular, function
FEATURES = [
    ("sunroof", "Sunroof", "Comfort", True, f_sunroof),
    ("pano", "Panoramic sunroof", "Comfort", False, f_pano),
    ("rearcam", "Rear camera", "Safety", True, f_rearcam),
    ("cam360", "360° camera", "Safety", True, f_cam360),
    ("aeb", "ADAS: collision warning and auto braking", "Safety", True, f_aeb),
    ("lka", "ADAS: lane keep assist", "Safety", False, f_lka),
    ("acc", "ADAS: adaptive cruise control", "Safety", False, f_acc),
    ("bsm", "Blind spot monitor or camera", "Safety", False, f_bsm),
    ("airbags6", "Six or more airbags", "Safety", True, f_airbags6),
    ("esc", "Electronic stability control", "Safety", False, lambda s: yn(s, "Electronic Stability Control (ESC)")),
    ("isofix", "ISOFIX child-seat mounts", "Safety", False, lambda s: yn(s, "ISOFIX Child Seat Mounts")),
    ("tpms", "Tyre pressure monitor", "Safety", False, lambda s: yn(s, "Tyre Pressure Monitoring System (TPMS)")),
    ("hillassist", "Hill-start assist", "Safety", False, lambda s: yn(s, "Hill Assist")),
    ("frontsensors", "Front parking sensors", "Safety", False, f_frontsensors),
    ("rearsensors", "Rear parking sensors", "Safety", False, f_rearsensors),
    ("rearwiper", "Rear wiper", "Safety", False, lambda s: yn(s, "Rear Window Wiper")),
    ("defog", "Rear defogger", "Safety", False, lambda s: yn(s, "Rear Window Defogger")),
    ("rainwipers", "Rain-sensing wipers", "Safety", False, lambda s: yn(s, "Rain Sensing Wiper")),
    ("autolamps", "Automatic headlamps", "Safety", False, lambda s: yn(s, "Automatic Headlamps")),
    ("autoac", "Automatic climate control", "Comfort", True, lambda s: yn(s, "Automatic Climate Control")),
    ("rearac", "Rear AC vents", "Comfort", False, lambda s: yn(s, "Rear AC Vents")),
    ("vent", "Ventilated front seats", "Comfort", True, f_vent),
    ("powerseat", "Powered driver seat", "Comfort", True, f_powerseat),
    ("leather", "Leather or leatherette seats", "Comfort", False, f_leather),
    ("cruise", "Cruise control", "Comfort", True, f_cruise),
    ("pushstart", "Push-button start", "Comfort", False, lambda s: yn(s, "Engine Start/Stop Button")),
    ("keyless", "Keyless entry", "Comfort", False, lambda s: yn(s, "KeyLess Entry")),
    ("rearpw", "Rear power windows", "Comfort", False, f_rearpw),
    ("foldmirror", "Electrically folding mirrors", "Comfort", False, f_foldmirror),
    ("powerboot", "Powered tailgate", "Comfort", False, f_powerboot),
    ("ambient", "Ambient lighting", "Comfort", False, f_ambient),
    ("paddles", "Paddle shifters", "Comfort", False, lambda s: yn(s, "Paddle Shifters")),
    ("drivemodes", "Drive modes", "Comfort", False, f_drivemodes),
    ("touch", "Touchscreen", "Tech", False, lambda s: yn(s, "Touchscreen")),
    ("bigscreen", "Touchscreen of 10 inches or more", "Tech", False, f_bigscreen),
    ("carplay", "Android Auto and Apple CarPlay", "Tech", True, f_carplay),
    ("wcarplay", "Wireless Android Auto and CarPlay", "Tech", False, f_wcarplay),
    ("wcharge", "Wireless phone charger", "Tech", True, f_wcharge),
    ("connected", "Connected-car app", "Tech", True, f_connected),
    ("hud", "Head-up display", "Tech", False, lambda s: yn(s, "Heads-Up Display (HUD)")),
    ("ota", "Over-the-air updates", "Tech", False, lambda s: yn(s, "Over the Air (OTA) Updates")),
    ("alloys", "Alloy wheels", "Looks", True, f_alloys),
    ("ledhead", "LED headlamps", "Looks", True, lambda s: yn(s, "LED Headlamps")),
    ("drl", "LED daytime running lamps", "Looks", False, lambda s: yn(s, "LED DRLs")),
    ("fog", "Front fog lamps", "Looks", False, f_fog),
    ("roofrails", "Roof rails", "Looks", False, lambda s: yn(s, "Roof Rails")),
]


def extract(items):
    """Feature values in FEATURES order: list of 1, 0 or None."""
    return [fn(items) for _, _, _, _, fn in FEATURES]
