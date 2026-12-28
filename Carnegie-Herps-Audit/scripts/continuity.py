"""Compare catalogue identities and study decisions with the last sealed edition.
Usage: python -B scripts/continuity.py 0.2
All data stay local. This check never writes to the database or checkpoints.
"""
import gzip,json,sys,re
from collections import Counter
from build import PRIVATE,SOURCE,MARK,VERSION,sha,database
def check(version):
    assert __debug__ and re.fullmatch(r'\d+\.\d+(?:\.\d+)?',version) and version!=VERSION
    folder=PRIVATE/'checkpoints'/version
    manifest=json.loads((folder/'manifest.json').read_text('utf8'))
    for name,expected in manifest['files'].items():
        assert sha(folder/name)==expected,name
    c=database()
    now=json.loads(SOURCE.read_text('utf8').split(MARK)[1].split('</script>',1)[0])
    before=json.loads((folder/'portable.html').read_text('utf8').split(MARK)[1].split('</script>',1)[0])
    def identities(a):return {r[0]:tuple(r[1:3]) for r in a['ix']}
    assert identities(now)==identities(before)=={g:(cat,urn) for g,cat,urn in c.execute('select g,cat,urn from records')}
    def decisions(data):
        return {e['id']:(p['id'],e['record'],e['cat'],e['status'],e['use']) for p in data['papers'] for e in p['evidence']}
    old=decisions(before);new=decisions(now)
    current={(row[0]):tuple(row[1:]) for row in c.execute('select e.id,work,g,cat,grade,usage from evidence e join records using(g)')}
    assert current==new and old.keys()<=new.keys()
    assert {(a['id'],a['doi'],a['title']) for a in before['papers']} <= {(a['id'],a['doi'],a['title']) for a in now['papers']}
    assert {(a['id'],a['doi']) for a in before['queue']}<={(a['id'],a['doi']) for a in now['queue']}
    def counted(e):return {(w,g) for w,g,cat,grade,use in e.values() if grade=='Confirmed' and use!='Mention only'}
    assert counted(old)<=counted(new)
    assert all(new[key][:3]==value[:3] for key,value in old.items())
    changes=Counter((a[0],a[3],new[key][3],new[key][4]) for key,a in old.items() if new[key]!=a)
    if (version,VERSION)==('0.2','0.3'):
        assert changes=={('R28','Strong candidate','Confirmed','Mention only'):22}
        assert len(counted(new)-counted(old))==627
        assert not list(c.execute("select y from yearly where links=0"))
        assert not list(c.execute("select work from confirmed where work in ('R35','R38','R39','R43','R51')"))
        assert len([1 for w,g in counted(new) if w=='R34'])==339
        assert {a[2] for a in new.values() if a[0]=='R28' and a[3]!='Confirmed'}=={'5985','14136'}
        assert len({e[1] for e in new.values()}-{e[1] for e in old.values()})==663
        assert c.execute("select count(*) from type_trails").fetchone()[0]==24
    if (version,VERSION)==('0.3','0.4'):
        assert changes=={('R28','Strong candidate','Confirmed','Mention only'):1,
                         ('R01','Strong candidate','Confirmed','External morphology'):2}
        assert {old[key][2] for key in old if new[key]!=old[key]}=={'20131','53884','5985'}
        assert len(counted(new)-counted(old))==454 and len(new)-len(old)==526
        assert Counter(row[3] for row in new.values() if row[0]=='R94')=={'Confirmed':228,'Strong candidate':29,'Unresolved':3}
        assert {row[2] for row in new.values() if row[0]=='R94' and row[3]=='Unresolved'}=={'2622','54620','55244'}
        assert {a[2] for a in new.values() if a[0]=='R28' and a[3]!='Confirmed'}=={'14136'}
        assert {w for w,g in counted(new) if g=='786492571'}=={'R91','R92','R93'}
        assert len([1 for w,g in counted(new) if w=='R87'])==18
        assert len([1 for w,g in counted(new) if w=='R93'])==47
        assert {p['id'] for p in now['papers'] if p['individual'] and not p['exact']}=={'R74','R92'}
        assert {now['aliases'][key] for key in ['785979109','786207105','786492571']}=={'MVZ 31842','USNM 121191','REE 150'}
        years=c.execute('select y,works,links from yearly where y in (2007,2009,2010) order by y')
        assert [tuple(r) for r in years]==[(2007,9,83),(2009,12,27),(2010,5,93)]
    if (version,VERSION)==('0.4','0.5'):
        assert changes=={('R28','Strong candidate','Confirmed','Mention only'):1,
                         ('R02','Strong candidate','Confirmed','Morphometrics'):23,
                         ('R02','Unresolved','Confirmed','Morphometrics'):1}
        assert {e[0] for e in new.values()}=={e[0] for e in old.values()}|{'R51'}
        assert len(new)-len(old)==511 and len(counted(new)-counted(old))==499
        added={row[2] for row in new.values()}-{row[2] for row in old.values()}
        assert added=={'13989','114331','62569','62570'}
        assert Counter(row[3] for row in new.values() if row[0]=='R51')=={'Confirmed':475,'Strong candidate':29,'Unresolved':7}
        assert new['E28-786021644'][2:]==('14136','Confirmed','Mention only')
        assert new['E02-786123193'][2:4]==('38978','Unresolved')
        assert new['E38-786231592'][2:]==('53198','Strong candidate','Mention only')
        assert {w for w,g in counted(new) if g=='786231592'}=={'R32'}
        assert not {g for w,g in counted(new) if g in {'786021644','786123193','786086947','786272014'}}
        assert {w for w,g in counted(new) if g=='786293825'}=={'R02','R29','R51'}
        assert len({g for w,g in counted(new) if w=='R02'} & {g for w,g in counted(new) if w=='R51'})==471
        assert c.execute('select count(*) from provider_checks').fetchone()[0]==168
        assert tuple(c.execute('select count(*),count(distinct base),count(distinct printed_name),count(distinct evidence_id) from appendix_tokens where work="R51"').fetchone())==(571,514,104,511)
        assert {r[0] for r in c.execute('select token from appendix_tokens where evidence_id is null')}=={'154569','154570','49100'}
        assert {r[0] for r in c.execute('select token from appendix_tokens group by token having count(*)>1')}=={'62418','27924','127686'}
        assert tuple(c.execute('select * from yearly where y=2009').fetchone())==(2009,12,502,502,0)
    if (version,VERSION)==('0.5','0.6'):
        assert len(new)-len(old)==352 and len(counted(new)-counted(old))==349
        assert len({g for w,g in counted(new)}-{g for w,g in counted(old)})==141
        ohio={'24129','34575','34576','43851'}
        for w,expected,n in [('R02',ohio|{'17399','135732','135735','135736','135744','135746'},759),('R51',ohio,479)]:
            changed={key for key in old if new[key]!=old[key] and old[key][0]==w}
            assert {old[key][2] for key in changed}==expected
            assert all(old[key][3]=='Strong candidate' and new[key][3]=='Confirmed' for key in changed)
            assert sum(work==w for work,g in counted(new))==n
        assert all(new[key]==v for key,v in old.items() if v[0] not in {'R02','R51'})
        assert {tuple(row) for row in c.execute('select work,printed from number_tests')}=={(w,cat) for w,g,cat,grade,use in new.values() if w in ('R02','R51') and grade=='Unresolved'}
        assert tuple(c.execute('select count(*),count(distinct g),count(sav),count(distinct case when sav is not null then g end) from loan_animals').fetchone())==(190,176,170,159)
        assert tuple(c.execute('select count(*),count(distinct g) from loan_animals where stage="retained"').fetchone())==(146,144)
        assert tuple(c.execute('select count(*),sum(n),sum(retained),sum(n*retained) from ratio_check').fetchone())==(305,2777,257,2342)
        assert tuple(c.execute('select count(*),count(foot_index) from loan_species').fetchone())==(15,13)
        assert c.execute('select count(*) from bibliography where work="R23"').fetchone()[0]==88
        assert {g for w,g in counted(new) if w=='R18'}=={r[0] for r in c.execute('select distinct g from loan_animals')}
        assert {g for w,g in counted(new) if w=='R95'}=={r[0] for r in c.execute('select distinct g from loan_animals where sav is not null')}
        assert {r[0] for r in c.execute('select g from evidence where work="R95" and json_extract(public,"$.analysis")')}=={r[0] for r in c.execute('select distinct g from loan_animals where stage="retained"')}
        assert not any(cat in {'1277720','127484','38618'} for w,g,cat,grade,use in new.values() if w in ('R18','R95'))
        assert all(r[0]==r[1] for r in c.execute('select a.decision,e.grade from appendix_tokens a join evidence e on e.id=a.evidence_id'))
        assert tuple(c.execute('select * from yearly where y=2009').fetchone())==(2009,12,506,506,0)
    if (version,VERSION)==('0.6','0.6.1'):
        assert old==new and now['totals']==before['totals']
        for key in ('annual','queue','ix','aliases','detail'):
            assert before[key]==now[key],key
        assert [{k:v for k,v in p.items() if k!='roles'} for p in before['papers']]==[
            {k:v for k,v in p.items() if k!='roles'} for p in now['papers']]
        assert len(now['people'])==len({p['name'] for p in now['people']})==15
        assert set(now['staff']) <= {p['name'] for p in now['people']}
        assert all(name in now['staff'] for name in ('Amy Henrici','Chase D. Mendenhall'))
    frozen={}
    with gzip.open(folder/'audit.jsonl.gz','rt',encoding='utf8') as file:
        for line in file:
            table,row=json.loads(line)
            if table=='evidence':
                e=json.loads(row[-1])
                frozen[row[0]]=(row[1],row[2],e['cat'],row[3],row[4])
    assert frozen==old
    print('Prior manifest, sealed register and catalogue identities verified',version,'to',VERSION)
    print('Retained',len(old),'decisions. Added',len(new)-len(old),'and',len(counted(new)-counted(old)),'uses.')
    print('Changes to previous grades or uses',changes)
if __name__=='__main__':check(sys.argv[1])
