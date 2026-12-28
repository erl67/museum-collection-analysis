"""Manually transcribed type evidence. An account indexed for a type is not an assignment."""
import json
from pathlib import Path
from collections import namedtuple

BASE=Path(__file__).parent
GROUPS=json.loads((BASE/'type-groups.json').read_bytes())
Entry=namedtuple('Entry','cat citations original choice author reason evidence')
def entries(volume):
    return [Entry(*s.split('|')) for s in (BASE/(volume+'.txt')).read_text(encoding='utf8').splitlines()
            if s and not s.startswith('#')]

def account(name):
    return 'rep'+name.replace(' ','')
def register(cite,volume):
    for e in entries(volume):
        name=GROUPS[e.cat][2]
        cite(account(name),'Uetz et al., eds. The Reptile Database. '+name+'.',
             'https://reptile-database.reptarium.cz/'+name.replace(' ','/'),name+', classification, synonymy and type section')

def sources(cite):
    for key,vol,author,part in [
       ('angola','negi221934','Schmidt, K. P. (1933)','Angolan reptiles collected by the Boultons'),
       ('ner','2719381939','Clay (1938)','Natrix rhombifera blanchardi'),
       ('epic','3019431947','Netting & Goin (1944)','Epicrates exsul'),
       ('hal','3319521956','Richmond (1954)','Haldea valeriae pulchra'),
       ('haas','negie3619','Haas (1961)','Reptiles from Saudi Arabia'),
       ('bar','negie10','Barbour (1916)','Reptiles of the Isle of Pines'),
       ('gr17','negie11','Griffin (1917)','South American lizards'),
       ('dix','negi521983','Dixon (1983)','Liophis andinus')]:
        cite(key,author+'. '+part+'. Annals of Carnegie Museum '+vol.lstrip('negi')[:2]+'.',
             'https://archive.org/details/annalsofcar'+vol+'carn','')
    for key,vol,year,id_ in [('p17','12D',1917,'act3868.0012.00d.umich.edu'),('p18','13D',1918,'act3868.0013.00d.umich.edu'),('p19','14',1919,'act3868.0014.001.umich.edu')]:
        cite(key,f'Taylor, E. H. ({year}). Philippine Journal of Science {vol}. Original descriptions.',
             'https://archive.org/details/'+id_,'')
    cite('snake22','Taylor, E. H. (1922). The Snakes of the Philippine Islands. Bureau of Science publication 16.',
        'https://archive.org/details/cu31924001803299','')
    cite('gall','Gallardo (1961). New toads from South America. Breviora 141.',
         'https://archive.org/details/breviora121178harv','No. 141, p. 4, Bufo quechua, type and paratypes')
    cite('will','Williams (1963). Anolis whitemani, new species from Hispaniola. Breviora 197.',
         'https://www.biodiversitylibrary.org/part/31342','No. 197, p. 2, type and paratypes, and discussion of Manneville')
    cite('barMCZ','Museum of Comparative Zoology, Harvard University. MCZbase, Herpetology R-11190.',
         'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3AR-11190','R-11190, paratype citation')
    cite('bol','Silva & Rodrigues (2008). Taxonomic revision of the Bothrops neuwiedi complex. Phyllomedusa 7, 45–90.',
         'https://doi.org/10.11606/issn.2316-9079.v7i1p45-90','p. 64, pattern E, CM 2728 and fig. 15E–F')
    cite('bur','Siler et al. (2020). Resurrection and redescription of Brachymeles burksi. Philippine Journal of Systematic Biology 14(2).',
         'https://doi.org/10.26757/pjsb2020b14005','pp. 8–9, holotype, referred specimens and fig. 4. Appendix I, material examined')
    register(cite,'H004')

def references(e,refs):
    return refs(account(GROUPS[e.cat][2]),'ipt',*filter(None,e.citations.split('/')))

def names(entries_,add,refs,NO,PRO,HOLD):
    for e in entries_:
        label,n,target,family=GROUPS[e.cat]
        if e.choice=='-':continue
        src=references(e,refs)
        why,_,alt=e.reason.partition('~')
        text,_,next_step=why.partition('^')
        goal,_,new_family=e.choice.partition('@')
        status={'=':NO,'?':HOLD}.get(goal,PRO)
        proposal=''
        changes={}
        if status==PRO:
            proposal=target if goal=='+' else goal
            old=label.lower().split()
            new=proposal.split()
            assert len(new)<=len(old),e
            for i,k in enumerate(['Genus','Species','Subspecies'][:len(old)]):
                if i>=len(new):changes[k]='No separate subspecies'
                elif old[i]!=new[i].lower():changes[k]=new[i]
            if new_family:
                assert family!=new_family
                changes['Family']=new_family
            assert changes,e
        if not next_step:
            next_step=('Confirm the type tag and the diagnosis before extending this treatment to other material.' if n==1 else
                       'This is a comparison of the recorded name. Check any associated material against the type diagnosis and individual labels.')
        add(label,n,status,text,next_step,src,e.author,proposal,changes,alt,history=e.original)

def cases(entries_,item,refs):
    for e in entries_:
        tag,sep,reason=e.evidence.partition('~')
        item(e.cat,tag if sep else 'Holotype evidence',reason if sep else tag,references(e,refs),e.original)

