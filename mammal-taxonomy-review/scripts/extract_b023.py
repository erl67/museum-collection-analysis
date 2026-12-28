"""Verify the cast comparisons against local copies of public catalogues and scans."""
import csv
import io
import json
import re
import sys
import zipfile
from research_b009 import DB, ROOT, digest, require
from research_b010 import raw, ZIP, ZIP_HASH
from research_b015 import readonly

BASE=ROOT/'research/B023'
CACHE=ROOT/'.work/B023'
PLATE=BASE/'leidy-1869-plate-xiii.webp'
EXTRACT=BASE/'extract.json'
URLS={
    'laus.json':'https://api.gbif.org/v1/occurrence/search?locality=Lautrec&limit=300&institutionCode=UCMP',
    'ansp.json':'https://api.gbif.org/v1/occurrence/4977525185/verbatim',
    'ypm.json':'https://api.gbif.org/v1/occurrence/1039441565/verbatim',
    'wigall.json':'https://paleobiodb.org/data1.2/occs/list.json?coll_id=16642&show=full&vocab=pbdb&idtype=all',
    'pbwig.json':'https://paleobiodb.org/data1.2/occs/list.json?strat=Wiggins%20Fm&cc=US&show=full&vocab=pbdb',
    'laus.html':'laut','milette.jpg':'sud','leidy.pdf':'leidp','wang.pdf':'wang',
    'wigtax.pdf':'fris','newmex.pdf':'rep',
    **{f'berk630{n}.html':f'u{n}' for n in (22,23,25,26,27,28)}
}

def extract():
    def data(name):
        return json.loads((CACHE/name).read_text('utf8'))
    sources=json.loads((BASE/'sources.json').read_text('utf8'))
    urls={f:sources[k][1].split('#')[0] if k in sources else k for f,k in URLS.items()}
    provenance={name:[url,digest(CACHE/name)]for name,url in urls.items()}
    with readonly(DB) as db:
        rows=raw(db)
    checks=json.loads((BASE/'checks.json').read_text('utf8'))
    selected={r['oid']:k for k,r in rows.items()if k in checks or r['donor']=='U CAL: EXCH' or
              'COTTONWOOD PEAK AREA' in r['loc']}
    require(digest(ZIP)==ZIP_HASH,'Public Carnegie archive 4.5')
    events={}
    with zipfile.ZipFile(ZIP)as z,z.open('occurrence.txt')as handle:
        for r in csv.DictReader(io.TextIOWrapper(handle,encoding='utf-8-sig'),delimiter='\t',quoting=csv.QUOTE_NONE):
            if r['occurrenceID'] not in selected:continue
            key=selected[r['occurrenceID']]
            require(key not in events and rows[key]['cat']==r['catalogNumber'] and
                    rows[key]['donor']==r['recordedBy'] and rows[key]['loc']==r['verbatimLocality'],key)
            events[key]=[r[c] for c in ['occurrenceID','recordedBy','eventDate','country','otherCatalogNumbers','associatedOccurrences','associatedMedia']]
    require(len(events)==len(selected),'Archive completeness')
    records=data('laus.json')
    require(records['endOfRecords'] and records['count']==len(records['results'])==13,'Lautrec release')
    berkeley=[]
    for r in records['results']:
        if r.get('genus')!='Cebochoerus':continue
        n=r['catalogNumber']
        s=' '.join(re.sub(r'<[^>]+>',' ',(CACHE/f'berk{n}.html').read_text('latin1')).split())
        elem=r.get('preparations','')
        require(all(word in s for word in ['Specimen '+n,'Other Cat. Num '+r['otherCatalogNumbers'],
                'Element '+(elem+' ' if elem else '')+'Duplicate','Donor MNHN','Genus Cebochoerus Subgenus Species lautricense',
                'Loc ID V65556 Loc Name Lautrec']),n)
        berkeley.append([n,r['otherCatalogNumbers'],elem,r['occurrenceID'],r['key']])
    require(len(berkeley)==6,'Berkeley specimens')
    ansp,yale=[{k.split('/')[-1]:v for k,v in data(name).items()} for name in ['ansp.json','ypm.json']]
    require(ansp['catalogNumber']=='10656' and ansp['year']=='1866' and 'Hayden' in ansp['recordedBy'] and
            'mandible' in ansp['identificationRemarks']and 'Agriochoerus latifrons' in ansp['taxonRemarks'],'ANSP')
    require(yale['catalogNumber']=='YPM VPPU 011255' and yale['eventDate']=='1895' and
            'skull' in yale['occurrenceRemarks'] and 'White River' in yale['group'],'Princeton')
    wiggins=[[r['occurrence_no'],r['collection_no'],r['collection_name'],r['identified_name'],r['reference_no']]
             for r in data('pbwig.json')['records']]
    hist=[[r['occurrence_no'],r.get('reid_no',''),r['identified_name'],r['ref_author'],r['ref_pubyr'],r['reference_no']]
          for r in data('wigall.json')['records'] if r['occurrence_no']=='176308']
    import pypdfium2 as pdf
    def page(file,n):
        with pdf.PdfDocument(CACHE/file)as doc:
            return ' '.join(doc[n-1].get_textpage().get_text_bounded().split())
    require(all(x in page('wang.pdf',140) for x in ['18253','27530']) and '61039' in page('wang.pdf',141),'Skull comparisons')
    require(all(x in page('wigtax.pdf',4) for x in ['12566','12.4','9.4']),'Molar measurements')
    require('N.P. 10' in (CACHE/'laus.html').read_text('latin1'),'Paris number')
    return dict(archive=ZIP_HASH,files=provenance,events=events,berkeley=sorted(berkeley),
                wiggins=sorted(wiggins),history=hist)

if __name__=='__main__':
    require(sys.argv[1:]in (['freeze'],['check']),'Use freeze once, then check')
    frozen=extract()
    if sys.argv[1]=='freeze':
        import pypdfium2 as pdf
        require(not EXTRACT.exists() and not PLATE.exists(),'Preserve frozen observations')
        with pdf.PdfDocument(CACHE/'leidy.pdf')as doc:
            # Printed sideways in the bound volume. Keep the entire public-domain page.
            image=doc[502].render(scale=1.8,rotation=90).to_pil()
            image.save(PLATE,'WEBP',quality=86,method=6)
            print(image.size)
        EXTRACT.write_text(json.dumps(frozen,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    require(json.loads(EXTRACT.read_text('utf8'))==frozen,'Source snapshot')
    print(len(frozen['events']),len(frozen['files']),digest(PLATE))
