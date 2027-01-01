"""Generate the standalone mammal viewer from read-only research databases."""
import argparse
import base64
import collections
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import tempfile
import sys
from contextlib import closing

from research_b009 import HERE, ROOT, digest, display, require
from research_b027 import DB

sys.path.insert(0, str(ROOT.parent / 'review-style'))
from review_layout import taxonomy
import atlas_links
import research_b032 as decisions

TEMPLATE = Path(__file__).with_suffix('.html')
OUT = ROOT / 'review' / 'index.html'
EVIDENCE = HERE / 'CMVP-B009-evidence.sqlite'
MARKER = '<meta name="cm-review" content="all-mammals">'
SOURCE = 'from specimens s join screening c using(specimen_id) join source_records r using(source_row)'
GEO = ['earliestEraOrLowestErathem', 'earliestPeriodOrLowestSystem', 'earliestEpochOrLowestSeries', 'earliestAgeOrLowestStage']
INTERVALS = ['Permian','Triassic','Jurassic','Cretaceous','Paleocene','Eocene','Oligocene','Miocene','Pliocene','Pleistocene','Holocene']
# These bins are ordinal, not estimates of specimen ages. A coarser date remains an interval.
INTERVALS_BY_NAME = {v:(i,i) for i,v in enumerate(INTERVALS)}
INTERVALS_BY_NAME.update({'Quaternary':(9,10), 'Cenozoic':(4,10)})
STAGES = {'Kimmeridgian':'Jurassic', 'Barremian':'Cretaceous','Albian':'Cretaceous','Turonian':'Cretaceous',
          'Ypresian':'Eocene','Lutetian':'Eocene','Bartonian':'Eocene','Rupelian':'Oligocene','Chattian':'Oligocene',
          'Aquitanian':'Miocene','Burdigalian':'Miocene','Tortonian':'Miocene'}
# Only the viewer copy is normalized for neutral language. Museum data are never rewritten.
def clean(x):
    if not isinstance(x, str):
        return x
    return display(x)


def query(db,sql):
    return [dict(row) for row in db.execute(sql)]


def make_data(db,ev):
    for con in (db,ev):
        require(not list(con.execute('pragma foreign_key_check')), 'Invalid research join')
    groups = query(db, """select g.identification_id id,g.verbatimScientificName name,g.identificationQualifier qualifier,
           g.higherClassification classification,g.museum_order ord,g.museum_family family,
           g.specimen_count n,g.opinion_id opinion,g.research_status status,g.queue_position position,
           g.conflicting_taxonomic_opinions conflicts,g.historical_names_and_synonyms history,
           i.museum_label label,i.name_form form,i.verbatimIdentification wording,i.verbatimTaxonRank rank
           from group_review g join identifications i using(identification_id) order by g.identification_id""")
    index = {g['id']:i for i,g in enumerate(groups)}
    require(len(index)==len(groups)==4128,'Identification coverage')
    for g in groups:
        for k in ['history','conflicts']:
            g[k]=clean(g[k])
        g['alt']=[]
    opinions={}
    for row in query(db,"""select opinion_id id,identification_id gid,opinion_scope scope,proposed_scientific_name name,
             proposed_genus genus,proposed_family family,proposed_order ord, nature_of_change change,
             taxonomic_status standing,taxonomic_authority authority,confidence,evidence_summary evidence,
             scope_note limits,curator_decision decision from proposal_review order by opinion_id"""):
        require(row['decision'] in ('Pending','Approved'),'Reconcile decisions before regenerating the page')
        group=groups[index[row['gid']]]
        if row['scope']=='Alternative':
            group['alt'].append(row['id'])
        elif row['scope']=='Group':
            require(group['opinion']==row['id'],'Group opinion mismatch')
        opinions[row['id']]={**{k:clean(v) for k,v in row.items() if v},'refs':[]}
    pubs={p['id']:p for p in query(db,'select reference_id id,citation,doi,url from publications order by reference_id')}
    for op,ref,role,loc in db.execute("""select opinion_id,reference_id,role,locator from opinion_references
        order by opinion_id,case role when 'primary' then 0 when 'additional' then 1 else 2 end,reference_id"""):
        require(ref in pubs,'Missing source')
        opinions[op]['refs'].append([ref,role,clean(loc)])
    require(len(opinions)==5100 and all(o['refs'] for o in opinions.values()),'Opinion coverage')
    individual=collections.defaultdict(dict)
    for sid,op,note in db.execute('select specimen_id,opinion_id,basis from individual_checks order by specimen_id'):
        individual[sid].update(op=op,basis=clean(note))
    for sid,op in db.execute('select specimen_id,opinion_id from opinion_specimens order by specimen_id,opinion_id'):
        if op==decisions.OP:continue  # Render the scoped species decision once, in Name review.
        individual[sid].setdefault('limited',[]).append(op)
    for r in query(db,"""select specimen_id,kind,documented_usages usages,comparison,limits,reference_locators locators
                         from type_checks order by specimen_id"""):
        sid=r.pop('specimen_id')
        individual[sid]['check']={k:clean(v) for k,v in r.items()}
    cases={}
    findings={}
    for r in query(ev,"""select specimen_id,identification_id gid,baseline_opinion_id op,finding_id id,
                        documented_match result,finding,proposed_follow_up follow,method,curator_decision decision
                        from b009_findings order by finding_id"""):
        sid=r.pop('specimen_id')
        require(sid not in cases and r['decision']=='Pending','Finding key or decision')
        cases[sid]=findings[r['id']]={**r,'refs':[],'related':[]}
    for key,ref,role,url,loc,citation,doi in ev.execute("""select finding_id,reference_id,role,c.url,locator,s.citation,s.doi
            from b009_citations c join b009_sources s using(reference_id) order by finding_id,role desc"""):
        findings[key]['refs'].append([ref,role,url,loc,citation,doi])
    for key,sid in ev.execute('select finding_id,specimen_id from b009_related_records order by finding_id,specimen_id'):
        findings[key]['related'].append(sid)
    rows=[]
    keys = """sid gid cat type year era period epoch stage rock formation member bed locality prep person
              date field identified idNote note scope layer url event dateId""".split()
    selection = """select s.specimen_id,s.identification_id,c.catalogNumber,r.typeStatus,r.year,
         r.earliestEraOrLowestErathem,r.earliestPeriodOrLowestSystem,r.earliestEpochOrLowestSeries,r.earliestAgeOrLowestStage,
         r."group",r.formation,r.member,r.bed,r.verbatimLocality,r.preparations,r.recordedBy,r.verbatimEventDate,
         r.fieldNumber,r.identifiedBy,r.identificationRemarks,r.occurrenceRemarks,s.scope_note,s.atlas_layer,s.catalogue_url,
         r.eventDate,r.dateIdentified """
    # A single value is safe here only when the two source endpoints coincide.
    require(db.execute('select count(*) '+SOURCE+' where '+' or '.join(
        'r.'+k+' is not r.'+k.replace('earliest','latest').replace('Lowest','Highest') for k in GEO)).fetchone()[0]==0,
        'Age ranges in new data need explicit handling')
    links = atlas_links.destinations()
    pool={'':0}
    known=set()
    tally=collections.Counter()
    for row in db.execute(selection+SOURCE+' order by c.source_row'):
        r=dict(zip(keys,row,strict=True))
        sid=r['sid']
        require(sid not in known and r['url'].startswith('https://'),'Link or specimen ID')
        known.add(sid)
        gi=index[r['gid']]
        group=groups[gi]
        tally[gi]+=1
        require(bool(r['type'])==(r['layer']=='paleontology-types') and r['type'] in ('','Holotype'),'Type mismatch')
        if sid in cases:
            item=cases[sid]
            require(item['gid']==r['gid'] and item['op']==group['opinion'] and r['type']=='Holotype'
                    and item['refs'][0][1]=='Main','B009 linkage')
        if sid in individual:
            notes=individual[sid]
            require(notes.get('op',group['opinion'])==group['opinion'] and
                    all(opinions[op]['gid']==r['gid'] for op in notes.get('limited',[])),'Individual linkage')
        # Refresh only the reader fields. The evidence snapshot retains the intake URLs.
        r['layer'],r['url']=links[sid,r['cat']]
        age=r['epoch'] or r['period'] or r['era']
        lo,hi=INTERVALS_BY_NAME[age] if age else (-1,-1)
        conflict=int(bool(r['stage']) and STAGES[r['stage']]!=age)
        values=[r[k] if k in ('sid','cat','url') else gi if k=='gid' else int(r[k] or 0) if k=='year'
                else pool.setdefault(r[k] or '',len(pool)) for k in keys]
        rows.append(values+[lo,hi,conflict])
    require(len(rows)==66463 and all(tally[i]==g['n'] for i,g in enumerate(groups)),'Specimen count')
    require(len(cases)==179 and len({f['gid'] for f in cases.values()})==175 and set(cases)<=known and
            set(individual)<=known and all(set(f['related'])<=known for f in findings.values()),'Case coverage')
    def natural(r):
        return tuple((0,int(x)) if x.isdecimal() else (1,x.casefold()) for x in re.split(r'(\d+)',r[2])),r[0]
    rows.sort(key=natural)
    return dict(keys=keys+['lo','hi','warning'],strings=list(pool),rows=rows,groups=groups,opinions=opinions,
                pubs=pubs,individual=individual,cases=cases,intervals=INTERVALS)


def encoded(data):
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    return base64.b64encode(gzip.compress(raw,compresslevel=6,mtime=0)).decode('ascii')


def generate(evidence=EVIDENCE):
    import research_b010 as latest
    import research_b011 as followup
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as b, \
         closing(sqlite3.connect(evidence.as_uri()+'?mode=ro',uri=True)) as ev:
        b.row_factory=ev.row_factory=sqlite3.Row
        data=make_data(b,ev)
    stamp=[digest(DB),digest(evidence),digest(latest.OUT),digest(followup.OUT)]
    ps,items=latest.read()
    methods=collections.Counter(x['method'] for x in items.values() if x['scope']=='Holotype')
    require(methods=={'Digitized publication text and catalogue':100,'B008 cited evidence and catalogue':57},
            'Check the evidence counts in the review guide')
    known={r[0]:r for r in data['rows']}
    require(ps.keys()==known.keys(),'Publisher rows')
    data.update(ages={},companions={},publisher=[],timeLabels=[])
    lookup={}
    for r in data['rows']:
        t=tuple(ps[r[0]])
        data['publisher'].append(lookup.setdefault(t,len(lookup)))
    data['timeLabels']=list(lookup)
    for item in items.values():
        sid=item['sid']
        g=data['groups'][known[sid][1]]
        require((g['id'],g['opinion'])==(item['gid'],item['op']) and set(item['related'])<=known.keys(),'B010 joins')
        scope=item['scope']
        field='cases' if scope=='Holotype' else 'companions' if scope=='Related' else 'ages'
        require(sid not in data[field],'Repeated review entry')
        data[field][sid]=item
    require(set(data['cases'])=={r[0] for r in data['rows'] if r[3]},'Flag union')
    require({s for s,v in data['ages'].items() if v['scope']=='Original 95'}==
            {r[0] for r in data['rows'] if r[-1]},'Age conflict union')
    data['followups']=checks=followup.read()
    prior={s:(v['result'],v['id']) for table in ('cases','companions') for s,v in data[table].items()
           if v['result'] in ('Discrepancy','Needs review','Possible paratype')}
    require(prior=={s:(v['scope'],v['prior']) for s,v in checks.items() if v['scope']!='Additional paratype'}
            and len(prior)==95,'Type follow-up queue')
    for sid,x in checks.items():
        row=known[sid]
        g=data['groups'][row[1]]
        require((g['id'],g['opinion'])==(x['gid'],x['op']) and sid==x['sid'] and x['refs']
                and x['decision']=='Pending' and set(x['related'])<=known.keys(),'B011 joins')
        if sid not in prior:
            require(not row[3] and followup.EXTRA[row[2]]==known[x['related'][0]][2]
                    and prior[x['related'][0]][1]==x['prior'],'B011 additional type series')
    require(collections.Counter(x['scope'] for x in checks.values())==followup.SCOPES and
            collections.Counter(checks[s]['result'] for s in prior)==dict(zip(followup.RESULTS,[31,22,33,9]))
            and collections.Counter(x['result'] for x in checks.values())==dict(zip(followup.RESULTS,[37,22,34,9])),
            'Update the evidence counts in the review guide')
    import research_b012 as literature
    stamp.append(digest(literature.OUT))
    data['updates']=updates=literature.read()
    required={sid:(checks[sid]['result'],checks[sid]['id']) for sid in prior if checks[sid]['result']!='Supported'}
    require(len(required)==64 and required=={sid:(x['scope'],x['prior']) for sid,x in updates.items()},'Literature coverage')
    for sid,x in updates.items():
        require(x['sid']==sid and x['decision']=='Pending' and x['refs'] and set(x['related'])<=known.keys()
                and all(x[k]==checks[sid][k] for k in ('gid','op')),'Literature joins')
    merged={**checks,**updates}
    for sub,totals in [(prior,[54,8,28,5]),(updates,[23,8,28,5]),(merged,[60,8,29,5])]:
        require(collections.Counter(merged[s]['result'] for s in sub)==dict(zip(followup.RESULTS,totals)),'Guide totals')
    import research_b013 as evidence_review
    stamp.append(digest(evidence_review.OUT))
    data['evidence']=evidence=evidence_review.read()
    needed={s:(x['result'],x['id']) for s,x in updates.items() if x['result']!='Supported'}
    require(len(needed)==41 and needed=={s:(x['scope'],x['prior']) for s,x in evidence.items()},'Reassessment coverage')
    for sid,x in evidence.items():
        require(x['sid']==sid and x['decision']=='Pending' and x['refs'] and x['need']
                and set(x['related'])<=known.keys() and all(x[k]==updates[sid][k] for k in ('gid','op')),'Evidence joins')
    merged.update(evidence)
    for sub,totals in [(prior,[67,7,17,4]),(updates,[36,7,17,4]),(merged,[73,7,18,4]),(evidence,[13,7,17,4])]:
        require(collections.Counter(merged[s]['result'] for s in sub)==dict(zip(followup.RESULTS,totals)),'Latest results')
    require(sum(len(x['refs']) for x in merged.values())==260 and sum(len(x['related']) for x in merged.values())==184,
            'Current citations and comparisons')
    import research_b014 as source_review
    stamp.append(digest(source_review.OUT))
    data['rechecks']=rechecks=source_review.read()
    unresolved={s:(x['result'],x['id']) for s,x in evidence.items() if x['result']!='Supported'}
    require(len(unresolved)==28 and unresolved=={s:(x['scope'],x['prior']) for s,x in rechecks.items()},'Source coverage')
    for sid,x in rechecks.items():
        require(x['sid']==sid and x['decision']=='Pending' and len(x['refs'])==3 and x['need']
                and set(x['related'])<=known.keys() and all(x[k]==evidence[sid][k] for k in ('gid','op')),'Source joins')
    merged.update(rechecks)
    for sub,totals in [(prior,[73,6,15,1]),(updates,[42,6,15,1]),(merged,[79,6,16,1]),
                       (evidence,[19,6,15,1]),(rechecks,[6,6,15,1])]:
        require(collections.Counter(merged[s]['result'] for s in sub)==dict(zip(followup.RESULTS,totals)),'Source totals')
    require(sum(len(x['refs']) for x in merged.values())==264 and sum(len(x['related']) for x in merged.values())==208,
            'Current source citations and comparisons')
    import research_b015 as publications
    import other_specimens
    stamp.extend([digest(publications.OUT),digest(other_specimens.OUT)])
    data['publications']=pub=publications.read()
    unresolved={s:(x['result'],x['id']) for s,x in rechecks.items() if x['result']!='Supported'}
    require(len(unresolved)==22 and unresolved=={s:(x['scope'],x['prior']) for s,x in pub.items()},'Publication coverage')
    for sid,x in pub.items():
        require(x['sid']==sid and x['decision']=='Pending' and len(x['refs'])==3 and x['need']
                and set(x['related'])<=known.keys() and all(x[k]==rechecks[sid][k] for k in ('gid','op')),'Publication joins')
    merged.update(pub)
    for sub,totals in [(prior,[82,1,12,0]),(updates,[51,1,12,0]),(merged,[88,1,13,0]),
                       (evidence,[28,1,12,0]),(rechecks,[15,1,12,0]),(pub,[9,1,12,0])]:
        require(collections.Counter(merged[s]['result'] for s in sub)==collections.Counter(dict(zip(followup.RESULTS,totals))),'Publication totals')
    require(sum(len(x['refs']) for x in merged.values())==264 and sum(len(x['related']) for x in merged.values())==222,
            'Current publication citations and comparisons')
    data['other']=other=other_specimens.read()
    require(len(other['matches'])==726 and not set(other['matches']).intersection(other['held']),'Other records')
    for sid,x in other['matches'].items():
        r=known[sid]
        g=data['groups'][r[1]]
        require(not r[3] and (x['gid'],x['op'])==(g['id'],g['opinion']) and set(x['related'])<=known.keys()
                and x['decision']=='Pending' and x['refs'],'Unmarked record joins')
    require(all(not known[k][3] for k in other['held']),'Prior type questions')
    import research_b016 as follow
    stamp.append(digest(follow.OUT))
    data['revisit']=recent=follow.read()
    for sid,x in recent.items():
        row=known[sid]
        g=data['groups'][row[1]]
        require(not row[3] and (x['gid'],x['op'])==(g['id'],g['opinion']) and x['sid']==sid and x['decision']=='Pending'
                and set(x['related'])<=known.keys() and sid not in other['held'] and x['refs']
                and x['prior']==other['matches'].get(sid,{}).get('id','') and (x['prior'] or g['status']=='Unresolved'),sid)
    require(len({x['gid']for x in recent.values()if not x['prior']})==148,'Group coverage')
    require(collections.Counter(x['level']for x in recent.values())==
            dict(zip(['Priority record']+follow.LEVELS,[9,34,248,471])),'Revisit population')
    import research_b017 as continued
    stamp.append(digest(continued.OUT))
    data['further'],data['verdigre']=continued.sets(continued.read())
    require(data['further'].keys()=={k for k,x in recent.items() if x['level']=='Catalogue comparison'
        or x['result'] in ('Conflicting accounts','Synonym proposal')},'Reassessment coverage')
    require(len(data['verdigre'])==130 and len(data['verdigre'].keys()&data['further'].keys())==4,'Age scope')
    for part in ('further','verdigre'):
        for sid,x in data[part].items():
            row=known[sid]
            g=data['groups'][row[1]]
            require(not row[3] and (x['gid'],x['op'])==(g['id'],g['opinion']) and sid==x['sid']
                    and set(x['related'])<=known.keys() and x['decision']=='Pending'
                    and x['prior']==(recent[sid]['id'] if part=='further' else ''),sid)
    import research_b018 as follow_up
    stamp.append(digest(follow_up.OUT))
    data['reinvestigated'],data['quarry']=follow_up.sets(follow_up.read())
    require(data['reinvestigated'].keys()=={k for k,x in data['further'].items()
        if x['result']=='Still open' or x['level']=='Catalogue comparison'},'Conflict and catalogue population')
    require(data['quarry'].keys()==data['verdigre'].keys(),'Verdigre population')
    data['catalogueHistory']=follow_up.history_notes()
    data['siteContext']=follow_up.site_notes()
    data['ageCaveat']=follow_up.age_caveat()
    quarry_refs=follow_up.load('sources')
    data['quarrySources']=[quarry_refs[k][1] for k in ('vb','vcimg','vp')]
    require(data['catalogueHistory'].keys()==data['reinvestigated'].keys()|data['quarry'].keys(),'History links')
    with follow_up.readonly(follow_up.OUT)as db:
        data['exportIds']={sid:oid for sid,oid in db.execute(
            'select specimen_id,occurrence_id from review order by specimen_id')}
        aliases={oid.lower():sid for sid,oid in db.execute('select distinct specimen_id,occurrenceID from publisher_history')}
    joined={oid.lower():sid for sid,oid in data['exportIds'].items()}
    joined.update({entry[2].lower():sid for sid,entry in data['catalogueHistory'].items()})
    require(len(aliases)==402 and joined==aliases and data['exportIds'].keys()==data['catalogueHistory'].keys(),'Occurrence aliases')
    data['printed']={}
    cat_index=data['keys'].index('cat')
    for part,former in [('reinvestigated','further'),('quarry','verdigre')]:
        for sid,x in data[part].items():
            row=known[sid]
            g=data['groups'][row[1]]
            require(not row[3] and (x['gid'],x['op'])==(g['id'],g['opinion']) and sid==x['sid']
                    and set(x['related'])<=known.keys() and x['decision']=='Pending'
                    and x['prior']==data[former][sid]['id'],sid)
            if row[cat_index] in follow_up.WITNESSES:
                data['printed'][x['id']]=list(follow_up.WITNESSES[row[cat_index]][1:])
    require(len(data['printed'])==14,'Published details')
    import research_b019 as detail
    import research_b020 as focused
    import research_b021 as evidence_notes
    stamp.extend([digest(detail.OUT),digest(focused.OUT),digest(evidence_notes.OUT)])
    data['tests']=evidence_notes.by_specimen()
    data['testTables']=test_tables(evidence_notes)
    import research_b022 as latest
    import change_levels as rank
    stamp.append(digest(latest.OUT))
    data['investigations']=latest.by_specimen()
    require(set(data['investigations'])=={k for k,x in data['tests'].items() if x['case']!='camel'},'Evidence subset')
    for k,x in data['investigations'].items():
        old=data['tests'][k]
        require((x['prior'],x['gid'],x['op'],x['result'],x['decision'],x['scope'])==
             (old['id'],old['gid'],old['op'],old['result'],'Pending','Evidence note only') and
             set(x['related'])<=known.keys(),k)
    import research_b024 as family
    stamp.append(digest(family.OUT))
    study=data['familyStudy']=family.reader()
    selected_groups={g['id'] for g in data['groups'] if g['status'] in ('Unresolved','Needs review')
        and g['family'] and (data['opinions'][g['opinion']].get('name') or '').casefold()==g['family'].casefold()}
    require(study['groups'].keys()==selected_groups and len(selected_groups)==66 and
        sum(g['n'] for g in study['groups'].values())==784,
        'Family review scope')
    with family.readonly(family.OUT) as con:
        reviewed=list(con.execute('select * from review'))
        require(len(reviewed)==784 and all(r['gid']==data['groups'][known[r['sid']][1]]['id']
          and r['cat']==known[r['sid']][2] and r['decision']=='Pending' and
          (not r['prior'] or r['prior'] in data['individual'][r['sid']]['limited'])for r in reviewed),
          'Individual family checks')
        require(con.execute("select count(*) from group_checks where decision='Pending'").fetchone()[0]==66,'Group decisions')
    import research_b025 as reassessment
    stamp.append(digest(reassessment.OUT))
    conflicts=data['conflictReview']=reassessment.reader()
    require(conflicts.keys()=={sid for sid,x in study['records'].items() if x['result']in
            ('Conflicting evidence','Cast lead')},'Conflict review scope')
    with reassessment.readonly(reassessment.OUT) as con:
        require(all(x['gid']==data['groups'][known[x['sid']][1]]['id'] and x['cat']==known[x['sid']][2]
             and x['decision']=='Pending' and x['previous']=='FS-'+x['sid'][5:] for x in con.execute('select * from findings')),
             'Conflict check keys')
        require(dict(con.execute('select * from inputs'))==reassessment.manifest(),'Stale conflict review')
    import research_b026 as traces
    stamp.append(digest(traces.OUT))
    data['traceReview']=traces.reader()
    with traces.readonly(traces.OUT) as con:
        require(dict(con.execute('select * from inputs'))==traces.manifest(),'Stale tooth and cast evidence')
        require(all(x['gid']==data['groups'][known[x['sid']][1]]['id'] and x['cat']==known[x['sid']][2]
                    and x['decision']=='Pending' and (x['sid'] in conflicts and x['previous']=='CR-'+x['sid'][5:]
                    or x['result']=='Type citation' and x['previous']==data['cases'][x['sid']]['id'])
                    for x in con.execute('select * from findings')),'Tooth and cast keys')
    import research_b023 as casts
    stamp.extend([digest(casts.OUT),digest(casts.PLATE)])
    data['castSources']=casts.by_specimen()
    data['leidyPlate']=base64.b64encode(casts.PLATE.read_bytes()).decode('ascii')
    data['castComparisons']=casts.load('comparisons')
    previous={**data['further'],**data['reinvestigated'],**data['investigations']}
    require(data['castSources'].keys()=={k for k,x in previous.items()if x['result']=='Possible cast source'},
            'Check every possible cast source')
    for k,x in data['castSources'].items():
        old=previous[k]
        require((x['prior'],x['op'],x['gid'],x['decision'],x['scope'])==
            (old['id'],old['op'],old['gid'],'Pending',casts.SCOPE)and set(x['related'])<=known.keys(),k)
    data['changes']=latest.by_group()
    data['changeLevels']=rank.LEVELS
    with latest.readonly(latest.DB)as source:
        records,index=rank.index(source)
    require(index==data['changes'] and index.keys()=={g['id']for g in data['groups']if g['status']=='Proposed change'},'Rank coverage')
    data['changeCounts']=rank.counts(records,index)

    from extract_b021 import PLATE
    require(digest(PLATE)=='aae52cacc7ff134de2c1cecf6d148a3bf88a7e0290935d430aa68f3f0243f6a3','Published skull plate')
    stamp.append(digest(PLATE))
    data['publishedSkull']=base64.b64encode(PLATE.read_bytes()).decode('ascii')
    data['focused']=focused.by_specimen()
    data['detailed']=detail.by_specimen()
    require(data['focused'].keys()=={k for k,v in data['detailed'].items() if v['case']not in ('prong','skinner')},'Evidence selection')
    for k,v in data['focused'].items():
        earlier=data['detailed'][k]
        require((v['prior'],v['gid'],v['op'],v['decision'])==(earlier['id'],earlier['gid'],earlier['op'],'Pending')
                and set(v['related'])<=known.keys() and k==v['sid'],k)
    require(data['tests'].keys()==data['focused'].keys(),'Same specimens')
    for k,v in data['tests'].items():
        x=data['focused'][k]
        require((v['prior'],v['gid'],v['op'],v['decision'],v['level'],v['case'],v['sid'])==
                (x['id'],x['gid'],x['op'],'Pending',x['level'],x['case'],k) and
                v['scope']=='Evidence note only' and set(v['related'])<=known.keys(),k)
    data['comparisons']=comparison_tables(focused)
    with focused.readonly(focused.OUT)as db:
        series=collections.Counter(tuple(r)for r in db.execute(
          "select identified_name,early_interval,late_interval from occurrences where sample='chapter' and identified_name like 'Procamelus %'"))
        require(series[('Procamelus occidentalis','Barstovian','')]==6 and
                sum(n for (name,a,t),n in series.items()if a=='Barstovian')==6,'Barstovian occurrences')
    data['camelRegion']=('The book places P. occidentalis on the High Plains during the Barstovian and Clarendonian. '
        'All six indexed Procamelus occurrences dated only to the Barstovian use that name. '
        'If the proposed age for Verdigre holds, the timing fits. The teeth still need their own evidence.')
    require(data['comparisons'].keys()=={v['case'] for v in data['focused'].values()},'Comparison coverage')
    data['publicNames']=detail.names()
    selected={k:x for k,x in {**data['reinvestigated'],**data['quarry']}.items()
        if x['result']in ('Anatomy conflict','No external match')or
        (k in data['siteContext'] and data['siteContext'][k][3])}
    require(len(selected)==50 and selected.keys()==data['detailed'].keys(),'Detailed selection')
    require(data['publicNames'].keys()==selected.keys(),'Public checks')
    for k,x in data['detailed'].items():
        y=data['publicNames'][k]
        require(y['sid']==k and y['published']==data['groups'][known[k][1]]['name'] and y['media']==0 and
                y['url']==detail.public.source_url(k)and y['verbatim']==y['url']+'/verbatim',k)
        o=selected[k]
        require((x['sid'],x['gid'],x['op'],x['prior'],x['decision'])==(k,o['gid'],o['op'],o['id'],'Pending')
            and set(x['related'])<=known.keys() and all(v[1].startswith('https://')for v in x['refs']),k)
    decisions.attach(data)
    stamp.append(digest(decisions.OUT))
    import research_b033 as levels
    levels.attach(data)
    stamp.append(digest(levels.OUT))
    import research_b034 as independent
    independent.attach(data)
    stamp.append(digest(independent.OUT))
    import review_terms
    review_terms.reader(data)
    stamp.append(digest(review_terms.TERMS))
    import research_b036 as follow_up
    follow_up.attach(data)
    stamp.append(digest(follow_up.OUT))
    template=TEMPLATE.read_text(encoding='utf-8')
    require(template.count('%PAYLOAD%')==1 and MARKER in template,'Review template')
    for token, filename in [('%CITATIONS%', 'specimen_citations.js'),
                            ('%SUMMARIES%', 'specimen_summaries.js'),
                            ('%DETAILS%', 'specimen_details.js')]:
        part = TEMPLATE.with_name(filename).read_text(encoding='utf-8')
        require(template.count(token) == 1 and '</script' not in part.lower(), filename)
        template = template.replace(token, part)
    return taxonomy(template, 'mammals').replace('%RELEASE%',','.join(stamp)).replace('%PAYLOAD%',encoded(data)).encode('utf-8')


def test_tables(batch):
    """Keep museum specimens and regional or experimental comparisons distinct."""
    with batch.readonly(batch.OUT) as db:
        camels=[[n,c,"Disputed" if n=="Sawyer Quarry" else m] for n,c,m in db.execute(
            """select collection_name,county,member from occurrences where reference_id='sites'
               and early_interval='Barstovian' and late_interval='' order by county,member desc,collection_name""")]
        beavers=[[cat,side+' '+span,other+' '+listed] for cat,side,span,other,listed in db.execute(
            """select catalogue,catalogue_side,catalogue_span,printed_side,printed_span
               from jaws join specimens using(specimen_id) order by catalogue""")]
        scores=[[{'M1':'First molar','P4':'Fourth premolar','M2':'Second molar'}[p],
                 str(up)+' / 66',str(lo)+' / 66']for p,up,lo in db.execute(
            """select a.position,a.correct,b.correct from procyon a join procyon b on lower(a.position)=b.position
               where a.position<>b.position order by a.correct desc""")]
        state=[[g,str(n),loc]for g,n,loc in db.execute(
            """select substr(accepted_name,1,instr(accepted_name,' ')-1),count(*),case when max(collection_name='Vista')=1 then 'Cedar Creek and Vista' else 'Cedar Creek' end from occurrences
               where reference_id='colorado' group by 1 order by 2 desc""")]
        lagny=[[cat,num,original]for cat,num,original in db.execute(
            """select distinct catalogue,field_number,original_name from lagny join specimens using(specimen_id)
               order by field_number,catalogue""")]
    require(tuple(map(len,(camels,beavers,scores,state,lagny)))==(6,4,3,3,6),'Comparison tables')
    return {
        'camel':['Barstovian comparisons indexed for chapter 9',['Quarry','County','Rock unit'],camels,
            'All six sites are in Nebraska. The index lists Devil’s Gulch for Sawyer, but its note also reports a placement in Crookston Bridge. Verdigre is in Knox County. No rock unit has been added to a Carnegie record.'],
        'beaver':['Four specimens in the same published list',['CM','Catalogue','Korth (2008)'],beavers,
            'L means left and R means right. Uppercase tooth labels indicate the upper jaw. A reversal of all four sides leaves only CM 18878 in full agreement.'],
        'frick':['Which specimen does the number identify?',['Number','Material','Role'],
            [['CM 11748','Skull cast','Model unknown'],['AMNH 18253','Partial skull','Possible model'],['AMNH 17203','Right lower jaw','Name-bearing type']],
            'AMNH is the American Museum of Natural History. The skull in figure 17 has the same species ending as the Carnegie label, but a different genus. A physical match still needs to be demonstrated.'],
        'flats':['Cricetids in a separate Colorado fossil index',['Genus','Occurrences','Localities'],state,
            'Seven Oligocene occurrences from Cedar Creek and Vista. These are records from other localities. The 63 Carnegie entries are a separate sample.'],
        'coon':['Correct identifications in the two-species study',['Tooth','Upper jaw','Lower jaw'],scores,
            'Each column compares 33 specimens of each living species. These counts describe the study sample. Neither Carnegie cast was scored.'],
        'lagny':['Six catalogue records from the Lagny pit',['CM','Field number','Filed under'],lagny,
            'The table preserves the combined field entry for CM 47637. The classification of CM 47626 includes question marks.']
    }


def comparison_tables(batch):
    """Small, topical tables drawn from checked records. Labels refer to the cited evidence."""
    with batch.readonly(batch.OUT)as db:
        hist={(r['occurrence_no'],r['reid_no']):r for r in db.execute("select * from occurrences where sample='history'")}
        changes=[db.execute('select sum('+k+') from assignments').fetchone()[0]
                 for k in ('p4_fit','short_row_fit','relaxed_fit','exact_fit')]
        require(changes==[6,2,1,0],'Jaw alternatives')
        spell={k:(n,edits)for k,n,edits in db.execute('select * from spellings')}
        codes=[['CM '+cat,field,place.split(' | ')[1].title()]for cat,field,place in db.execute(
            """select catalogue,field_number,locality from specimens
               where catalogue in ('47639','47625','47640','47626','47637','47638','47628')order by field_number""")]
    with batch.readonly(batch.prior.OUT)as db:
        jaws=[[r['catalogue'],r['comparable_side']+' '+r['lower_span'],r['printed_side']+' '+r['printed_span']]
              for r in db.execute("select * from jaws where lower_span<>'' order by catalogue")]
    require([j[0]for j in jaws]==['18875','18876','18877','18878'],'Lower rows')
    jaws[0][2]='p4 measured'
    jaws[1][2]='L p4–m2'
    return {
        'camel':['Two sites with the same earlier name',['Quarry','Original report','Later identification'],
            [[name,hist[n,'']['identified_name']+' ('+hist[n,'']['ref_pubyr']+')',
              hist[n,rev]['identified_name']+' ('+hist[n,rev]['ref_pubyr']+')' if rev else 'None indexed']
             for name,n,rev in [('Verdigre','187295',''),('Black Hawk Ranch','191104','43617')]],
            '“cf.” signals a tentative comparison. A change to a name can alter a database display even when nobody has reidentified that specimen.'],
        'beaver':['Lower teeth recorded for each jaw',['CM','Catalogue','Korth (2008)'],jaws,
            'L means left and R means right. No side is assumed for CM 18875. Two left jaws from Stewart Quarry, UNSM 50990 and 50991, retain teeth through m2 and an empty socket for m3. Korth corrected their name to Eucastor tortus in 2006. The correction concerns those examples alone.'],
        'frick':['Dates that constrain the cast source',['Record','Date','What it dates'],
            [['CM 11748','1928','Recorded event'],['F:AM 28307','1931–33','Quarry discovery'],['F:AM 25400','1939','Skull collection']],
            'These are dates in collection history. The age of the fossil is a separate question.'],
        'flats':['Spellings in the collection',['Entry','Records','Letter edits'],
            [[name,str(spell[name][0]),str(spell[name][1])]for name in ['ELIMYS','ELIOMYS','EUMYS','PLIOMYS','EOMYS','PERIMYS']],
            'Counts use the fourth part of the original classification. Each insertion, deletion or substitution costs one edit.'],
        'coon':['How to orient the comparison',['Cast','Recorded','Compare first'],
            [['CM 46622','Left upper molar','Mirror right M1 and M2'],['CM 46623','Right premolar and molar','Establish upper or lower']],
            'Koomen and colleagues illustrate the upper teeth on the right side of the animal. Mirror only the reference image for the left tooth.'],
        'lagny':['Field numbers around both jaws',['Specimen','Field no.','Area'],codes,
            'The table shows selected neighbours. Some codes occur more than once. The full field number matters.']
    }


def build(path=OUT,evidence=EVIDENCE):
    require(path.resolve()==OUT.resolve(),'The reader has a single permanent location')
    payload=generate(evidence)
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(payload)
    Path(f.name).replace(path)
    print('Built',path.name,len(payload),'bytes')


def verify(path=OUT):
    saved=path.read_bytes()
    require(saved==generate(),'Viewer is stale or was modified')
    blob=saved.split(b'<script id="payload" type="application/octet-stream">',1)[1].split(b'</script>',1)[0]
    data=json.loads(gzip.decompress(base64.b64decode(blob,validate=True)))
    rows=data['rows']
    text=data['strings']
    counts=collections.Counter()
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as b:
        src={x[0]:x[1:] for x in b.execute("""select s.specimen_id,s.identification_id,c.catalogNumber,r.typeStatus,
           r.year,r.earliestEraOrLowestErathem,r.earliestPeriodOrLowestSystem,r.earliestEpochOrLowestSeries,
           r.earliestAgeOrLowestStage,r."group",r.formation,r.member,r.bed,r.verbatimLocality,r.preparations,
           r.recordedBy,r.verbatimEventDate,r.fieldNumber,r.identifiedBy,r.identificationRemarks,r.occurrenceRemarks,
           s.scope_note,s.atlas_layer,s.catalogue_url,r.eventDate,r.dateIdentified """+SOURCE)}
    links = atlas_links.destinations()
    restored = set()
    for r in rows:
        sid,gi,cat,typ,year=r[:5]
        raw=(data['groups'][gi]['id'],cat,text[typ],str(year or ''),*(text[v] for v in r[5:23]),r[23],text[r[24]],text[r[25]])
        source=src.pop(sid)
        dest=links[sid,cat]
        require((*source[:21],*dest,*source[23:])==raw,'Source data mismatch '+sid)
        if not source[21]:
            restored.add((sid,cat))
        else:
            require(source[21]==dest[0] and source[22]==dest[1].split('&gbif=')[0], 'Atlas route changed '+sid)
        counts['occurrence_links']+=int('&gbif=' in dest[1])
        counts['records']+=1
        counts['holotypes']+=int(bool(typ))
        case=data['cases'].get(sid)
        if case:counts[case['id'][5:9].lower()]+=1
        counts['age_field_conflicts']+=r[-1]
        counts['undated']+=int(r[-3]<0)
        counts['broad']+=int(r[-3]!=r[-2])
        counts['no_year']+=int(not year)
        counts['fallbacks']+=int(not r[22])
    import research_b010 as latest
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as b:
        b.row_factory=sqlite3.Row
        ps=latest.load_ages(latest.raw(b))
    require(all(data['timeLabels'][v]==ps[r[0]] for r,v in zip(rows,data['publisher'],strict=True)),'Age text')
    study=data['familyStudy']
    counts['family_records']=sum(g['n']for g in study['groups'].values())
    counts['family_proposals']=sum(bool(s.get('proposed'))for s in study['records'].values())
    require((counts['family_records'],counts['family_proposals'],len(study['records']))==(784,3,71),'Family findings')
    traces=data['traceReview']
    counts['teeth_and_casts']=dict(collections.Counter(x['result'] for x in traces.values()))
    require(counts['teeth_and_casts']=={'Molar position':1,'Catalogue number':1,'Jaw position':2,'Jaw cast':1,'Skull cast':1,'Type citation':1}
            and sum(len(x['refs']) for x in traces.values())==40,'Teeth and casts')
    changes=data['conflictReview']
    counts['conflict_review']=dict(collections.Counter(x['result']for x in changes.values()))
    require(counts['conflict_review']=={'Name proposal':2,'Cast lead':2,'Number check':1,'Tooth position':2,'Published referral':3}
          and sum(bool(x.get('plate'))for x in changes.values())==2,'Conflict review results')
    combined={**study['records'],**changes}
    require({k:x['proposed'] for k,x in changes.items() if x.get('proposed')}==
            {'CMVP-1271956566':'Walshina mcgrewi','CMVP-1271944429':'Walshina shifrae'},'Restricted name proposals')
    counts['current_specimen_proposals']=sum(bool(x.get('proposed'))for x in combined.values())
    require(counts['current_specimen_proposals']==5,'Specimen proposals')
    counts['b011']=len(data['followups'])
    counts['b012']=len(data['updates'])
    require(counts['b012']==64 and sum(len(x['refs']) for x in data['updates'].values())==167,'Literature citations')
    counts['b013']=len(data['evidence'])
    require(counts['b013']==41 and sum(len(x['refs']) for x in data['evidence'].values())==118
            and sum(len(x['related']) for x in data['evidence'].values())==86,'Evidence citations and comparisons')
    counts['b014']=len(data['rechecks'])
    require(counts['b014']==28 and sum(len(x['refs']) for x in data['rechecks'].values())==84
            and sum(len(x['related']) for x in data['rechecks'].values())==85,'Source citations and comparisons')
    counts['b015']=len(data['publications'])
    counts['unmarked_checks']=len(data['other']['matches'].keys() | data['revisit'].keys())
    counts['further']=len(data['further'])
    counts['verdigre']=len(data['verdigre'])
    require((counts['further'],counts['verdigre'])==(485,130),'New coverage')
    levels=collections.Counter(data['further'][k]['level']if data['further'].get(k,{}).get('scope')=='Comparison'
        else r['level']for k,r in data['revisit'].items()if not r['prior'])
    require(levels=={'Numbered account':50,'Published context':632,'Catalogue comparison':71},'Unresolved evidence groups')
    counts.update(reinvestigated=len(data['reinvestigated']),quarry=len(data['quarry']),printed=len(data['printed']))
    after={**data['revisit'],**data['further'],**data['reinvestigated']}
    level_counts=collections.Counter('Possible cast source' if after[k]['result']=='Possible cast source'
        else after[k]['level'] if after[k].get('scope')=='Comparison' else x['level']
        for k,x in data['revisit'].items()if not x['prior'])
    require(level_counts=={'Numbered account':50,'Published context':693,'Possible cast source':5,
        'Catalogue comparison':5},'Earlier distribution')
    leads=[k for k,v in data['tests'].items() if v['result']=='Possible cast source' and after.get(k,{}).get('result')=='No external match']
    require(leads==['CMVP-1271940558'] and after[leads[0]]['level']=='Catalogue comparison','Cast evidence link')
    level_counts['Possible cast source']+=len(leads)
    level_counts['Catalogue comparison']-=len(leads)
    require(sum(level_counts.values())==753 and level_counts['Possible cast source']==6 and
            level_counts['Catalogue comparison']==4,'Latest name evidence')
    require(collections.Counter(x['result']for x in data['quarry'].values())==
        {'Anatomy conflict':2,'Numbered specimen':7,'Field series':121},'Quarry evidence')
    counts['current_name_evidence']=dict(level_counts)
    require(data['siteContext'].keys()<=data['quarry'].keys() and len(data['siteContext'])==99,'Site context coverage')
    counts['quarry_name_differences']=sum(bool(s[3])for s in data['siteContext'].values())
    require(counts['quarry_name_differences']==43 and len(data['ageCaveat'])==4,'Quarry differences')
    counts['detailed']=dict(collections.Counter(x['level']for x in data['detailed'].values()))
    require(counts['detailed']=={'Pronghorn':37,'Cranioceras':3,'Procamelus':3,'Beaver jaws':2,'Catalogue only':5},'Detailed review')
    require(sum(len(x['refs'])for x in data['detailed'].values())==265,'Detailed evidence links')
    counts['focused']=dict(collections.Counter(x['level']for x in data['focused'].values()))
    require(counts['focused']=={'Camel teeth':3,'Beaver jaws':2,'Catalogue only':5}and
            sum(len(x['refs'])for x in data['focused'].values())==65,'Specimen follow-up')
    casts=list(data['castSources'].values())
    counts['cast_sources']=dict(collections.Counter(x['result']for x in casts))
    require(counts['cast_sources']=={'Strong lead':4,'Possible lead':2}and len({x['gid']for x in casts})==5 and
            sum(len(x['refs'])for x in casts)==35 and sum(map(len,data['castComparisons'].values()))==19,
            'Cast evidence')
    family_only=[g for g in data['groups']if g['status']in ('Needs review','Unresolved') and g['family'] and
                 (data['opinions'][g['opinion']].get('name') or '').casefold()==g['family'].casefold()]
    require(len(family_only)==66 and sum(g['n']for g in family_only)==784 and
            all(g['id']not in data['changes'] for g in family_only),'Family names in unresolved groups')
    counts['individual_evidence_notes']=len(data['investigations'])
    counts['changes_by_level']=data['changeCounts']
    require(len(data['investigations'])==7 and sum(len(x['refs'])for x in data['investigations'].values())==43 and
            sum(g['n']for g in data['groups'] if g['id']in data['changes'])==5678,'New evidence or group counts')
    counts['specimen_tests']=dict(collections.Counter(x['result'] for x in data['tests'].values()))
    require(counts['specimen_tests']=={'Regional comparison':3,'Anatomy conflict':2,'Possible cast source':1,
            'Genus unresolved':1,'Cast untraced':2,'Notation unresolved':1} and
            sum(len(x['refs'])for x in data['tests'].values())==66 and
            set(data['testTables'])=={x['case']for x in data['tests'].values()},'Evidence notes')
    counts['published_pairs']=len(data['publicNames'])
    counts['name_comparisons']=sum(len(x['links'])for x in data['publicNames'].values())
    require(counts['published_pairs']==50 and counts['name_comparisons']==104,'Public coverage')
    counts['matched_since']=dict(collections.Counter(item[0]for item in data['catalogueHistory'].values()))
    require(counts['matched_since']=={'2016 · v4.0':199,'2022 · v4.1':4},'Catalogue history')
    require(not data['verdigre'].keys()&data['ages'].keys(),'Age series overlap')
    require(counts['unmarked_checks']==1479,'Double counted priority records')
    require(not src and counts['b011']==102 and counts['holotypes']==336 and counts['fallbacks']==0 and restored==atlas_links.restored() and len(restored)==18 and counts['occurrence_links']==19 and counts['b009']==179 and
            counts['b010']==157 and len(data['ages'])==330 and len(data['companions'])==10,'Incomplete specimen coverage')
    print(dict(counts),hashlib.sha256(saved).hexdigest())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true')
    if not parser.parse_args().verify:
        build()
    verify()
