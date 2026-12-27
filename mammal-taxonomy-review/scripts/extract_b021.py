"""Freeze selected reference fields and relationship checks. Never fetch during a build."""
import json
import sys
import zipfile
from research_b009 import DB, ROOT, digest, require
from research_b010 import ZIP, raw
from research_b015 import readonly
import research_b020 as prior
import publisher_history_b018 as history

BASE = ROOT/'research/B021'
INPUT = BASE/'extract.json'
CACHE = ROOT/'.work/B021'
URLS = {
    "camsites.json": "https://paleobiodb.org/data1.2/occs/list.json?ref_id=96578&show=full&vocab=pbdb",
    "camelstates.json": "https://paleobiodb.org/data1.2/occs/list.json?base_name=Procamelus&cc=US&state=Nebraska&show=full&vocab=pbdb&limit=5000",
    "verd.json": "https://paleobiodb.org/data1.2/occs/list.json?coll_id=18443&show=full&vocab=pbdb",
    "sutton.json": "https://paleobiodb.org/data1.2/occs/list.json?base_name=Rodentia&interval=Oligocene&cc=US&state=Colorado&show=full&vocab=pbdb&limit=5000",
    "castor.json": "https://paleobiodb.org/data1.2/occs/list.json?base_name=Eucastor&cc=US&show=full&vocab=pbdb&limit=5000"
}
OCC = ('occurrence_no reid_no collection_no collection_name county state early_interval late_interval '
       'member identified_name accepted_name difference family ref_author ref_pubyr reference_no').split()
EMPTY = ('individualCount organismQuantity associatedOccurrences associatedOrganisms organismID materialSampleID '
         'eventID associatedMedia otherCatalogNumbers fieldNotes eventRemarks').split()

def publication():
    require(digest(ZIP)==history.snapshot()['versions']['4.5']['sha256'],'Museum archive')
    with readonly(DB) as db:
        rows=raw(db)
    active=prior.by_specimen()
    expected={rows[s]['oid']:s for s in active}
    aliases={}
    with zipfile.ZipFile(ZIP) as z:
        def records(name):
            with z.open(name+'.txt') as f:
                fields=f.readline().decode('utf-8-sig').strip().split('\t')
                for line in f:
                    yield dict(zip(fields,line.decode().rstrip('\r\n').split('\t')))
        pairs=[r for r in records('resourcerelationship') if
               r['resourceID'] in expected or r['relatedResourceID'] in expected]
        require(len(pairs)==20 and all(r['relationshipOfResource']=='sameAs' for r in pairs),'Check relationships')
        for r in pairs:
            a,b=r['resourceID'],r['relatedResourceID']
            if b in expected:
                require(a not in expected and any(x['resourceID']==b and x['relatedResourceID']==a for x in pairs),b)
                aliases[a]=expected[b]
        require(len(aliases)==10 and set(aliases.values())==active.keys(),'Aliases')
        seen={}
        for r in records('occurrence'):
            if r['occurrenceID'] not in expected: continue
            k=expected[r['occurrenceID']]
            require(k not in seen and r['catalogNumber']==rows[k]['cat'] and not any(r[i] for i in EMPTY),k)
            seen[k]=r['eventDate']
    require(seen.keys()==active.keys(),'Museum coverage')
    return dict(archive_sha256=digest(ZIP),empty_fields=EMPTY,aliases=aliases,events=seen)

def extract():
    out=dict(publication=publication(),queries={})
    for name,url in URLS.items():
        p=CACHE/name
        doc=json.loads(p.read_text('utf8'))
        require(not doc.get('warnings') and not doc.get('errors'),name)
        pool=doc['records']
        if name in ('camelstates.json','castor.json'):
            require(all(r['state']=='Nebraska' if name=='camelstates.json' else r['cc']=='US' for r in pool),name)
            rows=[r for r in pool if r.get('county')=='Knox' and r.get('state')=='Nebraska']
        elif name=='sutton.json':
            require(all(r['state']=='Colorado' and r['cc']=='US' for r in pool),name)
            rows=[r for r in pool if r.get('family')=='Cricetidae']
        elif name=='verd.json':
            require(all(r['collection_no']=='18443' for r in pool),name)
            rows=[r for r in pool if r['occurrence_no'] in ('187278','187295')]
        else:
            require(all(r['reference_no']=='96578' for r in pool),name)
            rows=[r for r in pool if r['identified_name'].startswith('Procamelus ')]
            note=next(r['taxonomy_comments']for r in rows if r['occurrence_no']=='2081405')
            require('Skinner and Johnson 1984' in note and 'Crookston Bridge' in note and
                    'Woodburne 1996a' in note and 'Wang et al. 1999' in note,'Sawyer note')
            out['sawyer']='The database assigns Devil’s Gulch. Its note associates that placement with Woodburne (1996) and Wang et al. (1999) and reports a different placement high in Crookston Bridge by Skinner and Johnson (1984).'
        out['queries'][name[:-5]]=dict(url=url,sha256=digest(p),returned=len(pool),
            rows=[{field:r.get(field,'')for field in OCC}for r in rows])
    return out

PLATE=BASE/'matthew-1924-page-97.webp'

def render_plate():
    """Render the complete published page from the same scanned edition as the link."""
    import pypdfium2
    pdf=CACHE/'matthew.pdf'
    require(digest(pdf)=='935b1a46135119eda3f116dbe78b899ff8ca19bd7cc4fce8270d05e3bf084ec7','Check scan edition')
    require(not PLATE.exists(),'Preserve verified print page')
    with pypdfium2.PdfDocument(pdf)as doc:
        require(len(doc)==152,'Page offset')
        doc[38].render(scale=2.5).to_pil().save(PLATE,'WEBP',quality=84,method=6)
    print(PLATE,digest(PLATE))

if __name__=='__main__':
    if sys.argv[1:]==['plate']:
        render_plate()
        sys.exit(0)
    require(sys.argv[1:] in (['build'],['check']),'Use build or check')
    value=extract()
    if sys.argv[1]=='build':
        BASE.mkdir(exist_ok=True)
        require(not INPUT.exists(),'Protect snapshot')
        INPUT.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8',newline='\n')
    require(json.loads(INPUT.read_text('utf8'))==value,'Changed extract')
    print({k:(v['returned'],len(v['rows']))for k,v in value['queries'].items()})
