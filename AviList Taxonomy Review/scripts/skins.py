"""Specimen decisions for the 465 pending non-mixed skins after the subspecies pass."""
import csv
from catalogue import ROOT, clean
from names import short

SKINS = ROOT/'scripts/skins.tsv'
REVISIT = ROOT/'scripts/revisit.tsv'
DEEP = ROOT/'scripts/deep.tsv'
DETAILS = ('verbatimElevation','fieldNotes','AgeComment','reproductiveCondition','disposition','TNumber','occurrenceRemarks')


class SkinReview:
    def __init__(self,ck,ev):
        self.ck,self.ev=ck,ev
        self.cases={}
        self.seen=set()
        with SKINS.open(encoding='utf-8-sig',newline='') as f:
            for case in csv.DictReader(f,delimiter='\t'):
                assert case['reason'] and case['catalogue'] and None not in case
                for n in [case['target'],*case['compare'].split('|')]:
                    assert not n or self.ck.av[n][1] in ('species','subspecies'),n
                assert all(ref in self.ev.refs for ref in case['papers'].split()),case
                for k in case['catalogue'].split():
                    assert k not in self.cases,k
                    self.cases[k]=case
        assert len(self.cases)==465
        # Freeze the cohort at the previous release. A later resolution must
        # never shift a rule to another skin with the same scientific name.
        self.recheck=self.read_round(REVISIT,self.cases,141)
        self.deep=self.read_round(DEEP,self.recheck,79)

    def read_round(self,path,prior,size):
        cases={}
        with path.open(encoding='utf-8-sig',newline='') as f:
            for rev in csv.DictReader(f,delimiter='\t'):
                assert None not in rev and all(v is not None for v in rev.values())
                assert rev['reason'] and rev['catalogue'] and rev['basis'] in {'Series','Population','Name mapping','Hold'}
                assert bool(rev['target'])==(rev['basis']!='Hold')
                for n in [rev['target'],*rev['compare'].split('|')]:
                    assert not n or self.ck.av[n][1] in ('species','subspecies'),n
                assert all(ref in self.ev.refs for ref in rev['papers'].split()),rev
                for k in rev['catalogue'].split():
                    assert k not in cases and prior[k]['ornis']==rev['ornis'],k
                    cases[k]=rev
        assert len(cases)==size and cases.keys()=={k for k,c in prior.items() if not c['target']}
        return cases

    def apply(self,g,r,layer,scope,counts):
        cat=r['catalogNumber']
        if scope!='Pending' or layer!='skins' or g['status']!='Review' or 'Hybrid or intergrade' in g['flags']:
            assert cat not in self.cases,cat
            return scope
        case=self.cases[cat]
        n,old,mode=g['n'],g['t'],g['mode']
        assert (n,old,mode)==(case['ornis'],case['previous'],case['method']),cat
        assert cat not in self.seen
        self.seen.add(cat)
        for cases,summary in [(self.recheck,'skinRevisit'),(self.deep,'skinDeep')]:
            if cat not in cases:break
            rev=cases[cat]
            if cases is self.recheck:
                g['initialHold']=case['reason']
                g['skinSource']=[clean(r[k]) for k in ('continent','AccessionNumber','OtherCatalogNumbers')]
                g['skinBasis']=rev['basis']
            else:
                g['deepHold']=case['reason']
                g['deepBasis']=rev['basis']
                g['deepSource']=[clean(r[k]) for k in DETAILS]
                g['need']=rev['need']
                assert bool(g['need'])==(rev['basis']=='Hold'),cat
                if g['need']:
                    assert g['need'] in ('Provenance','Population limits','Specimen comparison')
                    counts['skinNeeds'][g['need']]+=1
            counts[summary][rev['basis']]+=1
            if rev['related']:
                assert cat not in self.ev.notes and rev['related']!=cat
                self.ev.notes[cat]=[rev['related'],'']
            case={**case,**rev,'papers':case['papers']+' '+rev['papers'],
                  'compare':case['compare']+'|'+rev['compare']}
        t=case['target']
        result='Resolved' if t else 'Hold'
        counts['skinFollowup'][result]+=1
        g['research']=[result,'Review',old,mode]
        g['skinPass']=g['why']
        g['why']=case['reason']
        g['mode']='Research'
        if t:
            ar=self.ck.av[t]
            flags=[f for f in g['flags'] if f not in {'Name','Genus','Rank','Order','Family','Species limits'}]
            if t!=n:flags.append('Name')
            if short(t)!=short(n):flags.append('Genus')
            if len(t.split())!=len(n.split()):flags.append('Rank')
            if g['f']!=ar[3]:flags.append('Family')
            if g['o']!=ar[2]:flags.append('Order')
            g['flags']=flags
            g['status']='Update' if flags else 'Match'
            g['t']=t
            if not flags:assert ' '.join(filter(None,g['s']))==t
        refs=tuple(dict.fromkeys([*g['refs'],*case['papers'].split()]))
        g['also']=tuple(dict.fromkeys(a for a in [*case['compare'].split('|'),old,*g['also']] if a and a!=g['t']))
        g['dec'],g['refs']=self.ev.links(n,g['f'],g['o'],g['t'],g['also'],(),refs)
        if t:
            evidence='AviList decision' if g['dec'] else 'Study and checklist' if g['refs'] else 'Checklist entry'
            counts['researchBasis'][evidence]+=1
            counts['skinFollowupBasis'][evidence]+=1
        return result

    def write(self,path):
        assert self.seen==self.cases.keys(),self.cases.keys()-self.seen
        with path.open(encoding='utf-8-sig',newline='') as f:
            data=csv.DictReader(f)
            records=[r for r in data if r['Catalog number'] in self.seen]
        assert len(records)==len(self.seen)
        for filename,ids in [('skins.csv',self.seen),('revisit.csv',self.recheck),('deep.csv',self.deep)]:
            with (path.parent/filename).open('w',encoding='utf-8-sig',newline='') as f:
                w=csv.DictWriter(f,data.fieldnames,lineterminator='\n')
                w.writeheader()
                w.writerows(r for r in records if r['Catalog number'] in ids)
