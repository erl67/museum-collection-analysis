"""Follow up the ten unresolved comparisons, keeping the source and earlier decisions read-only."""
from collections import Counter
from contextlib import closing
import csv
from itertools import permutations
import json
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

from research_b009 import ROOT, DB, digest, require
from research_b010 import raw
from research_b015 import readonly
import research_b019 as prior
from extract_b020 import BASE, INPUT, FIELDS

OUT=BASE/'CMVP-B020-evidence.sqlite'
LEVELS=['Camel teeth','Beaver jaws','Catalogue only']
SCOPE='This specimen only'
def load(k):
    return json.loads((BASE/(k+'.json')).read_text('utf8'))

def manifest():
    return {p.name:digest(p)for p in (DB,prior.OUT,INPUT,*(BASE/(k+'.json')for k in ['cases','sources','checks','measurements']))}

def distance(a,b):
    # Single letter insertions, deletions and substitutions. No automatic spelling normalization.
    prev=list(range(len(b)+1))
    for i,x in enumerate(a):
        cur=[i+1]
        for j,y in enumerate(b):
            cur.append(min(1+cur[-1],1+prev[j+1],prev[j]+(x!=y)))
        prev=cur
    return prev[-1]

def jaw_test(rows,measures):
    # Only test explicitly described, tooth-bearing mandibular rows. No printed side inferred for CM 18875.
    observed={rows[k]['cat']:(side,span)for k,side,span,*_ in prior.jaw_tests(rows)if span}
    require(set(observed)==set('18875 18876 18877 18878'.split()),'Jaw set')
    d={m[0]:m[1:]for m in measures}
    require({k for k in d if k.startswith('CM ')}=={'CM 18875','CM 18876','CM 18878'},'Measured p4')
    require(d['F:AM 64966 R'][1]==d['F:AM 64966 L'][1]==4.47 and
            [round(a-b,2)for a,b in zip(d['CM 18878'],d['CM 18876'])]==[0.22,0.83,0.27],'Table 2')
    tests=[]
    for a,b,c,e in permutations(sorted(observed)):
        # Map printed numbers 18875, 18876, 18877, 18878 to possible catalogue entries.
        p4=all(observed[k][1].startswith('p4')for k in (a,b,e)) and observed[c][1].startswith('m')
        short=p4 and observed[e][1]=='p4–m1'
        kept=short and observed[b]==('L','p4–m2')
        exact=kept and observed[c]==prior.PRINTED['18877'] and observed[e]==prior.PRINTED['18878']
        tests.append((*(a,b,c,e),*map(int,[p4,short,kept,exact])))
    require([len(tests)]+[sum(r[i]for r in tests)for i in range(4,8)]==[24,6,2,1,0] and
            [r[:4]for r in tests if r[6]]==[tuple(sorted(observed))],'Assignment tests')
    return tests

def check_index(ex):
    r=ex['chapter']
    require(len(r)==len({x['occurrence_no']for x in r})==38 and
            all(x['reference_no']=='96578'and x['collection_no']!='18443'for x in r),'Chapter coverage')
    camel=[x for x in r if x['identified_name'].startswith('Procamelus ')]
    require(Counter(x['identified_name']for x in camel)=={'Procamelus occidentalis':15,'Procamelus webbi':3} and
            sum(bool(x['reid_no'])for x in camel)==5,'Chapter identification count')
    require(Counter((x['identified_name'],x['early_interval'],x['late_interval'])for x in camel)=={
        ('Procamelus occidentalis','Barstovian',''):6,('Procamelus occidentalis','Clarendonian',''):7,
        ('Procamelus occidentalis','Clarendonian','Hemphillian'):2,('Procamelus webbi','Hemphillian',''):3},'Interval coverage')
    names={v['collection_no']:v['collection_name']for v in ex['collections']}
    require(names['18443']=='Verdigre Quarry' and 'Black Hawk Ranch'in names['19185'] and
            len({names[y['collection_no']]for y in camel})==18,'Collection names')
    h={(x['occurrence_no'],x['reid_no']):x for x in ex['history']}
    require([x for x in h if x[0]=='187295']==[('187295','')],'Verdigre history')
    for no,rev,site,name,ref in [
        ('187295','','18443','Procamelus cf. grandis','5714'),
        ('191104','','19185','Procamelus cf. grandis','2902'),
        ('191104','43617','19185','Procamelus occidentalis','96578'),
        ('187278','','18443','Eucastor sp.','5714'),('187278','22589','18443','Eucastor tortus','31435'),
        ('838491','','18443','Prodipoides burgensis','31435')]:
        rec=h[no,rev]
        require((rec['collection_no'],rec['identified_name'],rec['reference_no'])==(site,name,ref),no)
    require(h['187295','']['early_interval']=='Barstovian'and h['187295','']['accepted_name']=='Procamelus occidentalis' and
            all(h[x['occurrence_no'],x['reid_no']]==x for x in camel if x['reid_no']),'Indexed names')
    ops={r['opinion_no']:r for r in ex['opinions']}
    require(ops['1030817']['status']=='subjective synonym of' and ops['1030817']['taxon_name']=='Procamelus grandis'
            and ops['1030817']['parent_name']=='Procamelus occidentalis'and
            [ops[k]['pages']for k in ['1030811','1030812','1030817','1030820']]==['181','181','181','186'],'Names')
    require([ops[k]['parent_name']for k in ['968346','474703']]==['Canidae','Amphicyonidae'],'Family')
    m=ex['mammals']
    require(m['rows']==66616 and sum(m['procyon'].values())==101 and not any(m['hits'].values()) and
            len(ex['procyon'])==13 and all('ursanus'not in str(r).lower() for r in ex['procyon']),'Name lookup')
    return [(s,names.get(x['collection_no'],''),*x.values()) for s in ['chapter','history']for x in ex[s]]

def controls(rows,pub,active):
    def fourth(v):
        parts=v['hc'].split(' | ')
        return parts[3] if len(parts)>=4 else ''
    counts=Counter(fourth(x)for x in rows.values() if fourth(x))
    near=sorted((name,n,distance('ELIMYS',name))for name,n in counts.items()if distance('ELIMYS',name)<=2)
    require(len(counts)==1958 and {r[0]for r in near if r[2]==1}=={'ELIOMYS'} and
            {r[0] for r in near if r[2]==2}=={'PLIOMYS','EUMYS','EOMYS','PERIMYS'} and
            [s for s in counts if 'LI'in s and s.replace('LI','U')in counts]==['ELIMYS'],'Spelling controls')
    def cats(fn):return {r['cat']for r in rows.values()if fn(r)}
    by_cat={rows[k]['cat']:rows[k]for k in pub['records']}
    require(cats(lambda x:x['loc']==by_cat['29216']['loc']and fourth(x)=='EUMYS')=={'29231','29232','29237'}and
            counts['EUMYS']==930 and counts['PLIOMYS']==1 and 'POLAND' in by_cat['20209']['loc'] and
            by_cat['20209']['ep']=='Pleistocene','Flats comparisons')
    group=[x for x in rows.values()if x['donor']=='GERMAIN COLLECTION']
    require(len(group)==77 and {r['cat']for r in group if re.fullmatch(r'JAW WITH 2( _)? M/#;cast: NO',r['prep'])}
            =={'47625','47626'},'Germain jaws')
    lagny=[x for x in group if x['loc']==by_cat['47626']['loc']]
    require(len(lagny)==6 and sorted(re.findall(r'70-(\d+)',','.join(r['field']for r in lagny)))==list('3455667')
            and all(by_cat[k]['field']==code and 'NEBRASKA'in by_cat[k]['loc']for k,code in
                [('47639','57-4'),('47625','57-5'),('47640','57-6')]),'Field numbers')
    casts=[x for x in rows.values()if x['cat'].isdigit()and 46609<=int(x['cat'])<=46636]
    require(Counter(v['ep']for v in casts)=={'Eocene':14,'Paleocene':3,'':11}and
            all('cast: YES' in v['prep']for v in casts),'Cast series')
    amph=cats(lambda x:fourth(x)=='AMPHICYON')
    require(len(amph)==7 and amph<=by_cat.keys()and active<=pub['records'].keys(),'Archive selection')
    result=[]
    for k,runs in pub['records'].items():
        row=rows[k]
        require([v for vs,_ in runs for v in vs]==list(pub['versions'])and len(pub['versions'])==6,k)
        for vs,values in runs:
            a=dict(zip(FIELDS,values,strict=True))
            require((a['scientificName'],a['higherClassification'],a['fieldNumber'])==(row['nam'],row['hc'],row['field']),k)
            if row['cat']in amph:require(a['family']=='Canidae'and row['family']=='AMPHICYONIDAE',k)
            if row['cat']=='29216':require((a['genus'],a['taxonRank'])==('','family'),k)
            if row['cat']=='11748':require(a['eventDate']=='1928',k)
            if row['cat']in ('47625','47626'):
                require(a['eventDate']=='1987-08-25'and a['verbatimLocality']==row['loc'],k)
            result.extend((k,v,*values)for v in vs)
    require(len(result)==150,'Publication count')
    return near,result

def derive():
    m=manifest()
    require(m[DB.name]=='4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885' and
            m[prior.OUT.name]=='4ce07d644a5a040b95e64f477671ada6901e8f956289bbf1c2389d4ecab0ff7c','Earlier evidence changed')
    with readonly(DB)as db:rows=raw(db)
    checks,cases,sources,ex,measured=map(load,['checks','cases','sources','extract','measurements'])
    old={k:v for k,v in prior.by_specimen().items()if v['level']in ('Procamelus',*LEVELS[1:])}
    require(old.keys()==checks.keys()and len(rows)==66463 and len({v['gid']for v in old.values()})==7,'Selection')
    require(Counter(v['case']for v in old.values())==dict(camel=3,beaver=2,frick=1,flats=1,coon=2,lagny=1),'Scope')
    require({k for v in cases.values()for k in v['sources']}==sources.keys()and all(url.startswith('https://')
            and len(url)<256 and not re.search(r'["\s]',url)for label,url,loc in sources.values()),'Citations')
    data={}
    for k,o in old.items():
        c=checks[k]
        q=cases[c['case']]
        r=rows[k]
        require((r['cat'],r['gid'],r['op'],r['flag'],o['case'])==(c['cat'],o['gid'],o['op'],'',c['case']),k)
        require(k not in c['related'] and len(set(c['related']))==len(c['related'])and set(c['related'])<=rows.keys(),k)
        level=LEVELS[0]if o['case']=='camel'else o['level']
        data[k]=dict(id='CMVP-EF-'+k[5:],sid=k,gid=o['gid'],op=o['op'],prior=o['id'],level=level,
            scope=SCOPE,decision='Pending',qualifier=o['qualifier'],refs=[sources[i]for i in q['sources']],
            **{i:c[i]for i in ['material','finding','follow','need','case','related']},
            **{i:q[i]for i in ['result','topic','context','limit']})
    near,archive=controls(rows,ex['published'],set(old))
    indexes=check_index(ex)
    ids=set(ex['published']['records'])|{sid for v in data.values()for sid in v['related']}
    records=[tuple(rows[k][j]for j in 'sid gid op cat nam hc prep loc field flag oid ep'.split())for k in sorted(ids)]
    findings=[(v['id'],k,v['prior'],v['case'],v['level'],v['material'],v['finding'],v['follow'],v['need'],
               v['qualifier'],v['decision'],None,i)for i,(k,v)in enumerate(data.items(),1)]
    return data,dict(provenance=list(m.items()),specimens=records,
        questions=[(k,v['topic'],v['result'],v['context'],v['limit'],SCOPE)for k,v in cases.items()],
        findings=findings,sources=[(k,*s)for k,s in sources.items()],
        citations=[(v['id'],i,x)for v in data.values()for i,x in enumerate(cases[v['case']]['sources'],1)],
        related=[(v['id'],i,x)for v in data.values()for i,x in enumerate(v['related'],1)],
        jaw_measurements=list(map(tuple,measured)),assignments=jaw_test(rows,measured),
        published=archive,spellings=near,occurrences=indexes,opinions=[tuple(x.values())for x in ex['opinions']])

SCHEMA="""
create table provenance(file text primary key,sha256 text not null);
create table specimens(specimen_id text primary key,identification_id text,opinion_id text,catalogue text,original_name text,
 classification text,preparation text,locality text,field_number text,type_flag text,occurrence_id text,original_epoch text);
create table questions(question_id text primary key,topic text,result text,context text,evidence_limit text,scope text);
create table findings(finding_id text primary key,specimen_id text unique references specimens,previous_finding_id text unique not null,
 question_id text references questions,category text,material text,observation text,proposal text,next_step text,qualifier text,
 decision text not null default 'Pending' check(decision in ('Pending','Approved','Declined','Deferred')),notes text,position integer unique);
create table sources(reference_id text primary key,label text,url text unique,locator text);
create table citations(finding_id text references findings,position integer,reference_id text references sources,
 primary key(finding_id,position),unique(finding_id,reference_id));
create table related(finding_id text references findings,position integer,other_specimen_id text references specimens,
 primary key(finding_id,position),unique(finding_id,other_specimen_id));
create table jaw_measurements(specimen text primary key,p4_length_mm real,p4_width_mm real,incisor_width_mm real);
create table assignments(for_18875 text,for_18876 text,for_18877 text,for_18878 text,p4_fit integer,short_row_fit integer,
 relaxed_fit integer,exact_fit integer,primary key(for_18875,for_18876,for_18877,for_18878));
create table published(specimen_id text references specimens,release text,"""+', '.join(k+' text'for k in FIELDS)+""",primary key(specimen_id,release));
create table spellings(classification_entry text primary key,total integer,edits integer);
create table occurrences(sample text,collection_name text,occurrence_no text,reid_no text,collection_no text,identified_name text,
 accepted_name text,ref_author text,ref_pubyr text,reference_no text,early_interval text,late_interval text,primary key(sample,occurrence_no,reid_no));
create table opinions(opinion_no text primary key,taxon_name text,status text,parent_name text,author text,pubyr text,pages text,reference_no text);
create view review as select * from findings join specimens using(specimen_id) join questions using(question_id);
"""
EXPORTS={'review':'select * from review order by position',
         'assignments':'select * from assignments order by for_18875,for_18876,for_18877,for_18878',
         'quarry_history':"select * from occurrences where sample='history' or identified_name like 'Procamelus %' order by sample,occurrence_no,reid_no",
         'identifications':'select identification_id,original_name,count(*) as records from review group by identification_id,original_name order by identification_id'}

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
