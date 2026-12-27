"""Recheck two published conflicts, 71 catalogue comparisons and field 30/66. No source or decision updates."""
from collections import Counter
from contextlib import closing
from pathlib import Path
import csv
import gzip
import json
import re
import sqlite3
from urllib.parse import urlsplit
import sys
import tempfile

import publisher_history_b018 as history
import research_b017 as prior
from research_b009 import DB, ROOT, digest, require
from research_b010 import raw, EXTRACT, ZIP_HASH
from research_b015 import readonly

BASE=ROOT/'research/B018'
OUT=BASE/'CMVP-B018-evidence.sqlite'
LEVELS=['Possible cast source','Published context','Catalogue comparison']
AGE=['Numbered specimen','Anatomy conflict','Field series']
VERDIGRE='USA | NEBRASKA | VERDIGRE QUARRY, ORCHARD'

INDEX=BASE/'site_index.csv'
AGE_NOTE=('The pronghorn study calls Verdigre late Miocene in a discussion of horn variation. '
          'The proposed Middle Miocene age follows the stratigraphic placement of the quarry in the late '
          'Barstovian by the beaver and canid studies. The exact age within the Miocene needs review.')

def site_index():
    with INDEX.open(encoding='utf-8-sig',newline='')as f:
        fields='occurrence_no collection_no identified_name accepted_name difference early_interval ref_author ref_pubyr reference_no class'.split()
        rows=list(csv.DictReader(f))
        require(all(list(x)==fields and x['collection_no']=='18443' and x['early_interval']=='Barstovian' for x in rows),'Index fields')
        require(len({r['occurrence_no']for r in rows})==len(rows)==47 and
                sum(x['class']=='Mammalia'for x in rows)==39,'Locality index coverage')
        return {x['occurrence_no']:x for x in rows}

def site_notes(path=OUT):
    with readonly(path)as db:
        return {r[0]:list(r)[1:]for r in db.execute('select * from site_context order by specimen_id')}

def age_caveat(path=OUT):
    with readonly(path)as db:
        return list(db.execute('select label,url,locator,note from age_limit join sources using(reference_id)').fetchone())

def manifest():
    files=[DB,prior.OUT,EXTRACT,history.EXCERPT,INDEX,*(BASE/(k+'.json')for k in ('sources','checks','quarry','export'))]
    return {p.name:digest(p) for p in files}

def load(name):
    return json.loads((BASE/(name+'.json')).read_text('utf8'))

def review_export():
    """Scan both boundaries of the entire Darwin Core archive, including non-mammals."""
    import io, zipfile
    from research_b010 import ZIP, ZIP_HASH, PUBLISHER
    require(digest(ZIP)==ZIP_HASH,'Unexpected Darwin Core archive')
    distributions=[Counter(),Counter()]
    conflicts=[set(),set()]
    site={}
    series=set()
    with zipfile.ZipFile(ZIP) as z,z.open('occurrence.txt') as f:
        records=csv.DictReader(io.TextIOWrapper(f,encoding='utf8'),delimiter='\t',quoting=csv.QUOTE_NONE)
        for total,r in enumerate(records,1):
            oid=r['occurrenceID']
            for j,(epoch,age) in enumerate([('earliestEpochOrLowestSeries','earliestAgeOrLowestStage'),
                                             ('latestEpochOrHighestSeries','latestAgeOrHighestStage')]):
                if r[age].strip().upper()=='BARSTOVIAN':
                    label=r[epoch].strip().upper()
                    distributions[j][label or '(blank)']+=1
                    if label=='MIDDLE EOCENE':
                        conflicts[j].add(oid)
            if r['verbatimLocality']==VERDIGRE:
                require(oid not in site,'Duplicate occurrence at Verdigre')
                site[oid]=r['catalogNumber']
            if r['fieldNumber'].strip()=='30/66':
                series.add(oid)
    require(len(site)==138 and len(series)==130 and all(group==series for group in conflicts),'Full archive comparison')
    require(series<=site.keys() and total==84309,'Archive coverage')
    return dict(archive=ZIP_HASH,resource=PUBLISHER,records=total,
                epochs_for_exact_barstovian=dict(earliest=dict(distributions[0]),latest=dict(distributions[1])),
                site_records=len(site),field_30_66_and_both_boundaries=sorted(series),
                other_site_catalogues=sorted(site[k]for k in site.keys()-series))

# The references identify illustrations or occurrences. Nothing in this
# crosswalk authorizes assignment of the printed name to an object.
WITNESSES={
    '408':('pet','CM 408','Amphicyon ? crucians','Lower jaw with molar series','Inventory conflict'),
    '35839':('k84','CM 35839','Acritoparamys francesi','Referred material list, no individual dimensions','Name conflict'),
    '42929':('fris','UW 12566','Miocyon sp.','Lower m2, 12.4 × 9.4 mm, side to verify','Possible model'),
    '34968':('rep','USNM 264303','cf. Oryzomys sp.','Upper M1–M3, figure 1','Possible model'),
    '25747':('leidy','Plate XIII, figure 1','Agriochoerus latifrons','Hayden skull and lower jaw','Possible model'),
    '18875':('vb','CM 18875','Prodipoides burgensis','Lower p4 measured, side unspecified','Broader description'),
    '18876':('vb','CM 18876','Eucastor tortus','Left p4–m2, figure 7B','Matches'),
    '18877':('vb','CM 18877','Eucastor tortus','Left m2–m3','Side and position conflict'),
    '18878':('vb','CM 18878','Eucastor tortus','Right p4–m1','Side conflict'),
    '19672':('vb','CM 19672','Eucastor tortus','Right M1–M2','Matches'),
    '19675':('vcimg','CMNH 19675','Leptocyon vafer','Left m1','Matches'),
    '19676':('vcimg','CMNH 19676','Leptocyon vafer','Left m2','Matches'),
    '19678':('vcimg','CMNH 19678','Leptocyon vafer','Right P4','Published side is more specific'),
    '19679':('vcimg','CMNH 19679','Leptocyon vafer','Left p4–m1 with additional socket detail','Matches')}
def derive():
    earlier,age=prior.sets(prior.read())
    selected={k:v for k,v in earlier.items() if v['result']=='Still open' or v['level']=='Catalogue comparison'}
    checks,quarry,sources,audit=map(load,['checks','quarry','sources','export'])
    require(checks.keys()==selected.keys() and age.keys()==quarry.keys() and not checks.keys() & quarry.keys(),'Queue changed')
    require(digest(prior.OUT)=='2af3ac81eb75b471f272733cc2e43fadc6eefc8149a7cf91ad37206cd0454efb','Earlier release changed')
    with readonly(DB) as db:
        rows=raw(db)
        meta={s:(q or '',date or '') for s,q,date in db.execute("""
        select specimen_id,identificationQualifier,verbatimEventDate from source_values join screening using(source_row)
        where disposition='included'""")}
    with gzip.open(EXTRACT,'rt',encoding='utf-8-sig',newline='') as stream:
        published={a[0]:a[1:] for a in csv.reader(stream,delimiter='\t')if a[0]in rows}
    require(len(rows)==len(published)==66463,'Baseline')
    series={k for k,x in rows.items()if x['field']=='30/66'}
    site={k for k,x in rows.items()if x['loc']==VERDIGRE}
    require(series==quarry.keys()=={k for k,v in published.items()if v[-2:]==['MIDDLE EOCENE','BARSTOVIAN']},'Series')
    require(series<=site and len(site)==138 and len({rows[k]['gid']for k in series})==31,'Quarry scope')
    require(sorted(rows[k]['oid']for k in series)==audit['field_30_66_and_both_boundaries'] and
            sorted(rows[k]['cat']for k in site-series)==audit['other_site_catalogues']==[str(n)for n in range(42286,42294)],'Outside series')
    require(audit['archive']==ZIP_HASH and audit['records']==84309 and audit['site_records']==len(site),'Publisher')
    for counts in audit['epochs_for_exact_barstovian'].values():
        require(sum(counts.values())==4442 and counts['MIDDLE EOCENE']==130,'Publisher epoch breakdown')
    require(Counter(meta[k][1]for k in series)=={'31 Aug 1966':129,'1966':1},'Verbatim dates')
    data={}
    for k,v in {**checks,**quarry}.items():
        r=rows[k]
        n=r['cat']
        is_age=k in age
        prev=age[k] if is_age else selected[k]
        require(n==v['catalogue'] and not r['flag'] and prev['decision']=='Pending',k)
        require((r['gid'],r['op'],meta[k][0])==(prev['gid'],prev['op'],prev['qualifier']),k)
        refs=v['sources']
        related=v['related']
        require(1<=len(refs)<=3 and len(set(refs))==len(refs) and set(refs)<=sources.keys(),n)
        require(set(related)<=rows.keys() and len(set(related))==len(related) and k not in related,n)
        fid='CMVP-'+('VQ' if is_age else 'SR')+'-'+k[5:]
        kind=v['kind']
        if is_age:
            require((r['ep'],r['form'],r['member'])==('Eocene','VALENTINE','') and
                    published[k]==[r['oid'],'CENOZOIC','TERTIARY','MIDDLE EOCENE','BARSTOVIAN'],n)
            require((kind!=AGE[2])==(n in WITNESSES) and (kind==AGE[1])==(n in ('18877','18878')),n)
            scope,level,result='Age','Verdigre age',kind
            more='The publication names this specimen.' if result!=AGE[2] else 'This is a field-series inference.'
            finding='Field 30/66 pairs Middle Eocene with Barstovian. '+more+' '+v['finding']
            follow='Consider Middle Miocene, Barstovian, for age only. Two publications place numbered Carnegie material in the Valentine Formation at Verdigre. Confirm the field label. Keep names, body parts, dates and member unchanged.'
            need={'18855':'Year-only field label','18877':'Side and tooth row','18878':'Side and p4 size','19678':'Side of upper P4','18875':'Jaw and p4 size'}.get(n,'Field register')
        else:
            require((kind=='Open conflict')==(prev['result']=='Still open') and kind in ['Open conflict']+LEVELS,n)
            scope='Account' if kind=='Open conflict' else 'Comparison'
            level=kind
            result={'Possible cast source':'Possible cast source','Open conflict':'Still open',
                    'Catalogue comparison':'No external match','Published context':'Published comparison'}[kind]
            finding=v['finding']
            follow=v['follow']
            need=v['need']
        if n in WITNESSES:
            require(WITNESSES[n][0] in refs and ('cast: YES' in r['prep'])==(kind==LEVELS[0]),n)
        data[fid]=dict(id=fid,sid=k,gid=r['gid'],op=r['op'],scope=scope,prior=prev['id'],level=level,
            result=result,topic=v['topic'],finding=finding,follow=follow,need=need,qualifier=meta[k][0],
            decision='Pending',related=related,sources=refs)
    require(len(data)==len({x['sid']for x in data.values()})==203 and len({x['gid']for x in data.values()})==75,'Unique cases')
    require(Counter(x['level']for x in data.values()if x['scope']=='Comparison')==dict(zip(LEVELS,[3,63,5])),'Name counts')
    require(Counter(x['result']for x in data.values()if x['scope']=='Age')==dict(zip(AGE,[7,2,121])),'Quarry counts')
    require(set(WITNESSES)=={rows[x['sid']]['cat']for x in data.values()if x['level']in ('Open conflict',LEVELS[0])or x['result']in AGE[:2]},'Numbered comparisons')
    require(set(sources)=={'vh'}|{s for x in data.values()for s in x['sources']},'Unused source')
    for label,url,loc in sources.values():
        require(label and loc and urlsplit(url).scheme=='https' and urlsplit(url).netloc and len(url)<=255
                and '"'not in url+label and not re.search(r'\s',url),url)
    return data,rows,sources,meta,published

SCHEMA="""
create table provenance(file text primary key,sha256 text not null);
create table specimens(specimen_id text primary key,identification_id text not null,opinion_id text not null,
 catalogue text,original_name text,qualifier text,preparation text,locality text,field_number text,type_flag text,
 occurrence_id text,formation text,original_epoch text,event_date text);
create table findings(finding_id text primary key,specimen_id text not null references specimens,previous_finding_id text not null unique,
 scope text not null check(scope in ('Account','Comparison','Age')), evidence_level text,result text,
 question_or_usage text,evidence text,proposal text,next_step text,
 decision text not null default 'Pending' check(decision in ('Pending','Approved','Declined','Deferred')),notes text,
 unique(specimen_id));
create table editions(version text primary key,released text,url text,sha256 text,record_count integer,matched integer);
create table publisher_history(version text references editions,specimen_id text references findings(specimen_id),
 occurrenceID text,scientificName text,higherClassification text,identificationQualifier text,typeStatus text,
 preparations text,verbatimLocality text,fieldNumber text,formation text,earliestEpochOrLowestSeries text,
 latestEpochOrHighestSeries text,earliestAgeOrLowestStage text,latestAgeOrHighestStage text,
 primary key(version,specimen_id),unique(version,occurrenceID));
create table history_notes(specimen_id text primary key references findings(specimen_id),first_version text,note text,
 foreign key(first_version,specimen_id) references publisher_history(version,specimen_id));
create view first_match as select h.specimen_id, substr(e.released,1,4)||' · v'||e.version label,e.url,
 h.occurrenceID first_occurrence_id,n.note from publisher_history h join editions e using(version)
 join history_notes n on n.specimen_id=h.specimen_id and n.first_version=h.version;
create table sources(reference_id text primary key,label text,url text,locator text);
create table age_limit(reference_id text primary key references sources,note text not null);
create table site_occurrences(occurrence_no text primary key, collection_no text, identified_name text,
 accepted_name text,difference text,early_interval text,ref_author text,ref_pubyr text,reference_no text,class text);
create table site_comparisons(finding_id text primary key references age_evidence,
 occurrence_no text references site_occurrences,reference_id text references sources);
create view site_context as select f.specimen_id,o.occurrence_no,o.identified_name,o.accepted_name,o.difference,s.url
 from site_comparisons c join site_occurrences o using(occurrence_no) join findings f using(finding_id)
 join sources s on s.reference_id=c.reference_id;
create table citations(finding_id text references findings,position integer,reference_id text references sources,
 primary key(finding_id,position),unique(finding_id,reference_id));
create table related(finding_id text references findings,position integer,other_specimen_id text references specimens,
 primary key(finding_id,position),unique(finding_id,other_specimen_id));
create table age_evidence(finding_id text primary key references findings,publisher_epoch text,publisher_age text,
 proposed_epoch text,proposed_age text);
create view review as select * from findings join specimens using(specimen_id) left join age_evidence using(finding_id);
create view coverage as select scope,identification_id,opinion_id,original_name,count(*) records,
 sum(evidence_level='Possible cast source') possible_models,sum(evidence_level='Published context') context,
 sum(evidence_level='Catalogue comparison') catalogue_only from review group by scope,identification_id;
create table literature_comparisons(finding_id text primary key references findings,reference_id text references sources,
 printed_designation text not null, published_name text not null, published_material text, relationship text,
 foreign key(finding_id,reference_id) references citations(finding_id,reference_id));
create view comparisons as select specimen_id,identification_id,catalogue,original_name,preparation,printed_designation,
 published_name,published_material,relationship,locator,url,scope,decision,finding_id,previous_finding_id
 from literature_comparisons join review using(finding_id) join sources using(reference_id);
"""

def history_notes(path=OUT):
    with readonly(path) as db:
        return {r[0]:list(r)[1:] for r in db.execute('select * from first_match order by specimen_id')}

def read(path=OUT):
    with readonly(path)as db:
        require(db.execute('pragma integrity_check').fetchone()[0]=='ok' and not db.execute('pragma foreign_key_check').fetchall(),'Database integrity')
        require(dict(db.execute('select * from provenance'))==manifest(),'Inputs changed. Preserve existing decisions.')
        require(db.execute("""select count(*) from review where decision='Pending' and notes is null and type_flag=''
          and ((scope='Age' and proposed_epoch='Middle Miocene' and proposed_age='Barstovian') or scope!='Age')""").fetchone()[0]==203,'Decision or age mismatch')
        out={r['id']:dict(r,related=[],refs=[])for r in db.execute("""select finding_id id,specimen_id sid,identification_id gid,
          opinion_id op,scope,coalesce(previous_finding_id,'') prior,evidence_level level,result,question_or_usage topic,
          evidence finding,proposal follow,next_step need,qualifier,decision from review order by
          case scope when 'Account' then 1 when 'Comparison' then 2 else 3 end,
          case evidence_level when 'Possible cast source' then 1 when 'Published context' then 2 else 3 end,
          case result when 'Anatomy conflict' then 1 when 'Numbered specimen' then 2 else 3 end,
          result,original_name,cast(catalogue as integer),specimen_id""")}
        for a,b,c,d in db.execute('select finding_id,label,url,locator from citations join sources using(reference_id) order by finding_id,position'):
            out[a]['refs'].append([b,c,d])
        for a,b in db.execute('select finding_id,other_specimen_id from related order by finding_id,position'):
            out[a]['related'].append(b)
        require(Counter(x['scope'] for x in out.values())==dict(Account=2,Comparison=71,Age=130),'Coverage')
        require(all(x['refs']for x in out.values()),'Missing source')
        require({r[0]:tuple(r)[1:] for r in db.execute("""select catalogue,reference_id,printed_designation,
           published_name,published_material,relationship from literature_comparisons join review using(finding_id)""")}==WITNESSES,'Witnesses')
        snap=history.snapshot()
        require([tuple(r)for r in db.execute('select * from editions order by version')]==history.editions(snap),'Release metadata')
        require([tuple(r)for r in db.execute('select * from publisher_history order by version,specimen_id')]==
                list(history.lines(snap)),'Archive extracts')
        require(db.execute("""select count(*) from publisher_history h join specimens s using(specimen_id)
                where h.version='4.5' and s.occurrence_id=h.occurrenceID and s.original_name=h.scientificName
                and s.qualifier=h.identificationQualifier and s.type_flag=h.typeStatus""").fetchone()[0]==203,'Export crosswalk')
        require(history_notes(path)==history.summaries(),'Release summary')
        require(age_caveat(path)==load('sources')['vh']+[AGE_NOTE],'Age limitation')
        site=site_index()
        require({r[0]:dict(r)for r in db.execute('select * from site_occurrences')}==site,'Quarry index')
        links=site_notes(path)
        require(len(links)==99 and len({v[0]for v in links.values()})==20,'Quarry comparisons')
        require(Counter(v[0]for v in links.values()if v[3])=={'187295':3,'187297':3,'187299':37},'Index name differences')
        for k,q in load('quarry').items():
            nums=re.findall(r'\b[0-9]{6}\b',q['finding'])
            if k not in links:
                require('site_occurrence' not in q and not nums,k)
                continue
            num,o,a,diff,url=links[k]
            require(q['site_occurrence']==num and site[num]['class']=='Mammalia' and
                    url==load('sources')['vo'][1] and (nums==[num] if q['kind']==AGE[2] else
                    o==WITNESSES[q['catalogue']][2] and site[num]['ref_pubyr'] in ('2008','2009')),k)
        return out

def sets(data):
    return tuple({x['sid']:x for x in data.values()if (x['scope']=='Age')==age}for age in [False,True])

EXPORTS={'comparisons':'select * from comparisons order by scope, cast(catalogue as integer)',
         'identifications':'select * from coverage order by scope,records desc,identification_id',
         'specimens':"""select *, (select group_concat(other_specimen_id,' | ') from
             (select other_specimen_id from related where related.finding_id=review.finding_id order by position)) related_ids,
             (select group_concat(url,' | ') from (select url from citations join sources using(reference_id)
             where citations.finding_id=review.finding_id order by position)) links from review order by finding_id""",
         'references':'select * from sources order by reference_id',
         'quarry_comparisons':'select * from site_context order by specimen_id',
         'catalogue_history':'select * from first_match order by specimen_id'}

def run(check):
    data,rows,sources,meta,published=derive()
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
                    n=rows[x['sid']]['cat']
                    if n in WITNESSES:
                        db.execute('insert into literature_comparisons values(?,?,?,?,?,?)',(fid,*WITNESSES[n]))
                db.execute("insert into age_limit values('vh',?)",(AGE_NOTE,))
                db.executemany('insert into site_occurrences values(?,?,?,?,?,?,?,?,?,?)',
                    [tuple(r.values())for r in site_index().values()])
                db.executemany("insert into site_comparisons values(?,?,'vo')",
                    [('CMVP-VQ-'+k[5:],r['site_occurrence'])for k,r in load('quarry').items()if 'site_occurrence'in r])
                snap=history.snapshot()
                db.executemany('insert into editions values(?,?,?,?,?,?)',history.editions(snap))
                db.executemany('insert into publisher_history values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',history.lines(snap))
                db.executemany('insert into history_notes values(?,?,?)',
                    [(k,v[0].split(' · v')[1],v[3])for k,v in sorted(history.summaries().items())])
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
    for scope in ('Account','Comparison','Age'):
        print(scope,Counter(x['level'if scope=='Comparison'else 'result']for x in data.values()if x['scope']==scope))

if __name__=='__main__':
    if sys.argv[1:]==['check-export']:
        require(review_export()==load('export'),'Full publisher comparison')
        print('Both boundaries and complete field 30/66 set verified in 84,309 records')
    elif sys.argv[1:]==['check-index']:
        entry=site_index()
        data=json.loads((ROOT/'.work/B018/o1.json').read_text('utf8'))['records']
        require({r['occurrence_no']:{col:r.get(col,'') for col in next(iter(entry.values()))} for r in data}==entry,
                'Index extract')
        print('All 47 quarry index entries match the retrieved response')
    elif sys.argv[1:]==['check-history']:
        with readonly(DB)as db:
            rows=raw(db)
        used={k:rows[k] for k in load('quarry').keys() | load('checks').keys()}
        require(history.historical(used)==history.snapshot(),'Archive history')
        print('1,214 matched occurrences in six releases agree with the retained extract')
    elif sys.argv[1:] in ([],['check']):
        run(bool(sys.argv[1:]))
    else:
        raise ValueError('Use check, check-index, check-history or check-export, or leave blank to build.')
