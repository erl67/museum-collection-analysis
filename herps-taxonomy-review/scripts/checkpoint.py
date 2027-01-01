"""Save a source and validation snapshot privately after both reader variants pass."""
import shutil
from website import *


def freeze():
    v=json.loads(VALID.read_bytes())
    test=json.loads((WORK/'hosted.json').read_bytes())
    check(test['sha256']==v['sha256']==digest(OUT) and test['tested']==digest(FILE),'Recheck both builds')
    checked=WORK/'atlas-links.json'
    routing=json.loads(checked.read_bytes())
    check(routing['tested']==test['tested'] and routing['atlas']==v['atlas_manifest']
          and routing['hosts']==test['hosts'] and {s[2] for s in routing['samples']}==set(v['layers'])
          and routing['verified']==routing['returnLinks']==len(routing['hosts'])*len(routing['samples'])
          and routing['reopened']==(6 if int(WORK.name[1:])>=29 else 4 if int(WORK.name[1:])>=28 else 3)*len(routing['hosts']),'Recheck hosted Atlas links')
    if WORK.name>='H028':
        check(['11607','786003733','other'] in routing['samples'] and len(routing['samples'])==(27 if WORK.name>='H029' else 21),'Historical designation and original Atlas layer')
    check(candidate()==FILE.read_bytes(),'Hosted copy changed')
    check(v['exact_companion_links']==len(review_matches.targets('herps_literature')&review_matches.targets(PROJECT)),'Refresh companion links')
    selection()
    folder=WORK/'verified'/v['sha256']
    material={p.name:p for p in [OUT, VALID, ROOT/'README.md',ROOT/'ATLAS_HANDOFF.md',ROOT/'baseline.json',WORK/'offline.json',WORK/'hosted.json',
               WORK/'selection.json',WORK/'assessment.sqlite',WORK/'reader.gz']}
    material['hosted.html']=FILE
    material[checked.name]=checked
    for name in ('outside.json','historical-candidates.json','historical-exclusions.json','priority-85.csv'):
        if (WORK/name).is_file():material[name]=WORK/name
    if WORK.name>='H027':
        priority,=[p.name for p in WORK.glob('priority-*.csv')]
        for name in (priority,'scope-audit.json','scope-records.csv','research-log.md','verification.json',
                     'record_checks.py','navigation.py','site-nav.cjs','compare.cjs','compare.json','ranks-offline.png',
                     'ranks-cmbirds.org.png','ranks-ericlaslo.com.png'):
            material[name]=WORK/name
        if WORK.name>='H028':
            for name in ('scope.json','evidence-audit.json','evidence_audit.py','atlas-offline.json'):
                material[name]=WORK/name
            for name in ('mobile.png','detail.png','icons.png','desktop.png'):
                material['appearance/'+name]=PRIVATE/name
            for file in WORK.glob('*.png'):
                material[file.name]=file
            for file in (WORK/'navigation').glob('*.png'):
                material['navigation/'+file.name]=file
            offline=json.loads((WORK/'atlas-offline.json').read_bytes())
            check(offline['tested']==v['sha256'] and offline['samples']==routing['samples']
                  and offline['atlas']==v['atlas_manifest'] and offline['verified']==routing['verified'],'offline Atlas')
        if WORK.name=='H029':
            check(['9510','785997724','other'] in routing['samples'] and ['S7454','786207933','other'] in routing['samples'],'receipt numbers')
            material['receipt-audit.json']=WORK/'receipt-audit.json'
            for p in PRIVATE.glob('h29*.html'):
                material['inputs/'+p.name]=p
            for name in ('sir42252.png','led1819674.jpg','marx16.txt'):
                material['inputs/'+name]=PRIVATE/name
        if WORK.name>='H030':
            check(['9510','785997724','other'] in routing['samples'],'receipt coverage')
            for p in PRIVATE.glob('h'+WORK.name[-2:]+'*.html'):
                material['inputs/'+p.name]=p
            if WORK.name=='H036':
                for file in WORK.glob('*.jpg'):
                    material['inputs/plates/'+file.name]=file
                for tool in ('first-pass-bindings.json','validation-log.txt','refs.json','unused-zenodo-candidates.txt',
                             'comparison.py','comparison.json'):
                    material['inputs/'+tool]=WORK/tool
                for tool in ('checklist-selection.json','marisora.py','amazon.py','miralles.py','printed_pages.py','voucher_check.py','voucher-audit.json'):
                    material['inputs/'+tool]=WORK/tool
                material['inputs/hed15.pdf']=PRIVATE/'hed15.pdf'
                material['inputs/h22led2450963.jpg']=PRIVATE/'h22led2450963.jpg'
            if WORK.name=='H034':
                material['inputs/wilson.py']=WORK/'wilson.py'
                for file in PRIVATE.glob("h34*.png"):
                    material["inputs/"+file.name]=file
            if WORK.name in ('H033','H034'):
                material['inputs/papers.py']=WORK/'papers.py'
                for file in WORK.glob('*.jpg'):
                    material['inputs/'+file.name]=file
            if WORK.name=='H030':
                for file in ('taylor.txt','led1814725.jpg','led1814726.jpg'):
                    material['inputs/'+file]=PRIVATE/file
        audit=json.loads((WORK/'scope-audit.json').read_bytes())
        for name,h in audit['hashes'].items():
            original={'baseline.json':ROOT/name,'checksums.json':INPUTS}.get(name,WORK/name)
            check(digest(original)==h,name)
        fetcher='H030fetch.py' if WORK.name>='H030' else WORK.name+'fetch.py'
        material['inputs/'+fetcher]=PRIVATE/fetcher
        for name,h in json.loads(INPUTS.read_bytes()).items():
            if name.startswith('h'+WORK.name[-2:]):
                check(digest(PRIVATE/name)==h,name)
                material['inputs/'+name]=PRIVATE/name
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
