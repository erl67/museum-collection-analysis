"""Link the name originally described, never substitute the current species paper."""
from collections import defaultdict,Counter
import re
from catalogue import clean

BHL='https://www.biodiversitylibrary.org/'
AUK='https://digitalcommons.usf.edu/auk/vol'
# Anchor one ORNIS number per paper. Reuse only when author, year and title agree.
PAPERS={k:BHL+'part/'+v for k,v in (
    ('P19896','89526'),('P28203','328731'),('P141661','77642'),('P25254','68136'),
    ('P35755','81342'),('P35774','245256'),('P101457','48852'),('P72997','43414'),
    ('P76934','43351'),('P26676','215159'),('P59280','44421'),('P88507','43281'),
    ('P102527','43304'),('P100125','215219'),('P57348','215216'),('P133003','215217'),
    ('P132774','214935'),('P36753','18836'))}
PAPERS.update({
    'P140476':'https://doi.org/10.1111/j.1474-919X.1968.tb00062.x',
    'P113329':AUK+'51/iss2/7/', 'P122854':AUK+'56/iss2/6/',
    'P28271':AUK+'40/iss1/4/', 'P94237':AUK+'57/iss3/7/', 'P96399':AUK+'48/iss3/5/',
    'P122627':'https://doi.org/10.1007/978-94-011-5016-3',
    'P131840':'https://academic.oup.com/condor/article-abstract/50/3/131/5252656',
    'P134231':'https://repository.lsu.edu/opmns/vol1/iss26/1/',
    'P37409':'https://repository.si.edu/handle/10088/14359',
    'P35271':'https://revistas.unicauca.edu.co/index.php/novedades/article/view/2675',
    'P39646':'https://biostor.org/reference/238066',
    'P140201':'https://academic.oup.com/condor/article-abstract/69/1/78/5229100',
    'P36914':'https://hdl.handle.net/2246/1388',
    'P22963':'https://doi.org/10.1080/00222933908527006',
    'P41960':'https://upload.wikimedia.org/wikipedia/commons/2/20/Proceedings_of_the_Biological_Society_of_Washington_%28IA_proceedingsofbi441931biol%29.pdf#page=65',
    'P50668':'https://upload.wikimedia.org/wikipedia/commons/9/9c/Proceedings_of_the_Biological_Society_of_Washington_%28IA_proceedings6061194748biol%29.pdf#page=77',
    'P120247':'https://upload.wikimedia.org/wikipedia/commons/9/9a/Proceedings_of_the_Biological_Society_of_Washington_%28IA_proceedingsofbio67biol%29.pdf#page=105',
    'S16531':'https://doi.org/10.1111/j.1474-919X.1916.tb07952.x',
})
VOLUMES={
    'P118425':BHL+'item/122683', # J. Washington Academy of Sciences 33
    'P121558':BHL+'item/216727', # Annals of the Carnegie Museum 28
    'P26812':'https://www.washacadsci.org/Journal/journalscans/V.40-n.7.pdf',
    'P50887':BHL+'item/110822', # Proc. Biol. Soc. Wash. 63
    'P51396':BHL+'item/22866#page/208/mode/1up', # Todd 1921, p. 176 in the same paper
}
BOOKS={k:'https://search.worldcat.org/search?q=bn%3A'+isbn for k,isbn in
       [('P101836','9780961740207'),('P28458','9780961740214'),('P13557','9780961740214')]}

def parse(t):
    m=re.match(r'(\S+) of (.+?), (.*?(\d{4}))\. (.*)',t)
    if not m:return None
    tag,orig,by,year,title=m.groups()
    name=re.split(r'\. |\*|\(communicated',title)[0].strip().lower()
    return orig,year,(by.split(',')[0],year,name)

def descriptions(ck,notes):
    records={k:v for k,t in notes.items() if (v:=parse(t))}
    work={}
    found={}
    for cat,(orig,year,key) in records.items():
        # Two AviList ranks can cite the same original name. Keep one descriptive source.
        name=ck.protonym(orig)
        if name:
            row=ck.av[name]
            if year in row[5] or cat in ('P25254','P16981'):
                link=row[24] if row[24].startswith(('http://','https://')) else ''
                found[cat]=(name,link)
                if link and notes[cat].startswith('Holotype of '):work.setdefault(key,(link,'Same paper',cat))
    for links,label in [(PAPERS,'Publication'),(VOLUMES,'Journal volume or issue'),(BOOKS,'Library lookup by ISBN')]:
        for cat,link in links.items():
            work[records[cat][2]]=(link,label,'')
    result={}
    for cat,(orig,year,key) in records.items():
        name,direct=found.get(cat,('',''))
        url,kind,source=work.get(key,('','',''))
        if direct and cat not in ('P140476','P140191'):url,kind,source=direct,'AviList original description',''
        if url:
            result[cat]=[orig,url,kind,name,source]
    holos={k for k,t in notes.items() if t.startswith('Holotype of ')}
    assert len(holos)==520 and not holos-result.keys(), sorted(holos-result.keys())
    return result
