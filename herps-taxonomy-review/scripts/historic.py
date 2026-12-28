"""Generate private number leads from McCoy & Richmond. No automated status assignment.

Restrict line offsets to the pinned volume OCR. A hit can be the wrong animal,
even for a unique match with an existing flag. Negative results do not exclude
inclusion in a series. Check the page image where punctuation or digits matter.
"""
from review import *
def lite(s):
    return re.sub(r'\s+',' ',s.replace('¬','').replace('\u00ad','')).strip()
raw=PRIVATE/'mccoy.txt'
check(digest(raw)==json.loads(INPUTS.read_bytes())[raw.name],'source text changed')
t=[lite(s) for s in raw.read_text(encoding='utf8').splitlines()]
sections=[14260,14265,14787,15092,15122,15555,16008]
def expand(s):
 for pair in s.replace('–','-').split(','):
  p=pair.strip().split('-')
  a=int(p[0]);b=int(p[0][:-len(p[-1])]+p[-1]);assert 0<=b-a<220,(s,a,b)
  yield from range(a,b+1)
def cmrows():
 for j,b in enumerate(sections[:-1]):
  a=' '.join(t[b:sections[j+1]])
  a=re.sub(r'\s*\(\d+ (?:specimens?|lots?)\)','',a).replace('34063-64;','34063-64:').replace('paratype:,','paratype:').replace('- ','-')
  for m in re.finditer(r'(?P<role>(?:holotype|paratype|syntype|lectotype|allotype)s?: )?(?<![\d-])(?P<nums>(?:\d{1,5}(?:[-–]\d{1,5})?(?:, )?)+) *:(?!\d)',a,flags=re.I):
   i,k=m.span();role=m['role'];nums=m['nums'];right=a[k:k+75].strip();left=a[i-32:i]
   if not role and (re.match(r'^[ \-0-9]',right) and not re.match(r'\d+(?:\.\d+)? (?:mi|km|ft)',right)):continue
   if not role and ('holo' in left[-9:] or re.search(r'(?:Sci|Nat|Mus|Coll|vol|Hist|Publ|Zool|Acad|Bull|Jour)[\.,]? $',left)):continue
   yield j,role or '-',nums,left,right

def screening():
    con=source()
    con.execute('attach database ? as ed',((WORK/'assessment.sqlite').as_uri()+'?mode=ro',))
    cats={}
    for cat,sid,typ,name,later,kind in con.execute("""select r.cat,r.sid,typ,g.name,e.later_type,f.kind from records r
         join groups g using(gid) join ed.record e using(sid,cat) left join ed.finding f using(sid)"""):
        cats[cat]=[sid,typ,name,later,kind]
    leads=[]
    for j,x,n,left,rt in cmrows():
        for num in expand(n):
            choices={p+str(num):cats[p+str(num)] for p in ('','R','S','P') if p+str(num) in cats}
            leads.append(dict(section=j,role=x,printed=n,digits=num,before=left,after=rt,candidates=choices))
    check(len(leads)==737,'OCR range expansion changed')
    check(len([a for a in leads if a['digits']==3306])==2,'historical collision')
    save(WORK/'historical-candidates.json',leads)
    # H011. Only mentions without ANY same-number type flag. Other matches
    # may still be collisions. The candidate rows are exclusions, not new
    # type designations or additional entries in the individual-check count.
    screened={
        3304:('84521','Megalophrys ligayae','Renumbered',
              {'3304':'A 1913 Taylor tree frog, distinct from the 1917 Lednicky holotype.'}),
        3305:('84522','Megalophrys ligayae','Renumbered',
              {'3305':'A 1913 Taylor tree frog, distinct from the 1917 Lednicky paratype.'}),
        34954:('34854','Brachymeles gracilis taylori','Stanford identifier supports a different CM number',
               {'34954':'The Linhart frog from Korea, field SBL 396, cannot be the Philippine skink.'}),
        2544:('P2644','Sphenomorphus lednickyi','Verify the likely number error against the register',
              {'2544':'Brazilian frog, Haseman, 1907.',
               'P2544':'A Philippine gecko collected by Taylor in 1914, distinct from the Lednicky skink of 1917.',
               'R2544':'A Philippine Boiga credited to Weber. Wrong collector and taxon.'}),
        5697:('S5967','Varanus albigularis angolensis','Original monitor description supports transposed digits',
              {'5697':'Netting salamander MGN 3481 collected in August 1931.',
               'S5697':'Boulton agama from 16 January, also published by Schmidt. The male monitor was taken on 10 January.'}),
        2869:('R2669','Typhlops dendrophis','Candidate only. Check original field tags and correspondence',
              {'2869':'Cuban tree frog collected by Link.', 'R2869':'Bolivian Liophis collected by Steinbach in 1922.'}),
        2870:('R2670','Typhlops dendrophis','Candidate only. The order of the two former numbers remains open',
              {'2870':'Cuban tree frog collected by Link.', 'R2870':'Bolivian Leptomicrurus collected by Steinbach in 1922.'})}
    collisions=[a for a in leads if not any(row[1] for row in a['candidates'].values())]
    check(len(collisions)==len(screened) and {a['digits'] for a in collisions}==set(screened),'unflagged mentions')
    def identity(c):
        r=con.execute('select sid,gid,cat,gbif,occ,typ from records where cat=?',(c,)).fetchone()
        check(r and r['sid']==cats[c][0],c)
        return dict(r)
    records=[]
    for a in collisions:
        candidate,original,decision,reasons=screened[a['digits']]
        check(a['candidates'].keys()==reasons.keys() and original.casefold() in cats[candidate][3].casefold(),a['digits'])
        check(cats[candidate][1] in a['role'] and cats[candidate][4],candidate)
        excluded=[dict(identity(c),reason=reason) for c,reason in reasons.items()]
        records.append(dict(printed=a['printed'],digits=a['digits'],role=a['role'].strip(' :'),original=original,
                            exclusions=excluded,possible_record=identity(candidate),assessment=decision))
    check(sum(len(r['exclusions']) for r in records)==12,'alternative numbers')
    save(WORK/'historical-exclusions.json',dict(source=ev.SOURCES['cm'][1],source_sha256=digest(raw),
         mentions=len(leads),edition=ev.VERSION,screened=records))
    print(len(records),'unflagged number mentions, 12 excluded raw identities, no catalogue writes')
    print(len(leads),'number mentions. Identity must be checked against the collecting event and original account.')
if __name__=='__main__':screening()
