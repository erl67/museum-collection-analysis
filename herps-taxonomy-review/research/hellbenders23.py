"""Makowsky Table 3, catalogue cross-checks and study limits. No changes to either museum export."""
import collections
import re
import sqlite3
import json
from pathlib import Path
from decimal import Decimal

BASE=Path(__file__).resolve().parents[1]/'private'

def sources(cite):
    cite('mak23','Makowsky, R. (2004). Natural History and Sexual Dimorphism of the Eastern Hellbender, Cryptobranchus a. alleganiensis. Marshall University, thesis 719.',
         'https://mds.marshall.edu/etd/719/','Table 3, pp. 62–65')
    cite('mkart23','Makowsky, R., L. A. Wilson & T. K. Pauley (2010). Sexual dimorphism in the Eastern Hellbender (Cryptobranchus alleganiensis alleganiensis). Herpetological Conservation and Biology 5, 44–48.',
         'https://www.herpconbio.org/Volume_5/Issue_1/Makowsky_etal_2010.pdf','pp. 44–45, sample and methods, and Table 1')
    for c,key,inst in [('7212','214733604','NLU'),('21844','1324043803','UF')]:
        cite('mak'+c,inst+' '+c+'. Museum occurrence via GBIF.','https://www.gbif.org/occurrence/'+key+'/verbatim','Collecting date, watercourse and original identifiers')

def table():
    t=(BASE/'h23mak07.txt').read_text(encoding='utf8').split('61\x0cTable')[1].split('65\x0cTable')[0]
    animals=collections.defaultdict(list)
    for page,part in enumerate(t.split('\x0c'),62):
        for line in part.splitlines():
            m=re.match(r'^(\d+) (?:([A-Z]) )?(PE|VI|WV) (?:([MF]) )?([.\d]+) ([.\d]+)',line)
            if not m: continue
            c,letter,state,sex,total,svl=m.groups()
            animals[c].append((page,letter or '',state,sex,Decimal(total),Decimal(svl)))
    assert len(animals)==80 and sum(map(len,animals.values()))==109
    assert collections.Counter(y[2] for a in animals.values() for y in a if y[3])=={'PE':59,'VI':28,'WV':18}
    return animals

def cases(item,refs):
    with sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        keys=json.loads(db.execute("select v from meta where k='verbatim'").fetchone()[0])
        cm={c:dict(zip(keys,row.split('\t'))) for c,row in db.execute(
            "select cat,verbatim from records join groups using(gid) where name like 'CRYPTOBRANCHUS %'")}
    cats=table()
    assert set(cats)&set(cm)=={c for c,a in cats.items() if a[0][2]!='WV'}
    checks=collections.Counter()
    for c in sorted(cats.keys()&cm.keys(),key=int):
        v=cm[c]
        a=cats[c]
        page,letter,state,sex,total,svl=a[0]
        sexed=bool(sex)
        assert v['stateProvince']=={'PE':'Pennsylvania','VI':'Virginia'}[state]
        assert all(y[2]==state and bool(y[3])==sexed for y in a)
        extra=[]
        if c=='37480':
            assert sorted(y[1] for y in a)==list('ABCDEFGHIJKLMNOPQRSTUVWXY')
            assert [str(y[4]) for y in a if y[1]=='W']==['47.4']
            kind='Lot reconciliation'
            msg=('Table 3 lists 25 animals, A–Y, including male W at 47.4 cm. The recorded count agrees. Five reported exchanges from 29 would leave 24. '
                 'NLU 7212 matches the date and station of the Louisiana exchange candidate. UF 21844 shares the date and stream. Neither identifies a CM suffix. Check the 2003 letter and outgoing register.')
            extra=['mak7212','mak21844']
        elif c=='4138':
            kind='Lot reconciliation'
            msg=('Makowsky lists female A and male B under this number. A agrees with both recorded lengths. CM groups three animals under MGN 893–895. '
                 'Leave the third animal and the pairing of the field numbers open.')
        elif c=='5884':
            kind='Lot reconciliation'
            msg=('Table 3 lists five animals under the plain number and A, B, C and E. CM gives four sets of measurements. '
                 'For C the table gives a 13.5 cm tail and CM gives 13.5 mm. Check the unit on the original sheet. Do not supply a D suffix.')
        else:
            assert v['individualCount']=='1' and not letter
            assert v['sex'][:1].upper()==(sex or '') or (c=='6032' and sex=='M' and not v['sex'])
            note=v['occurrenceRemarks']
            kind='Voucher comparison'
            if 148164<=int(c)<=148173:
                assert v['eventDate'].startswith('1988-06') and 'FRESH' in note
                checks['fresh']+=1
                msg=('The Virginia number and sex agree. Table 3 gives '+str(svl)+' cm snout to vent after preservation. CM records fresh measurements in June 1988. '
                     'Compare like measurements before inferring a discrepancy. The separate preservation analysis has a different year in the article.')
            else:
                assert f'SVL {svl*10:.0f} MM' in note and f'TAIL {(total-svl)*10:.0f} MM' in note and '2003' in note
                checks['matched' if sexed else 'unsexed']+=1
                msg=('Table 3 matches the state and both 2003 measurements, '+str(svl)+' cm snout to vent and '+str(total-svl)+' cm tail. ')
                if not sex:
                    msg+='No sex is given. Exclude this measurement from the sex comparison.'
                elif c=='6032':
                    msg+='Makowsky records a male. The museum sex field is blank.'
                else:
                    msg+='The '+v['sex']+' entry agrees with the catalogue.'
        pages=', '.join(map(str,sorted(set(y[0] for y in a))))
        loc='mak23 Table 3, '+('pp. ' if len(a)>1 else 'p. ')+pages+', no. '+c
        if sexed:extra.append('mkart23')
        item(c,kind,msg,refs(loc,*extra))
    assert checks=={'matched':45,'fresh':10,'unsexed':4}
