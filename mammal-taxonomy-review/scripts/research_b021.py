"""Follow up the ten unresolved comparisons, keeping the source and earlier decisions read-only."""
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

from research_b009 import ROOT, DB, digest, require
from research_b010 import raw
from research_b015 import readonly
import research_b020 as prior
from extract_b021 import BASE, INPUT, OCC, URLS, EMPTY

OUT=BASE/'CMVP-B021-evidence.sqlite'
LEVELS=['Camel teeth','Beaver jaws','Catalogue only']
SCOPE='Evidence note only'
def load(k):
    return json.loads((BASE/(k+'.json')).read_text('utf8'))

def manifest():
    return {p.name:digest(p)for p in (DB,prior.OUT,INPUT,*(BASE/(k+'.json')for k in ['cases','sources','checks']))}

def controls(rows,ex,sources):
    """Recompute the comparisons at their own level of evidence."""
    ids={r['cat']:k for k,r in rows.items()}
    rec=lambda c:rows[ids[c]]
    publication=ex['publication']
    active=prior.by_specimen()
    require(set(publication['aliases'].values())==active.keys()==publication['events'].keys() and
            len(publication['aliases'])==10 and publication['empty_fields']==EMPTY,'Selection or archive')
    for c,s in [('11748','1928'),('29216','1974'),('47626','1987-08-25'),('46622',''),('46623','')]:
        require(publication['events'][ids[c]]==s,c)
    public=[(s,a,publication['events'][s])for a,s in publication['aliases'].items()]
    occurrences=[]
    counts={'camsites':(38,18,'sites'),'verd':(47,2,'quarry'),'sutton':(26,7,'colorado'),
            'camelstates':(78,5,'nebraska'),'castor':(55,1,'beaver')}
    sets={}
    for k,(n,size,src) in counts.items():
        r=ex['queries'][k]
        require((r['returned'],len(r['rows']),r['url'])==(n,size,sources[src][1]) and r['url']==URLS[k+'.json'],k)
        sets[k]=r['rows']
        occurrences.extend((src,*(v[f]for f in OCC))for v in sets[k])
    previous=prior.load('extract')['chapter']
    require({(x['occurrence_no'],x['collection_no'],x['identified_name'])for x in previous if x['identified_name'].startswith('Procamelus ')}==
            {(x['occurrence_no'],x['collection_no'],x['identified_name'])for x in sets['camsites']},'Chapter index drift')
    regional=[r for r in sets['camsites']if r['early_interval']=='Barstovian' and not r['late_interval']]
    require(all(r['reference_no']=='96578' and r['collection_no']!='18443'for r in sets['camsites']) and
            all(r['identified_name']=='Procamelus occidentalis' and r['state']=='Nebraska' for r in regional) and
            Counter((r['county'],r['member'])for r in regional)=={('Brown',"Devil's Gulch"):4,
            ('Brown','Crookston Bridge'):1,('Cherry',"Devil's Gulch"):1},'Regional comparison')
    require([r['occurrence_no']for r in regional if r['collection_name']=='Sawyer Quarry']==['2081405'] and
            'Crookston Bridge' in ex['sawyer'],'Member caution')
    knox=sets['camelstates']
    require(len({r['collection_no']for r in knox})==4 and all(r['county']=='Knox'and
            r['accepted_name']=='Procamelus occidentalis' and r['reference_no']!='96578' for r in knox),'Knox County')
    for r in sets['verd']:
        require(r['collection_no']=='18443' and r in knox+sets['castor'],'Site index')
        if r['occurrence_no']=='187295':
            require(r['identified_name']=='Procamelus cf. grandis' and r['difference']=='subjective synonym of'
                    and not r['reid_no'] and r['ref_pubyr']=='1969','Camel comparison')
        else:
            require(r['occurrence_no']=='187278' and r['reid_no']=='22589'and r['reference_no']=='31435','Beaver revision')

    jaws=[]
    for c,side,span in [('18876','L','p4–m2'),('18877','L','m2–m3'),('18878','R','p4–m1'),('19672','R','M1–M2')]:
        r=rec(c)
        m=re.search(r'\b([LR]) ([MP]/\d|M\d/)-([MP]/\d|M\d/);',r['prep'])
        require(m and r['nam']=='Eucastor' and r['field']=='30/66',c)
        tooth=lambda s:(s[0].lower()+s[2])if s[1]=='/' else s[:2]
        jaws.append((r['sid'],m[1],tooth(m[2])+'–'+tooth(m[3]),side,span))
    require([r[1:] for r in jaws]==[('L','p4–m2','L','p4–m2'),('R','m1–m2','L','m2–m3'),
           ('L','p4–m1','R','p4–m1'),('R','M1–M2','R','M1–M2')],'Tooth positions')
    models=[]
    for title,change in [('Catalogue',set()),('Reverse all',{0,1,2,3}),('Reverse lower only',{0,1,2}),('Reverse disputed pair',{1,2})]:
        equal=[(a==b) != (i in change) for i,(_,a,_,b,_) in enumerate(jaws)]
        both=[yes and row[2]==row[4] for yes,row in zip(equal,jaws)]
        models.append((title,sum(equal),sum(both),', '.join(rows[row[0]]['cat'] for ok,row in zip(both,jaws) if not ok)))
    require([r[1:3]for r in models]==[(2,2),(2,1),(3,2),(4,3)] and models[-1][3]=='18877','Side test')
    teeth=[]
    for c,prep,certain,possible in [('19620','R P3/-M2/','P3 P4 M1 M2',''),
                ('19621','MAX FRAG, R P2/-P4/ (P4/ PROBABLY ASSOCIATED)','P2 P3','P4'),('19622','M#/','','')]:
        r=rec(c)
        require(r['prep']==prep+';cast: NO' and r['field']=='30/66' and r['nam']=='Procamelus',c)
        teeth.append((ids[c],'R' if certain else '',certain,possible))
    require(set(teeth[0][2].split())&set(teeth[1][2].split())=={'P3'},'Right upper overlap')
    colo=[r for r in rows.values()if r['loc'].startswith('USA | COLORADO |') and r['ep']=='Oligocene'
          and r['hc'].split(' | ')[:3]==['MAMMALIA','RODENTIA','CRICETIDAE']]
    require(Counter(r['nam']for r in colo)=={'Eumys':58,'Eumys elegans':2,'Cricetidae':3} and
            sum(r['nam'].startswith('Eumys') and r['loc'].endswith(' | MELLINGER LOCALITY')for r in colo)==42 and
            {r['cat']for r in colo if r['loc']==rec('29216')['loc']}=={'29216','29231','29232','29237'},'Colorado records')
    require(Counter(r['accepted_name'].split()[0]for r in sets['sutton'])=={'Eumys':4,'Scottimus':2,'Wilsoneumys':1}
            and all(r['collection_name'].startswith(('Cedar Creek','Vista'))for r in sets['sutton']),'Colorado index')
    lagny=sorted((r for r in rows.values()if r['loc']==rec('47626')['loc']),key=lambda r:r['cat'])
    codes=[(r['sid'],f) for r in lagny for f in r['field'].split(', ')]
    gaps=[r for r in rows.values()if '_' in r['prep']]
    require(Counter(f for s,f in codes)=={'70-3':1,'70-4':1,'70-5':2,'70-6':2,'70-7':1}and
            len(lagny)==6 and all(r['donor']=='GERMAIN COLLECTION' for r in lagny) and len(gaps)==261 and
            [r['cat']for r in gaps if re.search(r'\d+ _ M/#',r['prep'])]==['47626'] and
            rec('20873')['prep'].startswith('_ L M/2-M/3;'),'Germain comparisons')
    require(all(rec(c)['donor']=='CHILDS FRICK: GIFT' and rec(c)['prep'].endswith('cast: YES')
                for c in ['11746','11747','11748']) and rec('11746')['nam']=='Tomarctus brevirostris'
            and rec('11747')['nam']=='Amphicyon frendens' and rec('11748')['nam']=='Amphicyon confertus','Cast context')
    validation=[('M1',33,31),('m1',31,30),('P4',30,29),('M2',27,29),('p4',28,27),('m2',25,24)]
    reference=[(p,c,l,c+l,66)for p,c,l in validation]
    require([r[3]for r in reference]==[64,61,59,56,55,49],'Table 1 totals')
    return (set(x['sid']for x in colo+gaps)|{k for k,_ in codes}|{ids['20873']},
            dict(aliases=public,occurrences=occurrences,jaws=jaws,side_tests=models,upper_teeth=teeth,
                 colorado=[(r['sid'],)for r in sorted(colo,key=lambda r:r['sid'])],
                 marks=[(r['sid'],)for r in sorted(gaps,key=lambda r:r['sid'])],lagny=codes,procyon=reference))

def derive():
    m=manifest()
    require(m[DB.name]=='4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885' and
            m[prior.OUT.name]=='43772d34552d57b21dba853fca6d9fd254e14e21ca6b6908a480cb0ca3a7331f','Earlier evidence changed')
    with readonly(DB)as db:rows=raw(db)
    checks,cases,sources,ex=map(load,['checks','cases','sources','extract'])
    old=prior.by_specimen()
    require(old.keys()==checks.keys()and len(rows)==66463 and len({v['gid']for v in old.values()})==7,'Selection')
    require(Counter(v['case']for v in old.values())==dict(camel=3,beaver=2,frick=1,flats=1,coon=2,lagny=1),'Scope')
    require({k for v in cases.values()for k in v['sources']}==sources.keys()and all(url.startswith('https://')
            and len(url)<256 and not re.search(r'["\s]',url)for label,url,loc in sources.values()),'Citations')
    require(sum(len(cases[v['case']]['sources'])for v in checks.values())==66 and all(1<=len(q["sources"])<=8 for q in cases.values()),"Reference count")
    data={}
    for k,o in old.items():
        c=checks[k]
        q=cases[c['case']]
        r=rows[k]
        require((r['cat'],r['gid'],r['op'],r['flag'],o['case'])==(c['cat'],o['gid'],o['op'],'',c['case']),k)
        require(k not in c['related'] and len(set(c['related']))==len(c['related'])and set(c['related'])<=rows.keys(),k)
        level=o['level']
        data[k]=dict(id='CMVP-ST-'+k[5:],sid=k,gid=o['gid'],op=o['op'],prior=o['id'],level=level,
            scope=SCOPE,decision='Pending',qualifier=o['qualifier'],refs=[sources[i]for i in q['sources']],
            **{i:c[i]for i in ['material','finding','follow','need','case','related']},
            **{i:q[i]for i in ['result','topic','context','limit']})
    related,tests=controls(rows,ex,sources)
    ids=set(old)|related|{sid for v in data.values()for sid in v['related']}
    records=[tuple(rows[k][j]for j in 'sid gid op cat nam hc prep loc field flag oid ep'.split())for k in sorted(ids)]
    findings=[(v['id'],k,v['prior'],v['case'],v['level'],v['material'],v['finding'],v['follow'],v['need'],
               v['qualifier'],v['decision'],None,i)for i,(k,v)in enumerate(data.items(),1)]
    return data,dict(provenance=list(m.items()),specimens=records,
        questions=[(k,v['topic'],v['result'],v['context'],v['limit'],SCOPE)for k,v in cases.items()],
        findings=findings,sources=[(k,*s)for k,s in sources.items()],
        citations=[(v['id'],i,x)for v in data.values()for i,x in enumerate(cases[v['case']]['sources'],1)],
        related=[(v['id'],i,x)for v in data.values()for i,x in enumerate(v['related'],1)],
        **tests)

SCHEMA=prior.SCHEMA.split('create table jaw_measurements')[0]+"""
create table aliases(specimen_id text primary key references specimens,alias text unique,event_date text);
create table occurrences(reference_id text references sources,"""+', '.join(k+' text' for k in OCC)+""",
    primary key(reference_id,occurrence_no,reid_no));
create table jaws(specimen_id text primary key references specimens,catalogue_side text,catalogue_span text,printed_side text,printed_span text);
create table side_tests(scenario text primary key,sides_in_agreement int,complete_agreements int,remaining_conflicts text);
create table upper_teeth(specimen_id text primary key references specimens,side text,recorded_positions text,association_uncertain text);
create table colorado(specimen_id text primary key references specimens);
create table marks(specimen_id text primary key references specimens);
create table lagny(specimen_id text references specimens,field_code text,primary key(specimen_id,field_code));
create table procyon(position text primary key,cancrivorus int,lotor int,correct int,sample int);
create view review as select * from findings join specimens using(specimen_id) join questions using(question_id);
"""
EXPORTS={'review':'select * from review order by position',
         'jaw_controls':'select catalogue,jaws.* from jaws join specimens using(specimen_id) order by catalogue',
         'side_tests':'select * from side_tests order by rowid',
         'regional_records':'select * from occurrences order by reference_id,collection_name,occurrence_no',
         'sources':'select * from sources order by reference_id'}

def by_specimen(path=OUT):
    with readonly(path)as db:
        require(db.execute('pragma integrity_check').fetchone()[0]=='ok'and not db.execute('pragma foreign_key_check').fetchall(),'Integrity')
        require(dict(db.execute('select * from provenance'))==manifest(),'Inputs changed')
        require(db.execute("select count(*) from review where decision='Pending' and notes is null and type_flag=''").fetchone()[0]==10,'Decision change')
        data={x['sid']:dict(x,refs=[],related=[])for x in db.execute("""select finding_id id,specimen_id sid,identification_id gid,
          opinion_id op,previous_finding_id prior,question_id as "case",category level,topic,result,context,material,
          evidence_limit as "limit",observation finding,proposal follow,next_step need,qualifier,decision,scope from review order by position""")}
        for k,a,b,c in db.execute("""select specimen_id,label,url,locator from citations c join sources using(reference_id)
                                 join findings using(finding_id) order by c.position"""):
            data[k]['refs'].append([a,b,c])
        for k,t in db.execute('select specimen_id,other_specimen_id from related r join findings using(finding_id) order by r.position'):
            data[k]['related'].append(t)
    return data

def run(check):
    data,tables=derive()
    with tempfile.TemporaryDirectory(dir=BASE)as work:
        path=OUT if check else Path(work)/OUT.name
        if not check:
            require(not OUT.exists(),'Keep existing evidence and decisions')
            with closing(sqlite3.connect(path))as db:
                db.execute('pragma foreign_keys=on')
                db.executescript(SCHEMA)
                for key,values in tables.items():
                    db.executemany('insert into '+key+' values('+','.join('?'*len(values[0]))+')',values)
                db.commit()
        require(by_specimen(path)==data,'Review differs')
        with readonly(path)as db:
            for key,values in tables.items():
                require([tuple(r)for r in db.execute('select * from '+key+' order by rowid')]==values,key)
            for k,query in EXPORTS.items():
                rs=db.execute(query)
                with (Path(work)/(k+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
                    w=csv.writer(f)
                    w.writerow([c[0]for c in rs.description])
                    w.writerows(rs)
        for p in Path(work).iterdir():
            dest=BASE/p.name
            if check or dest.exists():require(dest.exists()and digest(dest)==digest(p),'Preserve '+p.name)
        if not check:
            for p in Path(work).iterdir():
                if not (BASE/p.name).exists():p.replace(BASE/p.name)
    print({k:len(v)for k,v in tables.items()},digest(OUT))

if __name__=='__main__':
    require(sys.argv[1:]in (['check'],['build']),'Use check or build')
    run(sys.argv[1]=='check')
