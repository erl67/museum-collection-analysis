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
    gi={}
    for i,(gid,x) in enumerate(groups.items()):
        g=data['groups'][i];gi[gid]=i
        d=json.loads(x['determination'])
        check(all((k in ['n','op','changes'] or (k in d and d[k]==v)) for k,v in g.items()),gid)
        check(g.get('scientificName','')==x['name'] and g['n']==x['n'],gid)
        o=opinions.get(gid);references(o)
        check(g['op']==o and g['changes']==pairs(d,o),gid)
        status=o['status'] if o else NO
        group_stats[status]+=1;coverage[status]+=x['n'];group_types[status]+=bool(x['types'])
        by_rank.update(g['changes'].keys())
    check(len(data['rows'])==170040,'count')
    by_id={r[0]:r for r in data['rows']}
    check(len(by_id)==170040,'duplicate')
    cards=atlas()
    partner=review_matches.targets('herps_literature')
    linked=set()
    types,checked,rank,by_result,by_kind,layers,flags,remaining,proposed,types_assessed,refs=[Counter() for _ in range(11)]
    comps={};restricted=[];mapped=multi=conflicts=undated=0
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
            if n['specific']:references(n['specific']);restricted.append(c)
        elif t:remaining[t]+=1
        o=n['specific'] if n and n['specific'] else g['op']
        changes=n['changes'] if n and n['specific'] else g['changes']
        if t and g['op']:types_assessed[t]+=1
        by_result[o['status'] if o else NO]+=1
        label=n['kind'] if n else r['sourceFlag']
        conflicts+=bool((o and o.get('alternative')) or re.search('conflict|Unflagged|Transfer to check',label))
        if changes:
            check(o['status']==ev.PRO and changes==pairs(g,o),c)
            rank.update(changes.keys());multi+=len(changes)>1;proposed[t or 'non-type']+=1
        key=k+'/'+c
        if key in partner: linked.add(key)
        identity=(k,) if n or t or r['sourceFlag'] or key in partner else (i,r['previous'],*row[18:21],r['laterName'],r['sourceFlag'])
        check(comps.setdefault(r['cmp'],identity)==identity,'consolidation')
    check(not (by_id or cards or findings or manuscript) and sum(checked.values())==len(notes),'unmatched')
    check(all(v in html for v in [f"assesses {len(opinions):,} of 5,452",f"covering {170040-coverage[NO]:,} records",f"includes {len(notes):,} separate"]),'guide counts')
    check(len(comps)==len(set(comps.values()))==data['comparisons'],'comparison counts')
    check(all(g['n']==uses[i] for i,g in enumerate(data['groups'])),'group coverage')
    check(len(layers)==12 and layers['types']==152 and layers['syntypes-paratypes']==1844 and mapped==166191 and undated==9726,'atlas totals')
    check(set(restricted)=={'21462','116128',*(str(i) for i in range(9511,9518))} and sum(proposed.values())==by_result[ev.PRO],'restrictions')
    check(q('select count(*) from continuation').fetchone()[0]==q('select count(*) from queue').fetchone()[0],'continuation')
    queue=dict(q('select scope,count(*) from queue group by scope'))
    check(q("select count(*) from records r where typ!='' and not exists (select 1 from queue q where q.sid=r.sid)").fetchone()[0]==0,'type work')
    report=dict(version=ev.VERSION,date=ev.DATE,sha256=digest(OUT),size=OUT.stat().st_size,payload=sha256(capsule).hexdigest(),
        icon=digest(TURTLE),atlas_manifest=digest(ATLAS/'dist/data/records.json'),baseline=digest(ROOT/'baseline.json'),
        records=len(data['rows']),groups=len(groups),comparisons=len(comps),types=types,layers=layers,mapped=mapped,undated=undated,
        group_status=group_stats,group_coverage=coverage,groups_with_type=group_types,types_in_assessed_groups=types_assessed,
        effective_status=by_result,restricted=sorted(restricted),conflict_filter=conflicts,
        groups_by_rank=by_rank,records_by_rank=rank,multiple_ranks=multi,proposals=proposed,source_flags=flags,individual_checks=checked,
        checks_by_kind=by_kind,types_without_individual_check=remaining,used_sources=len(seen),queue=queue,
        partner_evidence=len(partner),exact_companion_links=len(linked))
    con.close()
    save(VALID,report)
    print(json.dumps(report,indent=2))
if __name__=='__main__':validate()
