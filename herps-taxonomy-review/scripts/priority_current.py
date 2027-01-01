"""Private documentary register for the remaining current edition type and transfer cases. No reader edits."""
import csv
from review import WORK, PRIVATE, source, json, check, defaultdict


def export():
    from review import ev
    e=ev.editions[-1]
    prior=f'H{int(WORK.name[1:])-1:03d}'
    db=source()
    for dbname,folder in [('before',prior),('after',WORK.name)]:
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
    check(len(table)==len({r[0] for r in table}) and len(table)==db.execute(
        "select count(*) from after.finding where kind in ('Type conflict','Paratype to check','Transfer to check','Transfer evidence')").fetchone()[0], 'priority register')
    check({v[0] for v in table if v[3]=='yes'}=={c for c,v in e.notes.items() if v[0] in ('Type conflict','Paratype to check','Transfer to check','Transfer evidence')}|
          {c for c,v in e.amend.items() if v[1] in ('Type conflict','Paratype to check','Transfer to check','Transfer evidence')},'revised priority rows')
    file=WORK/f'priority-{len(table)}.csv'
    with file.open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['CM catalogue',prior+' finding',WORK.name+' finding','Evidence revised','Type name','Filed type role',
                    'Filed determination','Field number','Field number in CM','Other CM records with same field number',
                    'Event date','Collector','Filed count','Documentary finding','References and locators','Review after publication','CMH record','CMHI identification','GBIF ID','Occurrence ID'])
        w.writerows(table)
    with file.open(encoding='utf-8-sig',newline='') as stream:
        check(list(csv.reader(stream))[1:]==table,'priority file readback')
    print(file,len(table),'priority cases,',sum(r[3]=='yes' for r in table),'updated findings')


if __name__=='__main__':
    export()
