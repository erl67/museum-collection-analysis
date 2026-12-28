"""Reconstruct the explicit numbered type lists (not the catalogue's narrative remarks).
One row is a catalogue number, even when the text specifies multiple animals.
These are independent checks on the individually researched accounts in tenth.py.
"""
import hashlib, json, re, sqlite3
from pathlib import Path
from collections import Counter

BASE=Path(__file__).resolve().parents[1]/'private'

def lite(t):
    return re.sub(r'\s+',' ',t.replace('¬','').replace('\u00ad','')).strip()

def txt(k):
    b=(BASE/(k+'.txt')).read_bytes()
    assert hashlib.sha256(b).hexdigest()=='3c534f0dc9077b1eb7943c5e5f989a543b2ab873a6538acdcD9304b33ac66ca7'.lower()
    return b.decode('utf8')

# IA volume 51, pp. 318–330. The two ambiguous P numbers were checked on
# printed pages 325 and 328. Never make these repairs in museum strings.
u=txt('acm51').splitlines();y=[(i,lite(u[i])) for i in range(37931,39009)]
def scans():
 for i,l in y:
  if not l.startswith("CM"):continue
  a=lite(' '.join(u[i:i+4])).split('—')[0].replace('para- types','paratypes').replace('PI 949','P1949').replace('PI 995','P1995')
  a=re.sub(r'(?<=\d) (?=\d)','',a).replace('CM ','')
  for m in re.finditer(r'([RSP]?\d+(?:-[RSP]?\d+)?(?:, [RSP]?\d+(?:-[RSP]?\d+)?)*)\s*\((?:\d+\s*)?(holotype|paratype)',a):
   for pair in m[1].split(', '):
    start=pair.split('-')[0];pref=re.match('[PSR]?',start)[0];v=int(start[len(pref):]);w=int(pair.split('-')[-1].lstrip('RSP'))
    assert 0<=w-v<160,(i,v,w)
    for k in range(v,w+1):yield i,pref+str(k),m[2]

page_starts=(37931,37990,38067,38161,38243,38332,38413,38503,38584,38674,38754,38840,38917)
def page(i):
    return 317+sum(x<=i for x in page_starts)

def index():
    ans={c:(i,role,page(i)) for i,c,role in scans()}
    assert len(ans)==len(list(scans()))==823
    assert Counter(r for i,r,p in ans.values())=={'holotype':56,'paratype':767}
    assert Counter(r for i,r,p in ans.values() if i<38288)=={'holotype':14,'paratype':258}
    return ans

def observed():
    # The page and raw field order are fixed by the original catalogue hashes.
    # Include the two early P. centralis and the two additional P. g. fracta.
    sup=index()
    cats=list(sup)+['39901','39902','54053','54054']
    con=sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True)
    try:
        h=json.loads(con.execute("select v from meta where k='verbatim'").fetchone()[0])
        data={}
        for c,typ,v in con.execute('select cat,typ,verbatim from records where cat in ('+','.join('?'*len(cats))+')',cats):
            assert c not in data and typ==sup.get(c,(0,'paratype'))[1],c
            data[c]=dict(zip(h,v.split('\t')))
        assert len(data)==len(cats)
        return data
    finally:
        con.close()

if __name__=='__main__':
    print(len(index()),'indexed numbers,',len(observed()),'exact catalogue matches including four comparisons')

