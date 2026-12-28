"""Read only the verified B026 release. Write the independent assessment inputs.

Run from mammal-taxonomy-review after the existing consolidated export.
python -B scripts/assess_proposals.py
node scripts/assessment.mjs
python -B scripts/assess_proposals.py verify
Manual judgements in proposal_assessment.txt use Proposed changes row numbers
for this exact release, never a taxon name or a floating row in a later export.
"""
from pathlib import Path as P
from collections import Counter, defaultdict
import re, json, sys, zipfile
from xml.etree import ElementTree as ET
from urllib.parse import urlsplit, parse_qs
import consolidated as c

ROOT = c.ROOT
out = ROOT/'.work/triage'
out.mkdir(exist_ok=True)
book = 'CM_Mammal_Proposal_Assessment.xlsx'
db = ROOT/'CM_Mammal_Research.sqlite'
report = json.loads(c.REPORT.read_text('utf8'))
assert report['workbook_sha256'] == c.sha(c.OUTPUT) == '6ec272cd5cfc87577a5ee9ad3c02439e05d2a729417838c3dd265832c5eb0435'
assert c.sha(c.HTML) == report['reader_sha256']
assert c.sha(db) == '4f76173f8e322036a6b6694472a409094c5345305d44ab655bdf414f71262885'
assert c.sha(c.WORK/'tables.json') == 'ebde5a7e28c4ad0aaf61ccc3d64184233da34c89428370a692db7e68575a3132'
t = json.loads((c.WORK/'tables.json').read_text('utf8'))
bundle,D = c.inputs()
rows,groups,ops,pubs = (D[k] for k in ('rows','groups','opinions','pubs'))
Pp = dict(enumerate(t['proposals'],2))
by = {r[0]:r for r in rows}
gg = {x['id']:x for x in groups}
bb = defaultdict(list)
for r in rows:
    bb[groups[r[1]]['id']].append(r)

def members(p):
    return bb[p[13]] if p[2]=='Group' else [by['CMVP-'+p[14].split('-')[-1]]]

def read_plan():
    a = {}
    for line in P(__file__).with_name('proposal_assessment.txt').read_text('utf8').splitlines():
        if not line: continue
        keys,topic,why,action = line.split('|')
        code,*numbers = keys.split()
        for n in map(int,numbers):
            assert n not in a and code in ('R','V','H'), n
            a[n]=(code,topic,why,action)
    assert set(a)==set(Pp)==set(range(2,612))
    return a

plan = read_plan()
classes = dict(R='Recommend approval', V='Check first', H='Hold as written')
expected = [[291,4232,288,3,30],[286,1289,284,2,50],[33,162,33,0,6]]
for k,totals in zip(classes,expected):
    pp=[p for i,p in Pp.items() if plan[i][0]==k]
    assert totals == [len(pp),sum(p[3] for p in pp),sum(p[2]=='Group' for p in pp),
                      sum(p[2]!='Group' for p in pp),sum(bool(r[3])for p in pp for r in members(p))]
assert len(set(p[14] for p in Pp.values()))==610
assert len(set(p[13] for p in Pp.values()))==606
assert len(t['owners'])==9288 and all(z['decision']=='Pending' for z in t['owners'].values())
finder = {f[3]:f[1] for f in t['finder']}
index = {u[0]:u for u in t['index']}
links = {rows[j][0]:href for v in bundle['comparisons'] for j,href in v['items']}
assert len(links)==len(finder)==66463
rootURL = 'https://cmbirds.org/research/vp/mammals/'
def record(r):
    q=links[r[0]]
    u=parse_qs(urlsplit(q).query)
    assert q.startswith('?record=') and u['record']==[re.sub(r'\s+','',r[2]).upper()] and u.get('gbif',[r[0][5:]])==[r[0][5:]], (q,r[2])
    return rootURL+q

def plain(s):
    s=re.sub(r'\[\d+\]','',s or '')
    s=re.sub(r'\nApplies to the identification shared by [\d,]+ records\.', '',s)
    return re.sub(r'(?m)^(?:Proposed name|Authority|Historical name) [^\n]+\n?', '',s).strip()

def cite(k,locator):
    pub=pubs[k]
    direct = re.search(r'https://www\.mammaldiversity\.org/taxon/\d+/',locator)
    url = direct[0] if direct else pub.get('url') or ''
    if direct: locator = locator.replace(url,'').replace(' ,',',').strip(' —,')
    if url: assert url.startswith(('https://','http://')) and len(url)<=255 and '"' not in url
    return pub['citation'], locator, url

def references(i,p):
    base = []
    if p[2]=='Group':
        for key,role,locator in ops[p[14]]['refs']:
            base.append([role.capitalize(),*cite(key,locator)])
        for a in gg[p[13]]['alt']:
            for key,role,locator in ops[a]['refs']:
                base.append(['Alternative',*cite(key,locator)])
    else:
        rr={int(x[1][1:-1]):x for x in t['refs'] if x[0]==p[1]}
        primary={254:3,348:3,403:3,404:1,405:1}[i]
        for j in [primary]+[n for n in map(int,re.findall(r'\d+',p[11])) if n!=primary]:
            ref=rr[j]
            for n,pair in enumerate([q for q in (ref[3:5]+ref[7:12]) if q]):
                desc,url = pair
                if j==1 and i in (404,405):desc='Fossil sample appendix, '+p[1]+' · calcaneus'
                base.append(['Primary' if j==primary and n==0 else 'Additional',ref[2],desc,url])
    unique=list(dict.fromkeys(tuple(x) for x in base))
    assert sum(u[0]=='Primary' for u in unique)==1
    return sorted(unique,key=lambda z:z[0]!='Primary')

def alternative(g):
    out=[]
    for k in g['alt']:
        z=ops[k]
        names=list(dict.fromkeys(z[x]for x in ['name','family','ord'] if z.get(x)))
        out.append(' · '.join(names)+'\n'+z['evidence'])
    return '\n\n'.join(out)

def flag(r):
    return D['individual'].get(r[0],{}).get('limited',[])

def latest_type(r):
    for k in ['traceReview','publications','rechecks','evidence','updates','followups','cases']:
        u=D[k].get(r[0])
        if u:return u['result'],u.get('finding') or u.get('title') or u.get('evidence')
    raise ValueError(r[0])

notes=defaultdict(list)
for f in t['details']:
    if f[2]=='Current' and f[1] in ['Age review','Priority finding','Molar position','Tooth measurements','Rock unit','Specimen check','Related record']:
        notes[f[0]].append(f)
result, evidence, sources, specimens, cases = [],[],[],[],[]
checked=set()
for i,p in Pp.items():
    k,topic,why,action=plan[i]
    status=classes[k]
    g=gg[p[13]]
    m=members(p)
    assert p[7]=='Pending' and len(m)==p[3] and len(set(r[0]for r in m))==p[3]
    owner=t['owners'][p[14]]
    assert owner['sheet']==p[8]
    dest=owner['sheet']+'!D'+str(owner['row'])
    ty=sum(bool(r[3]) for r in m)
    lim=sum(bool(flag(r)) for r in m)
    ct=len(g['alt']) if p[2]=='Group' else 0
    ref=references(i,p)
    main=ref[0]
    for role,cit,where,url in ref:
        sources.append([i,p[0],role,cit,where,url,p[14]])
    name=p[0] if p[2]=='Group' else p[1]+'  ·  '+p[0]
    result.append([i,status,name,p[3],p[4],p[5],p[6],why,action,topic,p[2],ty,lim,ct,main[3],dest,p[7],p[13],p[14]])
    evidence.append([i,name,status,plain(p[10]),main[1],main[2],main[3],alternative(g) if ct else '',p[12],p[1],p[14]])
    for r in m:
        s=r[0]
        assert s not in checked
        checked.add(s)
        cat='CM '+r[2]
        comp=finder[s[5:]]
        assert index[comp][12]==p[14],(s,comp,p[14])
        assert groups[r[1]]['id']==p[13]
        desc=record(r)
        types='Holotype' if r[3] else ''
        limits=flag(r)
        tags=[]
        def make_case(label,finding,body):
            tags.append(label)
            cases.append([i,cat,label,finding,plain(body),status,action,desc,s[5:],p[14]])
        if types:make_case('Holotype',*latest_type(r))
        if p[2]=='Specimen only':make_case('Specimen only',p[9],p[10])
        for v in limits:
            make_case('Restricted opinion',ops[v]['scope'],ops[v]['evidence'])
        if i==600 and not limits:
            make_case('Coverage gap','Outside the figure','The five illustrated Carnegie specimens exclude this record. The full referral list remains necessary.')
        for note in notes[comp]:
            if note[1]=='Specimen check' and note[3] not in ['Identifier check','Site conflict','Cast source','Caption conflict','Comparison only']:continue
            make_case(note[1],note[3],note[4])
        specimens.append([cat,i,status,p[0],p[4],p[6],p[2],types,' · '.join(dict.fromkeys(tags)),desc,s[5:],comp,p[14]])
assert len(checked)==len(specimens)==5683
assert len(set(s[11] for s in specimens))==846
assert sum(row[11]for row in result)==86 and sum(row[12]for row in result)==23
assert sum(row[13]>0 for row in result)==172
assert all(s[5]for s in sources if s[2]=='Primary')

# These source checks were made during this assessment. Other references
# retain the earlier evidence trail and its access limitations.
spotchecks=[
('Apheliscidae family','Classification','Zack et al. (2005), fig. 9 and pp. 824–825',
 'The six relevant genera appear in the discussion of apheliscid relationships. This supports family placement without identifying any individual tooth.',
 'https://www.app.pan.pl/archive/published/app50/app50-809.pdf#page=17'),
('Herpetotheriid family','Taxonomic review','Korth (2018), family accounts',
 'The review includes Herpetotherium and Copedelphys within Herpetotheriidae. A shift between species of these genera leaves that family unchanged.',
 'https://doi.org/10.1007/s12542-017-0396-y'),
('Altasciurus relictus','Explicit synonymy','Korth et al. (2022), species account and fig. 19',
 'The synonymy includes the old Prosciurus combination and the Altasciurus combination for relictus. The study does not verify all the Badwater referrals.',
 'https://rivp-paludicola.org/wp-content/uploads/2024/04/13-4-korth-et-al-2022-w-cover.pdf#page=37'),
('Diacodexeidae spelling','Family heading','Stucky and Krishtalka (1990), systematic section',
 'The family heading immediately above Bunophorinae uses Diacodexeidae. This checks the spelling in the cited treatment only.',
 'https://www.academia.edu/113495765/Revision_of_the_Wind_River_faunas_early_Eocene_of_central_Wyoming_Part_10_Bunophorus_Mammalia_Artiodactyla_'),
('Ground squirrel genera','One account','Mammal Diversity Database, account 1001722',
 'Ictidomys tridecemlineatus is the combination used for the thirteen-lined ground squirrel. This check applies to row 143.',
 'https://www.mammaldiversity.org/taxon/1001722/'),
('Galbreathia combinations','Comparative usage','Vertebrata PalAsiatica, p. 63, comparative discussion',
 'The comparison explicitly places both novellus and bettae in Galbreathia, corroborating the two combinations in the generic revision abstract.',
 'https://www.ivpp.cas.cn/cbw/gjzdwxb/xbwzxz/201301/P020130131415808799881.pdf#page=9'),
('Northern bog lemming','Genus concept','Hope et al., northern bog lemming study',
 'The authors recognize Mictomys at genus rank on evidence from living lineages. This supports a nomenclatural choice and says nothing about DNA in the Carnegie fossils.',
 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10959253/'),
('Heliscomys family','Abstract','Korth, Wahlert and Emry (1991), new family',
 'The abstract explicitly includes Heliscomys within the proposed family. This family decision does not require a species assignment.',
 'https://www.researchgate.net/publication/254313596_A_new_species_of_Heliscomys_and_recognition_of_the_Family_Heliscomyidae_Geomyoidea_Rodentia'),
('Cimolestid family','Genus account','Clemens (2017), Procerberus, systematic paleontology',
 'Clemens explicitly places Procerberus in Cimolestidae. This corroborates row 371 under that treatment and leaves higher relationships open.',
 'https://escholarship.org/content/qt1dv645n5/qt1dv645n5_noSplash_0c1140585c8c845fd959d388edcffff0.pdf#page=4'),
('Janimus family','Published list','Burger, comparative spatial paleoecology, genus list',
 'Janimus is listed under Eutypomyidae. For CM 12005, the table question concerns a different catalogue number.',
 'https://doi.org/10.1017/pab.2025.10048'),
('Scenopagus family','Classification','Gunnell et al. (2008), Lipotyphla, classification and figure key',
 'The chapter places Scenopagus with Sespedectidae. This is the treatment behind the proposal for all four names.',
 'https://api.pageplace.de/preview/DT0400.9780511406171_A23678093/preview-9780511406171_A23678093.pdf#page=67'),
('Scenopagus family','Systematic section','Murphey and Kelly (2017), Scenopagus, fig. 3',
 'The family and subfamily headings explicitly place Scenopagus under Sespedectidae. The account treats priscus and curtidens and discusses edenensis.',
 'https://www.palaeo-electronica.org/content/2017/1844-bridger-turtle-bluff-member-mammals'),
('Scenopagus family','Faunal list','Kelly (2021), Rancho Mission Viejo fauna, PDF p. 36',
 'Scenopagus sp. is listed under Sespedectidae and separately from Geolabididae. This corroborates the genus-level placement of open records.',
 'https://rivp-paludicola.org/wp-content/uploads/2024/04/13-3-kelly-2021-w-cover-1.pdf#page=36'),
('Scenopagus family','Alternative','Novacek et al., classification of early Tertiary Erinaceomorpha',
 'The authors include Scenopagus with Dormaaliidae. Distinguish this classification from the museum usage and the proposal.',
 'https://digitalcommons.unl.edu/usgsstaffpub/197/'),
('Mioclaenid family','Alternative','Zack et al. (2005), p. 825',
 'This framework subsumes Mioclaenidae into Hyopsodontidae. The separate family option needs an explicit choice about rank.',
 'https://www.app.pan.pl/archive/published/app50/app50-809.pdf#page=17'),
('Paradjidaumo synonymy','Species account','Korth (2013), synonymy and tables 2–3',
 'The account lists both minor and hypsodus in the synonymy of trilophus. A species merger requires considering the historical distinctions.',
 'https://rivp-paludicola.org/wp-content/uploads/2018/05/9-3-korth-2013a.pdf#page=2'),
('Montanacastor scope','Figure caption','Korth and Tabrum, fig. 3, White Hills teeth',
 'The caption identifies CM 85676, 85681, 85682, 85685 and 85687. It cannot establish a genus for the nine unlisted records.',
 'https://www.researchgate.net/figure/Cheek-teeth-of-Montanacastor-simplicidens-new-species-from-White-Hills-local-fauna-A_fig3_321279336'),
('CM 15799','Numbered tooth','López-Torres et al. (2018), upper teeth appendix',
 'The appendix associates CM 15799 with Walshina shifrae and dimensions of 1.20 × 1.90 mm. Keep the molar position unresolved.',
 'https://palaeo-electronica.org/content/pdfs/756.pdf#page=24'),
('CM 29005','Numbered tooth','López-Torres et al. (2018), figure on p. 8 and table on p. 27',
 'The figure identifies CM 29005. The appendix prints UCM but gives 2.00 × 1.85 mm and Badwater Creek. Retain the discrepancy alongside the proposed identification.',
 'https://palaeo-electronica.org/content/pdfs/756.pdf#page=27'),
('Heel bone referrals','Appendix','Gebo et al. (2012), fossil sample appendix',
 'CM 34804 and CM 34805 are listed as calcanei of Hemiacodon gracilis. A sample listing alone cannot test the species diagnosis or field code.',
 'https://doi.org/10.1016/j.jhevol.2012.03.010')]
def rowlist(topic):
    return ', '.join(str(i)for i in Pp if plan[i][1]==topic)
checks=[[topic,rowlist(topic),kind,cit,where,url] for topic,kind,cit,where,url in spotchecks]
assert all(row[1] for row in checks)
checks[4][1]='143'
checks[8][1]='371'
assert all(u[-1].startswith('https://') for u in checks)
# A pragmatic first set of high-coverage, single-rank decisions. Deliberately
# leave out even recommended alternatives, type questions and specimen issues.
starter = {'Apheliscidae family','Herpetotheriid family','Altasciurus relictus',
           'Diacodexeidae spelling','Heliscomys family'}
for rr in result:
    first=rr[9] in starter
    if first:
        assert rr[1]==classes['R'] and rr[4] in ['Family','Genus'] and not any(rr[11:14])
        assert not any(f[0]==rr[0] for f in cases)
    rr.insert(4,'First set' if first else '')
assert sum(rr[4]=='First set' for rr in result)==38
assert sum(rr[3] for rr in result if rr[4])==1731
data=dict(Proposals=result,Evidence=evidence,Cases=cases,Specimens=specimens,Sources=sources,Checks=checks)
def save():
    print({name:len(table) for name,table in data.items()})
    for key,ds in data.items():
        assert len(set(map(len,ds)))==1
        print(key, [max(len(str(x))for x in row)for row in zip(*ds)])
    (out/'data.json').write_text(json.dumps(data,ensure_ascii=False),'utf8')

if __name__=='__main__' and len(sys.argv)==1:save()

def validate():
    ns = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
    def names(z):
        el=ET.fromstring(z.read('xl/workbook.xml')).find(ns+'sheets')
        assert len({s.get('sheetId')for s in el})==len(el)
        return [s.get('name')for s in el]
    def cells(z,n):
        return ET.fromstring(z.read(f'xl/worksheets/sheet{n}.xml'))
    def get(rows):
        return {cell.get('r'):cell.findtext(ns+'v','')for cell in rows.iter(ns+'c')}
    # Check the source and the underlying approval addresses directly.
    with zipfile.ZipFile(c.OUTPUT) as src:
        labels=names(src)
        original=get(cells(src,labels.index('Proposed changes')+1))
        required=defaultdict(list)
        for nr,p in Pp.items():
            for j,x in enumerate(p,1):
                assert original.get(c.letter(j)+str(nr),'')==str(x or ''),(nr,j,x)
            ref=t['owners'][p[14]]
            required[ref['sheet']].append((str(ref['row']),ref['column'],p[14]))
        for label,items in required.items():
            contents=get(cells(src,labels.index(label)+1))
            assert all(contents['D'+r]=='Pending' and contents[key+r]==pid for r,key,pid in items),label
    nlinks=0
    with zipfile.ZipFile(out/book) as z:
        assert z.testzip() is None and names(z)==['Assessment']+list(data)
        assert not any('externalLinks/' in n or 'vbaProject' in n for n in z.namelist())
        allowed='sheetPr dimension sheetViews sheetFormatPr cols sheetData autoFilter mergeCells conditionalFormatting dataValidations hyperlinks printOptions pageMargins pageSetup drawing tableParts'.split()
        for j,title in enumerate(names(z),1):
            tab=cells(z,j)
            elements=[x.tag.split('}')[-1]for x in tab]
            assert [allowed.index(q)for q in elements]==sorted(set(allowed.index(q)for q in elements)),elements
            panes=list(tab.iter(ns+'pane'))
            assert len(panes)==1 and panes[0].get('state')=='frozen' and panes[0].get('topLeftCell')==('A5' if j==1 else 'C2')
            v=get(tab)
            fm={cell.get('r'):cell.findtext(ns+'f') for cell in tab.iter(ns+'c') if cell.find(ns+'f') is not None}
            assert not any(e.get('t')=='e' for e in tab.iter(ns+'c'))
            assert all(v[key] and '#REF!' not in f for key,f in fm.items())
            if j==1:
                assert len(fm)==44
                for n,row in enumerate(expected+[[610,5683,605,5,86]],5):
                    assert [int(v[q+str(n)]) for q in 'BCDEF']==row
                for n in [11,12,13,14,15,16,18,19,20,21,22,23]:
                    scope = [r for r in result if (r[4] if n==16 else r[10]==v['A'+str(n)])]
                    assert len(scope)==int(v['B'+str(n)]) and sum(r[3]for r in scope)==int(v['C'+str(n)])
                    if n!=16: assert v['D'+str(n)]==', '.join(str(r[0])for r in scope)
                continue
            table=data[title]
            linkcol=[15,6,7,9,5,5][j-2]
            assert len(fm)==len(table)
            bounds='A1:'+c.letter(len(table[0]))+str(len(table)+1)
            filt=ET.fromstring(z.read('xl/tables/table'+str(j-1)+'.xml'))
            assert filt.get('ref')==bounds and filt.find(ns+'autoFilter').get('ref')==bounds
            assert len(tab.find(ns+'sheetData'))==len(table)+1
            for k,line in enumerate(table,2):
                for h,val in enumerate(line):
                    pos=c.letter(h+1)+str(k)
                    if h==linkcol:
                        cap='Record' if j in [4,5] else 'Open'
                        if val:
                            assert fm[pos]==f'HYPERLINK("{val}","{cap}")' and v[pos]==cap, (title,pos)
                            nlinks+=1
                        else:
                            assert v[pos]=='Local record'
                    else:
                        assert v.get(pos,'')==str(val if val is not None else ''),(title,pos,v.get(pos),val)
        print('Verified release, approval targets, seven worksheets, all saved cells and',nlinks,'link destinations.')
    metrics={'sha256':c.sha(out/book),'reader':c.sha(c.HTML),'source':c.sha(c.OUTPUT),'database':c.sha(db),
             'rows':{key:len(x)for key,x in data.items()},'links':nlinks,'first_set':[38,1731],
             'counts':dict(zip(classes.values(),expected))}
    (out/'validation.json').write_text(json.dumps(metrics,indent=2),'utf8')
if __name__=='__main__' and sys.argv[1:]==['verify']:validate()
