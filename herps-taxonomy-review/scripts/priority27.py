"""Private documentary register for the 236 H027 type and transfer cases. No reader edits."""
import csv
from review import WORK, PRIVATE, source, json, check, defaultdict


def export():
    check(WORK.name=='H027','Use the H027 workflow for this comparison')
    db=source()
    for dbname,folder in [('before','H026'),('after','H027')]:
        db.execute(f'attach database ? as {dbname}',((PRIVATE/folder/'assessment.sqlite').as_uri()+'?mode=ro',))
    headers=json.loads(db.execute("select v from meta where k='verbatim'").fetchone()[0])
    idx=headers.index('fieldNumber')
    by_code=defaultdict(list)
    for cat,raw in db.execute('select cat,verbatim from records order by cat'):
        code=raw.split('\t')[idx].strip()
        if code:by_code[code].append(cat)
    query="""select r.cat,r.sid,r.gid,r.gbif,r.occ,r.verbatim,coalesce(a.kind,''),b.kind,b.original_type_name,b.evidence,
        coalesce(a.evidence!=b.evidence,1) as revised
        from records r join after.finding b using(sid,gid) left join before.finding a using(sid,gid)
        where b.kind in ('Type conflict','Paratype to check','Transfer to check','Transfer evidence')
        order by (case b.kind when 'Type conflict' then 1 when 'Paratype to check' then 2 when 'Transfer to check' then 3 else 4 end),
        b.original_type_name,r.cat"""
    table=[]
    for c,sid,gid,gbif,occ,raw,a,b,original,txt,rev in db.execute(query):
        v=dict(zip(headers,raw.split('\t')))
        tag=v['fieldNumber'].strip()
        others=[k for k in by_code[tag] if k!=c] if tag else []
        citations=[url+' ('+loc+')' for url,loc in db.execute("""select url,c.locator from after.citation c
             join after.publication p using(ref) where subject=? and ref!='ipt' order by ref""",(sid,))]
        check(citations,c)
        table.append([c,a,b,'yes' if rev else 'no',original,v['typeStatus'],v['scientificName'],tag,
                      'blank' if not tag else 'shared' if others else 'unique',', '.join(others),
                      v['eventDate'],v['recordedBy'],v['individualCount'],txt,'\n'.join(citations),
                      'https://ericlaslo.com/birds/research/herps/taxonomy/?record='+c,sid,gid,gbif,occ])
    check(len(table)==len({r[0] for r in table})==236 and sum(r[1]!=r[2] for r in table)==36 and sum(r[3]=='yes' for r in table)==62,'priority register')
    file=WORK/'priority-236.csv'
    with file.open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['CM catalogue','H026 finding','H027 finding','Evidence revised','Type name','Filed type role',
                    'Filed determination','Field number','Field number in CM','Other CM records with same field number',
                    'Event date','Collector','Filed count','Documentary finding','References and locators','Review after publication','CMH record','CMHI identification','GBIF ID','Occurrence ID'])
        w.writerows(table)
    with file.open(encoding='utf-8-sig',newline='') as stream:
        check(list(csv.reader(stream))[1:]==table,'priority file readback')
    print(file,len(table),'priority cases,',sum(r[3]=='yes' for r in table),'updated findings')


if __name__=='__main__':
    export()
