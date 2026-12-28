"""Reconcile the actual portable register with the frozen input and dated decisions."""
from build import *
from check_review import payload

VALID=ROOT/'validation.json'
def validate():
    html=OUT.read_text(encoding='utf8')
    capsule=base64.b64decode(payload(html),validate=True)
    data=json.loads(gzip.decompress(capsule))
    check(html.count(base64.b64encode(TURTLE.read_bytes()).decode())==2,'assigned turtle')
    check(html.count(review_matches.component(PROJECT))==1,'companion')
    check(not re.search(r'<(?:script|iframe|img)\b[^>]*\bsrc="(?!data:)|analytics\.js|<link rel="stylesheet"',html,re.I),'offline dependencies')
    check((data['version'],data['asOf'])==(ev.VERSION,ev.DATE),'release')
    check(set(data)==set('version asOf keys rows groups notes sources comparisons'.split()),'schema')
    check(data['keys']==KEYS and not re.search(r'locality|coordinate|latitude|longitude|remarks|fieldNotes|occurrenceID|georeference|email|address',dump(data['keys']),re.I),'public fields')
    base=json.loads((ROOT/'baseline.json').read_bytes())
    for file,h in base['hashes'].items():
        p=DWCA/file
        check(digest(p if p.exists() else DWCA/'dataset'/file)==h,file)
    check(base['ipt93_hash']==digest(PRIVATE/'cm_herps_9.3.zip'),'9.3')
    con=source()
    con.execute('attach database ? as x',((WORK/'assessment.sqlite').as_uri()+'?mode=ro',))
    q=con.execute
    check(not q('pragma x.foreign_key_check').fetchall(),'links')
    check(data['sources']==ev.SOURCES,'references')
    groups=groups_from(con)
    opinions=ev.opinions(groups)
    group_stats,coverage,group_types,by_rank,uses=[Counter() for _ in range(5)]
    notes=data['notes']
    seen=set()
    def references(o):
        if not o:return
        check(len(o['refs']) and all(k in ev.SOURCES and l and ev.SOURCES[k][1].startswith('https://') for k,l in o['refs'].items()),o)
        seen.update(o['refs'])
    check(len(groups)==len(data['groups'])==5452,'groups')
    portions=ev.twentieth.portions(ev.opinion,ev.refs,ev.NO,ev.PRO)
    regional=Counter()
    member={s:g for s,g in q('select sid,gid from x.included')}
    gi={}
    for i,(gid,x) in enumerate(groups.items()):
        g=data['groups'][i];gi[gid]=i
        d=json.loads(x['determination'])
        check(all((k in ['n','op','changes','portion'] or (k in d and d[k]==v)) for k,v in g.items()),gid)
        check(g.get('scientificName','')==x['name'] and g['n']==x['n'],gid)
        o=opinions.get(gid);references(o)
        check(g['op']==o and g['changes']==pairs(d,o),gid)
        choice=portions.get(x['name'])
        if choice:
            references(choice)
            check(g['portion']==dict(op=choice,changes=pairs(d,choice)) and o['status']==ev.HOLD,gid)
            raw,changes=q('select opinion,rank_changes from x.portion where gid=?',(gid,)).fetchone()
            check(json.loads(raw)==choice and json.loads(changes)==g['portion']['changes'],gid)
        else:check('portion' not in g,gid)
        status=o['status'] if o else NO
        group_stats[status]+=1;coverage[status]+=x['n'];group_types[status]+=bool(x['types'])
        by_rank.update(g['changes'].keys())
    check(len(data['rows'])==170040,'count')
    by_id={r[0]:r for r in data['rows']}
    check(len(by_id)==170040,'duplicate')
    cards=atlas()
    unique_cards(cards)
    check(html.count(atlas_icon())==1 and "new URL('atlas/herps',home)" in html and
          "new URLSearchParams({layer:'herps-'+r.layer,record:r.cat})" in html,'Atlas links and icon')
    partner=review_matches.targets('herps_literature')
    linked=set()
    types,checked,rank,by_result,by_kind,layers,flags,remaining,proposed,types_assessed,refs=[Counter() for _ in range(11)]
    comps={};restricted=[];holds=[];mapped=multi=conflicts=undated=0
    manuscript=json.loads(BIND.read_bytes())
    headers=[json.loads(q('select v from meta where k=?',(k,)).fetchone()[0]) for k in ('verbatim','interpreted')]
    findings={r['sid']:r for r in q('select * from finding')}
    for x in q('select r.*,a.later_name,a.flags as screened from records r join x.record a using(sid,gid,cat,gbif,occ)'):
        sid,k,c,t=x['sid'],x['gbif'],x['cat'],x['typ']
        row=by_id.pop(k)
        check(len(row)==len(KEYS),k)
        r=dict(zip(KEYS,row));i=gi[x['gid']];g=data['groups'][i]
        cat,layer,m,status=cards.pop(k)
        check(r['g']==i and cat==c==r['cat'] and t==status==r['type'].lower() and layer==r['layer']==TYPES.get(t,layer),k)
        if c in LINK_KEYS:check(LINK_KEYS[c]==(k,layer),c)
        mapped+=m;layers[layer]+=1;types[t or 'non-type']+=1;uses[i]+=1;undated+=not r['year']
        v,b=[dict(zip(h,x[col].split('\t'))) for h,col in zip(headers,['verbatim','interpreted'])]
        for y in (v,b):check((y['gbifID'],y['occurrenceID'],y['catalogNumber'])==(k,x['occ'],c),k)
        check(v['scientificName']==g.get('scientificName','') and r['year']==int(v['year'] or 0),k)
        for key,fieldname in zip(KEYS[18:24],'scientificName acceptedScientificName taxonRank class order family'.split()):
            check(r[key]==b[fieldname],k)
        for key,fieldname in [('field','fieldNumber'),('country','country'),('region','stateProvince'),('collector','recordedBy'),('date','eventDate'),('sex','sex'),('count','individualCount'),('stage','lifeStage'),('prep','preparations'),('previous','previousIdentifications')]:
            if r[key]:check(r[key]==v[fieldname] and not GUARD.search(r[key]),(k,key))
        check(r['other'] in ('',v['recordNumber'],v['otherCatalogNumbers']) and not GUARD.search(r['other']),k)
        check(r['laterName']==safe(x['later_name']),k)
        n=notes.get(k)
        if r['sourceFlag']:flags[r['sourceFlag']]+=1
        if n:
            f=findings.pop(sid);references(n);checked[t or 'non-type']+=1;by_kind[n['kind']]+=1
            check(manuscript.pop(c)==[sid,x['occ'],x['gid']],c)
            check((n['text'],n['original'],n['kind'],n['related'])==(f['evidence'],f['original_type_name'],f['kind'],f['related']),c)
            check(n['specific']==json.loads(f['restricted_opinion']) and n['changes']==json.loads(f['rank_changes']),c)
            if n['specific']:
                references(n['specific'])
                if n['specific']['status']==ev.HOLD:
                    check(not n['changes'] and not n['specific']['name'],c)
                    if c in ev.twentieth.HOLDS:
                        check((v['scientificName'],x['later_name'])==ev.twentieth.HOLDS[c] and 'ipt' in n['refs'],c)
                    else:check(g['op']['status']==ev.PRO and g['changes'],c)
                    holds.append(c)
                else:restricted.append(c)
        elif t:remaining[t]+=1
        include=(not n or n['kind']=='Habitat wording') and ev.twentieth.within(v['scientificName'],v,x['later_name'],x['screened'])
        check(r['portion']==int(include) and member.pop(sid,None)==(x['gid'] if include else None),c)
        if include:
            check(not t and (not n or n['kind']=='Habitat wording') and not v['identificationQualifier'] and g['op']['status']==ev.HOLD,c)
            regional[v['scientificName']]+=1
        selected=g['portion'] if include else g
        o=n['specific'] if n and n['specific'] else selected['op']
        changes=n['changes'] if n and n['specific'] else selected['changes']
        if t and g['op']:types_assessed[t]+=1
        by_result[o['status'] if o else NO]+=1
        label=n['kind'] if n else r['sourceFlag']
        conflicts+=bool((o and o.get('alternative')) or re.search('conflict|Unflagged|Transfer to check',label))
        if changes:
            check(o['status']==ev.PRO and changes==pairs(g,o),c)
            rank.update(changes.keys());multi+=len(changes)>1;proposed[t or 'non-type']+=1
        key=k+'/'+c
        if key in partner: linked.add(key)
        identity=(k,) if n or t or r['sourceFlag'] or key in partner else (i,r['portion'],r['previous'],*row[18:21],r['laterName'],r['sourceFlag'])
        check(comps.setdefault(r['cmp'],identity)==identity,'consolidation')
    check(not (by_id or cards or findings or manuscript) and sum(checked.values())==len(notes),'unmatched')
    check(all(v in html for v in [f"assesses {len(opinions):,} of 5,452",f"covering {170040-coverage[NO]:,} records",f"includes {len(notes):,} separate"]),'guide counts')
    check(len(comps)==len(set(comps.values()))==data['comparisons'],'comparison counts')
    check(all(g['n']==uses[i] for i,g in enumerate(data['groups'])),'group coverage')
    check(len(layers)==12 and layers['types']==152 and layers['syntypes-paratypes']==1844 and mapped==166191 and undated==9726,'atlas totals')
    check(set(holds)=={'P2220','P2221'}|set(ev.twentieth.HOLDS),'individual exceptions to name comparisons')
    check(not member and regional=={'DESMOGNATHUS FUSCUS FUSCUS':3892,'DESMOGNATHUS MONTICOLA':2383,
          'DESMOGNATHUS OCHROPHAEUS':5521,'EURYCEA BISLINEATA':1222,'RANA PIPIENS':157},'limited name comparisons')
    check(by_kind['Measured voucher']==13,'PLOS specimen list and measurement table')
    check(set(restricted)=={'20451','39611','39612','S5724','S5655','6754','6756','6788','50406','38696','60946','60950','26263','29290','29291','R216','39565','21462','116128','130371','3724','3496','P1975','P1976','P1981','P2052','65206','65217','65220','65225','65227','65228','65230','65235',*(str(i) for i in range(9511,9518))} and sum(proposed.values())==by_result[ev.PRO],'restrictions')
    check(q('select count(*) from continuation').fetchone()[0]==q('select count(*) from queue').fetchone()[0],'continuation')
    queue={'record':0,**dict(q('select scope,count(*) from queue group by scope'))}
    con.execute('attach database ? as h20',((PRIVATE/'H020'/'assessment.sqlite').as_uri()+'?mode=ro',))
    last_screen=q("""select a.sid,r.cat,b.kind from h20.queue a join records r using(sid)
                     left join x.finding b on (a.sid,a.gid)=(b.sid,b.gid) where a.scope='record'""").fetchall()
    check(len(last_screen)==337 and all(b for _,_,b in last_screen) and not queue['record'],'H020 screened warnings')
    check({c for _,c,_ in last_screen}==set(map(str,ev.twentyfirst.SELECTED)),'checked ID set')
    screened=Counter(b for _,_,b in last_screen)
    check(screened['Jar reconciliation']==262 and screened['Habitat wording']==44 and screened['Class retained']==10
          and screened['Call to trace']==1 and screened['Chorus association']==5 and screened['Mixed preparation']==3,'screening counts')
    check(q("select count(*) from records r where typ!='' and not exists (select 1 from queue q where q.sid=r.sid)").fetchone()[0]==0,'type work')
    # Count later type statements independently from the type flags and from
    # topotypes. A reviewed lead need not have been accepted as a type.
    lh=json.loads(q("select v from meta where k='later'").fetchone()[0])
    leads={}
    topotypes=Counter()
    formal_words=set()
    # Audit all source fields for explicit designations. This also catches
    # cross-species georeferencing citations and deliberate exclusions.
    pattern=re.compile(r'(?:holo|para|lecto|syn|allo|neo|co)type',re.I)
    for cat,gbif,raw in q("select cat,gbif,verbatim from records where typ='' and verbatim like '%type%'"):
        if pattern.search(raw):
            check(gbif in notes and notes[gbif]['refs'],cat)
            formal_words.add(cat)
    ev_catalogue=ev.individual()
    check(all(not n['related'] or (n['related'] in ev_catalogue and n['related']!=c)
              for c,n in ev_catalogue.items()),'related catalogue')

    col=lh.index('typeStatus')
    for cat,gbif,raw in q("select records.cat,gbif,raw from records join later on sid=exact_sid where typ=''"):
        later_type=raw.split('\t')[col].strip()
        if 'topotype' in later_type.lower():
            check(gbif in notes and notes[gbif]['refs'],cat)
            topotypes[notes[gbif]['kind']]+=1
        elif later_type:
            check(gbif in notes and notes[gbif]['refs'],cat)
            leads[cat]=notes[gbif]['kind']
    check(sum(topotypes.values())==70,'topotype statements')
    check(set(leads)==set('116128 117018 130371 21462 3272 3279 3282 38875 8679 R2625 S5724'.split()),'CM 9.3 type leads')
    check(checked['holotype']==types['holotype']==152 and checked['syntype']==22 and not remaining['holotype'],'name-bearing flags')
    check(q("select count(*) from records r join finding using(sid) where r.cat='R2321' and r.typ='' and kind='Unflagged paratype'").fetchone()[0]==1,'independent exchange evidence')
    pending_leads=Counter()
    for cat,gbif,raw in q("select cat,gbif,verbatim from records where typ='' and flags like '%status lead%'"):
        if gbif not in notes:
            pending_leads[raw.split('\t')[headers[0].index('class')]]+=1
    check(not pending_leads,'remaining archive remarks')
    status_checks=q("select count(*) from records where typ='' and flags like '%status lead%'").fetchone()[0]
    check(q("select count(*) from records r join finding using(sid) where r.typ='' and r.flags like '%status lead%'").fetchone()[0]==status_checks,'archive status remarks')
    for lo,hi in ((40214,40219),(40310,40356),(40426,40429)):
        for cat,raw,kind in q("select r.cat,r.verbatim,f.kind from records r join finding f using(sid) where r.cat between ? and ? and length(r.cat)=5",(str(lo),str(hi))):
            count=raw.split('\t')[headers[0].index('individualCount')]
            if cat in ('40214','40215','40217','40218'):
                check((count,kind)==('0','Transfer evidence') and
                      {'cat17'+str(i) for i in range(36363,36367)}<=ev_catalogue[cat]['refs'].keys(),cat)
            elif cat in ('40319','40337'):
                check((count,kind)==('0','Transfer documented') and 'mx17' in ev_catalogue[cat]['refs'],cat)
            else:
                check((count,kind) in [('0','Transfer to check'),('1','Paratype evidence')],cat)
    disagreements={r['cat']:r['kind'] for r in q("""select r.cat,f.kind from records r join x.record a using(sid)
        left join finding f using(sid) where typ<>'' and instr(lower(a.later_type),typ)=0""")}
    check(set(disagreements)=={'R198','R216','4346'} and all(disagreements.values()),'status discrepancies')
    check(q("select count(*) from records r join x.record a using(sid) join finding f using(sid) where r.cat='14101' and r.typ='' and a.later_type='' and f.kind='Unflagged paratype'").fetchone()[0]==1,'richmondi original series')
    check(q("select count(*) from records r join x.record a using(sid) join finding f using(sid) where r.cat='S5655' and r.typ='' and a.later_type='' and f.kind='Unflagged paratype'").fetchone()[0]==1,'attenboroughi original designation')
    check(ev_catalogue['5655']['kind']=='Number collision' and not ev_catalogue['5655']['specific'],'literal catalogue')
    check(all(ev_catalogue[c]['kind']=='Unflagged type-series lead' and not ev_catalogue[c]['specific'] and not ev_catalogue[c]['original'] for c in ('6755','6793')),'unassigned former numbers')
    check(all(ev_catalogue[c]['specific']['name']=='Hylarana adiscifera' for c in ('6754','6756','6788')),'western paratypes')
    check(ev_catalogue['8679']['kind']=='Unflagged paratype lead' and not ev_catalogue['8679']['specific'] and
          {'bis13','orig72','tighe'}<=ev_catalogue['8679']['refs'].keys(),'unassigned measurement rows')
    check(ev_catalogue['S5724']['specific']['name']=='Hemidactylus nzingae' and
          ev_catalogue['S5724']['kind']=='Unflagged paratype' and '51.5 mm' in ev_catalogue['S5724']['text'],'CM paratype in table 5')
    check(ev_catalogue['S5932']['kind']=='Unflagged paratype lead' and not ev_catalogue['S5932']['specific'] and
          '46.6 mm' in ev_catalogue['S5932']['text'],'distinct Chicago paratype')
    check(all(ev_catalogue[c]['kind']=='Number collision' and ev_catalogue[c]['related']=='S'+c and
          not ev_catalogue[c]['specific'] for c in ('5724','5932')),'unprefixed numbers')
    for n in (2482,2484,2501,2504,2505,2506,2508):
        x=ev_catalogue['P'+str(n)]
        check(x['kind']=='Unflagged type-series lead' and not x['specific'] and not x['original'],n)
        check({k for k in x['refs'] if k.startswith('hm12')}==({'hm12'+str(i) for i in range(20101,20105)}
              if n in (2484,2504,2506,2508) else set()),n)
    boulton={c:raw.split('\t') for c,raw in q("select cat,verbatim from records where length(cat)=5 and cat between 'S5617' and 'S5994'")}
    check(set(boulton)=={'S'+str(n) for n in range(5617,5995)} and set(boulton)<=ev_catalogue.keys(),'Pulitzer expedition')
    check(all('angola' in ev_catalogue[c]['refs'] for c in boulton),'Schmidt numbers')
    check(sum(r[headers[0].index('eventDate')].startswith('1931-01-') for r in boulton.values())==331,'January series')
    check(all(ev_catalogue[c]['kind']=='Catalogue conflict' and 'lang11' in ev_catalogue[c]['refs'] for c in ['46069','46070']),'Brussels lot conflict')
    check(all(k in ev_catalogue[c]['refs'] for c,k in [('S5620','fm18478'),('S5861','fm18481'),('S5933','fm18482'),('S5862','har39727'),('S5622','har39728'),('S5632','har38383'),('S5646','har38384')]),'gecko recipient numbers')
    check(not any(str(i) in ev_catalogue for i in range(172593,172599)) and len(json.loads((WORK/'outside.json').read_bytes())['records'])==6,'additional material excluded')
    check(all(ev_catalogue[str(n)]['kind']=='Year conflict' and 'st13' in ev_catalogue[str(n)]['refs']
              for n in range(39445,39465)),'cataplexis original paratypes')
    check(ev_catalogue['39611']['specific']['change']=={'Genus':'Antillotyphlops'} and
          ev_catalogue['39612']['specific']['change']=={'Genus':'Antillotyphlops','Species':'naugus'},'separate Virgin Islands paratypes')
    check(all(ev_catalogue[c]['kind']=='Voucher comparison' and not ev_catalogue[c]['original'] and
              len([k for k in ev_catalogue[c]['refs'] if k.startswith('hv13')])==count
              for c,count in [('37805',11),('37806',5),('37883',3),('37884',3),('37885',3),('37886',3)]),'Whiteman Harvard comparisons')
    check(all('tm13' in ev_catalogue[str(n)]['refs'] for n in range(40591,40595)) and
          'to13' in ev_catalogue['83302']['refs'],'Thomas type lists')
    from supplement import index
    supplement=index()
    check(status_checks==453 and not pending_leads,'archive lead coverage')
    explicit={cat:(gbif,typ) for cat,gbif,typ in q("select cat,gbif,typ from records where typ<>''") if cat in supplement}
    check(len(explicit)==823 and all(t==supplement[c][1] for c,(_,t) in explicit.items()),'numbered list roles')
    completed=Counter()
    for c,(gbif,role) in explicit.items():
        line=supplement[c][0]
        note=notes.get(gbif)
        if line<38288 or role=='holotype':
            check(note and 'ann51' in note['refs'] and note['original'],c)
        if note:completed[role]+=1
    check(sum('swf10' in n['refs'] and n['original'].endswith('Fowler, 1973') for n in notes.values())==103,'Jamaica paratypes')
    check(all((ev_catalogue[c]['kind'],source in ev_catalogue[c]['refs'])==(kind,True) for c,source,kind in [
        ('41595','bo10','Date conflict'),('37433','cg10','Holotype evidence'),('36085','cg10','Lot reconciliation'),
        ('41160','ann51','Outside type series'),('50403','cg10','Locality conflict')]),'published series')
    for c,label,exact in [('R302','Transfer documented','FMNH 22584'),('S7371','Transfer documented','121206'),
                          ('S4891','Transfer documented','R-48774'),('33518','Transfer documented','CAS 93034'),
                          ('45933','Type conflict','35751'),('R2291','Excluded by reviser','taylori'),('P2404','Type conflict','1967'),
                          ('38800','Transfer evidence','57325'),('89459','Paratype to check','Greer')]:
        check(ev_catalogue[c]['kind']==label and exact in ev_catalogue[c]['text'],c)
    check(all(ev_catalogue[str(c)]['kind']=='Date conflict' and 'dif15' in ev_catalogue[str(c)]['refs']
              for c in range(52265,52271)),'peratus printed year')
    check(ev_catalogue['37811']['kind']=='Lot reconciliation' and '45821' in ev_catalogue['45851']['text'] and
          all(ev_catalogue[str(n)]['kind']=='Associated material' for n in (41135,41136)),'lot and associated specimens')
    check(all(ev_catalogue[str(n)]['kind']=='Field number conflict' for n in (52300,54140,54141)),'sheplani field tags')
    # A documented contradiction is a completed comparison, never an automatic confirmation.
    check(not remaining and checked['paratype']==types['paratype']==1822 and
          not group_types[NO] and sum(types_assessed.values())==1996 and
          all(types[t]==checked[t]==types_assessed[t] for t in ('holotype','paratype','syntype')),'all flagged types and groups checked')
    check(sum(completed.values())==len(explicit),'coverage of published supplement')
    check(all(ev_catalogue[str(n)]['kind']=='Type conflict' and
              {'cm','t20','stejnegeri'}<=ev_catalogue[str(n)]['refs'].keys() and
              ev_catalogue[str(n)]['specific'] is None for n in range(3301,3304)),'disputed identity of Taylor frogs')
    for c,kind,key,phrase in [('3300','Type conflict','fm1722511','A3300/F319'),
                             ('18116','Transfer documented','dc17','109226'),
                             ('18117','Transfer documented','h17A-24584','18117'),
                             ('20387','Transfer documented','cat1790348','90348'),
                             ('40319','Transfer documented','fm17154773','154773'),
                             ('40337','Transfer documented','fm17154774','154774'),
                             ('P2365','Unflagged paratype lead','fm1722527','1916'),
                             ('S8808','Transfer documented','h17R-46681','M.8808'),
                             ('70115','Transfer evidence','cat17182298','30472'),
                             ('17428','Transfer evidence','cat1735943','17427–30'),
                             ('R313','Transfer conflict','harR-17699','373'),
                             ('3297','Transfer documented','cat668588224','22515'),
                             ('3458','Transfer documented','cat668588225','22516'),
                             ('S8113','Type conflict','mar16','1294'),
                             ('23932','Date conflict','harR-46121','4 October'),
                             ('147717','Field number conflict','du16','REE 201'),
                             ('53948','Paratype evidence','cad16','paratopotypes'),
                             ('20082','Lot reconciliation','cm','six larvae'),
                             ('P2645','Lot reconciliation','cm','nine juveniles')]:
        n=ev_catalogue[c]
        check(n['kind']==kind and key in n['refs'] and phrase in n['text'],c)
    check(all(ev_catalogue[c]['related']==other and not ev_catalogue[c]['original'] for c,other in
              [('2278','22780'),('S6490','S6491'),('R373','R313')]),'control records outside type series')
    from eighteenth import TABLES,MC,GREEN
    rows18={'R'+str(n) for _,_,cases in TABLES.values() for n,_,_,_ in cases}
    numbers18={'R'+str(n) for n,_,_,_ in GREEN}
    check(len(rows18)==149 and len(numbers18)==14 and not rows18.intersection(numbers18),'printed measurement tables')
    check(all(('griff' in ev_catalogue[c]['refs'] or 'gr18' in ev_catalogue[c]['refs'])
              for c in rows18|numbers18),'printed source per record')
    check(len(MC)==len(set(MC.values()))==15 and all('led17298' in ev_catalogue[c]['refs']
           and ('ms18'+str(n) if n!=11865 else 'mcz11865') in ev_catalogue[c]['refs']
           and 'R-'+str(n) in ev_catalogue[c]['text'] for n,c in MC.items()),'1916 accession ledger')
    check(all('led14725' in ev_catalogue[c]['refs'] and 'detached' in ev_catalogue[c]['text']
              for c in ('3308','3309','3311','3319')),'four detached tags')
    for c,kind,key,phrase in [('20451','Unflagged paratype','goin18','24585'),
                              ('R198','Paratype evidence','led17298','blank'),
                              ('R101','Probable range error','gr18','407 mm'),
                              ('R93','Transfer documented','led17298','11860'),
                              ('R92','Transfer to check','gr18','514 mm'),
                              ('R2682','Transfer documented','led17662','1919'),
                              ('R205','Measurement conflict','griff','404 mm'),
                              ('R1','Date conflict','griff','1901'),
                              ('P1896','Unflagged paratype lead','ms18R-20143','R406')]:
        detail=ev_catalogue[c]
        check(detail['kind']==kind and key in detail['refs'] and phrase in detail['text'],c)
    check(q("select count(*) from records r join x.record a using(sid) where r.cat='20451' and a.later_type='' and r.typ=''").fetchone()[0]==1,'unflagged 20451')
    # Compare decisions to the sealed H018 records, independent of the UI labels.
    con.execute('attach database ? as prev',((PRIVATE/'H018'/'assessment.sqlite').as_uri()+'?mode=ro',))
    priority={}
    for kind,total in [('Type conflict',25),('Type-series conflict',2),('Paratype to check',64),('Transfer to check',121)]:
        transitions=q("""select a.kind,b.kind,b.sid,a.evidence,b.evidence from prev.finding a
                         join x.finding b using(sid,gid) where a.kind=?""",(kind,)).fetchall()
        check(len(transitions)==total and all(x[3]!=x[4] for x in transitions),kind)
        priority[kind]=dict(Counter(x[1] for x in transitions))
    for c,kind,key,phrase in [('41160','Outside type series','orig72','41195–99'),
                              ('R216','Holotype evidence','code','180 mm'),
                              ('3503','Paratype evidence','t20','F334'),
                              ('S4380','Transfer documented','h19send','R-18600'),
                              ('S5829','Transfer documented','dest191987070966','76697'),
                              ('S5935','Transfer documented','dest191987172924','80391'),
                              ('S5927','Transfer documented','dest191987185502','80393'),
                              ('14276','Transfer documented','dest191324149060','167776'),
                              ('14278','Transfer documented','dest191324149062','167777'),
                              ('14279','Transfer documented','dest191324149077','167778'),
                              ('118695','Paratype to check','ped19','5311')]:
        d=ev_catalogue[c]
        check(d['kind']==kind and key in d['refs'] and phrase in d['text'],c)
    check(all(ev_catalogue[str(c)]['kind']=='Date conflict' and 'gali19' in ev_catalogue[str(c)]['refs'] for c in range(83051,83061)),'explicit Haitian series')
    check(all(ev_catalogue[str(c)]['kind']=='Paratype evidence' and k in ev_catalogue[str(c)]['refs'] for c,k in [(76256,'fml19'),(76257,'fml19'),(112377,'grip19'),(112378,'grip19')]),'direct paratype proofs')
    check(all(ev_catalogue[str(c)]['kind']=='Transfer to check' for c in [14272,14273,14274,14275,14277,14280,14281]),'no interpolation from Florida')
    check(all('h19send' not in ev_catalogue[c]['refs'] for c in ('S4381','P1770','P1773')),'no inferred Harvard receipts')
    focused=Counter()
    for row in data['rows']:
        n=notes.get(row[0])
        if not n:continue
        flagged=bool(dict(zip(KEYS,row))['type'])
        kind=n['kind']
        if kind=='Paratype to check':focused['paratypes']+=1
        if kind=='Transfer evidence':focused['partial_transfers']+=1
        if kind=='Transfer to check':
            focused['transfers']+=1
            if flagged:focused['flagged_transfers']+=1
        if kind.endswith('conflict') and flagged:focused['disputes']+=1
        if kind in ('Type conflict','Type-series conflict'):focused['type_disputes']+=1
    for k,condition in [('paratypes',"kind='Paratype to check'"),('partial_transfers',"kind='Transfer evidence'"),('transfers',"kind='Transfer to check'"),('flagged_transfers',"kind='Transfer to check' and typ<>''"),
                        ('disputes',"kind like '%conflict' and typ<>''"),('type_disputes',"kind in ('Type conflict','Type-series conflict')")]:
        check(q("select count(*) from records join finding using(sid) where "+condition).fetchone()[0]==focused[k],k)
    report=dict(h020_record_screen=screened,limited_name_comparisons=regional,h018_followup=priority,griffin_table_records=len(rows18|numbers18),harvard_1916=len(MC),focused_worklist=focused,boulton_reptile_records=len(boulton),additional_skinks_outside_archive=6,supplement_numbered_records=len(explicit),supplement_individually_checked=completed,checked_status_remarks=status_checks,outstanding_status_remarks=pending_leads,status_discrepancies=disagreements,version=ev.VERSION,date=ev.DATE,sha256=digest(OUT),size=OUT.stat().st_size,payload=sha256(capsule).hexdigest(),
        icon=digest(TURTLE),atlas_icon=digest(ATLAS/'dist/art/atlas-icon.svg'),unique_atlas_numbers=len(data['rows']),atlas_manifest=digest(ATLAS/'dist/data/records.json'),baseline=digest(ROOT/'baseline.json'),
        records=len(data['rows']),groups=len(groups),comparisons=len(comps),types=types,layers=layers,mapped=mapped,undated=undated,
        group_status=group_stats,group_coverage=coverage,groups_with_type=group_types,types_in_assessed_groups=types_assessed,
        effective_status=by_result,restricted=sorted(restricted),restricted_holds=sorted(holds),conflict_filter=conflicts,
        groups_by_rank=by_rank,records_by_rank=rank,multiple_ranks=multi,proposals=proposed,source_flags=flags,individual_checks=checked,
        reviewed_topotypes=topotypes,unflagged_designation_word_matches=len(formal_words),
        checks_by_kind=by_kind,reviewed_later_type_leads=dict(sorted(leads.items())),types_without_individual_check=remaining,used_sources=len(seen),queue=queue,
        partner_evidence=len(partner),exact_companion_links=len(linked))
    con.close()
    save(VALID,report)
    print(json.dumps(report,indent=2))
if __name__=='__main__':validate()
