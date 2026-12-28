"""Join public deliberations, research papers and the earlier record-specific judgments."""
from collections import Counter,defaultdict
import re,unicodedata,csv
from catalogue import ROOT,WORK,read,load,clean,digest
from names import binom,short
from functools import lru_cache

GIT='https://github.com/aviantaxonomy/Proposals-Public/blob/main/'
PAGES=load(ROOT/'scripts/proposals.json')
def discussion(code):
    if code=='2026-001':return 'https://www.avilist.org/checklist/errata/'
    year,prefix,num=re.fullmatch(r'(20\d\d)-(N?)(\d+)(?:[a-z]|\.\d+)?',code).groups()
    folder=f'v{year}/'+('nomenclature' if prefix else 'taxonomic')
    entry=prefix+str(int(num))
    assert entry in PAGES[folder],code
    return GIT+folder+'/issues/'+entry+'.md'

def norm(x):
    x=unicodedata.normalize('NFKD',x).lower().replace('&',' and ')
    return ' '.join(re.findall(r'[a-z0-9]+', ''.join(c for c in x if not unicodedata.combining(c))))

def url(x):
    x=clean(x).replace('https://doi:10.','https://doi.org/10.')
    x=x.replace('https://doi.org/doi.org/10.','https://doi.org/10.')
    if x.startswith('https://doi.org/'):x=x.rstrip('.')
    return x if re.fullmatch(r'https?://[^\s<>"]+',x) else ''

OLD_TAX=re.compile(r'\b(?:Avibase|ITIS|Clements|eBird|IOC|BirdLife|SACC|AOS)\b',re.I)
def narrative(text):
    if OLD_TAX.search(text):
        return 'The earlier review proposed this placement. Check the historical name, original determination and range before accepting the proposed synonymy or rank.'
    return text

class Evidence:
    def __init__(self,ck):
        self.ck=ck
        self.av=a=ck.av
        self.rows={n:i for i,n in enumerate(a,2)}
        self.refs={}
        self.proposals={}
        self.prior={}
        self.only_types={}
        self.original=defaultdict(list)
        self.notes={}
        self.books={}
        self.study={}
        self.earlier_decisions=defaultdict(set)
        self.pubs=defaultdict(set)
        self.bytitle={}
        self.bytext={}
        self.index={}
        self.used=set()
        # Index the complete citations, not the ambiguous author-year label.
        for i,r in enumerate(read('AviList')['References'][2:],3):
            key=str(i)
            citation=clean(r[1])
            link=url(r[3]) or url(r[2])
            if r[0]=='Carpenter et al. 2022':
                if 'warbling vireo' not in citation.lower():continue
                link='https://doi.org/10.1038/s41437-022-00529-x'
            self.refs[key]=[clean(r[0]),citation,link]
            self.bytitle[citation]=key
            tag=norm(r[0])
            assert tag and tag not in self.index
            self.index[tag]=key
        # Match the longest author string first, so "Donald & Collar 2011" does
        # not import a second, unrelated paper by Collar alone. Keep grouped years.
        keys=sorted(self.index,key=len,reverse=True)
        self.author_date=re.compile(r'\b('+'|'.join(map(re.escape,keys))+r')\b')
        for k in ['Eggs','Fluids','Types']:self.load_book(k)
        assert len(self.prior)==2196 and len(self.only_types)==534
        self.extra=load(ROOT/'scripts/studies.json')
        for k,(label,title,link) in self.extra.items():
            assert url(link)
            self.refs[k]=[label,title,link]
        # Supplements for the second pass. Keep the checklist's full citation.
        for key,doi in {
            '406':'10.2307/4089216',
            '967':'10.1006/mpev.1999.0611',
            '748':'10.1093/ornithology/ukaf056',
            '862':'10.1111/mec.15574',
            '975':'10.1642/AUK-15-232.1',
            '1040':'10.1016/j.ympev.2007.09.010',
            '1310':'10.7554/eLife.85422',
            '641':'10.1093/auk/ukaa034',
            '851':'10.1111/j.1558-5646.2010.01097.x',
            '1234':'10.1186/s40657-021-00257-6',
            '1258':'10.1016/j.ympev.2014.07.021',
            '1356':'10.3897/zookeys.1188.107047',
            '1371':'10.1016/j.ympev.2015.09.026',
        }.items():
            self.refs[key][2]='https://doi.org/'+doi
        # Links for AviList references cited in the 79-skin review.
        # Keep the exact workbook citation, including dates of print editions.
        for key,link in {
            '551':'https://doi.org/10.1016/j.ympev.2006.05.006',
            '569':'https://www.diva-portal.org/smash/get/diva2:1531220/FULLTEXT01.pdf',
            '1322':'https://doi.org/10.1642/AUK-16-61.1',
            '777':'https://doi.org/10.1098/rspb.2004.2679',
            '795':'https://doi.org/10.56178/eh.v30i2.585',
            '974':'https://doi.org/10.7717/peerj.15787',
            '1008':'https://www.bloomsbury.com/in/field-guide-to-the-birds-of-argentina-and-the-southwest-atlantic-9781472973108/',
            '1049':'https://digitalcollections.sdsu.edu/do/af128fea-31d9-4dce-b8ee-16a5d6fd5070/file/56a2c15d-1444-4ff6-8d40-189fd6f851aa/download/PriceWaldman_sdsu_0220N_13004.pdf',
            '1156':'https://doi.org/10.1093/auk/ukz070',
            '1273':'https://www.biodiversitylibrary.org/part/242231',
            '1275':'https://doi.org/10.1093/oso/9780198502135.003.0005',
            '1288':'https://epub.ub.uni-greifswald.de/frontdoor/deliver/index/docId/770/file/Dissertation_Viviane_Sternkopf_Uni_Bib.pdf#page=1',
            '1289':'https://doi.org/10.1186/1471-2148-10-348',
            '1303':'https://doi.org/10.1038/s41559-017-0364-7',
            '1329':'https://doi.org/10.2307/4081883',
            '1416':'https://www.airo-spea.com/_files/ugd/8fea7e_6357cc4f0f3c481caf86b62c97cac1e0.pdf',
        }.items():
            if not self.refs[key][2]:self.refs[key][2]=link
        self.refs['864'][2]='https://repository.naturalis.nl/pub/317858'
        self.refs['1038'][2]='https://fieldguides.com/files_miscellaneous/HBW-linked/258-262_Original%20Scientific%20Descriptions.pdf'
        self.refs['1163'][2]='https://doi.org/10.1016/j.ympev.2017.03.008'
        self.refs['1257'][2]='https://doi.org/10.11646/zootaxa.3884.2.8'
        self.refs['72'][2]='https://doi.org/10.11646/zootaxa.3669.2.11'
        self.refs['555'][2]='https://doi.org/10.1016/j.ympev.2013.02.012'
        self.refs['822'][2]='https://doi.org/10.1016/j.ympev.2006.04.014'
        for name,r in a.items():
            if r[12]:self.decision(name)
        for k in list(self.proposals):
            self.proposals[k]['cited']=sorted(self.proposals[k]['cited'],key=int)
        for n in ['Vireo gilvus','Vireo swainsoni']:
            c=self.proposals[self.decision(n)]['cited']
            assert any(self.refs[k][2].endswith('s41437-022-00529-x') for k in c)
            assert all('Black-throated Green Warbler' not in self.refs[k][1] for k in c)

    def load_book(self,k):
        b=read(k)
        affected=b['Affected records'][5:]
        cn=Counter()
        for r in b['All names'][5:]:
            cn[r[2]]+=int(r[3])
            if r[4] in self.av:
                ar=self.av[r[4]]
                assert (self.rows[r[4]],ar[3],ar[19])==(int(r[12]),r[5],clean(r[10])),(k,r[:6])
            else:assert not r[10] and r[2] in ['Review','Unresolved','Outside scope']
            if k=='Types':self.only_types[r[8]]=r
        assert cn.total()=={'Types':534,'Eggs':10174,'Fluids':6836}[k]
        assert Counter(r[4] for r in affected)=={key:v for key,v in cn.items() if key!='No change'}
        self.books[k]=dict(totals=cn,affected=len(affected),decisions=len(b['Decisions'])-5,
                           hash=b['sha'],confirmedNames=0,changedNames=0,compared=0)
        if k=='Eggs':
            raw=WORK/'eggs-source.csv'
            self.books[k]['sourceSHA256']=digest(raw)
            with raw.open(encoding='utf-8-sig',newline='') as f:
                source=list(csv.reader(f))[1:]
        else:source=b['Type Sheet' if k=='Types' else 'Fluid Sheet'][5:]
        names=Counter()
        tbl={}
        for i,r in enumerate(source,2):
            cat,n,f=map(clean,(r[0],r[2],r[1]) if k=='Fluids' else (r[13],r[6],r[2]))
            if not n or n=='No specimen':continue
            assert cat and cat not in tbl
            names[n,f]+=1
            tbl[cat]=(n,f,tuple(map(clean,r[3:6])),i if k=='Eggs' else int(r[-1]))
            self.original[cat].append((k,n))
        assert names.total()==cn.total()
        grouped=Counter()
        for r in b['All names'][5:]:grouped[r[1],r[0]]+=r[3]
        assert names==grouped
        for r in affected:
            assert tbl[r[0]]==(r[2],r[1],tuple(map(clean,r[8:11])),int(r[17])),r[0]
            if r[3] in self.av:assert r[20]==self.av[binom(r[3])][19]
        if k=='Types':
            for r in b['Type notes'][5:]:
                self.notes[r[0]]=[clean(r[4]),narrative(clean(r[5]))]
        # Older links were repaired by the author. Match them by citation, not mutable R numbers.
        refs={}
        for r in b['References'][5:]:
            if r[0].startswith('R'):
                key=self.bytitle[clean(r[2])]
                refs[r[0]]=key
                if url(r[3]) and (not self.refs[key][2] or url(r[3]).startswith('https://doi.org/')):self.refs[key][2]=url(r[3])
            if r[0].startswith('W') and url(r[3]).startswith('https://doi.org/'):
                key={'EW01':'712','EW02':'239','EW03':'289','FW06':'712','FW07':'239','FW08':'860'}.get(k[0]+r[0],k[0]+r[0])
                if key in self.refs:
                    self.refs[key][2]=url(r[3])
                    refs[r[0]]=key
                    continue
                self.refs[key]=[clean(r[1]),clean(r[2]),url(r[3])]
                refs[r[0]]=key
        decisions={}
        for r in b['Decisions'][5:]:
            name=r[1]
            assert self.av[name][11:13]==[r[2],clean(r[3])],(k,name)
            decisions[r[0]]=name
            for t in re.findall(r'R\d+[a-z]?',clean(r[4])):
                self.pubs[self.av[name][12]].add(refs[t])
        changes=defaultdict(list)
        for r in b['Changes'][1:]:changes[tuple(r[:4])].append(r)
        tally=Counter()
        for i,r in enumerate(affected,6):
            cat=r[0]
            assert cat not in self.prior
            options=changes[tuple(r[1:5])]
            if len(options)>1:
                direct=[x for x in options if cat in re.findall(r'[A-Z]+\d+',x[9 if k=='Types' else 8])]
                if direct:options=direct
                elif k!='Types':options=[x for x in options if not x[10] or x[10]==' '.join(filter(None,r[8:11]))]
            reason=narrative(clean(options[0][6])) if len(options)==1 else ''
            if r[3] in self.av:
                assert tuple(r[3].split())==tuple(filter(None,r[11:14]))
                assert self.av[r[3]][3]==r[14] and self.av[r[3]][19]==r[19],(cat,r[3])
            if not reason:reason='The earlier review left the precise identification open. Check the original documentation.'
            keys=re.findall(r'\b[DWR]\d+[a-z]?\b',clean(r[16]))
            dec=tuple(decisions[x] for x in keys if x.startswith('D'))
            extra=tuple(refs[x] for x in keys if x in refs)
            self.prior[cat]=(k,i,r[2],r[3],r[4],reason,dec,extra)
            tally[tuple(r[1:5])]+=1
            if r[4]=='Update':
                self.earlier_decisions[r[2],r[3]].update(dec)
                self.study.setdefault((r[2],r[3]),set()).update(extra)
        assert tally=={x:sum(r[4] for r in v) for x,v in changes.items()}

    @lru_cache(maxsize=None)
    def decision(self,name):
        row=self.av[name]
        if not row[12]:return ''
        code=row[11]
        k=(code,row[12])
        if k not in self.bytext:
            i=self.bytext[k]=str(self.rows[name])
            cited=set(self.pubs[row[12]])
            body=norm(row[12])
            for hit in self.author_date.finditer(body):
                tag=hit[1]
                cited.add(self.index[tag])
                author,year=tag.rsplit(' ',1)
                years=re.match(r'(?: (?:and )?(?:(?:1[89]|20)\d\d[a-z]*|[a-z])\b)*',body[hit.end():])[0]
                for y in years.replace(' and ',' ').split():
                    extra=author+' '+(year[:4]+y if y.isalpha() else y)
                    if extra in self.index:cited.add(self.index[extra])
            direct=code.split(', ')
            links=[[x,discussion(x)] for x in direct]
            targets={u for _,u in links}
            more=[]
            for label in re.findall(r'\b20\d\d-N?\d+(?:[a-z]|\.\d+)?\b',row[12]):
                u=discussion(label)
                if u not in targets:
                    targets.add(u)
                    more.append([label,u])
            self.proposals[i]=dict(codes=links,related=more,summary=row[12],cited=cited)
        return self.bytext[k]

    @lru_cache(maxsize=None)
    def links(self,n,f,o,target,also,earlier,extra):
        # Explicit evidence on a specimen, then the two taxonomic paths. Do not attach
        # unrelated decisions merely because two species share a family.
        seen={}
        for key in (n,target,*also,*earlier,*sorted(self.earlier_decisions[n,target])):
            if not key:continue
            for x in (key,binom(key),short(key)):
                if x in self.av and (d:=self.decision(x)):
                    seen.setdefault(d,x)
        if target and f!=self.av[target][3]:
            for x in [f,self.av[target][3]]:
                if x in self.av and (d:=self.decision(x)):seen.setdefault(d,x)
        if target and o!=self.av[target][2]:
            x=self.av[target][2]
            if d:=self.decision(x):seen.setdefault(d,x)
        pairs=tuple(seen.items())
        studies=set(extra)|self.study.get((n,target),set())
        if target and short(n)!=short(target):
            if short(n)=='Passerella' and short(target)=='Spizelloides':studies.add('FW01')
            if short(n) in ('Tangara','Hemispingus','Tiaris') and self.av[target][3]=='Thraupidae':studies.update(['238','239'])
            if short(n)=='Geotrygon' and short(target) in ('Zentrygon','Leptotrygon'):studies.add('72')
            if short(n)=='Tockus' and short(target)=='Lophoceros':studies.add('555')
            if short(n)=='Thryothorus' and short(target)=='Cantorchilus':studies.add('822')
            if short(n)=='Procacicus' and short(target)=='Cacicus':studies.add('1039')
            if short(n) in ('Lonchura','Estrilda') and self.av[target][3]=='Estrildidae':studies.add('961')
            if short(n)=='Diomedea' and self.av[target][3]=='Diomedeidae':studies.update(['1128','268'])
            if short(target)=='Phylloscopus':studies.update(['32','962'])
            if short(n)=='Phalacrocorax' and self.av[target][3]=='Phalacrocoracidae':studies.add('712')
            if short(n)=='Garrulax' and self.av[target][3]=='Leiothrichidae':studies.add('289')
            if short(n)=='Picoides' and self.av[target][3]=='Picidae':studies.add('501')
            if short(n)=='Charadrius' and self.av[target][3]=='Charadriidae':studies.add('264')
            if self.av[target][3]=='Trochilidae':studies.add('860')
        if target and f!=self.av[target][3]:
            if f=='Dendrocolaptidae' or f=='Scleruridae':studies.add('382')
            if f in ('Pipromorphidae','Platyrinchidae','Pipritidae'):studies.add('1316')
            if f=='Plectrophenacidae':studies.add('buntings')
            if f=='Ramphastidae' and self.av[target][3] in {'Lybiidae','Capitonidae','Megalaimidae','Semnornithidae'}:
                studies.add('897')
                if self.av[target][3] in ('Capitonidae','Semnornithidae'):studies.add('79')
        if target and o!=self.av[target][2] and o in ('Phoenicopteriformes','Upupiformes','Gruiformes'):
            studies.add('1300')
        if binom(n)=='Vireo olivaceus':studies.add('vireos')
        if binom(n)=='Circus cyaneus':studies.update(['946','harrier'])
        if binom(n)=='Gallinago gallinago':studies.add('snipe')
        if binom(n)=='Saltator coerulescens':studies.add('saltator')
        if binom(n)=='Cyanoloxia cyanoides':studies.add('grosbeak')
        if binom(n)=='Rallus longirostris':studies.add('rail')
        if binom(n)=='Cistothorus platensis':studies.add('sedge')
        if binom(n)=='Oxypogon guerinii':studies.add('oxypogon')
        if binom(n)=='Melanitta fusca':studies.add('scoter')
        if short(n)=='Epinecrophylla' and n!=target:studies.add('685')
        if n=='Empidonax [traillii]':studies.add('alder')
        if binom(n)=='Gallinula chloropus':studies.add('gallinule')
        if short(n)=='Kieneria' and short(target)=='Melozone':studies.add('1163')
        if short(n)=='Gymnopithys' and short(target)=='Oneillornis':studies.add('ants')
        if short(n)=='Cercomacra' and short(target)=='Cercomacroides':studies.add('cerco')
        if short(n)=='Dixiphia' and short(target)=='Pseudopipra':studies.add('pipra')
        if short(n)=='Momotus' and n!=target:studies.add('motmot')
        if n=='Manacus manacus candei':studies.add('collared')
        if binom(n)=='Sporophila torqueola':studies.add('seedeater')
        if short(n)=='Tachyphonus' and any(short(x)=='Loriotus' for x in (target,*also)):studies.update(['239','loriotus'])
        if not target and also and short(n)=='Tangara':studies.add('239')
        self.used.update(seen)
        return pairs,tuple(sorted(studies))
