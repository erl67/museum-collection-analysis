"""Specimen-scoped follow-up. An absent epithet alone never triggers a change."""
import csv
from catalogue import ROOT, clean
from names import short

SUBSPECIES = ROOT / 'scripts/subspecies.tsv'


class Subspecies:
    def __init__(self,ck,ev):
        self.ck,self.ev=ck,ev
        self.rules={}
        self.seen=set()
        self.former=set()
        with SUBSPECIES.open(encoding='utf-8-sig',newline='') as f:
            for case in csv.DictReader(f,delimiter='\t'):
                assert case['basis'] in {'Published population','Range and name','Earlier determination','Open'}
                assert bool(case['target'])==(case['basis']!='Open')
                for n in [case['target'],*case['compare'].split('|')]:
                    if n:assert n in ck.av and ck.av[n][1] in ('species','subspecies'),n
                assert all(key in ev.refs for key in case['papers'].split()),case
                assert case['finding']
                for cat in case['catalogue'].split():
                    assert cat not in self.rules,cat
                    self.rules[cat]=case

    def apply(self,g,r,layer,scope,counts):
        cat=r['catalogNumber']
        if scope=='Species only':
            self.former.add(cat)
            assert layer=='skins' and cat in self.rules,cat
        if cat not in self.rules:return scope
        self.seen.add(cat)
        case=self.rules[cat]
        name,previous=g['n'],g['t']
        assert (name,previous)==(case['ornis'],case['prior']),(cat,name,previous)
        assert g['status']=='Review' and scope in ('Species only','Pending'),(cat,scope)
        assert not set(g['flags'])&{'Hybrid or intergrade','Type conflict'},cat
        assert (scope=='Species only')==(case['cohort']=='698 skins'),cat
        target=case['target']
        old=g.get('research',[scope,g['status'],previous,g['mode']])
        refs=tuple(dict.fromkeys([*g['refs'],*case['papers'].split()]))
        g['refinement']=[scope,previous,g['why'],case['basis']]
        g['why']=case['finding']
        g['mode']='Research'
        out='Resolved' if target else 'Species only' if scope=='Species only' else 'Hold'
        g['research']=[out,*old[1:]]
        stats=counts['subspecies']
        stats['skins' if scope=='Species only' else 'related']+=1
        stats['skin'+out.replace(' ','') if scope=='Species only' else 'other'+out]+=1
        counts['subspeciesBasis'][case['basis']]+=1
        if scope=='Species only':
            counts['skinBasis'][case['basis']]+=1
            if not self.ck.sub.get(previous):
                assert not target and not case['compare']
                stats['monotypic']+=1
                g['monotypic']=True
        if target:
            ar=self.ck.av[target]
            assert ar[1]=='subspecies' and ar[19] and ar[13],cat
            assert case['basis']!='Earlier determination' or clean(r['previousIdentifications']),cat
            assert 'Type citation' not in g['flags']
            if scope=='Species only':
                if not target.startswith(previous+' '):
                    assert name=='Mesopicos goertae rhodeogaster' and target=='Dendropicos spodocephalus rhodeogaster'
                    assert clean(r['previousIdentifications'])=='Dendropicos goertae rhodeogaster'
            flags=[q for q in g['flags'] if q not in {'Name','Genus','Rank','Family','Order','Subspecies open','Species limits'}]
            if target!=name:flags.append('Name')
            if short(target)!=short(name):flags.append('Genus')
            if len(target.split())!=len(name.split()):flags.append('Rank')
            if g['f']!=ar[3]:flags.append('Family')
            if g['o']!=ar[2]:flags.append('Order')
            g['flags']=flags
            g['t']=target
            g['status']='Update' if flags else 'Match'
            if not flags:assert ' '.join(filter(None,g['s']))==target
        alts=[n for n in case['compare'].split('|') if n]
        g['also']=tuple(dict.fromkeys(n for n in (*alts,*g['also']) if n!=g['t']))
        g['dec'],g['refs']=self.ev.links(name,g['f'],g['o'],g['t'],g['also'],(),refs)
        if target:
            counts['researchBasis']['AviList decision' if g['dec'] else 'Study and checklist' if g['refs'] else 'Checklist entry']+=1
        return out

    def write(self,path):
        assert self.seen==self.rules.keys(),self.rules.keys()-self.seen
        assert len(self.former)==698
        with path.open(encoding='utf-8-sig',newline='') as f:
            records=[row for row in csv.DictReader(f) if row['Catalog number'] in self.seen]
        assert len(records)==len(self.seen)
        with (path.parent/'subspecies.csv').open('w',encoding='utf-8-sig',newline='') as f:
            names=['Catalog number','Preparation','Country','State or province','Locality','Collected','Previous identifications',
                   'ORNIS name','Previous comparison','Current outcome','AviList comparison','Subspecies evidence','Reason',
                   'AviList range','Other comparisons','Alternative description links','Decisions','Study links','AviList original name link','Type publication',
                   'AviList v2026 row','Taxon ID','ORNIS','Previous research result','Previous reasoning']
            w=csv.DictWriter(f,names,extrasaction='ignore',lineterminator='\n')
            w.writeheader()
            w.writerows(sorted(records,key=lambda x:(x['Catalog number'] not in self.former,x['ORNIS name'],x['Catalog number'])))
