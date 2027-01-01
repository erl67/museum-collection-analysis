"""Make the local queue of comparable cases from a validated standalone review."""
import base64
import csv
import gzip
import json
import re
from collections import Counter, defaultdict

from catalogue import ROOT, digest, load

def write_queue():
    page=ROOT/'review/index.html'
    assert digest(page)==load(ROOT/'validation.json')['htmlSHA256']
    raw=re.search(rb'id="payload">([^<]+)</script>',page.read_bytes())[1]
    data=json.loads(gzip.decompress(base64.b64decode(raw,validate=True)))
    cases=defaultdict(list)
    for row in data['rows']:
        g=data['groups'][row[1]]
        if g['status']!='Review' or 'Hybrid or intergrade' in g['flags']:continue
        key=json.dumps([g[q] for q in ('n','o','f','s','t','status','mode','flags','why','also','dec','refs')]
                       +[data['ranks'][row[1]],g.get('assessment')])
        cases[key].append(row)
    ranked=sorted(cases.values(),key=lambda rr:(-len(rr),rr[0][0]))
    folder=ROOT/'research'
    with (folder/'records.csv').open(encoding='utf-8-sig',newline='') as f:
        ledger={r['Catalog number']:r for r in csv.DictReader(f)}
    columns=['ORNIS name','AviList comparison','Other comparisons','Reason','Decisions','Study links']
    entries=[]
    seen=set()
    for rank,rr in enumerate(ranked,1):
        cats=[r[0] for r in rr]
        assert not seen.intersection(cats) and len(cats)==len(set(cats))
        seen.update(cats)
        prep=Counter(ledger[c]['Preparation'] for c in cats)
        for cat in cats:assert ledger[cat]['Current outcome']=='Review'
        check=sum(bool(data['groups'][r[1]].get('queue')) for r in rr)
        recent=sum(bool(data['groups'][r[1]].get('ranked481')) for r in rr)
        entries.append([rank,len(rr),' | '.join(f'{k} {n}' for k,n in prep.most_common()),check,recent,
                        *[ledger[cats[0]][k] for k in columns],' '.join(cats)])
    assert len(seen)==data['stats']['status']['Review']-data['stats']['flags']['Hybrid or intergrade']
    with (folder/'remaining.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['Rank','Records','Preparations','Checked in 560 review','Checked in 481 review',*columns,'Catalogue numbers'])
        w.writerows(entries)
    print(len(entries),'comparisons covering',len(seen),'records')

if __name__=='__main__':
    write_queue()
