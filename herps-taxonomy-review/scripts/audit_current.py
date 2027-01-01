"""Bind current edition's rank review and changed documentary cases to the three source rows."""
import csv
from review import (WORK, PRIVATE, ROOT, source, json, digest, save, check, sha256,
                    Counter, FIELDS, INPUTS)


def export():
    from review import ev
    e=ev.editions[-1]
    prior=f'H{int(WORK.name[1:])-1:03d}'
    db=source()
    for name,ed in [('old',prior),('cur',WORK.name)]:
        db.execute(f'attach database ? as {name}',((PRIVATE/ed/'assessment.sqlite').as_uri()+'?mode=ro',))
    headers={k:json.loads(v) for k,v in db.execute("select k,v from meta where k!='baseline'")}
    ranked={g:(json.loads(orig),n,status,previous) for g,orig,n,status,previous in db.execute("""
        select c.gid,c.original,c.n,c.status,o.status from cur.rank_review
        join cur.crosswalk c using(gid) join old.crosswalk o using(gid)""")}
    new={g:(d['scientificName'],n) for g,(d,n,s,b) in ranked.items() if b=='Unreviewed'}
    check(new=={g:(label,n) for g,label,n in json.loads((ROOT/f'research/{WORK.name}-scope.json').read_bytes())},'new scope')
    revisit={g for g, in db.execute('select gid from cur.rank_review except select gid from old.rank_review')}-new.keys()
    check(revisit==set(e.again),'revisited groups')
    changes={sid:'revised' if old else 'added' for sid,old in db.execute("""
        select b.sid,a.sid from cur.finding b left join old.finding a using(sid,gid)
        where a.sid is null or a.evidence!=b.evidence""")}
    check(Counter(changes.values())==Counter(added=len(e.notes),revised=len(e.amend)),'documentary deltas')
    idx={k:{name:j for j,name in enumerate(v)} for k,v in headers.items()}
    rows=WORK/'scope-records.csv'
    nrows=Counter()
    found=set()
    with rows.open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.writer(out)
        w.writerow(['sid','gid','CM catalogue','GBIF ID','occurrenceID',WORK.name+' scope','finding delta',
                    'type flag','qualifier','previous identification','file flags','review flags',
                    'GBIF interpretation','IPT 9.3','IPT type wording','IPT row','comparison segment',
                    'individual rank exception','verbatim sha256','interpreted sha256','later sha256'])
        for r in db.execute("""select r.*,l.raw,l.rowid93,b.flags as review_flags,b.later_name,b.later_type,
                        s.segment,e.sid is not null as has_exception,b.occ as paired_occ,b.gbif as paired_gbif,b.cat as paired_cat
                        from cur.record b join records r using(sid,gid)
                        join later l on l.exact_sid=r.sid
                        left join cur.comparison_scope s on s.sid=r.sid and s.gid=r.gid
                        left join cur.rank_exception e on e.sid=r.sid
                        order by r.gid,r.sid"""):
            sid,gid=r['sid'],r['gid']
            if gid not in ranked and sid not in changes:continue
            check(sid not in found and all(r['paired_'+k]==r[k] for k in ['cat','occ','gbif']),sid)
            found.add(sid)
            scope='additional individual'
            if gid in ranked:
                scope='new group' if gid in new else 'revisited group' if gid in revisit else 'inherited profile'
                nrows[gid]+=1
            hashes=[]
            for key,field in [('verbatim','verbatim'),('interpreted','interpreted'),('later','raw')]:
                raw=r[field]
                v=raw.split('\t')
                check(len(v)==len(headers[key]),(key,sid))
                j=idx[key]
                check((v[j['catalogNumber']],v[j['occurrenceID']])==(r['cat'],r['occ']),(sid,key))
                if key!='later':check(v[j['gbifID']]==r['gbif'],sid)
                if key=='verbatim':
                    qualifier=v[j['identificationQualifier']]
                    previous=v[j['previousIdentifications']]
                    if gid in ranked:check({k:v[j[k]] for k in FIELDS}==ranked[gid][0],gid)
                hashes.append(sha256(raw.encode('utf8')).hexdigest())
            w.writerow([sid,gid,r['cat'],r['gbif'],r['occ'],scope,changes.get(sid,''),r['typ'],qualifier,previous,
                        r['flags'],r['review_flags'],r['gbifname'],r['later_name'],r['later_type'],r['rowid93'],
                        r['segment'] or 0,r['has_exception'],*hashes])
    check(nrows=={g:r[1] for g,r in ranked.items()} and changes.keys()<=found,'membership')
    with rows.open(encoding='utf-8-sig',newline='') as f:
        check([r['sid'] for r in csv.DictReader(f)]==[r[0] for r in db.execute('select sid from records order by gid,sid') if r[0] in found],'readback')
    stats=dict(new_groups=len(new),new_records=sum(n for _,n in new.values()),ranked_groups=len(ranked),
               rank_scope=sum(nrows.values()),distinct_records=len(found),documentary=Counter(changes.values()))
    save(WORK/'scope-audit.json',dict(stats=stats,groups=nrows,fields=headers,
         hashes={p.name:digest(p) for p in [rows,ROOT/'baseline.json',INPUTS,WORK/'assessment.sqlite',next(WORK.glob('priority-*.csv'))]}))
    print(stats)


if __name__=='__main__':
    export()
