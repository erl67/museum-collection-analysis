"""Save a source and validation snapshot privately after both reader variants pass."""
import shutil
from website import *


def freeze():
    v=json.loads(VALID.read_bytes())
    test=json.loads((WORK/'hosted.json').read_bytes())
    check(test['sha256']==v['sha256']==digest(OUT) and test['tested']==digest(FILE),'Recheck both builds')
    check(candidate()==FILE.read_bytes(),'Hosted copy changed')
    check(v['exact_companion_links']==len(review_matches.targets('herps_literature')&review_matches.targets(PROJECT)),'Refresh companion links')
    selection()
    folder=WORK/'verified'/v['sha256']
    material={p.name:p for p in [OUT, VALID, ROOT/'README.md',ROOT/'baseline.json',WORK/'offline.json',WORK/'hosted.json',
               WORK/'selection.json',WORK/'assessment.sqlite',WORK/'reader.gz']}
    material['hosted.html']=FILE
    for location in [ROOT/'scripts',ROOT/'research',ROOT.parent/'review-style']:
        for p in location.iterdir():
            if p.is_file() and (location.name!='review-style' or p.name.startswith(('herps_taxonomy','herps.py','review_','base.','taxonomy','specimen-','header.','footer.','check_','check-links.cjs','test_review_matches.py'))):
                material[location.name+'/'+p.name]=p
    for name,path in material.items():
        target=folder/name
        target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():shutil.copyfile(path,target)
        check(digest(target)==digest(path),name)
    binding=review_matches.declaration(OUT.read_text(encoding='utf8'))
    (folder/'review-style/herps_taxonomy-partner.js').write_bytes(binding.encode())
    hashes={p.relative_to(folder).as_posix():digest(p) for p in folder.rglob('*') if p.is_file() and p.name!='manifest.json'}
    save(folder/'manifest.json',dict(version=ev.VERSION,date=ev.DATE,files=hashes))
    print('Checkpoint',folder,len(hashes),'files')
if __name__=='__main__':freeze()
