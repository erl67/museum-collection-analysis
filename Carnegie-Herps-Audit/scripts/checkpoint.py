"""Seal a validated register and the exact public release privately. Never replace a checkpoint."""
from website import *
import shutil,gzip
def save():
    if not __debug__:raise RuntimeError()
    c=database()
    assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
    assert not list(c.execute('pragma foreign_key_check'))
    files={'portable':SOURCE,'root':TARGET,'parent':TARGET}
    qa={}
    for k,f in files.items():
        stamp=json.loads((PRIVATE/(k+'-qa.json')).read_text())
        assert stamp['sha256']==sha(f)
        qa[k]=stamp
    page=SOURCE.read_text('utf8')
    validate(page,c)
    d=json.loads(page.split(MARK)[1].split('</script>',1)[0])
    assert len(d['papers'])==c.execute('select count(*) from works').fetchone()[0]
    assert TARGET.read_text('utf8').split(MARK)[1].split('</script>',1)[0]==jd(d)
    assert discovery.xml([ROUTE+'?study='+p['id'] for p in d['papers']])==(DIST/MAP).read_bytes()
    assert (PRIVATE/'selection.txt').read_text('utf8').splitlines().count(NAME)==1
    folder=PRIVATE/'checkpoints'/VERSION
    folder.mkdir(parents=True,exist_ok=False)
    for filename in ['works.py','decisions.py','register.py','a1.py','tighe.py','type_evidence.py','queries.json','expected.json','selection.txt','baseline.json','access.jsonl']:
        shutil.copyfile(PRIVATE/filename,folder/filename)
    shutil.copytree(HOME/'scripts',folder/'scripts',ignore=shutil.ignore_patterns('__pycache__'))
    components=folder/'review-style'
    components.mkdir()
    for name in ('base.css','literature.css','header.html','footer.html','herps_literature.css','herps.py',
                 'review_matches.py','review_layout.py','specimen-links.js','literature-links.js'):
        shutil.copyfile(STYLE/name,components/name)
    from review_matches import declaration
    (components/'herps_literature-partner.js').write_text(declaration(page),encoding='utf8')
    shutil.copyfile(ICON,components/'snake.svg')
    shutil.copyfile(SOURCE,folder/'portable.html')
    shutil.copyfile(TARGET,folder/'hosted.html')
    # Immutable snapshot tables are shared. Save every mutable row for this edition.
    with gzip.open(folder/'audit.jsonl.gz','wt',encoding='utf8') as out:
        for t, in c.execute("select name from sqlite_master where type='table' and name not in ('snapshot','headers','occurrence','verbatim','records','atlas') order by name"):
            assert re.fullmatch('[a-z_]+',t)
            for row in c.execute('select * from '+t):out.write(jd([t,row])+'\n')
    manifest=dict(edition=VERSION,cutoff=DATE,checks=qa,icon=sha(ICON),atlas=sha(ATLAS/'dist/data/records.json'),
        records=len(d['ix']),totals=d['totals'],ids=sorted(p['id'] for p in d['papers']),annual=d['annual'],
        files={str(p.relative_to(folder)):sha(p) for p in folder.rglob('*') if p.is_file()})
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('Checkpoint',VERSION,d['totals'],sha(folder/'manifest.json'))
if __name__=='__main__':save()
