"""Build one read-only, offline HTML file. No network, credentials or hosting steps."""
import base64,gzip,json,re,sys
from collections import Counter,defaultdict
from urllib.parse import unquote
from catalogue import ROOT,ATLAS,SITE,WORK,ORNIS,clean,digest,load,man,obj,ornis,projects
from names import Checklist,binom,short,proposed_levels
from descriptions import descriptions
from evidence import Evidence,url
from reconcile import review,CHECKS,RANGES
from research import Research,RULES
from subspecies import SUBSPECIES
from largest import LARGEST
from priority import PRIORITY,FOLLOWUP,QUEUE,RANKED481,NAMED481
from skins import SKINS, REVISIT, DEEP, ROUND61, ROUND49, ROUND39, ROUND35, ROUND29, ROUND27, LAKE

sys.path.insert(0, str(ROOT.parent/'review-style'))
from review_layout import taxonomy

HERE=ROOT/'scripts'
OUT=ROOT/'review/index.html'
LABELS={'eggs':'Eggs','taxidermy':'Taxidermy','types':'Types','skins':'Skins','skeletons':'Skeletons',
        'fluids':'Fluids','flatskins':'Flatskins','nests':'Nests','misc':'Misc / Other'}
DISCLAIMER='This is an unofficial, independently created and maintained website.'
def pack(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))

def validate_links(project,notes):
    byid=notes['byRecord']
    assert set(byid)<=project.keys()
    assert all(nt not in byid.get(y[0],[]) for nt,x in notes['conflicts'].items() for y in x['excluded'])
    actual={k:set() for k in ('ornis','notes','taxidermy','atlas')}
    for k in actual:
        for f in SITE.glob('sitemap-'+k+'-*'):
            s=(gzip.decompress(f.read_bytes()) if f.suffix=='.gz' else f.read_bytes()).decode()
            if k=='atlas':
                for layer,cat in re.findall(r'\?layer=(\w+)&amp;record=([^<]+)</loc>',s):
                    if layer in LABELS:actual[k].add((layer,unquote(cat)))
            else:
                actual[k].update(unquote(x.split('=')[-1]) for x in re.findall(r'<loc>[^?]+\?([^<]+)</loc>',s))
    assert actual['ornis']==project.keys()
    assert {nt for ns in byid.values() for nt in ns}<=actual['notes']&notes['cards'].keys()
    assert {cat for cat,r in project.items() if r.get('mount')}<=actual['taxidermy']
    eggs=load(SITE.parent/'local/egg-site/egg-reader/catalogue.json')
    assert {cat for cat,r in project.items() if r.get('egg')}==({k for loc in eggs['locations'] for k in loc['keys']}&project.keys())
    missing={(r['atlas'],cat) for cat,r in project.items()}-actual['atlas']
    assert not missing,(len(missing),list(missing)[:3])
    other=actual['atlas']-{(r['atlas'],cat) for cat,r in project.items()}
    assert other=={('types','E841')},other
    return {cat:layer for layer,cat in other}

def collect():
    ck=Checklist()
    ev=Evidence(ck)
    second=Research(ck,ev)
    assert all(t in ck.av for t,_ in CHECKS.values())
    for source,hints in RANGES.items():
        assert source in ck.av,source
        for _,_,_,options,_ in hints:
            assert all(x in ck.av for x in options),options
    project=projects()
    notes=obj(man['fieldNotes']['index'])
    other_layers=validate_links(project,notes)
    print('Reader links verified',flush=True)
    counts=defaultdict(Counter)
    prior=ev.prior
    groups=[]
    ranks=[]
    rows=[]
    ids=set()
    pool={'':0}
    def idx(v):return pool.setdefault(clean(v),len(pool))
    known={}
    bytype={}
    details={}
    date_notes={}
    default_records=0
    used=set()
    audit=Counter()
    reassessed=set()
    samples=[]
    for r in ornis():
        cat=r['catalogNumber']
        assert cat and cat not in ids and re.fullmatch('[A-Z]+[0-9]+',cat)
        ids.add(cat)
        p=project[cat]
        layer=p['atlas']
        assert layer in LABELS
        g=review(ck,ev,r)
        second.review(g,r,layer,counts,LABELS[layer])
        if cat=='P143125':
            assert g['t']=='Camptostoma imberbe thyellophilum' and g['status']=='Update'
            g['refs']=tuple(dict.fromkeys((*g['refs'],'camptype')))
            g['why']+=' Parkes and Phillips (1999, p. 60) name CM 143125 as holotype. The printed volume is 119. The original ORNIS entry gives 199.'
        if cat in {'P142075','P143089','P143199','P144760','P144761'}:
            ev.notes[cat]=['P143125','']
        key=pack(g)
        gi=known.setdefault(key,len(groups))
        if gi==len(groups):
            groups.append(g)
            ranks.append(proposed_levels(g,ck.av))
            used.update([g['n'],g['t'],*g['also'],*(n for d,n in g['dec'])])
        g=groups[gi]
        status=g['status']
        for book,oldname in ev.original.get(cat,[]):
            counts['compared'][book]+=1
            if cat not in prior or prior[cat][0]!=book:
                assert oldname==g['n']
                if status!='Match':
                    audit[book+' · No change to '+status]+=1
                    reassessed.add(cat)
        if cat in prior:
            book,position,old,proposed,action,*_=prior[cat]
            rec=ev.books[book]
            rec['compared']+=1
            rec['confirmedNames' if g['n']==old else 'changedNames']+=1
            if action!=status:
                audit[book+' · '+action+' to '+status]+=1
                reassessed.add(cat)
        else:position=0
        counts['status'][status]+=1
        counts['methods'][g['mode']]+=1
        counts['preparations'][LABELS[layer]]+=1
        counts['byPreparation'][LABELS[layer]+' · '+status]+=1
        if cat in other_layers:
            secondary=LABELS[other_layers[cat]]
            counts['preparations'][secondary]+=1
            counts['byPreparation'][secondary+' · '+status]+=1
        counts['flags'].update(g['flags'])
        counts['changeLevels'].update(ranks[gi])
        y=int(r['year'] or 0)
        if g['n'] in {'Unknown','No specimen'}:
            counts['hiddenByDefault'][g['n']]+=1
        else:default_records+=1
        if cat=='S2067':
            assert y==1560 and r['OtherCatalogNumbers']=='CM Anthropology 36-AL-16'
            date_notes[cat]='ORNIS records 1560 for this radius from McKees Rocks Village Site (CM Anthropology 36-AL-16). The collection date is unknown.'
            y=0
        assert y==0 or 1842<=y<=2022
        t=clean(r['typeStatus'])
        tag=short(t).strip(';')
        if t:
            if tag=='CM':tag='Other notation'
            if tag=='Possible':tag='Possible paratype'
            bytype[cat]=t
            counts['typeEntries'][tag]+=1
        if t or cat=='E841' or g.get('assessment') or g.get('queue') or g.get('followup') or g.get('priority') or g.get('large') or g.get('refinement') or g.get('skinPass') or (g.get('research') and ('Hybrid or intergrade' in g['flags'] or cat in {'P171603','P171604','P171605','A6515','P123768','P123769','P123770','P123771'})):
            details[cat]=[clean(r['occurrenceRemarks']),clean(r['RelatedCatalogedItems'])]
        if g['t']:counts['coverage']['withAviListEntry']+=1
        if g['n'] in ck.av:counts['coverage']['recordedStringInChecklist']+=1
        if g['dec']:counts['coverage']['withDecision']+=1
        if g['refs'] or any(ev.proposals[d]['cited'] for d,n in g['dec']):
            counts['coverage']['withStudy']+=1
            if status=='Update':counts['coverage']['updatesWithReference']+=1
        if not y:counts['coverage']['undated']+=1
        if cat in notes['byRecord']:counts['links']['fieldNotes']+=1
        if p.get('egg'):counts['links']['eggSlips']+=1
        if p.get('mount'):counts['links']['taxidermy']+=1
        if g['status']!='Match' and not position and g['mode']!='Placeholder':
            samples.append((g['n'],g['t'],g['status'],g['mode']))
        mask=int(bool(p.get('egg')))+2*int(bool(p.get('mount')))+4*int(cat in notes['byRecord'])
        date=' '.join(clean(x) for x in [r['day'],r['MonthCollected'] or r['month'],y or ''] if x)
        rows.append([cat,gi,y,idx(LABELS[layer]),idx(r['preparations']),idx(r['country']),idx(r['stateProvince']),
                     idx(r['county']),idx(r['locality']),idx(r['Collector']),idx(r['fieldNumber']),idx(date),
                     idx(' · '.join(filter(None,[clean(r['sex']),clean(r['lifeStage'])]))),
                     idx(r['previousIdentifications']),idx(t),mask,idx(tag),position])
    assert ids==project.keys() and len(ids)==man['count']==207377
    assert set(ev.original)<=ids and all(counts['compared'][k]==sum(v['totals'].values()) for k,v in ev.books.items())
    assert set(prior)<=ids and set(ev.only_types)<=ids and set(ev.notes)<=ids
    assert all(x['compared']==x['affected'] for x in ev.books.values())
    assert counts['typeEntries']['Holotype']==520
    series=('Holotype','Syntype','Lectotype','Paralectotype','Paratype','Paratopotype')
    total=sum(counts['typeEntries'][tag] for tag in series)
    counts['links']['ornisTypes']=total
    assert total==next(num for group,label,num in man['categories'] if group=='types')==755
    counts['links'].update(ornis=len(ids),atlas=len(ids),atlasMemberships=len(ids)+len(other_layers))
    desc=descriptions(ck,bytype)
    second.write(desc)
    counts['holotypeSources'].update(v[2] for k,v in desc.items() if bytype[k].startswith('Holotype'))
    used.update(d[3] for d in desc.values() if d[3])
    taxa={}
    for name in sorted(used|{binom(n) for n in used}):
        if name not in ck.av:continue
        ar=ck.av[name]
        taxa[name]=[ev.rows[name],ar[0],ar[1],ar[2],ar[3],ar[5],ar[7] or ck.av[binom(name)][7],ar[13],
                    ar[19],ar[25],ar[6],ar[23],url(ar[24]),ar[22],ar[10]]
    proposals={k:ev.proposals[k] for k in sorted(ev.used,key=int)}
    refids={k for v in proposals.values() for k in v['cited']}|{k for g in groups for k in g['refs']}
    refs={k:ev.refs[k] for k in sorted(refids)}
    assert all(v[1] and (not v[2] or url(v[2])) for v in refs.values())
    assert all(url(v[1]) for v in desc.values())
    assert all(v[4] in ids for v in desc.values() if v[4])
    assert all(all(code and url(link) for code,link in v['codes']+v['related']) for v in proposals.values())
    rows.sort(key=lambda row:(re.match('[A-Z]+',row[0])[0],int(re.search(r'\d+',row[0])[0])))
    (WORK/'name-audit.txt').write_text('\n'.join(f'{count}\t'+'\t'.join(s) for s,count in Counter(samples).most_common()),encoding='utf8')
    stats=dict(ranked481SHA256=digest(RANKED481),named481SHA256=digest(NAMED481),
        studiesSHA256=digest(HERE/'studies.json'),queueSHA256=digest(QUEUE),followupSHA256=digest(FOLLOWUP),prioritySHA256=digest(PRIORITY),largestSHA256=digest(LARGEST),researchSHA256=digest(RULES),subspeciesSHA256=digest(SUBSPECIES),skinsSHA256=digest(SKINS),revisitSHA256=digest(REVISIT),deepSHA256=digest(DEEP),round61SHA256=digest(ROUND61),round49SHA256=digest(ROUND49),round39SHA256=digest(ROUND39),round35SHA256=digest(ROUND35),round29SHA256=digest(ROUND29),round27SHA256=digest(ROUND27),lakeSHA256=digest(LAKE),ornisSnapshot=man['snapshot'],ornisWorkbook=man['source'],ornisSHA256=man['inputs']['workbook'],
        releaseManifest=digest(ORNIS/'catalogue.json'),aviListSHA256=digest(WORK/'AviList.xlsx'),
        aliasesSHA256=digest(ATLAS/'reference/avilist-aliases.json'),records=len(rows),
        defaultRecords=default_records,earlierUniqueRecords=len(ev.original),names=len({g['n'] for g in groups}),decisions=len(proposals),discussions=len({u for p in proposals.values() for code,u in p['codes']+p['related'] if 'github.com' in u}),
        publications=len(refs),linkedPublications=sum(bool(v[2]) for v in refs.values()),
        earlier=ev.books,reassessments=audit,reassessedRecords=len(reassessed),**counts)
    print(pack({k:stats[k] for k in ['records','names','status','methods','flags','coverage','discussions','decisions','publications','linkedPublications','holotypeSources','reassessments']}),flush=True)
    # The website may already have replaced its old worksheet landing page.
    sheetlinks={k:sorted(cat for cat,items in ev.original.items() if any(book==k for book,_ in items)) for k in ('Eggs','Fluids','Types')}
    assert len(sheetlinks['Types'])==534 and 'E841' in sheetlinks['Eggs'] and 'E841' in sheetlinks['Types']
    assert set(sheetlinks['Types'])=={r[0] for r in rows if r[3]==pool['Types']}|{'E841'}
    return dict(dateNotes=date_notes,ornisTypes=series,rows=rows,strings=list(pool),groups=groups,ranks=ranks,taxa=taxa,notes=notes['byRecord'],cards=notes['cards'],
                labels=LABELS,otherLayers=other_layers,types=desc,individual=details,typeNotes=ev.notes,decisions=proposals,
                pubs=refs,stats=stats,sheets=sheetlinks,reassessed=sorted(reassessed))

def build(cache=False):
    store=WORK/'data.json'
    if cache:
        data=load(store)
    else:
        data=collect()
        store.write_text(pack(data),encoding='utf8')
    payload=base64.b64encode(gzip.compress(store.read_bytes(),compresslevel=6,mtime=0)).decode()
    dodo=(ROOT/'favicon-options/dodo-mount.svg').read_bytes()
    # The current website importer checks this legacy filename against the favicon.
    (ROOT/'flamingo.svg').write_bytes(dodo)
    icon=base64.b64encode(dodo).decode()
    src=(HERE/'review.html').read_text(encoding='utf8').replace('%ICON%','data:image/svg+xml;base64,'+icon)
    html=taxonomy(src, 'avilist').replace('%SCRIPT%', (HERE/'review.js').read_text(encoding='utf8'))
    globe=(ATLAS/'dist/art/atlas-icon.svg').read_text(encoding='utf8').strip()
    html=html.replace('%ATLASICON%',globe).replace('%PAYLOAD%',payload)
    assert html.count(DISCLAIMER)==1 and len(payload)>1_000_000 and payload in html
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(html,encoding='utf8',newline='\n')
    stats={**data['stats'],'htmlBytes':OUT.stat().st_size,'htmlSHA256':digest(OUT)}
    (ROOT/'validation.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')
    print(f'{OUT}  {OUT.stat().st_size:,} bytes')
if __name__=='__main__':
    import sys
    build('--cached' in sys.argv)
