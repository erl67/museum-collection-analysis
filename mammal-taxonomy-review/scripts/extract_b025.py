"""Reproduce the compact publisher comparison from local downloads. Read only."""
import csv, io, json, sys, zipfile
from xml.etree import ElementTree as ET
from research_b009 import ROOT, DB, require, digest
from research_b015 import readonly
import research_b024 as previous

BASE = ROOT/'research/B025'
PRIVATE = ROOT/'.work/B025'
PILGRIM = {
    'Adjidaumo minimus': {38681,38684,38685,38686,38687,38688,38689},
    'Metanoiamys korthi': {38663,38673,38668,38669,38666,38667,38680,38660,38662,38664,38665,38670,38682,38694},
    'Aulolithomys vexilliames': {38674,38672,38661,38671},
    'Aulolithomys bounites': {38695,38652,91654,91729},
    'Paradjidaumo sp (large)': {51890,91657,91687,91730,51746,91674,91677,91676}
}
NUMBERS = sorted(set.union(*PILGRIM.values(), {38647,38675,38650,9531,9580,9591,14598,15103,15797,15798,15799},
                          set(range(2994,3003)),set(range(29001,29010))))
KEYS = ['occurrenceID','catalogNumber','scientificName','preparations']

def table(z,name):
    rows=csv.reader(io.TextIOWrapper(z.open(name+'.txt'),encoding='utf-8-sig'),delimiter='\t',quoting=csv.QUOTE_NONE)
    header=next(rows)
    return header,rows

def compact():
    with readonly(DB) as db:
        bynum={}
        for n in NUMBERS:
            r,=db.execute('select * from source_values where catalogNumber=?',(str(n),))
            bynum[r['occurrenceID']]=(n,'CMVP-'+r['gbifID'])
    require(len(bynum)==len(NUMBERS),'Ambiguous occurrence key')
    result={'releases':[],'rows':[],'verbatim':[]}
    for i in range(6):
        path=ROOT/('.work/B018/ipt4%d.zip'%i if i<5 else '.work/B010/vert.zip')
        with zipfile.ZipFile(path) as z:
            edition='4.'+str(i)
            pub=ET.fromstring(z.read('eml.xml')).find('.//pubDate').text.strip()
            head,rows=table(z,'resourcerelationship')
            aliases={}
            for row in rows:
                if row and row[-1]=='sameAs' and row[-2] in bynum:
                    require(row[0] not in aliases or aliases[row[0]]==row[-2],row[0])
                    aliases[row[0]]=row[-2]
            head,rows=table(z,'occurrence')
            indexes=[head.index(k) for k in KEYS]
            selected={}
            for row in rows:
                if not row: continue
                oid=aliases.get(row[0],row[0])
                if oid not in bynum:continue
                num,sid=bynum[oid]
                rec=[row[k] for k in indexes]
                require(rec[0]==row[0] and int(rec[1])==num and num not in selected,(edition,num))
                selected[num]=[edition,sid,str(num),oid,*rec]
            require(set(selected)==set(NUMBERS) if i else len(selected)==len(NUMBERS)-10,(edition,set(NUMBERS)-set(selected)))
            result['releases'].append([edition,pub,digest(path),len(selected)])
            result['rows'].extend(selected[k] for k in sorted(selected))
    with readonly(previous.OUT) as b:
        ids=[r[0][5:] for r in b.execute("select sid from review where result in ('Conflicting evidence','Cast lead') order by sid")]
    for key in ids+['5054400807']:
        path=PRIVATE/('ucm29005record.json' if key=='5054400807' else 'pub'+key+'.json')
        if key!='5054400807':
            cat=next(n for n,sid in bynum.values() if sid=='CMVP-'+key)
            path=PRIVATE/('pub'+str(cat)+'.json')
        raw=json.loads(path.read_text('utf8'))
        require(str(raw['key'])==key and not any('multimedia' in k.lower() for k in raw.get('extensions',{})),key)
        rec={k.rsplit('/',1)[-1]:v for k,v in raw.items() if '/' in k}
        result['verbatim'].append([key,*[rec.get(k,'') for k in KEYS+['stateProvince','locality','formation']]])
    return result

if __name__=='__main__':
    path=BASE/'catalogues.json'
    obj=compact()
    if path.exists():
        require(obj==json.loads(path.read_text('utf8')),'Changed publisher values')
    elif sys.argv[1:]==['--create']:
        path.write_text(json.dumps(obj,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    else:
        raise FileNotFoundError(path)
    print(len(NUMBERS),'controls and targets,',len(obj['rows']),'catalogue occurrences,',len(obj['verbatim']),'GBIF verbatim checks')
