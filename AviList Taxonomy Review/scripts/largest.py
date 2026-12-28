"""The ten most numerous Review comparisons, plus selected related series.

Each decision applies only to the enumerated ORNIS numbers. A changed source
record or egg-slip revision requires checking the evidence before rebuilding.
"""
import csv
import hashlib
import json
from collections import Counter
from catalogue import ROOT, SITE, load, clean
from names import short

LARGEST=ROOT/'scripts/largest.tsv'


class Largest:
    def __init__(self,ck,ev):
        self.ck,self.ev=ck,ev
        self.cases={}
        self.source={}
        self.trail={}
        self.sizes={}
        with LARGEST.open(encoding='utf8',newline='') as f:
            self.rules=list(csv.DictReader(f,delimiter='\t'))
        for case in self.rules:
            rank=int(case['group'])
            assert self.sizes.setdefault(rank,int(case['size']))==int(case['size'])
            assert case['basis'] in ('Population','Name mapping','Egg slip','Checklist rank','Hold')
            assert bool(case['target'])==(case['basis']!='Hold')
            assert not case['target'] or case['target'] in ck.av
            assert case['reason'] and set(case['studies'].split())<=ev.refs.keys()
            for cat in case['numbers'].split():
                assert cat not in self.cases
                self.cases[cat]=case
        assert len(self.cases)==605 and len(self.sizes)==29 and set(range(1,11))<=self.sizes.keys()
        assert Counter(int(v['group']) for v in self.cases.values())==self.sizes

    def apply(self,g,r,scope,counts):
        cat=r['catalogNumber']
        if cat not in self.cases:return scope
        case=self.cases[cat]
        assert cat not in self.source
        assert g['status']=='Review' and g['n']==case['recorded'],cat
        if r['typeStatus']:
            assert case['basis']=='Hold' and r['typeStatus'].startswith('Topotype of Pipra chloromelaena'),cat
        self.source[cat]=r
        basis=case['basis']
        target=case['target']
        previous=g.get('research',[scope,g['status'],g['t'],g['mode']])
        assert previous[0]==scope and not g.get('skinPass')
        trail=[int(case['group']),int(case['size']),basis,scope,g['t'],g['why']]
        self.trail[cat]=g['large']=trail
        counts['largeBasis'][basis]+=1
        counts['largeReview']['examined']+=1
        if trail[0]<=10:counts['largeReview']['topTen']+=1
        counts['largeReview']['placed' if target else 'held']+=1
        if case['slip_digest']:
            assert cat.startswith('E')
            counts['largeReview']['slips']+=1
        g['why']=case['reason']
        if target:
            assert not {'Hybrid or intergrade','Type conflict','Type citation'}&set(g['flags'])
            ar=self.ck.av[target]
            assert ar[1] in ('species','subspecies') and ar[19]
            flags=[]
            if g['n']!=target:flags.append('Name')
            if short(target)!=short(g['n']):flags.append('Genus')
            if len(g['n'].split())!=len(target.split()):flags.append('Rank')
            if g['f']!=ar[3]:flags.append('Family')
            if g['o']!=ar[2]:flags.append('Order')
            if 'Structured fields' in g['flags']:flags.append('Structured fields')
            if not flags:assert ' '.join(filter(None,g['s']))==target
            g['t']=target
            g['status']='Update' if flags else 'Match'
            g['flags']=flags
            g['also']=tuple(n for n in g['also'] if n!=target)
            if scope=='Species only':
                assert g['refinement'][3]=='Open'
                stats=counts['subspecies']
                stats['skinSpeciesonly']-=1
                if g.get('monotypic'):
                    assert basis=='Checklist rank' and not self.ck.sub.get(target)
                    assert target==trail[4]=='Geothlypis velata' and g['s'][2]=='ssp. nov.'
                    stats['skinMonotypicResolved']+=1
                else:
                    assert ar[1]=='subspecies' and target.startswith(trail[4]+' ')
                    stats['skinResolved']+=1
                g['refinement']=[*g['refinement'][:3],basis]
                for label in ('subspeciesBasis','skinBasis'):
                    counts[label]['Open']-=1
                    counts[label][basis]+=1
        elif cat=='E9774':
            g['also']=('Ortalis guttata','Ortalis canicollis')
        if 'Hybrid or intergrade' not in g['flags']:g['mode']='Research'
        result='Resolved' if target else 'Species only' if scope=='Species only' else 'Hold'
        g['research']=[result,*previous[1:]]
        refs=tuple(dict.fromkeys((*g['refs'],*case['studies'].split())))
        g['dec'],g['refs']=self.ev.links(g['n'],g['f'],g['o'],g['t'],g['also'],(),refs)
        if target:
            assert g['refs'] or g['dec']
            counts['researchBasis']['AviList decision' if g['dec'] else 'Study and checklist']+=1
        counts['largeReview'][g['status']]+=1
        return result

    def write(self,ledger):
        assert self.source.keys()==self.cases.keys()
        base=SITE.parent/'local/egg-site/egg-reader'
        loc={cat:l['data'] for l in load(base/'catalogue.json')['locations'] for cat in l['keys']}
        scans={}
        for case in self.rules:
            cats=case['numbers'].split()
            frozen=json.dumps([self.source[c] for c in cats],sort_keys=True,ensure_ascii=False).encode()
            assert hashlib.sha256(frozen).hexdigest()==case['ornis_digest'],cats[:2]
            if not case['slip_digest']:continue
            for cat in cats:
                h=loc[cat]
                cards=load(base/'data'/h[:2]/(h+'.json'))[cat]['cards']
                scans[cat]=[s['revision'] for card in cards for s in card['scans']]
            signature=''.join(h for cat in cats for h in scans[cat])
            assert hashlib.sha256(signature.encode()).hexdigest()==case['slip_digest'],cats
        assert len(scans)==44 and sum(map(len,scans.values()))==59
        with ledger.open(encoding='utf-8-sig',newline='') as f:
            rows={v['Catalog number']:v for v in csv.DictReader(f) if v['Catalog number'] in self.cases}
        assert rows.keys()==self.cases.keys()
        with (ledger.parent/'largest.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            cols=['Catalog number','Preparation','Country','State or province','Locality','Collected',
                  'ORNIS name','Previous identifications','Current outcome','AviList comparison',
                  'Proposed change levels','Reason','Decisions','Study links','AviList v2026 row','Taxon ID','ORNIS']
            w.writerow(['Starting group','Starting size','Evidence','Prior result','Prior comparison','Prior reasoning',
                        *cols,'Egg slip','Scan revisions','Catalogue notes','Reproductive condition','Age'])
            for cat in sorted(rows,key=lambda c:(self.trail[c][0],c[0],int(c[1:]))):
                src=self.source[cat]
                w.writerow([*self.trail[cat],*[rows[cat][k] for k in cols],
                            'https://cmbirds.org/egg-reader/?e='+cat if cat in scans else '',
                            ' | '.join(scans.get(cat,[])),*[clean(src[k]) for k in
                            ('occurrenceRemarks','reproductiveCondition','lifeStage')]])
