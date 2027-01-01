"""Reproducible, local-only discovery screen. Hits never change decisions or grades."""
import re,sqlite3,json,collections,hashlib,xml.etree.ElementTree as ET
from baseline import PRIVATE,DB,sha
from build import VERSION
def main():
    c=sqlite3.connect(DB)
    c.executescript("""
    create table if not exists corpus_files(edition,source,digest,characters,primary key(edition,source));
    create table if not exists alias_candidates(edition,g,source,token,method,primary key(edition,g,source,token,method));
    create table if not exists person_hits(edition,source,name,pattern,count,primary key(edition,source,name,pattern));
    create table if not exists coverage(edition,dimension,label,metrics,primary key(edition,dimension,label));
    """)
    names=collections.defaultdict(set)
    for person, in c.execute('select distinct name from appointments'):
        names[person].add(person.split()[-1].replace('-','[- ]'))
    for person,pattern in [('Mariana P. Marques',r'Mariann?a\s+(?:P\.?\s+)?Marques'),
      ('Jennifer A. Sheridan',r'Jen(?:nifer)?\s+(?:A\.?\s+)?Sheridan'),('Stephen P. Rogers',r'S(?:teve|tephen)?\.?\s+(?:P\.?\s+)?Rogers'),
      ('S. Rodgers',r'S\.?\s+Rodgers'),('C. J. McCoy',r'C\.?\s*J\.?\s*McCoy'),('M. Graham Netting',r'(?:M\.?\s*)?(?:G\.?|Graham)\s*Netting')]:
        names[person].add(pattern)
    key=re.compile(r'(?<![A-Za-z0-9])([A-Z]{2,9})(?:[-.:\s]+)(\d{3,7}[a-zA-Z]?)(?![a-zA-Z0-9])')
    def tokens(s):
        for m in key.finditer(s):yield m[1]+' '+m[2].upper()
    aliases=collections.defaultdict(set)
    for g,field,alt,notes in c.execute('select g,field,other,remarks from records'):
        for category,raw in [('field',field),('other',alt),('remark',notes)]:
            for token in tokens(raw):
                if token.split()[0] in {'THE','FOR','MAY','FROM','AND','APR','DEC','MAR','CM','SEP','NOV','JUN','JUL','OCT','JAN','AUG','FEB','YEAR','NOW','ABOUT','LOT','PREP','CAT','COLL'}:continue
                aliases[token].add((g,category))
    for file in sorted((PRIVATE/'sources').iterdir()):
        if not(file.suffix=='.txt' or file.match('PMC*.xml') or file.name=='v13-ustus.xml' or (file.suffix=='.json' and file.with_suffix('.xlsx').is_file())):continue
        text=file.read_text('utf8')
        if file.suffix=='.xml':text=' '.join(ET.fromstring(text).itertext())
        if file.suffix=='.json':text=' '.join(' '.join(row[2:]) for row in json.loads(text))
        text=' '.join(text.split())
        c.execute('insert or replace into corpus_files values(?,?,?,?)',(VERSION,file.name,sha(file),len(text)))
        for person,patterns in names.items():
            for pattern in patterns:
                count=len(re.findall(r'\b'+pattern+r'\b',text,re.I))
                c.execute('insert or replace into person_hits values(?,?,?,?,?)',(VERSION,file.name,person,pattern,count))
        for token in set(tokens(text))&aliases.keys():
            for g,category in aliases[token]:
                c.execute('insert or ignore into alias_candidates values(?,?,?,?,?)',(VERSION,g,file.name,token,category))
    def store(dim,label,metrics):
        c.execute('insert or replace into coverage values(?,?,?,?)',(VERSION,dim,label,json.dumps(metrics,ensure_ascii=False)))
    for group in ['cl','kind','taxon','family']:
        for row in c.execute(f'''select r.{group},count(*),sum(s.token_hits>0),sum(s.adjudications>0),sum(s.confirmed>0),sum(s.open>0)
          from records r join screening s using(g) group by r.{group}'''):
            store(group,row[0],dict(zip(['screened','direct_token_hit','individual_evidence','confirmed_use','open'],row[1:])))
    for y,w,r,l,q in c.execute('select * from yearly'):
        queue=c.execute('select count(*) from gbif_raw where year=?',(y,)).fetchone()[0]
        store('year',y,dict(reviewed=w,records=r,uses=l,displayed_leads=q,gbif_queue=queue,
             years_complete=False,work_ids=[row[0] for row in c.execute('select id from works where year=? order by id',(y,))]))
    for person, in c.execute('select name from appointments union select name from roles'):
        refs=[list(r) for r in c.execute('select work,role,locator from roles where name=? order by work',(person,))]
        count=c.execute('select count(distinct source) from person_hits where count>0 and name=? and edition=?',(person,VERSION)).fetchone()[0]
        store('person',person,dict(roles=refs,roster_search=person in names,possible_sources=count))
    for filename,status,url in c.execute('select name,status,url from sources order by stamp'):
        store('source',filename,dict(status=status,url=url,possible_cm_tokens=c.execute('select count(*) from token_hits where source=?',(filename,)).fetchone()[0]))
    for source,token,reason in [
        ('PMC10769094.xml','SVL 520, SVL 580','Body lengths cannot establish a record match.'),
        ('PMC4662599.xml','USNM 142163','Mammal record conflicts with the amphibian field number.'),
        ('PMC5666248.xml','CG 1988','Fossil comparison. The two Carnegie records share a field number for different preparations.'),
        ('PMC7180167.xml','IN 1960','Date phrase.'),
        ('rota.txt','SVL 1100','Body length.'),
        ('tighe.txt','USNM 142229','Published caecilian or salamander series conflicts with the frog field number.')]:
        c.execute('insert or replace into exclusions values(?,?,?)',(source,token,reason))
    c.commit()
    for label,query in [('files','select count(*) from corpus_files'),('possible independent aliases','select count(*),count(distinct g) from alias_candidates'),
        ('coverage','select dimension,count(*) from coverage group by dimension')]:
        print(label,list(c.execute(query+' where edition=?' if 'group by' not in query else query.replace(' group by',' where edition=? group by'),(VERSION,))))
    print('Non-adjudicated alias candidates',list(c.execute("""select source,token,method,count(*) from alias_candidates
       where edition=? and g not in (select g from evidence) group by source,token,method order by source,token limit 14""",(VERSION,))))
if __name__=='__main__':main()
