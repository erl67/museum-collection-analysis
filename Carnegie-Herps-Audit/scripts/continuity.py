"""Compare catalogue identities and study decisions with the last sealed edition.
Usage: python -B scripts/continuity.py 0.2
All data stay local. This check never writes to the database or checkpoints.
"""
import gzip,json,sys,re
from collections import Counter
from build import PRIVATE,MARK,VERSION,sha,database,build_data
def check(version):
    assert __debug__ and re.fullmatch(r'\d+\.\d+(?:\.\d+)?',version) and version!=VERSION
    folder=PRIVATE/'checkpoints'/version
    manifest=json.loads((folder/'manifest.json').read_text('utf8'))
    for name,expected in manifest['files'].items():
        assert sha(folder/name)==expected,name
    c=database()
    now=build_data(c)
    if (folder/'hosted/index.html').is_file():
        from website import NAME
        from literature_files import register
        assets={f.name:f.read_bytes() for f in (folder/'hosted/reader').iterdir() if f.is_file()}
        before=register(NAME,(folder/'hosted/index.html').read_text('utf8'),assets=assets)
    else:
        before=json.loads((folder/'portable.html').read_text('utf8').split(MARK)[1].split('</script>',1)[0])
    if (version,VERSION)==('0.13.1','0.13.2'):
        amended={w['id']:w for w in now['papers']}
        assert len(amended)==len(before['papers'])==219
        expected={'R19':'Complete','R20':'Complete','R78':'Partial'}
        for prior in before['papers']:
            key=prior['id']
            row=amended[key]
            if key in expected:
                assert prior['credit']=='Ungraded' and row['credit']==expected[key]
                assert not prior['evidence'] and not row['contributor_only']
                assert len(row['evidence'])=={'R19':13,'R20':2,'R78':0}[key]
                assert len(row.get('later',[]))==(63 if key=='R20' else 0)
                assert prior['roles']==row['roles']
            else:
                if prior['credit']=='Ungraded':prior['credit']='Contributor only'
                assert prior==row,key
        assert c.execute('select count(*), count(distinct g) from later_uses').fetchone()==(70,67)
        assert now['queue']==before['queue']
        assert sum(w['contributor_only'] for w in amended.values())==6
    if (version,VERSION)==('0.13','0.13.1'):
        expected=dict.fromkeys('R01 R29 R32 R42 R72 R93 R94 R105 R109 R120 R197 R210 R219'.split(),'Complete')
        expected['R200']='Dataset-only'
        amended={w['id']:w for w in now['papers']}
        for original in before['papers']:
            key=original['id']
            if key in expected:
                row=amended[key]
                assert (original['credit'],row['credit'])==('Partial',expected[key])
                assert original['credit_at']!=row['credit_at']
                original.update(credit=row['credit'],credit_at=row['credit_at'])
        assert expected.keys()<=amended.keys() and now==before
        print('Verified all fourteen credit decisions. Other public fields are unchanged.')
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
    if (version,VERSION)==('0.6.1','0.7'):
        assert {key for key in old if old[key]!=new[key]}=={'E02-786117575','E51-786480662'}
        assert changes=={(w,'Strong candidate','Confirmed','Morphometrics'):1 for w in ('R02','R51')}
        assert len(new)-len(old)==58 and len(counted(new)-counted(old))==60
        assert len({g for w,g in counted(new)}-{g for w,g in counted(old)})==55
        assert {new[key][0] for key in new.keys()-old.keys()}=={'R96'}
        def row(query):
            return tuple(c.execute(query).fetchone())
        assert row('select count(*),count(g),count(distinct g) from hellbenders')==(109,87,58)
        assert {g for w,g in counted(new) if w=='R96'}=={t[0] for t in c.execute('select distinct g from hellbenders where g is not null')}
        assert row('select count(*) from hellbender_summary')==(12,)
        assert row('select count(*),count(distinct g) from catalogue_history')==(305,61)
        assert row('select count(*),count(distinct cat) from number_screen')==(252,19)
        assert row('select count(*),sum(compatible=7) from series_comparison')==(24,18)
        assert row('select count(*),sum(quantity),sum(quantity>1),count(g) from specimen_sheet')==(2232,2344,20,144)
        assert row('select count(*),sum(archived),sum(difference!=0) from sheet_counts')==(257,2342,10)
        assert {t[0] for t in c.execute('select g from specimen_sheet where code="CM"')}=={t[0] for t in c.execute('select g from evidence where work="R95" and json_extract(public,"$.analysis")')}
        assert row('select count(*) from appendix_tokens a join evidence e on e.id=a.evidence_id where a.decision!=e.grade')==(0,)
        assert row('select * from yearly where y=2009')==(2009,12,507,507,0)
        assert row('select * from yearly where y=2010')==(2010,6,151,151,0)
        assert [sum(w==work for w,g in counted(new)) for work in ('R02','R51','R95','R96')]==[760,480,159,58]
    if (version,VERSION)==('0.7','0.8'):
        assert {k for k in old if old[k]!=new[k]}=={'E02-785968221','E51-785968221'}
        assert changes=={(w,'Strong candidate','Confirmed','Morphometrics'):1 for w in ('R02','R51')}
        assert len(new)-len(old)==780 and len(counted(new)-counted(old))==782
        assert {g for _,g in counted(new)}-{g for _,g in counted(old)}=={'785968221'}
        assert {new[k][0] for k in new.keys()-old.keys()}=={'R97','R98'}
        def one(sql):
            return tuple(c.execute(sql).fetchone())
        def ids(w):
            return {g for work,g in counted(new) if work==w}
        assert [len(ids(w)) for w in ('R02','R51','R97','R98')]==[761,481,299,481]
        assert ids('R97')<ids('R02') and ids('R98')==ids('R51')
        assert len(ids('R02') & ids('R51'))==477 and len(ids('R97') | ids('R98'))==484
        assert one('select count(*),sum(n),count(later_n),sum(later_n) from mean_comparison')==(190,1262,189,1258)
        assert one('select name from mean_comparison where later_n is null')==('Eurycea latitans',)
        assert one('select count(*),sum(decision="Single source"),sum(decision="Explicit mean of means") from size_sources')==(116,29,19)
        assert {r[0] for r in c.execute('select evidence_id from reuse_links')}==new.keys()-old.keys()
        assert all(new[a][1:3]==new[b][1:3] and new[b][3]=='Confirmed' for a,b in c.execute('select evidence_id,original from reuse_links'))
        assert one('select count(*) from appendix_tokens a join evidence e on e.id=a.evidence_id where a.decision!=e.grade')==(0,)
        assert one("select count(*) from exchange_checks where recipient='UMMZ 66688' and field='4181' and reported=3")==(1,)
        assert one('select count(*),count(distinct gbif) from event_checks')==(2524,2521)
        assert one('select * from yearly where y=2009')==(2009,13,511,807,0)
        assert one('select * from yearly where y=2012')==(2012,5,523,523,0)
    if (version,VERSION)==('0.8','0.9'):
        assert len(old)==4378 and len(new)-len(old)==704 and len(counted(new)-counted(old))==714
        assert changes=={('R02','Strong candidate','Confirmed','Morphometrics'):10,
                         ('R02','Unresolved','Strong candidate','Morphometrics'):2,
                         ('R51','Unresolved','Strong candidate','Morphometrics'):2}
        assert {new[k][0] for k in new.keys()-old.keys()}=={'R99'}
        pair={'135531','135532'}
        newts=set('135757 135763 135764 135765 135767 135768 135769 135771 135775 135787'.split())
        assert {new[k][2] for k in old if old[k]!=new[k]}==pair|newts
        assert {g for _,g in counted(new)}-{g for _,g in counted(old)}=={g for w,g,cat,_,_ in new.values() if cat in newts}
        assert {(w,k,s) for w,g,k,s,_ in new.values() if k in pair}=={(w,k,'Strong candidate')for w in ('R02','R51') for k in pair}
        def cats(wid):
            return {k for w,g,k,s,u in new.values() if w==wid and (w,g) in counted(new)}
        assert [len(cats(w)) for w in ('R02','R51','R97','R98','R99','R100')]==[771,481,299,481,704,0]
        assert newts<cats('R99')<cats('R02') and cats('R98')==cats('R51')
        assert not cats('R99')&{'135531','135532','135533','135534','135786','96958','86858'}
        def one(sql):return tuple(c.execute(sql).fetchone())
        assert one('select count(*),sum(body!=""),sum(trunk!=""),sum(decision="Matched") from adult_ratios')==(516,201,62,164)
        assert one("select body,svl,bw,n from adult_ratios where species='Pseudotriton montanus'")==('9.56','74.950','7.840',10)
        assert one("select count(*),count(distinct source_row) from reuse_links where evidence_id like 'E99-%'")==(704,161)
        assert {x[0] for x in c.execute("select evidence_id from reuse_links where evidence_id like 'E99-%'")}==new.keys()-old.keys()
        assert all(new[a][1:3]==new[b][1:3] and new[b][3]=='Confirmed' for a,b in c.execute('select evidence_id,original from reuse_links'))
        assert one("select count(*) from appendix_tokens a join evidence e on e.id=a.evidence_id where a.decision!=e.grade")==(0,)
        assert one('select count(*),count(distinct started) from process_dates')==(461,460)
        assert one("select reported,catalogue_rows,individuals from historic_counts where genus='Pseudotriton' and species='montanus'")==(224,168,221)
        assert one('select count(*),sum(archived_versions),count(previous_name) from determination_checks')==(2,10,0)
        assert one('select count(*) from number_tests')==(18,)
        assert one("select count(*) from catalogue_history")==(305,)
    if (version,VERSION)==('0.9','0.10'):
        assert not changes and len(old)==5082 and len(new)==5325
        assert len(counted(new)-counted(old))==235 and len({g for w,g in counted(new)}-{g for w,g in counted(old)})==197
        assert now['totals']==[2592,4877,136,2] and len(identities(now))==170040
        assert {p['id'] for p in now['papers']}-{p['id'] for p in before['papers']}=={f'R{n}' for n in range(101,137)}
        assert {q['id'] for q in now['queue']}=={'G01','G02'}
        delta=[new[k] for k in new.keys()-old.keys()]
        additions={99:2,101:1,102:1,103:31,104:1,105:1,106:7,107:1,108:2,109:2,110:1,111:1,112:1,
                   113:1,114:38,115:3,116:1,117:5,120:112,126:3,136:9}
        for i in (124,125,*range(127,136)):additions[i]=1
        assert Counter(a[0] for a in delta if a[3]=='Confirmed')=={f'R{k}':v for k,v in additions.items()}
        assert {(w,cat) for w,g,cat,grade,use in delta if grade=='Strong candidate'}=={('R120','144562'),('R120','68635'),('R123','134799')}
        assert {(w,cat) for w,g,cat,grade,use in delta if grade=='Unresolved'}=={('R104','2562'),('R117','12990'),('R117','12290'),('R120','69635'),('R123','13479')}
        def one(sql):return c.execute(sql).fetchone()
        def added(n):return {cat for w,g,cat,grade,use in delta if w==f'R{n}' and grade=='Confirmed'}
        assert added(99)=={'29138','29139'} and added(101)==added(102)=={'147859'}
        assert added(126)=={'R3198','26406','30903'} and added(117)=={'6266','26234','26235','26228','63651'}
        assert added(114)=={'62536','36867','70492'}|set(map(str,range(88440,88475)))
        assert added(136)==set(map(str,range(18752,18761)))
        assert {'144563','68636'}<=added(120) and '72360' in added(103)
        assert {(a[0],a[2],a[3]) for a in new.values() if a[2] in ('135531','135532')}=={
            (w,k,'Strong candidate') for w in ('R02','R51') for k in ('135531','135532')}
        assert one("select count(*),count(distinct g) from confirmed where usage='Reuse of species means'")==(1517,777)
        assert one("select count(*),count(distinct source_row) from reuse_links where evidence_id like 'E99-%'")==(706,162)
        assert one("select count(*) from adult_ratios where decision='Matched'")==(165,)
        assert one("select count(*) from calibration_inputs")==(62,)
        assert one("select count(*),max(delta)<1e-9 from logged_traits")==(56,1)
        assert one("select count(*) from issue_screen")==(58,)
        assert one("select count(*) from columbia_entries")==(47,)
        assert one("select count(*) from searches")==(514,)
        chain={x:y for x,y in c.execute('select evidence_id,original from reuse_links')}
        assert set(chain)=={i for i,a in new.items() if a[4]=='Reuse of species means'}
        for k,v in chain.items():
            a,b=new[k],new[v]
            assert a[1:3]==b[1:3] and a[3]==b[3]=='Confirmed'
            assert b[0]=={'R97':'R02','R98':'R51','R99':'R02','R103':'R18'}[a[0]]
        assert len(now['people'])==len({p['name'] for p in now['people']})==22
        # Compare the entire prior evidence row, not just grade and ID.
        unchanged={t:set(c.execute('select * from '+t)) for t in
                   ('works','evidence','roles','appointments','reuse_links','leads','searches','exclusions','sources','adult_ratios')}
        changed=[]
        with gzip.open(folder/'audit.jsonl.gz','rt',encoding='utf8') as stream:
            for line in stream:
                t,r=json.loads(line)
                if t in unchanged and tuple(r) not in unchanged[t]:changed.append((t,r[0]))
        assert sorted(changed)==[('adult_ratios',4),('leads','G01'),('works','R99')],changed[:10]
    if (version,VERSION)==('0.10','0.11'):
        assert not changes and (len(old),len(new))==(5325,17106)
        assert now['totals']==[14171,16644,193,2] and len(identities(now))==170040
        assert now['ix']==before['ix'] and now['queue']==before['queue']
        assert {p['id'] for p in now['papers']}-{p['id'] for p in before['papers']}=={f'R{i}' for i in range(137,194)}
        assert len(counted(new)-counted(old))==11767
        assert len({g for w,g in counted(new)}-{g for w,g in counted(old)})==11579
        regular={(w,g) for w,g in counted(new) if w!='R149'}
        assert (len(regular),len({g for w,g in regular}),len({w for w,g in regular}))==(5002,2691,157)
        assert len({g for w,g,*_ in new.values()})==14467
        delta=[new[k] for k in new.keys()-old.keys()]
        counts={n:1 for n in range(137,194) if n not in (145,146,156,169,185)}
        counts.update({137:3,139:17,140:2,141:2,142:2,143:10,144:7,148:6,149:11642,151:5,158:6,160:4,
                       161:3,164:2,167:2,168:9,180:7,188:2,192:3})
        assert Counter(w for w,g in counted(new)-counted(old))=={f'R{n}':v for n,v in counts.items()}
        assert {(w,k) for w,g,k,d,u in delta if d=='Strong candidate'}=={
            ('R140','95028'),('R144','95553'),('R158','27353'),('R161','64093'),('R185','37194')}
        assert {(w,k) for w,g,k,d,u in delta if d=='Unresolved'}=={
            ('R140','96028'),('R143','95770'),('R144','95593'),('R158','27363'),('R161','64903'),
            ('R169','116302'),('R169','116306'),('R185','37914')}
        assert [(w,k) for w,g,k,d,u in delta if u=='Mention only']==[('R146','62162')]
        assert {(w,k,d) for w,g,k,d,u in new.values() if k in ('135531','135532')}=={
            (w,k,'Strong candidate') for w in ('R02','R51') for k in ('135531','135532')}
        assert {k for w,g,k,d,u in delta if w=='R160'}=={'S9417','S9445','S9596','27365'}
        assert not any(k=='39148' for w,g,k,d,u in delta)
        assert {w for w,g,k,d,u in delta if k=='31440'}=={'R175','R177','R182'}
        def one(sql):return c.execute(sql).fetchone()
        assert one('select count(*),count(distinct g),sum(has_profile=0),sum(flagged) from attribution_claims')==(12799,11642,392,3)
        assert set(c.execute('select distinct g,cat,urn from attribution_claims'))==set(c.execute("select g,cat,urn from confirmed join records using(g) where work='R149'"))
        assert one('select count(*) from attribution_exclusions')==(3286,)
        assert not one("select g from attribution_exclusions intersect select g from attribution_claims")
        assert one('select count(*),sum(matched) from compilation_downloads')==(7,6)
        assert set(c.execute('select g,cat,urn from compilation_rows'))==set(c.execute("select g,cat,urn from confirmed join records using(g) where work='R148'"))
        assert one("select count(*),count(distinct g) from confirmed where usage='Reuse of species means'")==(1517,777)
        for table,total in [('issue_reviews',55),('journal_rows',131),('photo_labels',15),('searches',577)]:
            assert one('select count(*) from '+table)==(total,)
        assert one("select count(distinct work),count(distinct label) from photo_labels")==(6,15)
        assert not one('select code,pdf_page from issue_queue except select code,pdf_page from issue_reviews')
        assert one("select count(*) from corpus_files where edition='0.11'")==(348,)
        assert len(now['people'])==len({p['name'] for p in now['people']})==26
        unchanged={t:set(c.execute('select * from '+t)) for t in
                   ('works','evidence','roles','appointments','reuse_links','leads','searches','exclusions','sources',
                    'adult_ratios','issue_queue','issue_hits','note_index','note_locations','gbif_raw')}
        changed=[]
        with gzip.open(folder/'audit.jsonl.gz','rt',encoding='utf8') as stream:
            for line in stream:
                t,r=json.loads(line)
                if t in unchanged and tuple(r) not in unchanged[t]:
                    changed.append((t,r[0]))
                    if t=='gbif_raw':
                        assert tuple(r[:-1])==one("select id,doi,year,metadata from gbif_raw where disposition like 'R148.%'")
        assert changed==[('gbif_raw','1d599c49-bff8-3766-b260-c4d64c670ea5')],changed[:8]
    if (version,VERSION)==('0.11','0.12'):
        assert now['ix']==before['ix'] and now['aliases']==before['aliases']
        assert now['queue']==before['queue'] and all(p in now['papers'] for p in before['papers'])
        assert not changes and len(old)==17106 and len(new)==17562
        assert len(counted(new)-counted(old))==444
        assert len({g for w,g in counted(new)}-{g for w,g in counted(old)})==365
        assert len({v[1] for v in new.values()}-{v[1] for v in old.values()})==374
        delta={k:v for k,v in new.items() if k not in old}
        assert Counter(v[0] for v in delta.values())==dict(zip(
            ['R'+str(n) for n in range(194,203)],[6,11,3,1,107,44,271,11,2]))
        assert {(w,k,status) for w,g,k,status,use in delta.values() if status!='Confirmed'}=={
            ('R200',str(n),'Strong candidate') for n in range(41785,41797)}
        def one(sql):return c.execute(sql).fetchone()
        assert one('select count(*) from searches')==(651,)
        assert one("select count(*) from corpus_files where edition='0.12'")==(363,)
        assert one('select count(*),sum(reported),sum(actual),sum(provider) from seg_inputs')==(57,38446,38440,132)
        assert set(c.execute("select distinct g from seg_records where deposit_row is not null"))==set(c.execute("select g from confirmed where work='R198'"))
        assert one('select count(*),count(distinct g),count(distinct deposit_row) from seg_records')==(132,127,107)
        assert one('select count(*),count(clean_row) from venom_sources')==(244,224)
        assert set(c.execute("select distinct g from venom_matches where decision='Supported'"))==set(c.execute("select g from confirmed where work='R200'"))
        assert one("select count(distinct g) from venom_matches join venom_sources using(source_id) where decision='Supported' and clean_row is not null")==(247,)
        assert one('select count(*),count(distinct doi),sum(occurrences) from article_screen')==(105,102,19886)
        assert one('select count(*),count(distinct archive) from archive_screen')==(2971,14)
        assert one("select count(*),count(distinct g) from confirmed where usage='Reuse of species means'")==(1517,777)
        assert len(now['people'])==26 and len(now['names'])==675
        saved={t:set(c.execute('select * from '+t)) for t in
               ('works','evidence','roles','appointments','reuse_links','leads','searches','exclusions','sources','gbif_raw',
                'adult_ratios','issue_queue','issue_hits','note_index','note_locations','issue_reviews','attribution_claims',
                'attribution_exclusions','journal_rows','photo_labels','compilation_downloads','compilation_rows')}
        updated=set()
        with gzip.open(folder/'audit.jsonl.gz','rt',encoding='utf8') as stream:
            for line in stream:
                name,row=json.loads(line)
                if name in saved and tuple(row) not in saved[name]:
                    assert name=='gbif_raw',(name,row[0])
                    latest=c.execute('select * from gbif_raw where id=?',(row[0],)).fetchone()
                    assert latest[:-1]==tuple(row[:-1])
                    updated.add(latest[-1].split('.')[0])
        assert updated=={'R194','R196','R197','R198','R200'}
    if (version,VERSION)==('0.12','0.13'):
        assert before['ix']==now['ix'] and before['queue']==now['queue']
        assert all(now['aliases'][g]==v for g,v in before['aliases'].items())
        added=set(now['aliases'])-set(before['aliases'])
        assert len(added)==8
        assert {t.strip() for g in added for t in now['aliases'][g].split(',')}=={
            *('FMNH '+str(i) for i in range(53807,53830)),'USNM 121185'}
        assert not changes and (len(old),len(new))==(17562,17826)
        delta={k:v for k,v in new.items() if k not in old}
        assert Counter(v[0] for v in delta.values())==Counter(dict(zip(
            ['R'+str(i) for i in range(203,216)],[15,2,1,39,19,8,2,43,0,1,105,0,29])))
        assert {(w,k,status) for w,g,k,status,use in delta.values() if status!='Confirmed'}=={
            ('R210','64614','Strong candidate'),('R213','64613','Strong candidate'),('R213','64614','Strong candidate')}
        assert {(w,k) for w,g,k,status,use in delta.values() if use=='Mention only'}=={('R205','R2728'),('R212','51741')}
        assert len(counted(new)-counted(old))==259 and len({g for w,g in counted(delta)})==243
        assert len({g for w,g in counted(new)}-{g for w,g in counted(old)})==195
        assert len({v[1] for v in new.values()}-{v[1] for v in old.values()})==196
        assert len(now['names'])==712 and len(now['people'])==26
        # Published bylines and stored role rows are unchanged. Only three R201
        # display names are expanded from the second paper with this same team.
        by={p['id']:p for p in now['papers']}
        for p in before['papers']:
            if p['id']=='R201':
                for r in p['roles']:
                    r['name']={'Mario Espinal':'Mario R. Espinal','Carlos O’Reilly':'Carlos M. O’Reilly','Rony Valle':'Rony E. Valle'}.get(r['name'],r['name'])
            assert p==by[p['id']],p['id']
        assert c.execute('select count(*) from searches').fetchone()==(759,)
        assert c.execute("select count(*) from corpus_files where edition='0.13'").fetchone()==(380,)
        assert c.execute("select count(*),count(distinct g) from later_uses").fetchone()==(7,4)
        assert c.execute("select count(*),count(distinct g) from island_transfers").fetchone()==(23,7)
        assert c.execute("select count(*),sum(original!=upper(reported)) from provider_review").fetchone()==(254,43)
        # Compare every prior mutable table other than the per-record screening rollup.
        # Its decisions, by contrast, are compared individually above.
        skip={'snapshot','headers','occurrence','verbatim','records','atlas','screening'}
        tables={t for t, in c.execute("select name from sqlite_master where type='table'")}-skip
        assert all(re.fullmatch('[a-z_]+',t) for t in tables)
        saved={t:set(c.execute('select * from '+t)) for t in tables}
        with gzip.open(folder/'audit.jsonl.gz','rt',encoding='utf8') as stream:
            for line in stream:
                name,row=json.loads(line)
                if name!='screening':assert tuple(row) in saved[name],(name,row[0])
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
