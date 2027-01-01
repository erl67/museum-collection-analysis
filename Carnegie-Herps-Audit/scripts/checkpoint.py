"""Seal a validated register and the exact public release privately. Never replace a checkpoint."""
from website import *
import shutil,gzip
def save():
    if not __debug__:raise RuntimeError()
    c=database()
    assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
    assert not list(c.execute('pragma foreign_key_check'))
    files={'root':TARGET,'parent':TARGET}
    qa={}
    for k,f in files.items():
        stamp=json.loads((PRIVATE/(k+'-qa.json')).read_text())
        assert stamp['sha256']==sha(f)
        qa[k]=stamp
    page=build(write=False)
    validate(page,c)
    d=json.loads(page.split(MARK)[1].split('</script>',1)[0])
    assert len(d['papers'])==c.execute('select count(*) from works').fetchone()[0]
    import literature_files
    assert jd(literature_files.read_page(TARGET,NAME))==jd(d)
    maps=discovery.study_files(NAME,TARGET.read_text('utf8'),(DIST/'sitemap.xml').read_bytes())
    assert all((DIST/n).read_bytes()==v for n,v in maps.items())
    assert (PRIVATE/'selection.txt').read_text('utf8').splitlines().count(NAME)==1
    folder=PRIVATE/'checkpoints'/VERSION
    folder.mkdir(parents=True,exist_ok=False)
    for name in ('README.md','CHECKPOINT.md'):
        shutil.copyfile(HOME/name,folder/name)
    core=['works.py','decisions.py','register.py','a1.py','tighe.py','type_evidence.py','collect.py','extract.py',
          'expected.json','selection.txt','baseline.json','access.jsonl']
    for filename in core+[p.name for pattern in ('queries*.json','*03.py','refs03-*.json','*04.py','refs04-*.json','*05.py','refs05-*.json','*05.tsv','*06.py','refs06-*.json','*06.tsv','*07.py','refs07-*.json','*07.tsv','*08.py','refs08-*.json','*08.tsv','refs09-*.json','*09.py','*09.tsv','*10.py','refs10-*.json','*10.tsv','*11.py','refs11-*.json','*11.tsv','v11-check-*.png','*12.py','refs12-*.json','*12.tsv','v12-check-*.png','*13.py','refs13-*.json','*13.tsv','v13-check-*.png','*-qa.json') for p in sorted(PRIVATE.glob(pattern))]:
        shutil.copyfile(PRIVATE/filename,folder/filename)
    if VERSION=='0.13.2':
        for name in ['decisions','evidence']:
            shutil.copyfile(PRIVATE/'contributor-review-2026-12-31'/(name+'.json'),folder/(name+'-0132.json'))
    if VERSION in ('0.13.1','0.13.2'):
        shutil.copyfile(PRIVATE/'attribution-2026-12-31/decisions.json',folder/'attribution-0131.json')
    # Hash the private reference material in place. No second copy of source documents.
    inventory={p.name:sha(p) for p in sorted((PRIVATE/'sources').iterdir()) if p.is_file()}
    (folder/'sources.json').write_text(json.dumps(inventory,indent=2),encoding='utf8')
    shutil.copytree(HOME/'scripts',folder/'scripts',ignore=shutil.ignore_patterns('__pycache__'))
    components=folder/'review-style'
    components.mkdir()
    for name in ('literature_web.py','literature-web.css','literature-load.js','literature-test.cjs',
                 'check-split.cjs','base.css','literature.css','header.html','footer.html','herps_literature.css','herps.py',
                 'contribution-filters.css','contribution-filters.js','role-categories.json',
                 'review_matches.py','review_layout.py','specimen-links.js','literature-links.js','literature-years.js','study-index.js'):
        shutil.copyfile(STYLE/name,components/name)
    from review_matches import declaration
    (components/'herps_literature-partner.js').write_text(declaration(page),encoding='utf8')
    shutil.copyfile(ICON,components/'snake.svg')
    shutil.copyfile(SITE/'literature_files.py',folder/'literature_files.py')
    hosted=folder/'hosted'
    (hosted/'reader').mkdir(parents=True)
    shutil.copyfile(TARGET,hosted/'index.html')
    for file in literature_files.names(NAME):
        shutil.copyfile(TARGET.parent/'reader'/file,hosted/'reader'/file)
    for n in maps:
        shutil.copyfile(DIST/n,folder/n)
    # Immutable snapshot tables are shared. Save every mutable row for this edition.
    with gzip.open(folder/'audit.jsonl.gz','wt',encoding='utf8') as out:
        for t, in c.execute("select name from sqlite_master where type='table' and name not in ('snapshot','headers','occurrence','verbatim','records','atlas') order by name"):
            assert re.fullmatch('[a-z_]+',t)
            for row in c.execute('select * from '+t):out.write(jd([t,row])+'\n')
    manifest=dict(edition=VERSION,cutoff=DATE,search_cutoff=SEARCH_CUTOFF,checks=qa,icon=sha(ICON),atlas=sha(ATLAS/'dist/data/records.json'),
        records=len(d['ix']),totals=d['totals'],ids=sorted(p['id'] for p in d['papers']),annual=d['annual'],
        files={p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*') if p.is_file()})
    (folder/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf8')
    print('Checkpoint',VERSION,d['totals'],sha(folder/'manifest.json'))
if __name__=='__main__':save()
