import json, sys, re
tables = json.load(open(sys.argv[1])); variants = json.load(open(sys.argv[2])); out = sys.argv[3]
TRIMS = ["E","EX","EX(O)","S(O)","SX","SX Premium","King"]
rows = {}
for t in tables[:4]:
    for r in t["rows"][1:]:
        rows[r[0].strip()] = [c.strip() for c in r[1:8]]
def yes(c): return c.startswith("✅")
def row(label): 
    if label not in rows: sys.exit("missing row: "+label)
    return rows[label]
def flags(label, test=yes): return [1 if test(c) else 0 for c in row(label)]
def notes(label, keep): return [keep(c) for c in row(label)]
paren = lambda c: (re.search(r"\((.*)\)", c).group(1) if yes(c) and "(" in c else None)
F = []
def add(id, label, group, by, popular=False, note=None, cond=None, unsure=None, hint=None):
    F.append({k:v for k,v in dict(id=id,label=label,group=group,popular=popular,by=by,note=note,cond=cond,unsure=unsure,hint=hint).items() if v is not None})
# --- popular must-haves ---
add("sunroof","Panoramic sunroof","Comfort",flags("Panoramic sunroof"),True,note=notes("Panoramic sunroof",paren))
add("rearcam","Rear camera","Safety",flags("Rear parking camera with dynamic guidelines"),True)
add("cam360","360° camera","Safety",flags("360-degree camera setup (with blind view monitor)"),True,hint="With blind view monitor")
add("adas","Level-2 ADAS","Safety",flags("Level-2 ADAS"),True,hint="Lane keep, auto braking, adaptive cruise")
add("vent","Ventilated front seats","Comfort",flags("Ventilated front seats"),True)
add("autoac","Automatic climate control","Comfort",flags("Climate control",lambda c:c.startswith("Auto")),True,hint="Dual-zone")
add("wcharge","Wireless phone charger","Tech",flags("Wireless phone charger"),True)
add("cruise","Cruise control","Comfort",flags("Cruise control"),True,note=notes("Cruise control",paren))
add("alloys","Alloy wheels","Looks",flags("Wheels",lambda c:"alloy" in c),True,note=notes("Wheels",lambda c:(re.match(r"(\d+-inch)",c).group(1) if "alloy" in c else None)))
add("ledhead","LED headlamps","Looks",flags("Headlights",lambda c:"LED" in c),True)
add("wcarplay","Wireless Android Auto & CarPlay","Tech",flags("Wireless Apple CarPlay and Android Auto"),True,note=notes("Wireless Apple CarPlay and Android Auto",paren))
add("powerseat","Powered driver seat","Comfort",flags("Driver-seat height adjustment",lambda c:"powered" in c),True,note=notes("Driver-seat height adjustment",lambda c:("with memory" if "memory" in c else None)))
add("bose","Bose 8-speaker audio","Tech",flags("Speakers",lambda c:"8 speakers" in c),True,hint="With centre speaker and subwoofer")
add("connected","Connected car (Bluelink)","Tech",flags("Connected car tech"),True,hint="App control, OTA updates, Alexa")
# --- more ---
add("touch","Touchscreen","Tech",flags("Touchscreen infotainment system"),note=notes("Touchscreen infotainment system",paren))
add("bigscreen","10.25-inch touchscreen","Tech",flags("Touchscreen infotainment system",lambda c:"10.25" in c))
add("digicluster","10.25-inch digital cluster","Tech",flags("Instrument cluster",lambda c:"10.25" in c))
add("pushstart","Push-button start","Comfort",flags("Push-button start/stop"))
add("leather","Leatherette seats","Comfort",flags("Seat upholstery",lambda c:c=="Leatherette"),hint="SX has semi-leatherette")
add("ambient","Ambient lighting","Comfort",flags("Ambient lighting"))
add("frontsensors","Front parking sensors","Safety",flags("Parking sensors",lambda c:"front" in c))
add("rearwiper","Rear wiper and defogger","Safety",[a&b for a,b in zip(flags("Rear wiper with washer"),flags("Rear defogger"))])
add("dashcam","Dashcam","Safety",flags("Dashcam"))
add("drl","LED DRLs and tail lamps","Looks",[a&b for a,b in zip(flags("LED DRLs"),flags("LED tail lights"))])
add("roofrails","Roof rails","Looks",flags("Roof rails"))
add("recline","Reclining rear seat","Comfort",flags("2-step reclining rear seat"))
add("rainwipers","Rain-sensing wipers","Safety",flags("Rain-sensing wipers"))
add("autodim","Auto-dimming mirror","Safety",flags("IRVM",lambda c:c.startswith("Auto-dimming")))
add("copower","Powered co-driver seat","Comfort",flags("8-way power-adjustable co-driver seat"))
# powertrain-conditional (source: "with CVT and AT only" / "with CVT only")
def cond_of(label):
    c={}
    for t,cell in zip(TRIMS,row(label)):
        if not yes(cell): continue
        if "CVT and AT" in cell: c[t]=["iVT","AT"]
        elif "CVT only" in cell: c[t]=["iVT"]
        else: c[t]=["MT","iVT","AT","DCT"]
    return c
for id,label,src in [("epb","Electronic parking brake with auto-hold","Electronic parking brake with auto-hold"),("paddles","Paddle shifters","Paddle shifters")]:
    add(id,label,"Comfort" if id=="epb" else "Tech",flags(src),cond=cond_of(src),unsure={"King":["DCT","AT"]},hint="Automatics only")
add("dualtone","Dual-tone paint","Looks",[0]*7,hint="Variants marked DT")
add("rse","Rear-seat entertainment screen","Tech",[0]*7,hint="11.6-inch, Lounge Edition")
# --- variants ---
V=[]
for v in variants:
    n=v["name"].replace("Creta ","")
    trim = "King" if n.startswith("King") else "SX Premium" if n.startswith("SX Premium") else "SX" if n.startswith("SX") else "S(O)" if n.startswith("S (O)") else "EX(O)" if re.match(r"EX ?\(O\)",n) else "EX" if n.startswith("EX") else "E"
    eng = "turbo" if "1482" in v["sub"] else "diesel" if "Diesel" in v["sub"] else "petrol"
    auto = "Automatic" in v["sub"]
    gear = ("DCT" if eng=="turbo" else "AT" if eng=="diesel" else "iVT") if auto else "MT"
    ed = "Lounge" if "Lounge" in n else "Knight" if "Knight" in n else None
    V.append(dict(id=re.sub(r"[^a-z0-9]+","-",n.lower()).strip("-"),name=n,trim=trim,edition=ed,dt=bool(re.search(r"\bDT\b",n)),engine=eng,gear=gear,
                  price=int(v["ex"]),onroad=int(v["orp"]) if v.get("orp") else None,kmpl=v["mileage"]))
meta=dict(model="Hyundai Creta",as_of="2026-12-15",price_basis="Ex-showroom, New Delhi, December 2026",onroad_basis="On-road New Delhi (CarDekho estimate, Dec 2026)",
  engines={"petrol":"1.5 petrol, 115 PS, 144 Nm","turbo":"1.5 turbo petrol, 160 PS, 253 Nm","diesel":"1.5 diesel, 116 PS, 250 Nm"},
  gears={"MT":"6-speed manual","iVT":"CVT automatic (iVT)","DCT":"7-speed DCT automatic","AT":"6-speed automatic"},
  editions={"Knight":"All-black styling: black alloys, skid plates, emblems and roof rails, black interior with brass inserts.","Lounge":"King plus an 11.6-inch rear-seat entertainment screen, Lounge seat pattern, embossed headrests, Golden Bronze colour option and black 18-inch alloys (launched Sept 2026)."},
  sources=[
   dict(name="CarDekho: 2026 Hyundai Creta variant-wise features explained (15 Dec 2026)",url="https://www.cardekho.com/news/general/2026-hyundai-creta-variants-explained-which-one-gives-you-the-most-for-your-money-37113.htm",used_for="Features of each trim; engine outputs"),
   dict(name="CarDekho: Hyundai Creta variants and prices (Dec 2026)",url="https://www.cardekho.com/hyundai/creta/variants.htm",used_for="Ex-showroom and on-road prices of all 38 variants; mileage"),
   dict(name="CarWale: Hyundai Creta price (Dec 2026)",url="https://www.carwale.com/hyundai-cars/creta/",used_for="Cross-check of base, top and automatic price ranges"),
   dict(name="V3Cars and Cars24: December 2026 Creta price revision",url="https://www.cars24.com/news/auto/2026-hyundai-creta-gets-a-price-hike-december-2026/",used_for="Cross-check of 9 variant prices"),
   dict(name="Business Today / Hyundai press release: Lounge Edition (Sept 2026)",url="https://www.businesstoday.in/auto/story/hyundai-creta-gets-new-lounge-edition-prices-start-at-rs19-21-lakh-554618-2026-09-10",used_for="What the Lounge Edition adds")])
SKIP={"LED positioning lamp (front)","LED positioning lamp (rear)","Body-coloured ORVMs","Dual-tone cabin theme","4-spoke steering wheel","Central locking","Door scuff plates","12V power socket","Height-adjustable front seatbelts","Rear centre armrest with twin cupholders","Front centre armrest with storage","Front skid plate","Rear skid plate","Instrument cluster","Adjustable headrests"}
std=[k for k,v in rows.items() if all(yes(c) for c in v) and k not in SKIP]
NICE={"Six airbags":"Six airbags","Electronic stability control (ESC)":"Electronic stability control","ABS with EBD":"ABS with EBD","Hill-start assist":"Hill-start assist","Tyre pressure monitoring system (TPMS)":"Tyre pressure monitor","All-wheel disc brakes":"Disc brakes on all four wheels","3-point seat belts for all occupants":"3-point belts for every seat","ISOFIX child seat anchorages":"ISOFIX child-seat mounts","Anti-theft alarm":"Anti-theft alarm","USB Type-C charging ports (x1)":"USB-C charging front and rear","Tilt and telescopic adjustment for the steering wheel":"Tilt and telescopic steering","60:40 split-folding rear seats":"60:40 split rear seat","Rear AC vents":"Rear AC vents","Keyless entry":"Keyless entry","All four power windows":"Four power windows","Driver-seat height adjustment":"Driver seat height adjust","Parking sensors":"Rear parking sensors"}
standard=[NICE.get(k,k) for k in std]
data=dict(meta=meta,trims=TRIMS,standard=standard,features=F,variants=V)
json.dump(data,open(out,"w"),ensure_ascii=False,separators=(",",":"))
print(len(F),"features,",len(V),"variants ->",out)
for f in F: print(f"{f['id']:<12}{f['by']}{' cond' if 'cond' in f else ''}")
