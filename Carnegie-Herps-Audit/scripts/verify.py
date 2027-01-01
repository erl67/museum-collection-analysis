"""Calculate independent reference totals and reconcile the actual browser downloads."""
from build import *
from pathlib import Path
import csv,io
def calc(c,a,b):
    vals=(a,b)
    def rows(table):return list(c.execute('select work,g from '+table+' join works w on w.id=work where w.year between ? and ?',vals))
    links=rows('confirmed')
    eligible=set(g for w,g in rows('evidence'))
    repeats=collections.Counter(g for w,g in links)
    count=lambda table:c.execute('select count(*) from '+table+' where year between ? and ?',vals).fetchone()[0]
    return dict(metrics=[len(repeats),len(links),count('works'),count('leads')],repeats=sum(v>1 for v in repeats.values()),
                index=170040 if vals==(2005,2026) else len(eligible), evidence=len(rows('evidence')))
def run():
    c=database()
    assert not c.execute('pragma foreign_key_check').fetchall()
    assert not c.execute("select id from evidence where printed='' or locator='' or reason=''").fetchall()
    assert not c.execute("select lower(doi) from works where doi!='' group by lower(doi) having count(*)>1").fetchall()
    page=build(write=False)
    validate(page,c)
    d=json.loads(page.split(MARK)[1].split('</script>',1)[0])
    assert {p['id'] for p in d['papers'] if p['individual']}=={w for w, in c.execute('select distinct work from confirmed')}
    assert all(p['exact']==(p['individual'] and p['type'] in ('Journal article','Museum serial')) for p in d['papers'])
    assert all(p['year']==y for y,p in ((c.execute('select year from works where id=?',(p['id'],)).fetchone()[0],p) for p in d['papers']))
    ranges={f'{a}-{b}':calc(c,a,b) for a in range(2005,2027) for b in range(a,2027)}
    for row in d['annual']:
        y=row['year']
        assert [row[f] for f in ['records','links','works','gbif_leads']]==ranges[f'{y}-{y}']['metrics']
    credit={}
    for mode,clause in [('all',''),('exact',"and id in (select work from confirmed) and json_extract(public,'$.type') in ('Journal article','Museum serial')")]:
        credit[mode]=dict(c.execute("select credit,count(*) from works where credit!='Contributor only' "+clause+" group by credit"))
    report={'sha256':hashlib.sha256(page.encode()).hexdigest(),'ranges':ranges,'credit':credit}
    (PRIVATE/'expected.json').write_text(json.dumps(report),encoding='utf8')
    print('Verified',len(ranges),'ranges',ranges['2005-2026'],credit)
def csv_check(mode,period):
    c=database()
    data=csv.DictReader(io.TextIOWrapper(sys.stdin.buffer,encoding='utf-8-sig',newline=''))
    a,b=map(int,period.split('-'))
    if mode=='index':
        seen={r['gbif']:(r['catalogue'],r['occurrence'],r['type'].lower(),r['layer']) for r in data}
        exp={g:(cat,urn,k,l) for g,cat,urn,k,l in c.execute('select g,cat,urn,kind,atlas.layer from records join atlas using(g,cat)')}
        if period!='2005-2026':
            ids={g for g, in c.execute('select g from evidence join works w on w.id=work where year between ? and ?',(a,b))}
            exp={k:v for k,v in exp.items() if k in ids}
        assert seen==exp and data.line_num==1+len(exp)
    elif mode=='evidence':
        rows=list(data)
        # The shared reader labels a verified passing reference as Mention.
        # Keep the public label and the independent confirmed-use flag distinct.
        seen={r['id']:(r['work'],r['record'],r['printed'],r['confidence'],r['confirmed_use']) for r in rows}
        exp={key:tuple(values) for key,*values in c.execute('''
            select e.id,e.work,e.g,e.printed,
                   case when e.grade='Confirmed' and lower(e.usage) in ('mention','mention only')
                        then 'Mention' else e.grade end,
                   iif(e.id in (select id from confirmed),'Yes','No')
              from evidence e join works w on w.id=e.work where year between ? and ?''',(a,b))}
        assert len(seen)==len(rows) and seen==exp, (len(rows),len(seen),len(exp),
            [key for key in seen.keys()|exp.keys() if seen.get(key)!=exp.get(key)][:5])
    else:
        table='works' if mode=='works' else 'leads'
        rows=list(data)
        if mode=='works':
            for row in rows:
                assert (row['attribution'],row['credit_at'])==c.execute(
                    "select credit,json_extract(public,'$.credit_at') from works where id=?",(row['id'],)).fetchone()
                extras=list(c.execute('select g,cat,accession from later_uses where work=?',(row['id'],)))
                assert int(row['outside_snapshot_uses'])==len(extras)
                assert int(row['confirmed'])==c.execute('select count(*) from confirmed where work=?',(row['id'],)).fetchone()[0]
                assert all(all(token in row['outside_snapshot_evidence'] for token in e) for e in extras)
        seen={r['id'] for r in rows}
        assert seen=={r[0] for r in c.execute('select id from '+table+' where year between ? and ?',(a,b))}
    print(mode,period,len(seen),'rows verified')
if __name__=='__main__':
    if len(sys.argv)>1:csv_check(*sys.argv[1:])
    else:run()
