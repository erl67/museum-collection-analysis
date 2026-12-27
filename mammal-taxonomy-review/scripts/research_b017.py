"""Additional source checks and a separate Verdigre age review. No source or decision updates."""
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path
import csv
import gzip
import json
import re
import sqlite3
from urllib.parse import urlsplit, parse_qs
import sys
import tempfile

import research_b016 as prior
from research_b009 import DB, ROOT, digest, require
from research_b010 import raw, EXTRACT
from research_b015 import readonly

BASE=ROOT/'research/B017'
OUT=BASE/'CMVP-B017-evidence.sqlite'
LEVELS=['Numbered account','Published context','Catalogue comparison']
AGE=['Numbered specimen','Anatomy conflict','Field series']
CONFLICT='Conflicting accounts'
VOLE='Synonym proposal'
VERDIGRE='USA | NEBRASKA | VERDIGRE QUARRY, ORCHARD'

def manifest():
    files=[DB,prior.OUT,EXTRACT,*(BASE/(k+'.json')for k in ('sources','priority','checks'))]
    return {p.name:digest(p) for p in files}

def load(name):
    return json.loads((BASE/(name+'.json')).read_text('utf8'))

def derive():
    before=prior.read()
    sources=load('sources')
    with readonly(DB) as db:
        rows=raw(db)
        meta={s:(q or '',date or '') for s,q,date in db.execute("""
        select specimen_id,identificationQualifier,verbatimEventDate from source_values join screening using(source_row)
        where disposition='included'""")}
    bycat=defaultdict(list)
    for k,v in rows.items():
        bycat[v['cat']].append(k)
    def key(n):
        match=bycat[str(n)]
        require(len(match)==1,'Ambiguous catalogue key '+str(n))
        return match[0]
    checks=load('checks')
    priority=load('priority')
    require(set(map(key,checks))=={k for k,r in before.items()if r['level']==LEVELS[2]},'Comparison queue')
    require({key(r[0])for r in priority}=={k for k,r in before.items()if r['result']in (CONFLICT,VOLE)},'Focused review')
    data={}
    def add(n,scope,level,result,topic,note,act,need,refs,related):
        k=key(n)
        r=rows[k]
        earlier=before[k]['id'] if scope!='Age' else ''
        linked=list(map(key,related))
        fid='CMVP-'+('VD' if scope=='Age'else 'FE')+'-'+k[5:]
        require(fid not in data and not r['flag'] and k not in linked and len(linked)==len(set(linked)),n)
        require(len(refs)==len(set(refs)) and 1<=len(refs)<=3 and set(refs)<=sources.keys(),n)
        if earlier:
            require((before[k]['gid'],before[k]['op'],before[k]['qualifier'])==(r['gid'],r['op'],meta[k][0]),n)
        if level==LEVELS[2]:
            require(sources[refs[0]][1]==before[k]['refs'][0][1],n)
        data[fid]=dict(id=fid,sid=k,gid=r['gid'],op=r['op'],scope=scope,prior=earlier,level=level,result=result,topic=topic,
           finding=note,follow=act,need=need,qualifier=meta[k][0],decision='Pending',related=linked,sources=refs)
    for n,result,topic,note,act,need,refs,related in priority:
        scope='Account' if before[key(n)]['result']==CONFLICT else 'Vole'
        add(n,scope,'Conflicting account' if scope=='Account'else 'Vole comparison',result,topic,note,act,need,refs.split(),related)
    for n,parts in checks.items():
        add(n,'Comparison',*parts)
    # Verify against the publisher's longer age fields. No normalization enters the catalogue.
    with gzip.open(EXTRACT,'rt',encoding='utf-8-sig',newline='') as stream:
        published={a[0]:a[1:] for a in csv.reader(stream,delimiter='\t')if a[0]in rows}
    site={s for s,v in rows.items()if v['loc']==VERDIGRE}
    series={k for k in site if rows[k]['field']=='30/66'}
    require(len(site)==138 and len(series)==130 and len({rows[k]['gid']for k in series})==31,'Verdigre population')
    require({rows[k]['cat']for k in site-series}=={str(i)for i in range(42286,42294)},'Other Verdigre material')
    require({rows[k]['cat']for k in series&before.keys()}=={'18837','19626','19627','19628'},'Overlapping cases')
    links={
    '18875':('Korth places CM 18875 at Verdigre in the Devil’s Gulch Member of the Valentine Formation. He lists mandibles with teeth collectively. The right side and p4–m2 come from the catalogue.','JAW, R P/4-M/2'),
    '18876':('Korth’s left lower jaw with p4–m2 agrees with the side and tooth positions here. The geographic account places the CM material at Verdigre.','JAW L P/4-M/2'),
    '18877':('Korth places this number at Verdigre but describes a left lower jaw with m2–m3. The catalogue records a right jaw with m1–m2. Check both side and tooth position.','JAW FRAG, R M/1-M/2'),
    '18878':('Korth places this number at Verdigre and lists p4–m1 on the right. The catalogue has the same teeth on the left. Check the side on the actual fragment.','JAW, L P/4-M/1'),
    '19672':('Korth’s partial upper jaw with right M1–M2 agrees with this record. The geographic account places the CM material at Verdigre.','MAX, R M1/-M2/')}
    for k in sorted(series):
        r=rows[k]
        n=r['cat']
        require((r['ep'],r['form'],r['member'])==('Eocene','VALENTINE','') and
            published[k]==[r['oid'],'CENOZOIC','TERTIARY','MIDDLE EOCENE','BARSTOVIAN'],n)
        date='1966'if n=='18855'else '31 Aug 1966'
        require(meta[k][1]==date,n)
        if n in links:
            extra,prep=links[n]
            require(r['prep'].split(';')[0]==prep and r['nam']=='Eucastor',n)
        else:
            extra='Five published beaver numbers connect this field series to the middle Miocene Valentine Formation. The age comparison here rests on the shared site, unit and field number.'
            if n=='18855':extra+=' This record gives only the year.'
        result=AGE[1]if n in ('18877','18878')else AGE[0]if n in links else AGE[2]
        add(n,'Age','Verdigre age',result,'Field 30/66 · Eocene and Barstovian',
            'The catalogue says Eocene. The publisher pairs Middle Eocene with Barstovian, a Miocene interval. '+extra,
            'Consider middle Miocene, Barstovian, for the age only after verifying the field label. Preserve both source readings. Leave the identification, anatomy and member unchanged.',
            'Jaw and field label' if result==AGE[1] else 'Field register',
            ['ver','ver2','pb18443'],[v for v in links if v!=n])
    require(len(data)==615 and len({x['sid']for x in data.values()})==611,'Distinct specimens')
    require(len({x['gid'] for x in data.values() if x['scope']=='Comparison'})==116,'Group population')
    require(set(sources)=={s for x in data.values() for s in x['sources']},'Unused source')
    for label,url,loc in sources.values():
        require(label and loc and url.startswith('https://')and len(url)<=255 and '"'not in url+label,url)
    return data,rows,sources,meta,published

SCHEMA="""
create table provenance(file text primary key,sha256 text not null);
create table specimens(specimen_id text primary key,identification_id text not null,opinion_id text not null,
 catalogue text,original_name text,qualifier text,preparation text,locality text,field_number text,type_flag text,
 occurrence_id text,formation text,original_epoch text,event_date text);
create table findings(finding_id text primary key,specimen_id text not null references specimens,previous_finding_id text unique,
 scope text not null check(scope in ('Account','Vole','Comparison','Age')), evidence_level text,result text,
 question_or_usage text,evidence text,proposal text,next_step text,
 decision text not null default 'Pending' check(decision in ('Pending','Approved','Declined','Deferred')),notes text,
 unique(specimen_id,scope),check((scope='Age')=(previous_finding_id is null)));
create table sources(reference_id text primary key,label text,url text,locator text);
create table citations(finding_id text references findings,position integer,reference_id text references sources,
 primary key(finding_id,position),unique(finding_id,reference_id));
create table related(finding_id text references findings,position integer,other_specimen_id text references specimens,
 primary key(finding_id,position),unique(finding_id,other_specimen_id));
create table age_evidence(finding_id text primary key references findings,publisher_epoch text,publisher_age text,
 proposed_epoch text,proposed_age text);
create view review as select * from findings join specimens using(specimen_id) left join age_evidence using(finding_id);
create view coverage as select scope,identification_id,opinion_id,original_name,count(*) records,
 sum(evidence_level='Numbered account') numbered,sum(evidence_level='Published context') context,
 sum(evidence_level='Catalogue comparison') catalogue_only from review group by scope,identification_id;
create view vole_comparisons as select finding_id,previous_finding_id,specimen_id,identification_id,original_name,
 'Alexandromys oeconomus' as comparison_name, 'Earlier name proposal only. Identification unresolved.' as limits,
 decision,notes from review where scope='Vole';
"""

def read(path=OUT):
    with readonly(path)as db:
        require(db.execute('pragma integrity_check').fetchone()[0]=='ok' and not db.execute('pragma foreign_key_check').fetchall(),'Database integrity')
        require(dict(db.execute('select * from provenance'))==manifest(),'Inputs changed. Preserve existing decisions.')
        require(db.execute("""select count(*) from review where decision='Pending' and notes is null and type_flag=''
          and ((scope='Age' and proposed_epoch='Middle Miocene' and proposed_age='Barstovian') or scope!='Age')""").fetchone()[0]==615,'Decision or age mismatch')
        out={r['id']:dict(r,related=[],refs=[])for r in db.execute("""select finding_id id,specimen_id sid,identification_id gid,
          opinion_id op,scope,coalesce(previous_finding_id,'') prior,evidence_level level,result,question_or_usage topic,
          evidence finding,proposal follow,next_step need,qualifier,decision from review order by
          case scope when 'Account' then 1 when 'Vole' then 2 else 3 end,
          case evidence_level when 'Numbered account' then 1 when 'Published context' then 2 else 3 end,
          case result when 'Anatomy conflict' then 1 when 'Numbered specimen' then 2 else 3 end,
          result,original_name,cast(catalogue as integer),specimen_id""")}
        for a,b,c,d in db.execute('select finding_id,label,url,locator from citations join sources using(reference_id) order by finding_id,position'):
            out[a]['refs'].append([b,c,d])
        for a,b in db.execute('select finding_id,other_specimen_id from related order by finding_id,position'):
            out[a]['related'].append(b)
        require(Counter(x['scope'] for x in out.values())==dict(Account=10,Vole=4,Comparison=471,Age=130),'Coverage')
        require(all(x['refs']for x in out.values()),'Missing source')
        return out

def sets(data):
    return tuple({x['sid']:x for x in data.values()if (x['scope']=='Age')==age}for age in [False,True])

EXPORTS={'identifications':'select * from coverage order by scope,records desc,identification_id',
         'specimens':"""select *, (select group_concat(other_specimen_id,' | ') from
             (select other_specimen_id from related where related.finding_id=review.finding_id order by position)) related_ids,
             (select group_concat(url,' | ') from (select url from citations join sources using(reference_id)
             where citations.finding_id=review.finding_id order by position)) links from review order by finding_id""",
         'references':'select * from sources order by reference_id'}

def check_source_links(sources, *, cache=None):
    """Check every site and occurrence pointer. Optionally compare the cached public API responses."""
    sites=set()
    occurrences=set()
    totals=Counter()
    for code,(label,url,locator) in sources.items():
        u=urlsplit(url)
        require(u.scheme=='https' and u.netloc and not re.search(r'\s',url),code)
        if u.hostname!='paleobiodb.org':
            continue
        query=parse_qs(u.query)
        if code.startswith('pb'):
            number=query['id'][0]
            require(code=='pb'+number and u.path.endswith('/colls/single.json'),code)
            if cache:
                record=json.loads((cache/('au'+number+'.json')).read_text('utf8'))['records'][0]
                require(record['collection_no']==number and locator.startswith(record['collection_name']),code)
            totals['site']+=1
        else:
            number=query['coll_id'][0]
            head,*cited=code.split('-')
            require(head=='oc'+number and cited and u.path.endswith('/occs/list.json'),code)
            if cache:
                items=json.loads((cache/('occ'+number+'.json')).read_text('utf8'))['records']
                names={x['occurrence_no']:x['identified_name'] for x in items if x['collection_no']==number}
            for occurrence in cited:
                require(occurrence+' · ' in locator,code)
                if cache:
                    require(occurrence+' · '+names[occurrence] in locator,code)
                occurrences.add(occurrence)
            totals['fauna']+=1
        sites.add(number)
    require(totals==dict(site=99,fauna=45)and len(sites)==100 and len(occurrences)==72,'Locality and occurrence coverage')
    print('PBDB site and fauna links checked',dict(totals),'using local responses' if cache else 'using recorded locators')

def run(check):
    data,rows,sources,meta,published=derive()
    check_source_links(sources)
    ids={x['sid']for x in data.values()}.union(*(x['related'] for x in data.values()))
    with tempfile.TemporaryDirectory(dir=BASE) as work:
        new=OUT if check else Path(work)/OUT.name
        if not check:
            with closing(sqlite3.connect(new))as db:
                db.execute('pragma foreign_keys=on')
                db.executescript(SCHEMA)
                db.executemany('insert into provenance values(?,?)',manifest().items())
                db.executemany('insert into specimens values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',[
                    (k,v['gid'],v['op'],v['cat'],v['nam'],meta[k][0],v['prep'],v['loc'],v['field'],v['flag'],v['oid'],
                    v['form'],v['ep'],meta[k][1]) for k in sorted(ids)for v in [rows[k]]])
                db.executemany('insert into sources values(?,?,?,?)',[(r,*sources[r])for r in sorted(sources)])
                for fid,x in data.items():
                    db.execute("insert into findings values(?,?,?,?,?,?,?,?,?,?,'Pending',null)",
                        (fid,x['sid'],x['prior'] or None,x['scope'],x['level'],x['result'],x['topic'],x['finding'],x['follow'],x['need']))
                    if x['scope']=='Age':
                        db.execute("insert into age_evidence values(?,?,?,'Middle Miocene','Barstovian')",(fid,*published[x['sid']][-2:]))
                    for table,col in [('citations','sources'),('related','related')]:
                        db.executemany('insert into '+table+' values(?,?,?)',[(fid,i,r) for i,r in enumerate(x[col])])
                db.commit()
        for x in data.values():
            x['refs']=[sources[r]for r in x.pop('sources')]
        require(read(new)==data,'Recomputed evidence mismatch')
        with readonly(new)as db:
            for name,sql in EXPORTS.items():
                result=db.execute(sql)
                with (Path(work)/(name+'.csv')).open('w',encoding='utf-8-sig',newline='')as stream:
                    writer=csv.writer(stream)
                    writer.writerow([a[0]for a in result.description])
                    writer.writerows(result)
        for f in Path(work).iterdir():
            target=BASE/f.name
            if check or target.exists():require(target.exists()and digest(target)==digest(f),'Preserve existing '+f.name)
        if not check:
            for f in list(Path(work).iterdir()):
                if not (BASE/f.name).exists():f.replace(BASE/f.name)
    print(len(ids),'including comparators,',len(sources),'source entries,',digest(OUT))
    for scope in ('Account','Vole','Comparison','Age'):
        print(scope,Counter(x['level'if scope=='Comparison'else 'result']for x in data.values()if x['scope']==scope))

if __name__=='__main__':
    if sys.argv[1:]==['check-cache']:
        check_source_links(load('sources'),cache=ROOT/'.work/B017')
    elif sys.argv[1:] in ([],['check']):
        run(bool(sys.argv[1:]))
    else:
        raise ValueError('Use check or check-cache, or leave blank to build.')
