import sys, json, re
from html.parser import HTMLParser
class T(HTMLParser):
    def __init__(s):
        super().__init__(); s.tables=[]; s.cur=None; s.row=None; s.cell=None; s.skip=0; s.last_heading=''; s.htext=None
    def handle_starttag(s,t,a):
        if t in('script','style','noscript'): s.skip+=1
        if t in('h2','h3','h4') : s.htext=[]
        if t=='table': s.cur={'heading':s.last_heading,'rows':[]}
        if t=='tr' and s.cur is not None: s.row=[]
        if t in('td','th') and s.row is not None: s.cell=[]
        if t=='br' and s.cell is not None: s.cell.append(' ')
    def handle_endtag(s,t):
        if t in('script','style','noscript') and s.skip: s.skip-=1
        if t in('h2','h3','h4') and s.htext is not None:
            s.last_heading=re.sub(r'\s+',' ',''.join(s.htext)).strip(); s.htext=None
        if t in('td','th') and s.cell is not None and s.row is not None:
            s.row.append(re.sub(r'\s+',' ',''.join(s.cell)).strip()); s.cell=None
        if t=='tr' and s.row is not None and s.cur is not None:
            if s.row: s.cur['rows'].append(s.row)
            s.row=None
        if t=='table' and s.cur is not None:
            s.tables.append(s.cur); s.cur=None
    def handle_data(s,d):
        if s.skip: return
        if s.htext is not None: s.htext.append(d)
        if s.cell is not None: s.cell.append(d)
p=T(); p.feed(open(sys.argv[1],encoding='utf-8',errors='replace').read())
json.dump(p.tables,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
for i,t in enumerate(p.tables): print(i, repr(t['heading'][:70]), len(t['rows']), 'rows; header:', t['rows'][0][:8] if t['rows'] else None)
