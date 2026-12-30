"""Independent rank assessment. Read-only catalogue, decisions and earlier research."""
from contextlib import closing
from collections import Counter, defaultdict
import csv, json, sqlite3, hashlib, re
import research_b032 as prior
from research_b032 import (ROOT,DB,digest,read,require,OP,GID,EXCEPT,PARENT,ARCHIVE,SCOPE,
                            EVIDENCE,WOLF,MONTANA,REGISTER)
BASE=ROOT/'research/B033'
WORK=ROOT/'.work/B033'
OUT=BASE/'CMVP-B033-ranks.sqlite'
CSV=BASE/'rank-review.csv'
LAST=ROOT/'validation_B032.json'
RULES=BASE/'findings.json'
SOURCES=BASE/'sources.json'
DBHASH='90ff4f90e356148f9fc9a0ea2d5ea6e07205c9267875d272797a32544fbb7149'
SUMMARY='29 Dec 2026     Rank review of 2,024 groups. All 92 new suggestions remain pending. See Consolidated findings.'
RANKS=['Order','Family','Genus','Species','Subspecies']
TOPICS=RANKS+['Subfamily','Higher placement','Qualifier','Spelling','Locality','Geologic age','Cast source','Material','Type status','Catalogue','Identification']
QUERY="""SELECT o.*,i.*,count(*) n,min(u.catalogNumber) cat FROM current_name_review u
 JOIN opinions o ON o.opinion_id=u.opinion_id JOIN identifications i ON i.identification_id=u.identification_id
 WHERE review_status IN ('Unresolved','Needs review') GROUP BY o.opinion_id
 ORDER BY review_status DESC,o.opinion_id"""

def inputs():
    prior.inputs()
    last=read(LAST)
    require(digest(DB)==last['database_sha256']==DBHASH and digest(prior.OUT)==last['B032_sha256'],'Earlier research')
    book,=(ROOT/'outputs').glob('*/'+last['workbook'])
    require(digest(book)==last['workbook_sha256'],'Reconcile workbook edits first')
    return {p.name:digest(p) for p in (DB,LAST,prior.OUT,SOURCES,RULES)}

def groups(c):
    rows=[dict(r) for r in c.execute(QUERY)]
    require(len(rows)==2024 and sum(r['n'] for r in rows)==23708 and
       hashlib.sha256('\n'.join(r['opinion_id'] for r in rows).encode()).hexdigest()=='d17ebe4a3a5d19a19bc05ab35b7f87fc6abf6409d315462483978990ea8316ae','Recheck membership')
    return rows

def labels(r):
    return [r['museum_order'].title(),r['museum_family'].title(),r['name_genus'],r['name_epithet'],r['third_epithet']]

def describe(r,rule):
    # Rank evidence is independent of the decision. A shorter name, blank,
    # question mark or lower rank omitted by a source never implies deletion.
    orig=labels(r)
    order,family,genus,species,sub=orig
    name=r['verbatimScientificName']
    form=r['name_form']
    q=r['identificationQualifier']
    label=r['museum_label']
    text=r['evidence_summary'].lower()
    kind=r['taxonomic_status'].lower()
    parsed=(r['accepted_scientific_name'] or '').split()
    genus2=r['accepted_genus']
    epithet=parsed[1] if len(parsed)>1 and parsed[0]==genus2 and re.fullmatch('[a-z]{3,}',parsed[1]) else None
    finer=parsed[2] if len(parsed)==3 and epithet and re.fullmatch('[a-z]{3,}',parsed[2]) else None
    other=[r['accepted_order'],r['accepted_family'],genus2,epithet,finer]
    rank=rule.get('rank')
    target=rule.get('target')
    issues=set()
    has=lambda pattern:bool(re.search(pattern,text))
    if form in ('Class','No name'):issues.add('Identification')
    if form=='Other higher name':issues.add('Order' if order else 'Higher placement')
    if form=='Family form':
        issues.add('Genus' if label and not label.rstrip('?').endswith(('ID','IDAE','INDET')) else 'Family')
    if form=='Genus only':issues.add('Genus')
    if form in ('Binomial form','Alternatives','Trinomial form') or species or 'species in question' in q:issues.add('Species')
    if sub or 'subspecies' in kind or has(r'trinomen|trinominal|nominate subspec'):issues.add('Subspecies')
    if 'genus in question' in q or '?' in label or 'genus' in kind or 'generic' in kind:issues.add('Genus')
    if genus and not genus2 and label and (genus.upper() not in label or re.search(r'\b(?:CF|AFF|OR)\b',label)):issues.add('Genus')
    if 'genus in question' in q or 'family in question' in q:issues.add('Qualifier')
    if form=='Genus with notation':
        issues.add('Species' if re.search(r'sp\b|species|nov\b|[a-z]{3,}\?',name.lower()) else 'Genus')
        issues.add('Qualifier')
    if 'family' in kind or '?' in family or has(r'family (?:is (?:doubtful|uncertain)|rank|placement|limits|assignment|spelling|mapping|level|concept|affinity|change|transfer|move|boundar)|families (?:differ|conflict)|questioned family|question.s? the family|place.*?at family rank'):issues.add('Family')
    if '?' in order or has(r'order limits|order placement|ordinal (?:rank|placement|position)|order-level|order assignment|revised order'):issues.add('Order')
    if has(r'generic (?:assignment|affinity|placement|position|usage|limits|concept|boundar|identity|transfer|name|referral|question|split|synonym)|different gen(?:us|era)|two genera|competing genus|other genera|genus (?:itself|first|before|unresolved|uncertain|is questioned|is uncertain|is disputed)|another genus|genera (?:are|now)|across genera|placed in (?:a )?different genus|restricted .*?genus|generic diagnosis|genus-level|genus as|(?:choos|question|verify|confirm|recheck|assign|apply|establish|chang|replac)\w* (?:even |the |a |one |its |either ){0,3}genus'):issues.add('Genus')
    if q not in ('','sp.') or re.search(r'\b(cf|aff|nr|nov|indet|new species|or)\b|[?/+]',(name+' '+label).lower()) or has(r'qualifier|question mark|preserve (?:cf|aff)|retain (?:cf|aff)|tentative comparison|qualified comparison'):issues.add('Qualifier')
    if has(r'spell|transcri|misread|copy(?:ing)? error|misspell|typographic|orthograph|typ[o ] error|truncat|letter transpos|abbreviat(?:ion|ed epithet)|unusual ending'):issues.add('Spelling')
    # Link contextual questions to a review of the group. Never use a bare
    # occurrence of a place, epoch, cast or type as proof of a discrepancy.
    if has(r'locality (?:is )?(?:conflict|unverified|uncertain|itself|mismatch|unknown|discrep|missing|spell|needs|not |could not|remain)|(?:no|without|lacks?|missing|unknown|unverified|conflicting|queried|different|uncertain) (?:precise |exact |a |reported |original |verified )?(?:provenance|locality|station)|(?:verify|check|reconcile|recover|confirm|resolve|compare|trace|separate).{0,40}(?:localit|station|provenance|type site|geograph|sublocality)|provenance (?:is |and )?(?:unknown|missing|imprecise|poor|conflict|unverified|uncertain)'):issues.add('Locality')
    if has(r'(?:check|verify|confirm|reconcile|resolve|recover|trace|conflict|question|discrepancy).{0,38}\b(?:age|horizon|formation|stratigra\w*|epoch|geology|dating|stratigraphic unit)\b|(?:age|stratigraph\w*|horizon|formation|epoch) (?:code |is )?(?:conflict|mismatch|discrep|uncertain|unverified|inconsistent|needs)|age-locality'):issues.add('Geologic age')
    if has(r'(?:cast|replica|mould|mold|plaster|donor|master)') and has(r'provenance|donor|master|original|trace|source|cast parent|mould|mold|copy of|copied from|cast of|identify|match|replica of'):issues.add('Cast source')
    if has(r'(?:(?:verify|check|resolve|confirm|reconcile|inspect|question|uncertain|unknown|conflict|mixed|identify|determine).{0,29}(?:preparation|position|material|bone list|tooth code|element|association|jaw side|side of|inventory|locus|body part)|mixed (?:lot|material)|(?:jaw|tooth|tooth position|element|side|material) (?:discrepancy|mismatch|conflict|uncertain|unverified)|unassociated|unknown preparation|lacks preparation|no preparation|wrong side|composite skeleton)'):issues.add('Material')
    if has(r'(?:verify|confirm|resolve|check|reconcile|match|unverified|uncertain|conflict).{0,34}\b(?:holo|para|syn|lecto)?type (?:status|number|flag|designation|series|listing|citation|claim)|(?:type status|type number|holotype number|type flag|type claim).{0,32}(?:discrep|unverified|not verified|unclear|conflict|incorrect|unconfirmed|uncertain|verify|confirm|could not)'):issues.add('Type status')
    if has(r'cross-reference|duplicate (?:number|record)|accession|catalogue (?:number|error|conflict|discrepancy)|number (?:mismatch|conflict|discrepancy)|verify (?:the )?(?:exact )?number|transposed number'):issues.add('Catalogue')
    if has(r'(?:jaw|molar|teeth|limb|bone|tooth|skull) position') and 'generic position' in text and 'tooth position' not in text:issues.discard('Material')
    if 'override' in rule:issues=set(rule['override'])
    for k,old,new in zip(RANKS,orig,other):
        if new and old and new.casefold()!=old.casefold() and k!=rank:issues.add(k)
    issues.update(rule.get('add',[]))
    if rank:issues.discard(rank)
    if not issues:issues.add('Identification')
    require(issues<=set(TOPICS),'Topic')
    levels=[k for k in TOPICS if k in issues]
    trail={}
    for k,old,new in zip(RANKS,orig,other):
        same=old and new and old.casefold()==new.casefold()
        if rank==k:
            require(old==rule['before'] and old!=target and target.isalpha() and rule['refs'] and rule['reason'],'Rank scope')
            value='Propose '+target
        elif k in issues:
            value='Check'
            if new and not same and old.rstrip('?').casefold()!=new.casefold() and new.isalpha() and new.lower() not in ['indet','unknown','undet','incertae','sedis']:value+=' · compare '+new
        elif not old:value='Not recorded'
        elif same:value='Same in review'
        else:value='Recorded only'
        trail[k]=value
    return dict(checks=levels,assessment=trail,**{k:rule[k] for k in ('rank','before','target','reason','confidence','refs','note') if k in rule})

def make():
    WORK.mkdir(exist_ok=True,parents=True)
    rules,sources=read(RULES),read(SOURCES)
    staging=WORK/'ranks.tmp'
    require(staging.parent==WORK,'Work directory')
    if staging.exists():staging.unlink()
    totals=Counter()
    used=set()
    with closing(sqlite3.connect(DB.as_uri()+'?mode=ro',uri=True)) as c,closing(sqlite3.connect(staging)) as ev:
        c.row_factory=sqlite3.Row
        rset=groups(c)
        require(set(rules)<={r['opinion_id'] for r in rset},'Unknown scope')
        ev.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE inputs(file TEXT PRIMARY KEY,sha TEXT NOT NULL);
        CREATE TABLE assessments(gid TEXT PRIMARY KEY,opinion_id TEXT UNIQUE,recorded TEXT,prior_status TEXT,n INTEGER,review TEXT);
        CREATE TABLE ranks(gid TEXT REFERENCES assessments,rank TEXT,recorded TEXT,assessment TEXT,proposed TEXT,decision TEXT,
          PRIMARY KEY(gid,rank),CHECK((proposed IS NULL AND decision IS NULL) OR (proposed IS NOT NULL AND decision='Pending')));
        CREATE TABLE issues(gid TEXT REFERENCES assessments,topic TEXT,PRIMARY KEY(gid,topic));
        CREATE TABLE members(specimen_id TEXT PRIMARY KEY,cat TEXT,gid TEXT REFERENCES assessments);
        CREATE TABLE citations(id TEXT PRIMARY KEY,label TEXT,url TEXT,locator TEXT);
        CREATE TABLE links(gid TEXT REFERENCES assessments,source_id TEXT REFERENCES citations,PRIMARY KEY(gid,source_id));
        CREATE TABLE original_sources(gid TEXT REFERENCES assessments,reference_id TEXT,role TEXT,locator TEXT);
        CREATE VIEW pending_ranks AS SELECT gid,opinion_id,n,rank,r.recorded,proposed,decision FROM assessments JOIN ranks r USING(gid) WHERE proposed IS NOT NULL;
        """)
        ev.executemany('INSERT INTO inputs VALUES(?,?)',inputs().items())
        ev.executemany('INSERT INTO citations VALUES(?,?,?,?)',[(k,*v)for k,v in sources.items()])
        members=defaultdict(list)
        for a,b,g in c.execute('SELECT specimen_id,catalogNumber,identification_id FROM current_name_review ORDER BY specimen_id'):
            members[g].append((a,b,g))
        links=defaultdict(list)
        for a,b,k,l in c.execute('SELECT opinion_id,reference_id,role,locator FROM opinion_references ORDER BY opinion_id,reference_id,locator'):
            links[a].append((b,k,l))
        with (WORK/CSV.name).open('w',encoding='utf-8-sig',newline='') as out:
            writer=csv.writer(out)
            writer.writerow(['Identification ID','Opinion ID','Recorded name','Qualifier','Classification','Status','Records','Open questions',*RANKS,'Proposed rank','Old','New','Decision','Confidence in change','Reason','Limits','Earlier references','Additional references'])
            for r in rset:
                gid,op,n=r['identification_id'],r['opinion_id'],r['n']
                rule=rules.get(op,{})
                if rule:require((rule['group'],rule['recorded'])==(gid,r['verbatimScientificName']),'Scope drift')
                v=describe(r,rule)
                refs=v.get('refs',[])
                used.update(refs)
                require(links[op] and len(members[gid])==n,'Evidence or membership')
                ev.execute('INSERT INTO assessments VALUES(?,?,?,?,?,?)',(gid,op,r['verbatimScientificName'],r['review_status'],n,json.dumps(v,ensure_ascii=False)))
                ev.executemany('INSERT INTO members VALUES(?,?,?)',members[gid])
                ev.executemany('INSERT INTO issues VALUES(?,?)',[(gid,k)for k in v['checks']])
                ev.executemany('INSERT INTO links VALUES(?,?)',[(gid,k)for k in refs])
                ev.executemany('INSERT INTO original_sources VALUES(?,?,?,?)',[(gid,*x) for x in links[op]])
                for k,old in zip(RANKS,labels(r)):
                    selected=v.get('rank')==k
                    ev.execute('INSERT INTO ranks VALUES(?,?,?,?,?,?)',(gid,k,old,v['assessment'][k],v['target'] if selected else None,'Pending' if selected else None))
                if 'rank'in v:
                    totals[v['rank']]+=n
                    totals[r['review_status']]+=n
                writer.writerow([gid,op,r['verbatimScientificName'],r['identificationQualifier'],r['higherClassification'],r['review_status'],n,' | '.join(v['checks']),*v['assessment'].values(),v.get('rank'),v.get('before'),v.get('target'),'Pending' if 'rank'in v else '',v.get('confidence'),v.get('reason'),v.get('note'),' | '.join(dict.fromkeys(x[0]for x in links[op])),' | '.join(refs)])
        require(used==sources.keys() and not list(ev.execute('PRAGMA foreign_key_check')) and ev.execute('PRAGMA integrity_check').fetchone()==('ok',),'Evidence links')
        require(ev.execute('SELECT count(*),sum(n) FROM pending_ranks').fetchone()==(92,2002),'Proposal count')
        print(ev.execute('SELECT rank,count(*),sum(n) FROM pending_ranks GROUP BY rank').fetchall())
        ev.commit()
    for src,dst in [(staging,OUT),(WORK/CSV.name,CSV)]:
        if not dst.exists() or digest(src)!=digest(dst):src.replace(dst)
    print(totals,digest(OUT))

def attach(data):
    with closing(sqlite3.connect(OUT.as_uri()+'?mode=ro',uri=True)) as ev:
        require(dict(ev.execute('SELECT * FROM inputs'))==inputs(),'Refresh rank evidence')
        audit={g:json.loads(s) for g,s in ev.execute('SELECT gid,review FROM assessments')}
        require(audit.keys()=={g['id']for g in data['groups']if g['status']in ('Needs review','Unresolved')},'Open groups')
        refs=read(SOURCES)
        for gid,v in audit.items():
            # Share citation numbers between original DOIs and the full text.
            dois={'tur':'10.1016/j.quascirev.2020.106740','sk2':'10.1016/j.ympev.2021.107266'}
            v['refs']=[[refs[k][0],'Rank assessment',refs[k][1],refs[k][2],refs[k][0],dois.get(k,'')] for k in v.get('refs',[])]
            if 'rank'in v:
                require(gid not in data['changes'] and gid not in data['familyStudy']['groups'],'Scope collision')
        require(dict(ev.execute('SELECT specimen_id,gid FROM members'))==
            {r[0]:data['groups'][r[1]]['id']for r in data['rows'] if data['groups'][r[1]]['id'] in audit},'Scope by occurrence')
        data['rankAudit']=audit
        data['issueLabels']=TOPICS
        # The list is indexed by occurrence. Separate checks cannot spread
        # from one entry in a group to the rest of its members.
        extra={EXCEPT:['Species','Material']}
        topics={'Tooth position':'Material','Anatomy conflict':'Material','Inventory check':'Material',
            'Number check':'Catalogue','Number conflict':'Catalogue','Published qualifier':'Qualifier',
            'Possible cast source':'Cast source','Cast untraced':'Cast source','Cast lead':'Cast source',
            'Spelling lead':'Spelling','Locality limit':'Locality','Locality discrepancy':'Locality',
            'Site separation':'Locality','Association test':'Material','Mixed assemblage':'Material',
            'Notation unresolved':'Qualifier','Genus unresolved':'Genus'}
        current={**data['other']['matches']}
        for k in ['revisit','further','reinvestigated','detailed','focused','tests','investigations','castSources','conflictReview','traceReview']:
            current.update(data[k])
        for sid,x in current.items():
            if x.get('result') in topics:extra[sid]=[topics[x['result']]]
        data['rankExceptions']=extra

if __name__=='__main__':
    make()
