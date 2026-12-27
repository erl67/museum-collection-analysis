"""Screen all blank type flags. Keep published number matches separate from approvals."""
from collections import Counter, defaultdict
from contextlib import closing
import csv
import json
import re
import sqlite3
import tempfile
from pathlib import Path
import research_b010 as catalogue
import research_b011 as followups
import research_b015 as current
from research_b009 import ROOT, DB, digest, require

BASE=current.BASE
SETS=BASE/'comparisons.json'
OUT=BASE/'CMVP-other-specimens.sqlite'
GROUPS=BASE/'identification_priorities.csv'
LIST=BASE/'specimen_checks.csv'
ORDER=['Cast source','Number conflict','Identifier check','Anatomy conflict','Type series','Name comparison',
       'Published qualifier','Tooth position','Inventory check','Field number','Type wording','Juvenile material','List comparison']
catalogue_ref=lambda v:['Carnegie record','https://api.gbif.org/v1/occurrence/'+v['sid'][5:],'Carnegie Museum of Natural History, Vertebrate Paleontology. Compare the original catalogue number, preparation, locality and occurrence identifier.']
code=['ICZN Article 72','https://code.iczn.org/types-in-the-species-group/article-72-general-provisions/','Review inclusion and exclusions under 72.4.1 and 72.4.5–7 before assigning type status.']
positions=['Anemone et al. (2012)', 'https://www.researchgate.net/publication/237043677_The_Early_Eocene_Rodent_Tuscahomys_Cylindrodontidae_from_the_Great_Divide_Basin_Wyoming_Phylogeny_Biogeography_and_Paleoecology#read','pp. 195–196. Red Hot upper molars compared with the Wyoming series.']
bat=['Mueller et al. (2020)','https://www.depts.ttu.edu/nsrl/publications/downloads/SP74.pdf#page=65','p. 61. Ancenycteris rasmusseni. Texas Tech type inventory, TTU-P04093 and CM 54093.']
bat74=['Sutton & Genoways (1974)','https://www.depts.ttu.edu/nsrl/publications/downloads/OP20.pdf#page=2','pp. 1–2. The original designation gives TTU-P 4093, left lower jaw i1–m2 from Anceney.']
horses=['Equid premolars','https://doi.org/10.1080/08912963.2017.1291637','Deciduous premolars of Eocene Equidae and their phylogenetic significance. Abstract on limits of identification from milk teeth. No specimen-level attribution.']
BADWATER_GROUP='CMI-a79f6cd3bb29e086f78b'
def revision(page):
    return ['Krishtalka & Stucky ('+str(page)+')',
      'https://archive.org/download/annalsofcarnegi521983carn/page/n'+str(page+21)+'_w1120.jpg',
      'Krishtalka & Stucky (1983). Paleocene and Eocene marsupials of North America. Annals of Carnegie Museum 52, p. '+str(page)+'. '+
      {232:'Numbers referred to P. innominatum.',234:'Continuation of the P. innominatum list.',235:'Exceptions to the previous P. knighti sample.',238:'Three species represented in the previous Badwater sample.'}[page]]

def scan():
    with current.readonly(DB) as db:
        allr=catalogue.raw(db)
        held=dict(db.execute("select specimen_id,kind from type_checks where kind!='Flagged holotype'"))
        prior={r[0] for r in db.execute('select specimen_id from individual_checks')}
        conflict={r[0] for r in db.execute('select distinct identification_id from conflicts')}
        info={r[0]:tuple(r[1:]) for r in db.execute("""select identification_id,confidence,name_form from
            identifications join research_groups using(identification_id) join opinions using(identification_id,opinion_id)""")}
        require(db.execute("select museum_class from screening where catalogNumber='26750'").fetchone()[0]=='SARCOPTERYGII','Check excluded number')
    for v in catalogue.read()[1].values():
        if v['scope']=='Related':held[v['sid']]=v['result']
    for k,v in followups.read().items():
        if not allr[k]['flag']:held[k]=v['scope']
    blank={k:v for k,v in allr.items() if not v['flag']}
    pool={k:v for k,v in blank.items() if k not in held}
    require((len(allr),len(blank),len(held),len(pool))==(66463,66127,55,66072),'Screening denominator')
    ids=defaultdict(list)
    for k,v in allr.items():ids[v['cat']].append(k)
    def sid(n):
        a,=ids[str(n)]
        return a
    dct=json.loads(SETS.read_text('utf8'))
    hits=defaultdict(list)
    exceptions=[]
    def ref(k):
        r=dct[k]
        return [r['label'],r['url'],r['where']]
    for source,item in dct.items():
        for anatomy,nums in item['pairs']:
            for n in nums:
                if n in (26750,361762):
                    require(not ids.get(str(n)),'Unmatched source number changed')
                    exceptions.append((source,n,anatomy,'Fish in source export' if n==26750 else 'No Carnegie record. Also appears in USNM list.'))
                else:hits[sid(n)].append([source,anatomy])
    require(len(hits)==578 and sum(map(len,hits.values()))==582 and len(exceptions)==2,'Published list reconciliation')
    notes={}
    def note(k,reason,finding,action,sources=None,associated=()):
        v=pool[k]
        seq=hits.get(k,[])
        links=[] if not seq else [ref(seq[0][0])]
        links+=sources or []
        if not links:links=[catalogue_ref(v)]
        require(len(links)<=3 and all(len(p[1])<=255 and p[1].startswith('https://') for p in links),k)
        require(reason in ORDER and k not in notes,k)
        notes[k]=dict(id='CMVP-N-'+k[5:],sid=k,gid=v['gid'],op=v['op'],result=reason,
            published=dct[seq[0][0]]['name'] if seq else '',part=' | '.join(p for _,p in seq),
            finding=finding,follow=action,refs=links,related=[sid(n) for n in associated],decision='Pending')
    # Case-level interpretations of the registers. A literature match is never a type grant.
    for k,seq in hits.items():
        v=pool[k]
        n=int(v['cat'])
        group=seq[0][0]
        def add(*a,**kw):note(k,*a,**kw)
        if group=='badwater':
            require('BADWATER' in v['loc'] and (n==23794)==(len(seq)==2),k)
            if n in (23787,23788,23832,23935,23936):
                require(v['nam']=='Peratherium innominatum',k)
                detail=('The later list includes this right upper jaw under P. innominatum on p. 232. Its number is omitted from the short list of exceptions on p. 235.' if n==23788 else
                        'Krishtalka and Stucky list it under P. innominatum and explicitly remove it from their P. knighti sample on p. 235.')
                add('Name comparison','Setoguchi included this number tentatively under P. knighti. '+detail,
                    'Keep both published usages with their dates. The catalogue already records the later name. Check the original label before any further assignment.',
                    [revision(232 if n in (23787,23788,23832) else 234),revision(235)])
            else:
                require(v['nam']=='Peratherium knighti',k)
                add('Published qualifier','Setoguchi listed this number tentatively under P. knighti. The later review retained part of that sample under P. knighti. The catalogue omits the qualifier.'+
                    (' The jaw and m3 entries have the same number. The recorded jaw spans m2 to m4.' if n==23794 else ''),
                    'Retain the earlier qualified usage and the later group discussion separately. Confirm the determination on the label. A group referral alone cannot confirm an individual tooth.',
                    [revision(235),revision(238)])
        elif group=='lag':
            if n==18190:
                add('Number conflict','The Cameron Springs list prints CM 18190 for a rabbit jaw. This number is a horse tooth from Badwater 5A. The paper illustrates a matching rabbit row under CM 17190.',
                    'Keep the horse separate. Check the printed list against figure 3 and the label for CM 17190. Do not transfer the rabbit identification.',associated=[17190])
            elif n==17190:
                add('Name comparison','Figure 3 shows the right p3–m3 of CM 17190 reversed as a stage 2 example of Chadrolagus emryi. The catalogue agrees on the side, teeth and site. The list on p. 87 prints 18190, a horse record.',
                    'Prioritize this illustrated identification for approval as a published usage. Retain Palaeolagus temnodon and document the conflicting number.',associated=[18190])
            elif n==21241:
                add('Number conflict','The same number appears in both mandible and maxilla lists. The preparation records an upper series on the left.',
                    'Check the register and both specimen lots. Do not count the two mentions as separate catalogue records.')
            elif n in (62121,62128):
                add('Anatomy conflict','The list of lower jaws includes this number. The Carnegie tooth notation describes an upper row.',
                    'Inspect the teeth and check the printed ranges before applying Chadrolagus emryi.')
            elif n in (17185,62124,17188):
                add('Inventory check',{17185:'The paper counts three jaws under this number. The preparation records a jaw fragment.',62124:'The paper counts two specimens. The catalogue lists one left lower series without an individual count.',17188:'The account lists a palate or partial cranium with teeth on both sides. The catalogue says maxillary fragments.'}[n],
                    'Check all fragments under this number and the extent of the lot before using the published referral.')
            else:
                add('Name comparison',('The stage 1A illustration in figure 3 also identifies this left dP3–dP4. ' if n==91731 else '')+
                    'The Cameron Springs study includes this number under Chadrolagus emryi. The catalogue uses '+v['nam']+'.',
                    'Compare the labelled material to the 2017 account. Limit any referral to this number and site.')
        elif group=='jerae':
            verdict={27835:'Figure 5B identifies its right upper molars.',27836:'Figure 5C–D shows the right jaw with p4–m3.',27837:'The range includes this toothless jaw. Table 5 gives no measurements for it.',27838:'Table 5 lacks an m1 measurement. The recorded range includes m1.',27839:'Table 5 includes a p4 measurement, while the catalogue starts at m1.',27840:'Table 5 measures m1–m3. The catalogue lists p4, m2 and m3 instead.',27844:'The paper identifies a partial postcranial skeleton. The preparation includes an articulated foot.'}[n]
            add('Type series','Sutton and Korth designate CM 27834, then list this record as referred material. '+verdict+(' The preparation also says paratype.' if 'PARATYPE' in v['prep'] else ' The preparation does not say paratype.'),
                'Check inclusion and exclusions for all seven referred records together. Compare the tooth inventory separately. Keep the type field blank pending a decision.',[code],[27834])
        elif group in ('gapperi','meadow'):
            if ' cf' not in v['nam']:
                add('Published qualifier',('Figure 10d identifies the right m1–m3. ' if n==8298 else '')+
                    'The Robinson Cave account qualifies the species with cf. The catalogue gives an unqualified identification.'+
                    (' The authors specifically caution about identifying lower jaws. This is an upper specimen.' if group=='meadow' else ''),
                    'Record the qualified historical usage alongside the existing name. Look for a subsequent determination. Do not extend the cave result to other sites.')
            else:
                add('List comparison','The Robinson Cave list and the catalogue both retain a tentative species identification. The study pools counts across lots.',
                    'Preserve cf. and the separate lot number. Do not convert a count of jaws into a count of catalogue entries.')
        elif n in (86784,86717):
            add('Number conflict',{86784:'The same number is printed for a right upper jaw with M1–M2 and an isolated left upper M2. The catalogue matches the jaw. CM 86748 is a left M2 and would fit the sequence between 86747 and 86749.',86717:'The upper tooth lists repeat CM 86717 for both a left M1 and a left M2. The catalogue has M2. CM 86718 is a left M1, absent from those lists.'}[n],
                'Compare the original tooth labels and field numbers. The neighbouring number is a candidate for checking only. Do not substitute it or split this record.',associated=[86748 if n==86784 else 86718])
        elif n in (86710,85989,68237,85436,85438,54090):
            a={86710:'The authors list a left upper M1. The preparation gives a left M2.',85989:'The published right jaw stops at m1. The catalogue notation runs to M2 after a lower incisor. The final tooth needs checking.',68237:'The left P4 in figure 1C is recorded as a right P4. The preparation for panel B, CM 68245, also gives right.',85436:'Figure 2C–D and table 3 give a right M3, 1.85 by 2.31 mm. The catalogue gives a left M1 or M2.',85438:'The paper includes a partial M3. The catalogue gives a partial right M1 or M2.',54090:'The account places this tooth among upper molars. Table 1 gives 1.51 by 1.88 mm. The catalogue gives a right lower molar. A separate bat cast also cites this number.'}
            add('Anatomy conflict',a[n],'Check side, jaw and tooth position directly before revising any preparation. Keep the published and recorded readings separate.',associated={85436:[85437],85438:[85437],54090:[93795,54093],68237:[68245]}.get(n,[]))
        elif n in (85990,85985,85991,85992,86704,34598):
            add('Inventory check',{86704:'The study says a right jaw with m1–m3. The preparation lists the teeth without specifying a jaw.',34598:'The specimen list gives a deciduous premolar. Figure 2E questions that assignment and Carnegie records an uncertain fourth premolar.',85990:'The catalogue starts at the incisor while the paper starts at p4.',85985:'The catalogue starts at the incisor while the paper starts at p4.',85991:'The catalogue includes an incisor in addition to the reported molars.',85992:'The catalogue includes p4 before the reported molars.'}[n],
                'Compare the full preparation to the published subset. A shorter list need not mean that anything is missing.')
        elif n in (34591,34590,76085):
            add('Tooth position','The 2007 account leaves M1 or M2 open. In 2012 the authors identified this tooth as '+{34591:'left M2 (fig. 1D)',34590:'right M1 (fig. 3E)',76085:'left M2 (fig. 3C)'}[n]+'.',
                'Add the later reading as a proposed interpretation. Preserve both positions in the original record.',[positions])
        elif n in (76173,76713):
            add('Number conflict','Figure 1C prints 76173 for the Blue Ash left p4. The specimen list and 1.47 by 1.47 mm table entry give 76713. The catalogue assigns 76173 to a Teleoceras vertebra from Kansas.',
                'Flag the likely caption error. Keep the two catalogue records independent and verify the tooth label.',associated=[76713 if n==76173 else 76173])
        elif group in ('nicholsi','white','dry'):
            add('Name comparison','The catalogue stops at family. The study refers this number to '+dct[group]['name']+'. '+
                {84756:'It gives m1 where the catalogue leaves m1 or m2 open.',84833:'It gives M1 where the catalogue leaves M1 or M2 open.',85808:'Figure 5B distinguishes this worn jaw from the type in panel A.',37497:'Figure 6D gives a right m3. The paper explicitly includes Dry Gulch among locality variants.',85809:'The study gives M2. The catalogue leaves the exact position unclear.'}.get(n,'The published material list identifies the tooth or row.'),
                'Check the publication against the labelled tooth. Keep this candidate identification separate from the family-wide review.')
        else:
            require(group in ('walshi','medius','minor','major','clausulus') and dct[group]['name']==v['nam'],k)
            add('List comparison','The published series includes this number under the same name. '+('The paper uses CM locality 4026, Smiley Draw fauna. The recorded site is Tim’s Confession.' if group=='walshi' else 'The recorded locality is consistent with the published sample.'),
                'Preserve the published association for comparison. Verify type-series scope separately before making any designation. No identification change proposed.')
    comparison={k:v for k,v in pool.items() if v['gid']==BADWATER_GROUP}
    printed={k for k,seq in hits.items() if seq[0][0]=='badwater'}
    require(len(printed)==27 and len(comparison)==41 and not printed.intersection(comparison),'Badwater comparison')
    for k,v in comparison.items():
        require('BADWATER' in v['loc'] and k not in hits and v['nam']=='Peratherium knighti cf',k)
        part=v['prep'].split(';')[0]
        detail=('The catalogue describes a fragment of a lower molar.' if 'TRIGONID' in part or 'TALONID' in part else
                'The record describes only part of the crown.' if 'PROTOCONE' in part or 'STYLAR SHELF' in part else
                'Compare the tooth description and the field number with the original lot.')
        note(k,'List comparison','CM '+v['cat']+' is absent from the 27 Carnegie numbers under the tentative name in the 1975 list. The 1983 review found three species in that sample. '+detail,
             'Preserve the tentative identification. Check the label and dental features before assigning a species. Neither shared locality nor a nearby catalogue number proves inclusion in the study.',
             [ref('badwater'),revision(235),revision(238)])
    for n in (86748,86718,27650):
        k=sid(n)
        require(k not in hits,k)
        if n==27650:
            note(k,'Number conflict','The list has CM 26750 between CM 21242 and CM 27651. CM 26750 is a fish in the complete export. CM 27650 is a Cameron Springs rabbit, but its listed left molars do not establish the pair of jaws described in print.',
                'Check possible transposition against the labels. Do not add this number to the published list on sequence alone.',[ref('lag')],[27651])
        else:
            orig=86784 if n==86748 else 86717
            note(k,'Number conflict','This number is absent from the comparative list. Its preparation fits one of two entries printed under CM '+str(orig)+'.',
                'Check the field slip for the repeated number. No substitution is supported by the number pattern alone.',[ref('walshi')],[orig])
    for n in (87617,87619):
        note(sid(n),'Field number','The enamel study identifies an upper incisor by WMU 10487 and laboratory number KOE 4103. Two Carnegie incisor entries carry this field number.',
            'Look for the section or lab slip before choosing either entry. Do not apply the observation to both.',[[ref('walshi')[0],ref('walshi')[1],'Incisor enamel, figure 5A. WMU 10487 and KOE 4103.']],[87619 if n==87617 else 87617])
    note(sid(27841),'Type series','The 1995 account lists CM 27836–27840 and 27844. It skips this jaw fragment at the same site.',
         'Do not extend a proposed type series by proximity alone. Check the original determination.',[ref('jerae'),code],[27834,27840])
    note(sid(93795),'Cast source','The cast record names the bat Ancenycteris rasmusseni but cites CM 54090 and Blue Ash. CM 54090 is a rodent tooth. The 1974 description identifies an Anceney bat jaw as TTU-P 4093. The 2020 inventory records its transfer to CM 54093 and reports the original unlocated in 2019.',
         'Check the mold history and the Montana locality against the transfer ledger. CM 54093 is the likely intended reference. It has a different occurrence suffix. Keep this cast separate and do not infer the current location of the original.',[bat,bat74,ref('clausulus')],[54090,54093])
    # Detect possible join hazards without using either number to change a specimen.
    for k,v in pool.items():
        p=v['prep']
        tail=v['oid'].split(':')[-1]
        diff=tail.upper()!=v['cat'].replace(' ','').upper()
        shared=len(ids[v['cat']])>1
        if diff or shared:
            note(k,'Identifier check',('The occurrence identifier ends in '+tail+' and the catalogue gives '+v['cat']+'. ' if diff else '')+
                 ('The catalogue number also occurs on another mammal record.' if shared else 'The difference persists after removing spaces and ignoring letter case.'),
                 'Check the accession ledger before joining external records. Keep the specimen ID as the key. A suffix difference alone cannot establish a corrected number.')
            notes[k]['related']=[s for s in ids[v['cat']] if s!=k]
        elif k in notes:continue
        elif re.search(r'\b(?:HOLOTYPE|PARATYPE|TYPE|TOPOTYPES)\b',p,re.I):
            if 'cast: YES' in p:
                note(k,'Cast source','The preparation mentions a type while marking the material as a cast.',
                     'Check the originating repository and object number. Keep the cast distinct from any original specimen.')
            else:
                meaning=('tooth shape' if 'TOOTH TYPE' in p else 'comparison with a holotype' if 'THAN THE HOLOTYPE' in p else 'collection at the type locality')
                note(k,'Type wording','The preparation refers to '+meaning+'. This is not a designation of the specimen as a name-bearing type.',
                     'Retain this wording. Do not create a type flag from a keyword.')
        elif v['gid']=='CMI-eb8794c682d591c12fea' and re.search(r'JUV|DECID|DP/?[1234]',p):
            note(k,'Juvenile material','A juvenile or deciduous tooth term occurs in the preparation. Published comparisons caution that milk premolars alone often cannot distinguish these early horse species.',
                 'Check for associated permanent teeth, wear, formation and locality before proposing a narrower name. This is a screening lead, not a published match to this number.',[horses])
    audits=Counter(x['result'] for x in notes.values())
    assert set(notes)<=pool.keys() and len(audits)==len(ORDER)
    allcounts=Counter(v['gid'] for v in blank.values())
    aggregated=defaultdict(Counter)
    samples={}
    screens=[]
    for k,v in sorted(blank.items()):
        gid=v['gid'];samples[gid]=v
        a=aggregated[gid]
        category=notes[k]['result'] if k in notes else 'Prior type check' if k in held else 'Screen only'
        seen=int(k in prior)
        cast=int('cast: YES' in v['prep'])
        a['held']+=int(k in held)
        a['new']+=int(k in notes)
        a['list']+=int(k in hits)
        a['case']+=seen
        a['cast']+=cast
        a['remaining']+=int(k not in held and not seen and k not in notes)
        screens.append((k,gid,v['op'],v['cat'],v['nam'],v['status'],category,held.get(k,''),cast,seen,int(k in hits)))
    groups=[]
    for gid,c in aggregated.items():
        v=samples[gid]
        cnt=allcounts[gid]-c['held']
        conf,form=info[gid]
        groups.append((gid,v['op'],v['nam'],v['family'],v['ord'],form,v['status'],conf,allcounts[gid],c['held'],cnt,c['case'],c['list'],c['new'],c['cast'],int(gid in conflict),c['remaining']))
    groups.sort(key=lambda v:(v[10]==0,{'Unresolved':0,'Needs review':1,'Proposed change':2,'No change':3}[v[6]],-v[-1],v[0]))
    def priority(k):return ORDER.index(notes[k]['result']),int(pool[k]['cat'].split()[0]),k
    notes={k:notes[k] for k in sorted(notes,key=priority)}
    require(len(groups)==3996 and sum(bool(r[10]) for r in groups)==3985 and sum(allcounts.values())==66127,'Group totals')
    return screens,groups,notes,hits,exceptions,held,allr

def build():
    screens,groups,notes,hits,exceptions,held,rows=scan()
    with tempfile.TemporaryDirectory(dir=BASE) as tmp:
        loc=Path(tmp)/OUT.name
        with closing(sqlite3.connect(loc)) as db:
            db.executescript("""
            pragma foreign_keys=on;
            create table provenance(item text primary key, value text);
            create table screen(specimen_id text primary key,identification_id text,opinion_id text,catalogue text,original_name text,
              name_status text,category text,prior_type_question text,cast_yes integer,earlier_individual_check integer,printed_number integer) without rowid;
            create table findings(finding_id text primary key,specimen_id text unique references screen,category text,
              published_name text,published_part text,evidence text,proposal text,decision text default 'Pending'
              check(decision in ('Pending','Approved','Declined','Deferred')),notes text) without rowid;
            create table citations(finding_id text references findings,location integer,label text,url text,locator text,
              primary key(finding_id,location)) without rowid;
            create table comparisons(finding_id text references findings,position integer,other_specimen_id text,primary key(finding_id,position)) without rowid;
            create table published_mentions(specimen_id text references screen,source text,part text,primary key(specimen_id,source,part)) without rowid;
            create table unmatched(source text,printed_number text,anatomy text,reason text);
            create view review as select f.*,s.identification_id,s.opinion_id,s.catalogue,s.original_name,s.name_status from findings f join screen s using(specimen_id);
            """)
            db.executemany('insert into provenance values(?,?)',[(p.name,digest(p)) for p in (DB,catalogue.OUT,followups.OUT,current.OUT,SETS,Path(__file__))])
            db.executemany('insert into screen values(?,?,?,?,?,?,?,?,?,?,?)',screens)
            db.executemany('insert into published_mentions values(?,?,?)',[(k,j,t) for k,v in hits.items() for j,t in v])
            db.executemany('insert into unmatched values(?,?,?,?)',exceptions)
            for k,a in notes.items():
                db.execute("insert into findings values(?,?,?,?,?,?,?,'Pending',null)",[a[z] for z in ('id','sid','result','published','part','finding','follow')])
                db.executemany('insert into citations values(?,?,?,?,?)',[(a['id'],i,*r) for i,r in enumerate(a['refs'])])
                db.executemany('insert into comparisons values(?,?,?)',[(a['id'],i,j) for i,j in enumerate(a['related'])])
            db.commit()
            require(db.execute('pragma integrity_check').fetchone()[0]=='ok' and not list(db.execute('pragma foreign_key_check')),'Integrity')
        def export(f,head,data):
            with (Path(tmp)/f.name).open('w',encoding='utf-8-sig',newline='') as fp:
                writer=csv.writer(fp)
                writer.writerow(head.split())
                writer.writerows(data)
        export(GROUPS,'identification_id opinion_id original_name family order name_form existing_name_review confidence blank_type prior_type_set other_records earlier_individual_checks published_number_matches new_checks cast_yes conflicting_opinions remaining_without_individual_check',groups)
        export(LIST,'specimen_id identification_id opinion_id catalogue original_name category published_name published_part evidence proposal decision finding_id other_specimens links',
            [(k,a['gid'],a['op'],rows[k]['cat'],rows[k]['nam'],a['result'],a['published'],a['part'],a['finding'],a['follow'],a['decision'],a['id'],' | '.join(a['related']),' | '.join(v[1] for v in a['refs']))for k,a in notes.items()])
        for f in (OUT,LIST,GROUPS):
            temp=Path(tmp)/f.name
            if f.exists():require(digest(temp)==digest(f),'Preserve any edited results: '+f.name)
            else:temp.replace(f)
    result=read()
    require(result['matches']==notes and result['held']==held,'Other specimen round trip')
    print(result['counts'],len(notes),len(groups),len(hits),'Supplement verified')

def read():
    with current.readonly(OUT) as db:
        require(dict(db.execute('select * from provenance'))=={p.name:digest(p) for p in (DB,catalogue.OUT,followups.OUT,current.OUT,SETS,Path(__file__))},'Screen inputs changed')
        notes={r['specimen_id']:dict(id=r['finding_id'],sid=r['specimen_id'],gid=r['identification_id'],op=r['opinion_id'],result=r['category'],
             published=r['published_name'],part=r['published_part'],finding=r['evidence'],follow=r['proposal'],decision=r['decision'],refs=[],related=[]) for r in db.execute('select * from review')}
        for k,label,url,locator in db.execute('select specimen_id,label,url,locator from findings join citations using(finding_id) order by location'):
            notes[k]['refs'].append([label,url,locator])
        for k,other in db.execute('select specimen_id,other_specimen_id from findings join comparisons using(finding_id) order by position'):
            notes[k]['related'].append(other)
        held=dict(db.execute("select specimen_id,prior_type_question from screen where prior_type_question<>''"))
        counts=dict(db.execute('select category,count(*) from screen group by category'))
        badwater=dict(db.execute('''select specimen_id,printed_number from screen where identification_id=? or specimen_id in
                   (select specimen_id from published_mentions where source='badwater') order by specimen_id''',(BADWATER_GROUP,)))
        require(len(badwater)==68 and sum(badwater.values())==27 and set(badwater)<=notes.keys(),'Badwater links')
        require(len(held)==55 and sum(counts.values())==66127 and len(notes)==sum(counts[t] for t in ORDER)
                and db.execute("select count(*) from findings where decision='Pending' and notes is null").fetchone()[0]==len(notes),'Coverage or existing decisions')
        return dict(matches=notes,held=held,counts=counts,order=ORDER,badwater=badwater)
if __name__=='__main__':build()
