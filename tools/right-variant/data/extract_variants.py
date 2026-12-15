# usage: python3 -I extract_variants.py <cardekho creta variants.htm> <out.json>
# Pulls every variant object (name, subText, fuelName, exShowRoomPrice, onRoadPrice, araiMileage) from the page's embedded JSON.
import re,sys,json
h=open(sys.argv[1],encoding='utf-8',errors='replace').read(); out={}
for m in re.finditer(r'\{"url":"/overview/Hyundai_Creta/[^"]+\.htm".*?"dcbDtoOverrides"',h,re.S):
    seg=m.group(0)
    def f(k,num=False):
        r=re.search(r'"%s":(%s)'%(k, r'[0-9.]+' if num else r'"[^"]*"'),seg)
        return None if not r else (float(r.group(1)) if num else json.loads(r.group(1)))
    n=f('name')
    if n and n not in out: out[n]={'name':n,'sub':f('subText'),'fuel':f('fuelName'),'ex':f('exShowRoomPrice',True),'orp':f('onRoadPrice',True),'status':f('variantStatus'),'mileage':f('araiMileage',True)}
json.dump(sorted(out.values(),key=lambda r:r['ex'] or 0),open(sys.argv[2],'w'),ensure_ascii=False,indent=1); print(len(out),'variants')
