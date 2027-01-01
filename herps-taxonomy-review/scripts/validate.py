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
    portions=ev.portions()
    regional=Counter()
    ranks=ev.names27.profiles(groups,opinions,ev.opinion,ev.refs)
    ranks.update(ev.names28.evaluate(groups,ev.opinion,ev.refs)[1])
    ranks.update(ev.names29.profiles(groups,opinions,ev.opinion,ev.refs))
    ranks.update(ev.additional(groups,opinions))
    multi_open=0
    subsets=ev.names27.subsets(ev.opinion,ev.refs)
    rank_extra,partial_states,new_regions,all_levels=Counter(),Counter(),Counter(),Counter()
    new_members=dict(q('select sid,gid from x.selected'))
    exceptions={s:json.loads(z) for s,z in q('select * from x.rank_exception')}
    check(len(exceptions)==len(ev.types27.CHECKS)+len(ev.types28.H)+len(ev.types28.PRO)+len(ev.types29.H)+len(ev.types29.PRO)+len(ev.types29.RETAIN)+sum(len(e.holds)+len(e.proposed)+len(e.retain) for e in ev.editions) and len(ranks)==388+sum(len(e.scope)+len(e.again) for e in ev.editions),'rank applicability')
    check({g:json.loads(z) for g,z in q('select * from x.rank_review')}==ranks,'rank register')
    member={s:g for s,g in q('select sid,gid from x.included')}
    gi={}
    for i,(gid,x) in enumerate(groups.items()):
        g=data['groups'][i];gi[gid]=i
        d=json.loads(x['determination'])
        check(all((k in ['n','op','changes','portion','subset','ranks'] or (k in d and d[k]==v)) for k,v in g.items()),gid)
        check(g.get('scientificName','')==x['name'] and g['n']==x['n'],gid)
        o=opinions.get(gid);references(o)
        check(g['op']==o and g['changes']==pairs(d,o),gid)
        check(g.get('ranks')==ranks.get(gid),gid)
        if gid in ranks:references(ranks[gid])
        sub=subsets.get(x['name'])
        if sub:
            references(sub)
            check(g['subset']==dict(op=sub,changes=pairs(d,sub)) and o['status']==ev.HOLD,gid)
            raw,changes=q('select opinion,rank_changes from x.subset where gid=?',(gid,)).fetchone()
            check(json.loads(raw)==sub and json.loads(changes)==g['subset']['changes'],gid)
        else:check('subset' not in g,gid)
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
                    if c in ev.HOLDS:
                        check((v['scientificName'],x['later_name'])==ev.HOLDS[c] and 'ipt' in n['refs'],c)
                    else:check(g['op']['status']==ev.PRO and g['changes'],c)
                    holds.append(c)
                elif c in ev.types29.RETAIN or c in ev.extraNo:
                    check(n['specific']['status']==ev.NO and not n['changes'] and not t,c)
                else:restricted.append(c)
        elif t:remaining[t]+=1
        include=(not n or n['kind']=='Habitat wording' or c in ev.preserve) and ev.within(v['scientificName'],v,x['later_name'],x['screened'])
        extra=not n and ev.names27.within(v['scientificName'],v,x['later_name'],x['screened'])
        check(not (extra and include) and new_members.pop(sid,None)==(x['gid'] if extra else None),c)
        if extra:
            check(not t and not v['identificationQualifier'] and not v['previousIdentifications'],c)
            new_regions[v['scientificName']]+=1
        check(r['portion']==(2 if extra else int(include)) and member.pop(sid,None)==(x['gid'] if include else None),c)
        if include:
            check(not t and (not n or n['kind']=='Habitat wording' or c in ev.preserve) and not v['identificationQualifier'] and g['op']['status']==ev.HOLD,c)
            regional[v['scientificName']]+=1
        selected=g['subset'] if extra else g['portion'] if include else g
        o=n['specific'] if n and n['specific'] else selected['op']
        changes=n['changes'] if n and n['specific'] else selected['changes']
        profile=n.get('ranks') if n and n['specific'] else selected.get('ranks')
        if n:check(n.get('ranks')==exceptions.pop(sid,None),c)
        if c in ev.extraNo or c in ev.extraPro or any(c in e.holds for e in ev.editions):
            check(n['ranks']==ev.extra_case(c,json.loads(groups[x['gid']]['determination']),o),c)
        if c in ev.types29.H or c in ev.types29.PRO or c in ev.types29.RETAIN:
            check(n['ranks']==ev.types29.exception(c,json.loads(groups[x['gid']]['determination']),o),c)
        if c in ev.types28.H or c in ev.types28.PRO:
            check(n['ranks']==ev.types28.exception(c,json.loads(groups[x['gid']]['determination']),o),c)
        if profile:
            references(profile)
            check(profile['states'].keys()==RANKS.keys(),c)
            for level,(prior,target) in profile['pairs'].items():
                check(prior==v[RANKS[level]] and prior and target and prior.casefold()!=target.casefold()
                      and profile['states'][level].startswith('Proposed'),c)
            if o['status']==ev.PRO:check(changes==profile['pairs'],c)
            elif profile['pairs']:
                check(not changes and o['status'] in (ev.HOLD,ev.OPEN),c)
                rank_extra.update(profile['pairs'].keys())
                partial_states[o['status']]+=1
                multi_open+=len(profile['pairs'])>1
        all_levels.update((changes or (profile or {}).get('pairs',{})).keys())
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
        check(comps.setdefault(r['cmp'],identity)==identity,('consolidation',c,identity,comps.get(r['cmp'])))
    check(not (by_id or cards or findings or manuscript) and sum(checked.values())==len(notes),'unmatched')
    check(all(v in html for v in [f"assesses {len(opinions):,} of 5,452",f"covering {170040-coverage[NO]:,} records",f"includes {len(notes):,} separate"]),'guide counts')
    check(len(comps)==len(set(comps.values()))==data['comparisons'],'comparison counts')
    check(all(g['n']==uses[i] for i,g in enumerate(data['groups'])),'group coverage')
    check(len(layers)==12 and layers['types']==152 and layers['syntypes-paratypes']==1844 and mapped==166191 and undated==9726,'atlas totals')
    check(set(holds)=={'P2220','P2221'}|set(ev.HOLDS),'individual exceptions to name comparisons')
    check(not exceptions and not new_members and new_regions=={'BUFO VALLICEPS':177,'KINOSTERNON SCORPIOIDES CRUENTATUM':14},'new scopes')
    check(not member and regional=={'DESMOGNATHUS FUSCUS FUSCUS':5393,'DESMOGNATHUS MONTICOLA':2383,
          'DESMOGNATHUS OCHROPHAEUS':5521,'EURYCEA BISLINEATA':1686,'RANA PIPIENS':389,
          'PLETHODON GLUTINOSUS':1772,'PLETHODON WEHRLEI':257,'DESMOGNATHUS FUSCUS':718,
          'ACRIS CREPITANS CREPITANS':487,'CHELYDRA SERPENTINA':440,'GRAPTEMYS OUACHITENSIS':369,
          'HOLBROOKIA MACULATA APPROXIMANS':177,'AMBYSTOMA TIGRINUM TIGRINUM':124,
          'PHRYNOSOMA HERNANDEZI':97,'HEMIDACTYLUS MABOUIA':86,'EUPHLYCTIS HEXADACTYLUS':79,
          'RANA ANGOLENSIS':72,'RANA ERYTHRAEA':68,'SCINAX RUBRA':52,'BUFO VALLICEPS':51,
          'MANNOPHRYNE TRINITATIS':28,'HOPLOBATRACHUS TIGERINUS':106,
          'SISTRURUS CATENATUS CATENATUS':71,'SCELOPORUS UNDULATUS HYACINTHINUS':461,
          'SCELOPORUS UNDULATUS UNDULATUS':50,'LEPTODACTYLUS PODICIPINUS':71,'BUFO MARINUS':52,
          'AMBYSTOMA TIGRINUM MELANOSTICTUM':46,'SPHAERODACTYLUS CINEREUS':16,'TROPIDOPHIS PARDALIS':12,
          'ANOLIS SAGREI ORDINATUS':282,'PSEUDACRIS FERIARUM':108,'PLETHODON RICHMONDI':129,
          'DESMOGNATHUS FUSCUS CONANTI':355,'ELAPHE OBSOLETA OBSOLETA':235,'ELAPHE OBSOLETA':5,
          'ECHIS CARINATUS':50,'RANA PRETIOSA':37,'ASCAPHUS TRUEI':14,'AMPHIUMA MEANS':46,
          'LAMPROPELTIS CALLIGASTER RHOMBOMACULATA':52,'NERODIA FASCIATA FASCIATA':32,
          'CROTALUS VIRIDIS VIRIDIS':18,'CERBERUS RYNCHOPS':55,'DIPSOSAURUS DORSALIS DORSALIS':42,
          'AGKISTRODON CONTORTRIX PHAEOGASTER':39,'BOA CONSTRICTOR IMPERATOR':6,'PLETHODON JORDANI':113,
          'DESMOGNATHUS AURICULATUS':51,'ELAPHE OBSOLETA QUADRIVITTATA':36,'ELAPHE OBSOLETA LINDHEIMERI':22,
          'DESMOGNATHUS QUADRAMACULATUS':173,'MACROCLEMYS TEMMINCKII':298,
          'GASTROPHRYNE OLIVACEA':169,'BUFO REGULARIS REGULARIS':70,'DRYMARCHON CORAIS COUPERI':12,
          'PLETHODON HOFFMANI':65,'PSEUDACRIS REGILLA':20,'SCELOPORUS MAGISTER BIMACULOSUS':29,
          'DENDRELAPHIS CAUDOLINEATUS':25,'CNEMIDOPHORUS SEPTEMVITTATUS SCALARIS':29,
          'PSEUDIS PARADOXA':19,'BATRACHOSEPS ATTENUATUS ATTENUATUS':9,'LEPTODACTYLUS BOLIVIANUS':1,
          'POLYCHRUS MARMORATUS':12,'CNEMIDOPHORUS OCELLIFER':4},'limited name comparisons')
    # Check the printed checklist pages independently of the web addresses.
    ssar=(PRIVATE/'ssar.txt').read_text(encoding='utf8').split('---PAGE ')[8:]
    for label,term in [('BUFO VALLICEPS','valliceps'),('PHRYNOSOMA HERNANDEZI','hernandesi'),
                       ('SISTRURUS CATENATUS CATENATUS','catenatus'),('PITUOPHIS MELANOLEUCUS SAYI','P. c. sayi'),
                       ('THAMNOPHIS PROXIMUS ORARIUS','orarius'),('NECTURUS MACULOSUS MACULOSUS','maculosus'),
                       ('AGKISTRODON PISCIVORUS CONANTI','A. conanti')]:
        [ref]=[op['refs']['ss'] for i,op in opinions.items() if groups[i]['name']==label]
        check(term in ssar[int(ref.removeprefix('p. '))],label)
        if label in portions and 'ss' in portions[label]['refs']:
            check(ref==portions[label]['refs']['ss'],label)
    check(by_kind['Measured voucher']==13,'PLOS specimen list and measurement table')
    check(set(restricted)=={'25368','54540','54541','54542','15808','17724','17725','17726','20451','39611','39612','S5724','S5655','6754','6756','6788','50406','38696','60946','60950','26263','29290','29291','R216','39565','21462','116128','130371','3724','3496','P1975','P1976','P1981','P2052','65206','65217','65220','65225','65227','65228','65230','65235',*(str(i) for i in range(9511,9518))}|set(ev.types28.PRO)|set(ev.types29.PRO)|set(ev.extraPro) and sum(proposed.values())==by_result[ev.PRO],'restrictions')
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
            elif cat in ('40317','40328'):
                check((count,kind)==('0','Transfer evidence') and
                      {'cat1795795','cat1795796','ku26'}<=ev_catalogue[cat]['refs'].keys(),cat)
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
    for n in range(3300,3304):
        old_id,new_id=str(n),str(n+81217)
        a,b=ev_catalogue[old_id],ev_catalogue[new_id]
        check(a['kind']=='Number collision' and a['specific'] is None and a['related']==new_id and
              b['kind']=='Paratype evidence' and b['related']==old_id and 'ann51' in a['refs'] and
              'ann51' in b['refs'] and b['original'].startswith('Megalophrys stejnegeri'),old_id)
        if n>3300:check({'cm','t20','stejnegeri'}<=a['refs'].keys() and 'fm1722511' not in a['refs'],old_id)
    for c,kind,key,phrase in [('3300','Number collision','fm1722511','A3300/F319'),
                             ('84517','Paratype evidence','fm1722511','A3300/F319'),
                             ('84577','Transfer documented','cmfm22507','22507'),
                             ('S8114','Type conflict','m231289','1903'),
                             ('S8115','Type conflict','m23109929','109929'),
                             ('5884','Lot reconciliation','mak23','13.5 cm'),
                             ('143110','Identification conflict','adams23','JAF 1621'),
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
                              ('R92','Transfer evidence','gr18','514 mm'),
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
    con.execute('attach database ? as h21',((PRIVATE/'H021'/'assessment.sqlite').as_uri()+'?mode=ro',))
    con.execute('attach database ? as h22',((PRIVATE/'H022'/'assessment.sqlite').as_uri()+'?mode=ro',))
    old=q("""select a.kind,b.kind from h21.finding a join h22.finding b using(sid,gid)
             where a.kind!=b.kind""").fetchall()
    changes21=Counter(a+' to '+b for a,b in old)
    check(changes21=={'Type conflict to Syntype evidence':2,'Type conflict to Paralectotype evidence':1,
          'Type-series conflict to Outside type series':2,'Paratype to check to Paratype evidence':3,
          'Transfer evidence to Transfer documented':36,'Transfer to check to Transfer documented':1,
          'Disposition to check to Transfer documented':1},'H021 changed findings')
    check(q("""select count(*) from h21.finding join x.finding using(sid,gid)""").fetchone()[0]==3749,
          'carry over individual findings')
    check(q("""select count(*) from h21.crosswalk a join h22.crosswalk b using(gid,original,n)
               where a.status!='Unreviewed' and a.opinion=b.opinion""").fetchone()[0]==822,'retain earlier assessments')
    for c,kind,key,phrase in [('S5633','Paratype transfer','led22R-355','R-35551'),
            ('S5645','Paratype transfer','led22R-355','R-35552'),('6823','Transfer documented','led22A-269','A-26993'),
            ('6845','Number conflict','led22A-215','6645'),('6846','Number conflict','led22A-215','6646'),
            ('32138','Transfer documented','uc2232138','35886'),('32139','Transfer evidence','uc2232138','32138'),
            ('52460','Transfer documented','uc22x44946','18262'),('52583','Transfer documented','uc22x44935','45446'),
            ('36378','Date conflict','uc22x35879','1942'),('39406','Date conflict','uc22x35926','July'),
            ('43723','Syntype evidence','an229178','9178'),('43724','Syntype evidence','an229179','9179'),
            ('S8116','Paralectotype evidence','zwe22','2535'),('32806','Outside type series','tighe','1953'),
            ('32807','Outside type series','tighe','1953'),('60883','Identification conflict','ipt','Busack')]:
        n=ev_catalogue[c]
        check(n['kind']==kind and key in n['refs'] and phrase in n['text'],c)
    check(all(ev_catalogue[str(i)]['kind']=='Paratype evidence' and 'boa22' in ev_catalogue[str(i)]['refs']
              for i in (29084,29085,29086)),'Lewellen paratypes')
    check(all(ev_catalogue[str(i)]['kind']=='Paratype to check' and 'lara22' in ev_catalogue[str(i)]['refs']
              for i in (105995,105996,105997)),'original lot does not identify split')
    con.execute('attach database ? as h23',((PRIVATE/'H023'/'assessment.sqlite').as_uri()+'?mode=ro',))
    changes22=Counter(a+' to '+b for a,b in q("""select a.kind,b.kind from h22.finding a join h23.finding b
               using(sid,gid) where a.kind!=b.kind"""))
    check(changes22=={'Transfer to check to Transfer evidence':8,'Type conflict to Number collision':4,
                       'Custody conflict to Paratype evidence':1},'H022 changed findings')
    check(q("select count(*) from h22.finding join x.finding using(sid,gid)").fetchone()[0]==3864,
          'retain H022 individual findings')
    retained=list(q("""select name,a.opinion=b.opinion from h22.crosswalk a join x.crosswalk b using(gid,original,n)
                       join groups using(gid) where a.status!='Unreviewed'"""))
    check(len(retained)==951 and {n for n,same in retained if not same}==
          {'STAUROIS NATATOR','CRYPTOBRANCHUS ALLEGANIENSIS ALLEGANIENSIS'},'H022 group amendments')
    revised=Counter(a for a, in q("""select a.kind from h22.finding a join h23.finding b using(sid,gid)
                     where a.evidence!=b.evidence or a.related!=b.related or a.kind!=b.kind"""))
    frozen=PRIVATE/'H022'/'verified'/'ed0475a48838854887da84ce4060d1defa6f9d8bc34d0dd1d7678a00b6561571'
    js=(frozen/'review-style/herps_taxonomy-partner.js').read_text(encoding='utf8')
    earlier=set(json.loads(js[js.index('{'):js.rindex('}')+1])['matches'])
    study={gbif+'/'+cat for cat,gbif in q("""select cat,gbif from x.record where sid in
           (select subject from x.citation where ref='mkart23')""")}
    check(len(earlier)==2669 and len(study)==58 and len(study-earlier)==54 and study|earlier<=linked and
          study&earlier=={'786428875/112202','786114653/36604','786117575/37480','786432997/113385'},
          'Makowsky return links and previous exact matches')
    check({c for c,d in ev_catalogue.items() if 'mak23' in d['refs'] and 'mkart23' not in d['refs']}==
          {'1555','6221','28632','29204'},'unsexed measurements outside the sex comparison')
    con.execute('attach database ? as h24',((PRIVATE/'H024'/'assessment.sqlite').as_uri()+'?mode=ro',))
    changes23=Counter(a+' to '+b for a,b in q("""select a.kind,b.kind from h23.finding a join h24.finding b
               using(sid,gid) where a.kind!=b.kind"""))
    check(changes23=={'Transfer evidence to Transfer documented':9,'Transfer to check to Transfer documented':1},
          'H023 changed findings')
    check(q("select count(*) from h23.finding join x.finding using(sid,gid)").fetchone()[0]==3998,
          'retain H023 individual findings')
    check(q("""select count(*) from h23.crosswalk a join x.crosswalk b using(gid,original,n)
             where a.status!='Unreviewed' and a.opinion=b.opinion""").fetchone()[0]==1056,'retain H023 assessments')
    check(not q("""select 1 from h23.included a left join x.included b using(sid,gid)
                   where b.sid is null limit 1""").fetchone(),'no loss of earlier limited comparisons')
    check(not q("""select 1 from h23.portion a join x.portion b using(gid)
                where a.rank_changes!=b.rank_changes""").fetchone(),'preserve earlier ranks in limited comparisons')
    for c,kind,ref,detail in [('17384','Holotype evidence','klaub24','636 mm'),('17385','Transfer documented','klaub24','454 mm'),
                             ('5296','Transfer documented','dest2432680','MGN 3041'),('14183','Transfer documented','dest2423055','1941'),
                             ('5295','Transfer evidence','tighe','7817'),('S5974','Date conflict','yr23','8 January'),
                             ('R137','Transfer to check','dest2463924','Steinbach'),('90808','Voucher comparison','ipt','Wynn'),
                             ('90846','Voucher comparison','ipt','11786'),('119046','Voucher comparison','ipt','PSF 3125'),
                             ('107285','Identification conflict','ipt','LLH 382'),('123209','Identification conflict','ipt','skeleton')]:
        d=ev_catalogue[c]
        check(d['kind']==kind and ref in d['refs'] and detail in d['text'],c)
    for n,dest in [(5650,18477),(5651,18484),(5653,18483),(5965,18486),(5966,18487),(5969,18488),(5768,140233)]:
        d=ev_catalogue['S'+str(n)]
        check(d['kind']=='Transfer documented' and {'yr23','fm'+str(dest)}<=d['refs'].keys() and
              str(dest) in d['text'] and '1933' in d['text'],n)
    for label,word,page in [('KINOSTERNON FLAVESCENS FLAVESCENS','K. flavescens',59),
                            ('HYLA ARENICOLOR','D. arenicolor',4),('APALONE SPINIFERA HARTWEGI','A. s. spinifera',55),
                            ('BUFO ALVARIUS','I. alvarius',5),('BUFO SPECIOSUS','A. speciosus',3)]:
        op,=[o for i,o in opinions.items() if groups[i]['name']==label]
        check(op['refs']['ss']==f'p. {page}' and word in ssar[page],label)
    check(q('select count(*) from h24.finding join x.finding using(sid,gid)').fetchone()[0]==4007,
          'retain all H024 individual checks')
    check(q("""select count(*) from h24.crosswalk a join x.crosswalk b using(gid,original,n)
             where a.status!='Unreviewed' and a.opinion=b.opinion""").fetchone()[0]==1138,'preserve H024 group opinions')
    check(q("select count(*) from h24.included join x.included using(sid,gid)").fetchone()[0]==22047,
          'retain H024 limited memberships')
    check(not q("""select 1 from h24.portion a join x.portion b using(gid)
                where a.rank_changes!=b.rank_changes""").fetchone(),'preserve H024 limited rank changes')
    con.execute('attach database ? as h25',((PRIVATE/'H025'/'assessment.sqlite').as_uri()+'?mode=ro',))
    changes24=Counter(a+' to '+b for a,b in q("""select a.kind,b.kind from h24.finding a
                    join h25.finding b using(sid,gid) where a.kind!=b.kind"""))
    check(changes24=={'Type conflict to Paralectotype evidence':1,'Transfer to check to Transfer evidence':3},
          'H024 changed findings')
    for c,kind,ref,word in [('10937','Paralectotype evidence','br25','449'),
                            ('R12','Transfer evidence','ls2511820','416 mm'),
                            ('R312','Transfer evidence','ls2511822','494 mm'),
                            ('R92','Transfer evidence','ls2511825','541 mm'),
                            ('S4778','Transfer documented','ls2511819','4778'),
                            ('R2796','Transfer to check','ls2511819','Incachaca'),
                            ('P2256','Type conflict','tay25main','metal tag 37'),
                            ('P2404','Type conflict','tay25bun','1967'),
                            ('45933','Type conflict','mus252629118596','JLL 7'),
                            ('60584','Paratype to check','mus251057463048','12273'),
                            ('89459','Paratype to check','mus25668484113','092567N'),
                            ('145156','Voucher comparison','ipt','CG 576'),
                            ('66532','Voucher comparison','ipt','DEH 882')]:
        d=ev_catalogue[c]
        check(d['kind']==kind and ref in d['refs'] and word in d['text'],c)
    for c,fieldno in [('91033','LJV 1526'),('91035','LJV 1528'),('91037','LJV 1530')]:
        d=ev_catalogue[c]
        check(fieldno in d['text'] and d['specific']['status']==ev.HOLD,c)
    # This screen can identify discontinuities, never transfer an identification between records.
    series={c:(g,name) for c,g,name in q("select cat,gid,later_name from x.record")}
    boundaries=set()
    for c,(g,n) in series.items():
        if not c.isdecimal() or not n:continue
        before=series.get(str(int(c)-1))
        after=series.get(str(int(c)+1))
        if before and after and before[0]!=g and after[0]==g and before[1]==n and after[1]!=n:
            boundaries.add(c)
    check(boundaries=={'91033','91035','91037','127720','66532','145156'},'catalogue transitions')
    def effective(schema):
        return f"""select r.sid, coalesce(json_extract(f.restricted_opinion,'$.status'),
                               json_extract(p.opinion,'$.status'),c.status) as status
                   from {schema}.record r join {schema}.crosswalk c using(gid)
                   left join {schema}.finding f using(sid,gid)
                   left join {schema}.included i using(sid,gid)
                   left join {schema}.portion p on p.gid=i.gid"""
    check(q("select count(*) from h25.finding join x.finding using(sid,gid)").fetchone()[0]==4060,
          'retain H025 individual checks')
    check(q("""select count(*) from h25.crosswalk a join x.crosswalk b using(gid,original,n)
             where a.status!='Unreviewed' and a.opinion=b.opinion and a.rank_changes=b.rank_changes""").fetchone()[0]==1305,
          'preserve H025 group opinions')
    check(q("select count(*) from h25.included join x.included using(sid,gid)").fetchone()[0]==23332,
          'retain H025 limited memberships')
    check(not q("""select 1 from h25.portion a left join x.portion b using(gid)
                where a.rank_changes is not b.rank_changes or a.opinion is not b.opinion""").fetchone(),'retain H025 portions')
    # Repeated field labels in other taxa can invalidate apparent one-to-one matches.
    con.execute('attach database ? as h26',((PRIVATE/'H026'/'assessment.sqlite').as_uri()+'?mode=ro',))
    field_idx=headers[0].index('fieldNumber')
    codes={cat:raw.split('\t')[field_idx].strip() for cat,raw in q('select cat,verbatim from records')}
    uses26=Counter(codes.values())
    field_audit={}
    for kind,expected in [('Paratype to check',(12,20,13)),('Transfer to check',(17,8,0)),('Type conflict',(3,6,0))]:
        subset=[codes[c] for c, in q("select cat from h26.finding join h26.record using(sid) where kind=?",(kind,))]
        counts=Counter('blank' if not x else 'unique' if uses26[x]==1 else 'shared' for x in subset)
        check(tuple(counts[k] for k in ('blank','unique','shared'))==expected,kind)
        field_audit[kind]=counts
    for tag,n in [('092509',4),('092510',2),('092511',4),('092513',8),('092514',6),('092515',1),('092516',2)]:
        check(uses26['USNMFS '+tag]==n,tag)
    changes25=Counter(a+' to '+b for a,b in q("""select a.kind,b.kind from h25.finding a
                    join x.finding b using(sid,gid) where a.kind!=b.kind"""))
    check(changes25=={'Transfer to check to Transfer documented':1,'Transfer to check to Transfer evidence':5},
          'H025 changed findings')
    for c,kind,ref,word in [('6825','Transfer documented','fm21222','16 January'),
                            ('R2722','Catalogue conflict','uc26','52144'),
                            ('33516','Transfer evidence','hu26','93034'),
                            ('40317','Transfer evidence','ku26','5784'),
                            ('40328','Transfer evidence','ku26','5801'),
                            ('P1770','Transfer evidence','ill19','1952'),
                            ('P1773','Transfer evidence','ill19','1916'),
                            ('67931','Paratype to check','skin19','67879'),
                            ('60583','Paratype to check','nu26','12235'),
                            ('S8114','Type conflict','gad22','1901'),
                            ('40220','Identification conflict','ipt','5861')]:
        d=ev_catalogue[c]
        check(d['kind']==kind and ref in d['refs'] and word in d['text'],c)
    for c in range(37899,37919):
        d=ev_catalogue[str(c)]
        check('aurifer' in d['text'] and d['specific']['status']==ev.HOLD,str(c))
    check(digest(PRIVATE/'H026'/'assessment.sqlite')=='2f8a85f6ac4b42ce521995151d8a9187cb744fc0d61399d1b6535bc171b18763','H026 source')
    check(q("select count(*) from h26.record join x.record using(sid,gid,gbif,occ,cat,later_name,later_type,later_identification,flags)").fetchone()[0]==170040,'unchanged input')
    check(q("select count(*) from h26.finding join x.finding using(sid,gid,kind,original_type_name,restricted_opinion,rank_changes,related)").fetchone()[0]==4112,'H026 findings')
    check(q("select count(*) from h26.crosswalk join x.crosswalk using(gid,original,n,types,opinion,rank_changes,status) where status!='Unreviewed'").fetchone()[0]==1464,'H026 decisions')
    check(q("select count(*) from h26.included join x.included using(sid,gid)").fetchone()[0]==len(list(q('select sid from x.included')))==23796,'old memberships')
    check(not q('select * from h26.portion except select * from x.portion').fetchone(),'old portion treatment')
    check(not q('select * from h26.publication except select * from x.publication').fetchone(),'sources and dates')
    con.execute('attach database ? as h28',((PRIVATE/'H028'/'assessment.sqlite').as_uri()+'?mode=ro',))
    check(digest(PRIVATE/'H028'/'assessment.sqlite')=='6588a7e4cd40f442d28846b66465dc9f81eeffaaa35ee3c103c98862e5e85854','H028 source')
    revised26=Counter(k for k, in q('select a.kind from h26.finding a join h28.finding b using(sid,gid) where a.evidence!=b.evidence'))
    check(revised26=={'Paratype evidence':4,'Paratype to check':7,'Transfer evidence':7,'Transfer to check':4,'Type conflict':8},'reviewed old findings')
    for c,key,phrase in [('P2039','rc2720156','2039'),('P2040','rc2720157','mixed'),('P2041','rc2720158','mixed'),
           ('P2404','rc2720124','R-20124'),('P2253','led36686','R975'),('R214','dix27','50444'),
           ('S8113','ledger27','53927'),('R3132','has27','June 1908'),('R3133','has27','1909'),('56469','spix27','1970'),
           ('S9996','tt','9995'),('3803','a27Pelophylaxlessonae','wax model'),('157399','tt','shell pattern')]:
        check(key in ev_catalogue[c]['refs'] and phrase in ev_catalogue[c]['text'],c)
    con.execute('detach database h20')
    con.execute('attach database ? as h27',((PRIVATE/'H027'/'assessment.sqlite').as_uri()+'?mode=ro',))
    check(digest(PRIVATE/'H027'/'assessment.sqlite')=='04fa8ae9d57ad6b03a1ad9689cf1525470bd581f19ba986459f010fac44cc320','H027 source')
    new=list(q("""select a.gid,a.n,json_extract(a.original,'$.order') from h26.crosswalk a join h27.crosswalk b using(gid)
                   where a.status='Unreviewed' and b.status!='Unreviewed'"""))
    check({r[0] for r in new}=={r[0] for r in ev.names27.SCOPE} and len(new)==248 and sum(r[1] for r in new)==1627
          and sum(r[1]==22 for r in new)==19 and sum(r[2]=='Testudines' for r in new)==221,'coverage')
    check(not q("select 1 from x.crosswalk where status='Unreviewed' and (n>=22 or json_extract(original,'$.order')='Testudines')").fetchone(),'remaining tails')
    check(all_levels==rank+rank_extra and rank_extra['Class']==36 and rank_extra['Order']==37 and multi_open>=37 and q('select count(*) from h27.finding').fetchone()[0]==4338 and len(notes)==4632+sum(len(e.notes) for e in ev.editions),'rank and record totals')
    decisions={}
    for before,after,total in q(f"""with a as ({effective('h25')}), b as ({effective('h26')})
             select a.status,b.status,count(*) from a join b using(sid) group by a.status,b.status"""):
        decisions.setdefault(before,{})[after]=total
    prev_report=json.loads(next((PRIVATE/'H026'/'verified').glob('*/validation.json')).read_bytes())
    check(decisions==prev_report['h025_effective_results'],'H025 to H026 effective results')
    def recent(schema):
        return f"""select r.sid,coalesce(json_extract(f.restricted_opinion,'$.status'),json_extract(p.opinion,'$.status'),
                     json_extract(u.opinion,'$.status'),c.status) status
          from {schema}.record r join {schema}.crosswalk c using(gid) left join {schema}.finding f using(sid,gid)
          left join {schema}.included i using(sid,gid) left join {schema}.portion p on i.gid=p.gid
          left join {schema}.selected s using(sid,gid) left join {schema}.subset u on s.gid=u.gid"""
    def transition(src,dst,old,new):
        delta={}
        for before,after,total in q(f"""with a as ({src}), b as ({dst})
                   select a.status,b.status,count(*) from a join b using(sid) group by a.status,b.status"""):
            delta.setdefault(before,{})[after]=total
        check({s:sum(d.values()) for s,d in delta.items()}==old
              and {s:sum(d.get(s,0) for d in delta.values()) for s in new}==new,'effective transitions')
        return delta
    last=json.loads(next((PRIVATE/'H027'/'verified').glob('*/validation.json')).read_bytes())
    current=transition(effective('h26'),recent('h27'),prev_report['effective_status'],last['effective_status'])
    check(current==last['h026_effective_results'] and current[ev.HOLD].get(ev.PRO)==177
          and current[ev.NO]=={ev.NO:77852} and current[ev.PRO]=={ev.PRO:54176},'H026 to H027')
    old28=json.loads(next((PRIVATE/'H028'/'verified').glob('*/validation.json')).read_bytes())
    changes27=transition(recent('h27'),recent('h28'),last['effective_status'],old28['effective_status'])
    check(changes27==old28['h027_effective_results'],'H027 to H028')
    con.execute('detach database prev')
    con.execute('attach database ? as h29',((PRIVATE/'H029'/'assessment.sqlite').as_uri()+'?mode=ro',))
    check(digest(PRIVATE/'H029'/'assessment.sqlite')=='fc2e7d3c95faef3987163ce5f8a3ee95ca55286d62306befd5df0857134ef366','H029 source')
    old29=json.loads(next((PRIVATE/'H029'/'verified').glob('*/validation.json')).read_bytes())
    changes28=transition(recent('h28'),recent('h29'),old28['effective_status'],old29['effective_status'])
    check(changes28==old29['h028_effective_results'],'H029 reconstruction')
    check(changes28[ev.HOLD].get(ev.PRO)==1 and changes28[ev.NO]=={ev.NO:78973,ev.HOLD:4}
          and changes28[ev.PRO]=={ev.PRO:54986,ev.HOLD:1} and sum(changes28[NO].values())-changes28[NO][NO]==711,'H028 to H029')
    check(all(changes27[k]=={k:v} for k,v in last['effective_status'].items() if k!=NO),'preserved determinations')
    for table in ['finding','publication','portion','included','subset','selected','rank_review','rank_exception','citation']:
        check(not q(f'select * from h27.{table} except select * from h28.{table}').fetchone(),table)
    check(q("""select count(*) from h27.crosswalk a join h28.crosswalk b
               using(gid,original,n,types,status,later_names,checklist_candidates,opinion,rank_changes)
               where a.status!='Unreviewed' and a.snapshot='H027' and b.snapshot='H028'""").fetchone()[0]==1712,'prior groups')
    check(q("select count(*) from h28.crosswalk where snapshot='H028'").fetchone()[0]==5452,'edition')
    fresh=list(q("""select a.gid,a.n,json_extract(a.original,'$.order') from h27.crosswalk a join h28.crosswalk b using(gid)
                   where a.status='Unreviewed' and b.status!='Unreviewed'"""))
    check({r[0] for r in fresh}=={r[0] for r in ev.names28.SCOPE} and len(fresh)==69 and sum(r[1] for r in fresh)==673
          and sum(r[1]==21 for r in fresh)==24,'H028 scope')
    for order,ng,nr in [('Crocodylia',15,72),('Gymnophiona',28,89),('Rhynchocephalia',2,8)]:
        counts=[r[1] for r in fresh if r[2]==order]
        check((len(counts),sum(counts))==(ng,nr),order)
    check(not q("""select 1 from x.crosswalk where status='Unreviewed' and (n>=21
                  or json_extract(original,'$.order') in ('Crocodylia','Gymnophiona','Rhynchocephalia'))""").fetchone(),'next size')
    for c,m in [(11607,24520),(11609,24521),(11608,24522),(12293,24524),(12294,24525),(12296,24526),(12295,24527)]:
        d=ev_catalogue[str(c)]
        check(d['kind']==('Unflagged holotype' if c==11607 else 'Transfer documented')
              and {'dun28','reg28','mz28'+str(m)}<=d['refs'].keys() and 'A-'+str(m) in d['text'],str(c))
    check(ev_catalogue['11607']['original']=='Caecilia caribea Dunn, 1942' and 'tag28' in ev_catalogue['11607']['refs']
          and q("select count(*) from records r join x.record a using(sid) where r.cat='11607' and a.later_type='' and r.typ=''").fetchone()[0]==1,'original flags')
    for j,c in enumerate([7847,7849,7851,7853,7855]):
        d=ev_catalogue[str(c)]
        check(d['kind']=='Transfer documented' and 'fm28'+str(19961+j) in d['refs'],str(c))
    check(ev_catalogue['7859']['kind']=='Transfer evidence' and ev_catalogue['7860']['kind']=='Transfer conflict'
          and all('fm2819966' in ev_catalogue[c]['refs'] for c in ('7859','7860')),'unassigned 19966')
    check(ev_catalogue['7351']['specific']['status']==ev.HOLD and 'fm2819994' in ev_catalogue['7351']['refs'],'conflicting frog names')
    for table in ['record','publication','portion','included','subset','selected','rank_review','rank_exception','citation']:
        check(not q(f'select * from h28.{table} except select * from h29.{table}').fetchone(),table)
    check(q("""select count(*) from h28.finding a join h29.finding b using(sid,gid,kind,original_type_name,
            restricted_opinion,rank_changes,related) where instr(b.evidence,a.evidence)=1""").fetchone()[0]==4442,'prior findings')
    check({c for c, in q("""select cat from h28.finding a join h29.finding b using(sid,gid)
            join h29.record using(sid) where a.evidence!=b.evidence""")}=={'92650','92651','92652','92653','S7371'},'follow-up')
    check(q("""select count(*) from h28.crosswalk a join h29.crosswalk b
               using(gid,original,n,types,status,later_names,checklist_candidates,opinion,rank_changes)
               where a.status!='Unreviewed' and a.snapshot='H028' and b.snapshot='H029'""").fetchone()[0]==1781,'prior decisions')
    check(q("select count(*) from h29.crosswalk where snapshot='H029'").fetchone()[0]==5452,'edition')
    fresh=list(q("""select a.gid,a.n from h28.crosswalk a join h29.crosswalk b using(gid)
                   where a.status='Unreviewed' and b.status!='Unreviewed'"""))
    check({r[0] for r in fresh}=={r[0] for r in ev.names29.SCOPE} and len(fresh)==46 and sum(r[1] for r in fresh)==711
          and sum(r[1]==20 for r in fresh)==30 and q("select max(n) from h29.crosswalk where status='Unreviewed'").fetchone()[0]==19,'H029 scope')
    usnums=[]
    for cat,tag,date,receipts in ev.types29.US:
        v=dict(zip(headers[0],q('select verbatim from records where cat=?',(cat,)).fetchone()[0].split('\t')))
        check((tag,date,'0')==(v['fieldNumber'],v['eventDate'],v['individualCount']) and
              '1945' in v['occurrenceRemarks'] and 'USNM' in v['occurrenceRemarks'],cat)
        cited=[int(n) for n in re.findall(r'121[12]\d\d',v['occurrenceRemarks'])]
        check([r[0] for r in receipts]==list(range(cited[0],cited[-1]+1)),cat)
        for num,key,name,day in receipts:
            usnums.append(num)
            specimen={k.split('/')[-1]:v for k,v in json.loads((PRIVATE/f'h29n{num}.json').read_bytes()).items()}
            check((specimen['catalogNumber'],specimen['datasetKey'],specimen['collectionCode'],specimen['key'],
                   specimen['scientificName'],specimen['eventDate'])==(f'USNM {num}','821cc27a-e3bb-4bc5-ac34-89ada245069d','HERP',key,name,day)
                   and 'us29'+str(num) in ev_catalogue[cat]['refs'] and (day!=date)==(cat in ('7739','S7272')),cat)
    check(usnums==list(range(121131,121214)) and len(ev.types29.US)==75,'Washington exchange')
    for num,key in ev.types29.FM.items():
        fm={k.split('/')[-1]:v for k,v in json.loads((PRIVATE/f'h29rc668590{key}.json').read_bytes()).items()}
        check(fm['catalogNumber']==str(num) and fm['institutionCode']=='FMNH',num)
        if num==25007:
            check((fm['typeStatus'],fm['fieldNumber'],fm['scientificName'])==('Paratype','9510','Pseudobranchus striatus axanthus')
                  and ev_catalogue['9510']['kind']=='Unflagged paratype' and {'ng','mar16','fm2925007'}<=ev_catalogue['9510']['refs'].keys()
                  and q("select count(*) from records r join x.record a using(sid) where r.cat='9510' and a.later_type='' and r.typ=''").fetchone()[0]==1,'FMNH paratype')
    check(ev_catalogue['92651']['kind']=='Paratype to check' and 'fig29' in ev_catalogue['92651']['refs'],'author caption')
    check(ev_catalogue['7822']['related']=='S7454' and ev_catalogue['S7454']['related']=='7822','prefix')
    check(all('led19674' in ev_catalogue[c]['refs'] for c in ('S7854','S7865','S7342')),'MCZ ledger')
    for db in ('h21','h22','h23','h24','h25','h26','h27','h28'):
        con.execute('detach database '+db)
    from succession import reconcile
    delta=reconcile(q,ev,PRIVATE,by_result,by_kind,recent,transition)
    report=dict(**delta,h028_effective_results=changes28,partial_multiple=multi_open,h027_effective_results=changes27,h026_effective_results=current,h026_reassessments=revised26,additional_scopes=new_regions,rank_profiles=len(ranks),
        partial_by_rank=rank_extra,partial_by_status=partial_states,all_by_rank=all_levels,h026_field_numbers=field_audit,h025_effective_results=decisions,h025_changes=changes25,h024_changes=changes24,transition_checks=sorted(boundaries),h023_changes=changes23,h022_changes=changes22,h022_revised_text_or_status=revised,h022_new_links=len(linked-earlier),h021_changes=changes21,h020_record_screen=screened,limited_name_comparisons=regional,h018_followup=priority,griffin_table_records=len(rows18|numbers18),harvard_1916=len(MC),focused_worklist=focused,boulton_reptile_records=len(boulton),additional_skinks_outside_archive=6,supplement_numbered_records=len(explicit),supplement_individually_checked=completed,checked_status_remarks=status_checks,outstanding_status_remarks=pending_leads,status_discrepancies=disagreements,version=ev.VERSION,date=ev.DATE,sha256=digest(OUT),size=OUT.stat().st_size,payload=sha256(capsule).hexdigest(),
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
