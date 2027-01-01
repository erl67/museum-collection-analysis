"""Check edition boundaries against the preceding sealed database and the research schedule."""
from collections import Counter
import json
from intake import check,digest

def reconcile(q,ev,private,by_result,by_kind,recent,transition):
    last=ev.editions[-1]
    prior=f'H{int(last.tag[1:])-1:03d}'
    sealed,=(private/prior/'verified').glob('*/manifest.json')
    db=private/prior/'assessment.sqlite'
    check(digest(db)==json.loads(sealed.read_bytes())['files']['assessment.sqlite'],prior)
    old=json.loads((sealed.parent/'validation.json').read_bytes())
    q("attach database ? as prior",(db.as_uri()+'?mode=ro',))
    changes=transition(recent('prior'),recent('x'),old['effective_status'],by_result)
    for table in ('record','publication','portion','included','subset','selected','rank_review','rank_exception','citation'):
        check(not q(f'select * from prior.{table} except select * from x.{table}').fetchone(),'preserve '+table)
    for table in ('record','portion','included','subset','selected'):
        check(not q(f'select * from x.{table} except select * from prior.{table}').fetchone(),'scope '+table)
    check(q("""select count(*) from prior.crosswalk a join x.crosswalk b using(gid,original,n,types,later_names,checklist_candidates)
          where (a.status='Unreviewed' or (a.opinion=b.opinion and a.rank_changes=b.rank_changes and a.status=b.status))
          and a.snapshot=? and b.snapshot=?""",(prior,ev.VERSION)).fetchone()[0]==5452,'group histories')
    fresh=set(tuple(v) for v in q("""select a.gid,json_extract(a.original,'$.scientificName'),a.n
          from prior.crosswalk a join x.crosswalk b using(gid) where a.status='Unreviewed' and b.status!='Unreviewed'"""))
    check(fresh==set(map(tuple,last.scope)) and len(fresh)==len(last.scope) and
          sum(n for _,_,n in fresh)==old['effective_status']['Unreviewed']-by_result['Unreviewed'],'new assessments')
    identical=q("""select count(*) from prior.finding a join x.finding b using(sid,gid,original_type_name,
                restricted_opinion,rank_changes,related)""").fetchone()[0]
    promoted={c:t for c,t in q("""select cat,b.original_type_name from prior.finding a
              join x.finding b using(sid,gid,rank_changes,related) join x.record r using(sid)
              where a.original_type_name='' and a.restricted_opinion='null' and b.original_type_name!=''
              and json_extract(b.restricted_opinion,'$.status')='Needs review' and a.kind='Transfer to check'
              and b.kind='Unflagged paratype lead'""")}
    check(promoted==last.amended_type and identical+len(promoted)==sum(old['individual_checks'].values()),'old decisions')
    edits={c:(a,b) for c,a,b in q("""select r.cat,a.kind,b.kind from prior.finding a join x.finding b using(sid,gid)
                join x.record r using(sid) where a.evidence!=b.evidence or a.kind!=b.kind""")}
    check(edits=={c:v[:2] for c,v in last.amend.items()},'targeted amendments')
    added={c:k for c,k in q("""select cat,kind from x.finding join x.record using(sid,gid)
               where sid not in (select sid from prior.finding)""")}
    check(added=={c:v[0] for c,v in last.notes.items()},'documentary membership')
    check(set(last.sources)=={k for k, in q('select ref from x.publication except select ref from prior.publication')},'added sources')
    counts=Counter(old['checks_by_kind'])
    counts.update(added.values())
    for a,b in edits.values():
        counts[a]-=1
        counts[b]+=1
    check(counts==by_kind,'documentary totals')
    for cat,num,name,year,key in json.loads((private.parent/'research/H030-chicago.json').read_bytes()):
        fields={k.split('/')[-1]:v for k,v in json.loads((private/f'h30v{num}.json').read_bytes()).items()}
        check((fields['institutionCode'],fields['catalogNumber'],fields['fieldNumber'],fields['scientificName'],
               fields.get('year',''),fields['key'])==('FMNH',num,cat[1:],name,year,key),cat)
        check(q("""select count(*) from x.record join x.finding using(sid,gid) join x.citation on sid=subject
            where cat=? and ref=? and kind='Transfer documented'""",(cat,'v30'+num)).fetchone()[0]==1,cat)
    check(q("""select r.cat from records r join x.record a using(sid) join x.finding f using(sid)
        where r.cat='36155' and r.typ='' and a.later_type='' and f.kind='Unflagged paratype'
        and json_extract(f.restricted_opinion,'$.name')='Ameerega boehmei'""").fetchone() and
        'CM 36155' in (private/'h30boehmei.txt').read_text('utf8'),'documented paratype lot')
    check(q("select kind from x.finding join x.record using(sid) where cat='P472'").fetchone()[0]=='Transfer documented','ledger')
    if ev.VERSION>='H031':
        def field_record(filename):
            return {k.split('/')[-1]:v for k,v in json.loads((private/filename).read_bytes()).items()}
        headers=json.loads(q("select v from meta where k='verbatim'").fetchone()[0])
        cm={c:(sid,dict(zip(headers,raw.split('\t'))),later,kind) for c,sid,raw,later,kind in
              q("select cat,r.sid,verbatim,later_name,kind from records r join x.record a using(sid,gid,cat) join x.finding using(sid,gid)")}
        links=json.loads((private.parent/'research/H031-chicago.json').read_bytes())
        check(len(links)==len({v[0] for v in links})==len({v[1] for v in links})==115,'Good series')
        for cat,num,fn,name,when,key,original,later,event,aig,balance in links:
            d=field_record(f'h31v{num}.json')
            sid,v,modern,kind=cm[cat]
            check((d['institutionCode'],d['catalogNumber'],d['fieldNumber'],d['scientificName'],d['key'],d['recordedBy'],d['country'])==
                  ('FMNH',str(num),fn,name,key,'A. I. Good','Cameroon'),cat)
            check(when=='-'.join(str(d[k]).zfill(2) for k in ('year','month','day') if k in d),cat)
            check((v['scientificName'],modern,v['eventDate'],v['fieldNumber'],v['individualCount'],v['country'])==
                  (original,later,event,aig,balance,'Cameroon') and 'GOOD' in v['recordedBy'],cat)
            if cat=='S9365':check(fn=='DEH 10' and aig=='AIG 2038' and event==when,cat)
            else:check(fn.removeprefix('CM ')==cat.removeprefix('S') and cat.startswith('S')==(v['class']=='Reptilia'),cat)
            check(kind==('Transfer evidence' if cat in ('S9365','S8080','7177','7184','7227','15293') else 'Transfer documented'),cat)
            check(q("select 1 from x.citation where subject=? and ref=?",(sid,'v31'+str(num))).fetchone(),cat)
        for n,c in enumerate(['P832','P829','P875','P830','P827'],11140):
            d=field_record(f'h31v{n}.json')
            sid,v,modern,kind=cm[c]
            check(d['catalogNumber']=='R-'+str(n) and 'collector number='+c[1:] in d['otherCatalogNumbers']
                  and '1912' in d['eventDate'] and v['eventDate']=='1910-05' and not v['typeStatus'],c)
            check((kind=='Unflagged paratype lead')==('Paratype of Anolis angusticeps paternus' in d.get('typeStatus',''))==(11141<=n<=11143),c)
        for n in range(3835,3842):
            d=field_record(f'h31jll{n}.json')
            check(d['catalogNumber']==str(n) and d['recordedBy']=='J. L. Lorenzo' and d['locality']=='14 Km N El Infiernillo'
                  and not d.get('fieldNumber') and not d.get('eventDate'),n)
        for num,key,date,ep in [(23965,4905552818,'1970-08-26','scutifrons'),(23974,4905552931,'1970-08-28','incognitus'),(16424,4905565996,'1967-12','incognitus')]:
            d=field_record(f'h31b{key}.json')
            check(d['occurrenceID'].endswith(' '+str(num)) and d['eventDate']==date and ep in d['scientificName'],num)
        check(q("select max(n) from x.crosswalk where status='Unreviewed'").fetchone()[0]<=16,'remaining sizes')
    if ev.VERSION>='H032':
        sd={int(d['catalogNumber']):d for p in private.glob('h32v45*.json')
            if (d:=field_record(p.name)).get('institutionCode')=='SDNHM'}
        check(sd[54176]['typeStatus']=='holotype' and 'San Borjas' in sd[54176]['locality'],'SDNHM type station')
        sdn={}
        for first,length,base in [(44474,10,54144),(44485,10,53409),(44496,14,54048),(44510,6,53744),
                                  (44516,8,54321),(44524,6,44779),(44530,3,44828),(44533,12,53239)]:
            for j in range(length):sdn[first+j]=min(base+j,54060) if first==44496 else base+j
        check(len(sdn)==69 and len(set(sdn.values()))==68,'Jameson number counts')
        for n in range(44474,44561):
            sid,v,modern,kind=cm[str(n)]
            check('DONATED BY D L JAMESON' in v['occurrenceRemarks'] and not v['typeStatus'],n)
            if n in sdn:
                num=sdn[n]
                d=sd[num]
                prefix='SDSNJ ' if 44530<=n<=44532 else 'JS 858, SDSNH ' if 44496<=n<=44509 else 'SDSNH '
                check(v['fieldNumber']==prefix+str(num) and not d.get('typeStatus') and
                      'Jameson' in d.get('recordedBy','')+d.get('eventRemarks',''),n)
                if 44496<=n<=44509:
                    check((d['eventDate'],v['eventDate'],kind)==('1962-04-18','1962-04-15','Date conflict'),n)
                else:check(d['eventDate']==v['eventDate'],n)
                check(q("select 1 from x.citation where subject=? and ref=?",(sid,'sd32'+str(num))).fetchone(),n)
            elif n in (44484,44495):
                check(v['fieldNumber']==('SDSNH 839' if n==44484 else 'JS 858'),n)
            else:
                check(v['fieldNumber']=='SDSNH '+str(min(54767+n-44545,54776))+(' (6)' if n>44554 else '')
                      and v['eventDate']=='1961-06-17' and kind=='Number conflict',n)
        for key,num,fn,qty,ids in [(1987045032,90346,'20441',1,[20441]),(1987123162,90349,'20395',1,[20395]),
            (1987079504,90350,'20428-9',2,[20428,20429]),(1987118792,90351,'20406-8',2,[20406,20407,20408]),
            (1987206464,90352,'20375-7',3,[20375,20376,20377]),(1987228951,90353,'20382',1,[20382])]:
            d=field_record(f'h32v{key}.json')
            check((d['institutionCode'],d['catalogNumber'],d['fieldNumber'],d['individualCount'],d['recordedBy'])==
                ('UMMZ',str(num),fn,str(qty),'GEORGE R CAMPBELL') and d['eventDate'].startswith('1941-06'),num)
            if num==90351:check('HANLON' in d['occurrenceRemarks'],num)
            for c in ids:
                sid,v,modern,kind=cm[str(c)]
                check('EXCHANGED TO MUSEUM OF ZOOLOGY, JAN 1942' in v['occurrenceRemarks'] and v['individualCount']=='0'
                      and kind==('Transfer documented' if len(ids)==1 else 'Series transfer'),c)
                check(q("select 1 from x.citation where subject=? and ref=?",(sid,'mi32'+str(num))).fetchone(),c)
        for c,num,key in [(61803,20685,4905560407),(61804,20686,4905560406),(61805,20688,4905560402)]:
            d=field_record(f'h32v{key}.json')
            sid,v,modern,kind=cm[str(c)]
            check(d['occurrenceID'].endswith(' '+str(num)) and str(num) in v['occurrenceRemarks']
                  and d['eventDate']==v['eventDate']=='1969-09-08' and 'swynnertoni' in d['scientificName'].lower()
                  and kind=='Transfer documented',c)
        check('568 MM' in cm['R2036'][1]['occurrenceRemarks'] and cm['R2036'][3]=='Measurement conflict'
              and 'FIELD TAG IS WRONG' in cm['107284'][1]['occurrenceRemarks'],'case restrictions')
        check(q("select max(n) from x.crosswalk where status='Unreviewed'").fetchone()[0]<=15,'remaining sizes')
    if ev.VERSION>='H033':
        # Verify the actual provider fields, including disqualifying entries in adjacent runs.
        receipts={int(d['catalogNumber']):d for p in private.glob('h33v*.json')
                  if (d:=field_record(p.name)).get('institutionCode')=='NLU'}
        schedule={36881:(2011,2016),20912:(2034,2039),6556:(2064,2069),17812:(2075,2080),
                  20736:(2108,2113),11748:(2121,2126),32442:(2173,2180),39415:(2198,2203),
                  20855:(2213,2218),6351:(2237,2242),27747:(7200,7205),39069:(7213,7216),
                  20754:(7217,7218),39250:(7219,7223),25979:(7224,7229),32775:(7245,7250),
                  20738:(7251,7256),26601:(7257,7259),27451:(7260,7265),21596:(7266,7271),
                  20555:(7272,7274),9454:(7275,7280),32774:(7281,7286),43058:(9497,9498),
                  42932:(9499,9500),42893:(9501,9502),42493:(9503,9504),42528:(9503,9504),
                  43092:(9505,9506),43500:(9507,9508),43509:(9507,9508),43333:(9509,9510),
                  43217:(9511,9511),43241:(9512,9513),42560:(9530,9531),42590:(9532,9533),42593:(9532,9533)}
        checked=set()
        for c,(lo,hi) in schedule.items():
            sid,v,modern,kind=cm[str(c)]
            check('LOUISIANA STATE COLLEGE' in v['occurrenceRemarks'],c)
            for num in range(lo,hi+1):
                d=receipts[num]
                checked.add(num)
                check(q("select 1 from x.citation where subject=? and ref=?",(sid,'v33'+str(d['key']))).fetchone(),(c,num))
                if c==32442 and not 2176<=num<=2178:
                    check('LONGICAUDA' not in d['scientificName'],num)
                    continue
                if num==2066:
                    check(d['scientificName'].startswith('MASTICOPHIS') and d['year']=='1965' and d['stateProvince']=='LA',num)
                    continue
                day='-'.join(str(d[k]).zfill(2) for k in ('year','month','day'))
                if c in (42893,42560):
                    check((v['eventDate'],day) in (('1966-06-10','1966-07-10'),('1966-06-22','1966-06-18')),num)
                else:check(day.startswith(v['eventDate']), (num,day,v['eventDate']))
                if c==32774:
                    check(d['locality']=='CRATER LAKE' and d['recordedBy']=='R.H. MCCAULEY' and
                          d['scientificName']=='AMBYSTOMA MACRODACTYLUM' and kind=='Series transfer',num)
                if c==17812:check('CARNEGIE' in d['recordedBy'] and 'RABUN BALD' in d['locality'],num)
                if c==20736:check('CHETCO RIVER' in d['locality'] and '100 FT' in d['locality'],num)
                if c in (42493,42528):check('GALEANAE' in d['scientificName'] and 'WAKE' in v['occurrenceRemarks'],c)
        check(len(schedule)==37 and len(checked)==148,'Louisiana register')
        for c in ('R339','R2919'):
            sid,v,modern,kind=cm[c]
            check(v['scientificName']=='Thamnodynastes lanei' and modern=='Zonateres lanei' and not v['typeStatus']
                  and kind=='Unflagged paratype lead' and 'STRIGILIS' in v['previousIdentifications'],c)
            check(q("select count(*) from x.citation where subject=? and ref in ('bal33','orig72','r33134')",(sid,)).fetchone()[0]==3,c)
        for c in ['R2573',*map(str,range(69133,69146))]:
            sid,v,modern,kind=cm[c]
            check((v['scientificName'],modern,v['stateProvince'])==('LYCODON MULLERI','Lycodon muelleri',
                  'LUZON' if c=='R2573' else 'MARINDUQUE IS') and q("select 1 from x.citation where subject=? and ref='bern33'",(sid,)).fetchone(),c)
        check(q("select max(n) from x.crosswalk where status='Unreviewed'").fetchone()[0]<=13,'remaining sizes')
    if ev.VERSION>='H034':
        def provider(n):
            return field_record(f'h34v{n}.json')
        for n,num,tag,day,mo,yr,sp in [
            (1987028486,'179343','0543 NO. 11','11','NOVEMBER','1976','ANAHUACUS'),
            (1987085840,'179341','0547 NO. 15','16','MAY','1977','PALACIOSI'),
            (1987151423,'179342','0547 NO. 19','16','MAY','1977','PALACIOSI')]:
            d=provider(n)
            check((d['catalogNumber'],d['fieldNumber'],d['day'],d['month'],d['year'],d['identificationRemarks'])==
                  (num,'MZHRL-'+tag,day,mo,yr,'PARATYPE OF SCELOPORUS '+sp),num)
        for n,num,tag in [(1893319465,'5212','547-25'),(1893319386,'5213','547-26')]:
            d=provider(n)
            check((d['catalogNumber'],d['day'],d['month'],d['year'],d['occurrenceRemarks'])==
                  (num,'16','5','1977',tag+'.-PARATIPO'),num)
        for n,num in enumerate([1317721613,1320700618,1322408770,1322926360],195358):
            d=provider(num)
            c='56751' if n==195358 else '56765'
            _,v,_,kind=cm[c]
            check(d['catalogNumber']=='USNM '+str(n) and not d.get('fieldNumber') and
                  v['eventDate']=='-'.join(d[k].zfill(2) for k in ('year','month','day')) and
                  v['individualCount']=='1' and kind=='Transfer evidence',n)
        for c,n in [('54554',1061357955),('54555',1061357932)]:
            d=provider(n)
            _,v,_,kind=cm[c]
            check(d['catalogNumber'].endswith(':'+v['fieldNumber'].split()[1]) and kind=='Transfer documented' and
                  v['eventDate']=='-'.join(d[k].zfill(2) for k in ('year','month','day')) and
                  'bedriagai' in d['scientificName'].lower(),c)
        d=provider(668595672)
        check(d['catalogNumber']=='30541' and d['startDayOfYear']=='18' and not d.get('fieldNumber') and
              cm['S4156'][1]['eventDate']=='-'.join(d[k].zfill(2) for k in ('year','month','day')) and
              cm['S4156'][3]=='Transfer evidence' and cm['S4157'][1]['individualCount']=='1','Holt')
        for first,others in [('67919',['67926','67927','67928']),('67920',['67929']),('67921',['67930']),
                             ('67923',['67938']),('67924',['67940'])]:
            a=cm[first][1]
            for c in others:
                z=cm[c][1]
                check(a['fieldNumber']==z['fieldNumber'] and a['scientificName']=='LANKASCINCUS FALLAX'
                      and not a['typeStatus'] and z['typeStatus']=='paratype' and cm[c][3]=='Paratype to check',c)
        for c,num in [('R48','568'),('R361','581'),('R104','1515')]:
            sid,v,_,kind=cm[c]
            check(num+' MM' in v['occurrenceRemarks'] and kind=='Published comparison' and
                  q("select 1 from x.citation where subject=? and ref='griff'",(sid,)).fetchone(),c)
        chicago=[]
        for entry in json.loads((private/'h34twm2.json').read_bytes())['results']:
            d=provider(entry['key'])
            num=int(d['catalogNumber'])
            c=d['fieldNumber'].removeprefix('CM ')
            sid,v,_,kind=cm[c]
            check(kind=='Transfer documented' and d['recordedBy']=='A. C. Twomey' and d['country']=='Honduras'
                  and '1948' in v['occurrenceRemarks'] and v['eventDate']=='-'.join(d[k].zfill(2) for k in ('year','month','day'))
                  and q('select 1 from x.citation where subject=? and ref=?',(sid,'v34'+str(d['key']))).fetchone(),num)
            if num==53832:check(d['preparations']=='head' and 'HEAD ONLY' in v['occurrenceRemarks'],num)
            if num in (53828,53829):check(d['scientificName']=='Anolis roatanensis',num)
            if num==53831:check(d['scientificName']=='Ctenosaura oedirhina',num)
            chicago.append((num,c))
        check([n for n,_ in sorted(chicago)]==list(range(53807,53835)) and len(set(c for _,c in chicago))==12,'Twomey shipment')
        by_lot=Counter(c for n,c in chicago if n<=53827)
        check(by_lot=={'27600':2,'27601':4,'27604':5,'27605':4,'27612':6} and
              sum(int(cm[c][1]['individualCount']) for c in by_lot)==57,'allisoni split lots')
        for c in ('27598','27599','27602','27603','64593'):
            sid,v,_,kind=cm[c]
            check(q("select json_extract(restricted_opinion,'$.name') from x.finding where sid=?",(sid,)).fetchone()[0]=='Anolis roatanensis' and
                  q("select count(*) from x.citation where subject=? and ref in ('roa34','mc34')",(sid,)).fetchone()[0]==2,c)
        check(q("select max(n) from x.crosswalk where status='Unreviewed'").fetchone()[0]<=12,'remaining sizes')
    if ev.VERSION>='H035':
        shipment=json.loads((private.parent/'research/H035-series.json').read_bytes())
        register={n:field_record(f'h35v{n}.json') for n in range(21112,21248)}
        check(len(shipment)==133 and len(register)==136,'Boulton series totals')
        check([n for n,d in register.items() if d.get('fieldNumber')]==[21222]
              and register[21222]['fieldNumber']=='6825','single tagged entry')
        check([(n,d['typeStatus']) for n,d in register.items() if d.get('typeStatus')]==[(21170,'Paratype'),(21171,'Holotype')],'Chicago types')
        for n,d in register.items():
            check(d['institutionCode']=='FMNH' and d['catalogNumber']==str(n) and d['year']=='1931' and d['recordedBy']=='R. Boulton',n)
            check(q("select 1 from x.citation join x.publication using(ref) where ref=? and url=?",
                  ('v35'+str(n),'https://www.gbif.org/occurrence/'+str(d['gbifID'])+'/verbatim')).fetchone(),n)
        ten=[]
        for c,(filed,date,prior_kind,_,_) in shipment.items():
            sid,v,_,kind=cm[c]
            check(v['scientificName']==filed and v['eventDate']==date and v['individualCount']=='0'
                and 'RETAINED BY KARL P SCHMIDT' in v['occurrenceRemarks'] and 'BOULTON' in v['recordedBy']
                and ('1934' if c=='7026' else '1935') in v['occurrenceRemarks'] and v['country']=='Angola',c)
            check((kind==prior_kind if prior_kind else kind in ('Series transfer','Transfer evidence'))
                  and q("select 1 from x.citation where subject=? and ref like 'v3521%' ",(sid,)).fetchone()
                  and q("select 1 from x.citation where subject=? and ref='sch36'",(sid,)).fetchone(),c)
            if filed=='PHRYNOBATRACHUS NATALENSIS' and date=='1931-01-10':
                ten.append(int(c))
                check(kind=='Series transfer' and q("select count(*) from x.citation where subject=? and ref between 'v3521188' and 'v3521213'",(sid,)).fetchone()[0]==26,c)
        check(sorted(ten)==list(range(6908,7009,4)) and all(register[n]['startDayOfYear']==register[n]['endDayOfYear']=='10'
            and register[n]['scientificName']=='Phrynobatrachus natalensis' for n in range(21188,21214)),'Gauca 10 January')
        for c in ('6755','6793'):
            sid,v,_,kind=cm[c]
            check(kind=='Unflagged type-series lead' and not v['sex'] and not v['typeStatus'] and
                q("select count(*) from x.citation where subject=? and ref in ('v3521170','v3521171')",(sid,)).fetchone()[0]==2,c)
        for c,other in [('48133','144744'),('144744','48133')]:
            sid,v,_,kind=cm[c]
            check(v['lifeStage']=='TADPOLE' and v['individualCount']=='1' and other in v['occurrenceRemarks']
                  and q("select related from x.finding where sid=?",(sid,)).fetchone()[0]==other,c)
        for c in ('2601','2605','63354','63355','109120','142437','142438','142439','142440'):
            check(q("select json_extract(restricted_opinion,'$.name') from x.finding where sid=?",(cm[c][0],)).fetchone()[0]=='Rhinella ornata',c)
    if ev.VERSION>='H036':
        for j,c in enumerate(('S7376','S7377','S7986','S7987')):
            sid,v,_,kind=cm[c]
            n=476685718+j
            d=field_record(f'h36v{n}.json')
            check(d['catalogNumber']=='R-'+str(39733+j) and d['institutionCode']=='MCZ'
                  and ('collector number='+c[1:]+';') in d['otherCatalogNumbers']
                  and v['eventDate']==d['eventDate'] and v['individualCount']=='0'
                  and 'EXCHANGED TO MCZ' in v['occurrenceRemarks']
                  and q("select count(*) from x.citation where subject=? and ref in (?, 'led362450963')",
                        (sid,'v36'+str(n))).fetchone()[0]==2,c)
            if j>=2:
                check(kind=='Unflagged paratype' and d['typeStatus']=='Paratype of Mabuya croizati'
                    and not v['typeStatus'] and not q("select later_type from x.record where sid=?",(sid,)).fetchone()[0]
                    and q("select 1 from x.citation where subject=? and ref='hort36'",(sid,)).fetchone(),c)
            else:check(kind=='Transfer documented' and not d.get('typeStatus'),c)
        check(cm['S7985'][1]['fieldNumber']==cm['S7986'][1]['fieldNumber']=='MGN 2427'
              and cm['S7985'][3]=='Field number conflict','Netting number')
        check(cm['P2404'][3]=='Type conflict' and 'Paratype of Tropidophorus rivularis'==
              field_record('h36v476493191.json')['typeStatus'],'unassigned Taylor exchange')
        for n,tag in [(476665855,'R714'),(476665856,'R718'),(476665857,'R712')]:
            d=field_record(f'h36v{n}.json')
            check('collector number='+tag+';' in d['otherCatalogNumbers'] and
                d['verbatimEventDate']=='0/7/1912-0/9/1912' and '/2012-' in d['eventDate'],tag)
        banta={c:v['individualCount'] for c,(_,v,_,_) in cm.items() if v['scientificName']=='CALLISAURUS DRACONOIDES BOGERTI'
               and 'BANTA' in v['occurrenceRemarks']}
        check(len(banta)==12 and banta.get('38221')=='1' and list(banta.values()).count('0')==11,'Banta loan')
        assigned={cat:(name,state) for cat,name,state in q("""
             select cat,json_extract(restricted_opinion,'$.name'),json_extract(restricted_opinion,'$.status')
             from x.finding join x.record using(sid,gid) where gid='CMHI-a3a3d03f165787224aeedee9'""")}
        expected={str(n):('Marisora roatanae','Proposed change') for n in range(65381,65388)}
        for c in '52754 47214 65371 90965 105699 105799 105834 105835 105842 105896 112112 112177'.split():
            expected[c]=('Marisora lineola','Proposed change')
        expected['41258']=(None,None)
        check(assigned==expected and q("select status from x.crosswalk where gid='CMHI-a3a3d03f165787224aeedee9'").fetchone()[0]=='Needs review','bounded Marisora')
        for c,(name,_) in expected.items():
            sid,v,_,kind=cm[c]
            check(q("select 1 from x.citation where subject=? and ref='mr36'",(sid,)).fetchone() and
                  not v['identificationQualifier'] and not v['previousIdentifications'] and not v['typeStatus']
                  and v['individualCount']=='1' and v['scientificName']=='MARISORA BRACHYPODA',c)
            check((kind=='Voucher revision')==(c=='52754' or name=='Marisora roatanae'),c)
        for c,pairs in [('S7920',{'Genus':['Marisora','Copeoglossum']}),('S7960',{'Genus':['Marisora','Copeoglossum']}),
                        ('147881',{'Species':['dorsivitatta','dorsivittatum']})]:
            result=q('select rank_changes from x.crosswalk join x.record using(gid) where cat=?',(c,)).fetchone()[0]
            check(json.loads(result)==pairs,c)
        check(cm['55650'][1]['identificationQualifier']=='species in question' and
              q("select status from x.crosswalk join x.record using(gid) where cat='55650'").fetchone()[0]=='Needs review','qualifier preserved')
        check(q("select max(n) from x.crosswalk where status='Unreviewed'").fetchone()[0]<=11,'remaining sizes')
    data={k:v for k,v in old.items() if k.endswith('_effective_results') and k>'h028_effective_results'}
    data[prior.lower()+'_effective_results']=changes
    data['latest_edition']=dict(previous=prior,new_groups=len(fresh),new_records=sum(n for _,_,n in fresh),new_findings=len(added),
          revised_findings=edits,new_sources=len(last.sources),revisited_groups=len(last.again),
          proposals=len(last.proposed),holds=len(last.holds),specific_retentions=len(last.retain))
    return data
