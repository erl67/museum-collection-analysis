"""Number-bounded rechecks of ranked non-hybrid comparisons in Review."""
import csv
import hashlib
import json
from collections import Counter
from catalogue import ROOT, SITE, load, clean
from names import short

PRIORITY=ROOT/'scripts/priority.tsv'


FOLLOWUP=ROOT/'scripts/followup.tsv'
QUEUE=ROOT/'scripts/queue.tsv'
RANKED481=ROOT/'scripts/ranked481.tsv'
NAMED481=ROOT/'scripts/named481.tsv'
LEVELS=('Order','Family','Genus','Species','Subspecies')


def assessment(ck,ev,g,rule):
    # The historical comparison may go deeper than the support for a specimen.
    # Check each retained level against all viable alternatives on holds.
    depth=int(rule['supported'])
    assert 2<=depth<=5 and (depth==5)==bool(rule['target'])
    names=[n for n in (g['t'],*g['also']) if n] if depth<5 else [g['t']]
    if not names:
        assert g['status']=='Unresolved' and g['n']=='Xiphorhynchus sp.'
        names=[g['s'][0]]
    def path(n):
        r=ck.av[n]
        sp=' '.join(n.split()[:2])
        if r[1]=='genus':return [r[2],r[3],n,'','']
        assert r[1] in ('species','subspecies') and r[19]
        return [r[2],r[3],short(n),sp,n if r[1]=='subspecies' else
                'Monotypic' if not ck.sub[sp] else 'Not proposed']
    values=path(names[0])[:depth]
    assert all(values) and all(path(n)[:depth]==values for n in names),names
    key=values[-1] if depth<5 else g['t']
    assert ck.av[key][1]==LEVELS[depth-1].lower() or depth==5
    g['assessment']=values+['Open']*(5-depth)
    g['assessmentRow']=[ev.rows[key],key,ck.av[key][19]]
    return [level for level,x in zip(LEVELS,g['assessment']) if x not in ('Open','Not proposed')]



class Priority:
    def __init__(self,ck,ev,path=PRIORITY):
        self.stage=path.stem
        self.ck,self.ev=ck,ev
        self.cases={}
        self.source={}
        self.trail={}
        self.results={}
        sizes={}
        with path.open(encoding='utf8',newline='') as f:
            self.rules=list(csv.DictReader(f,delimiter='\t'))
        for rule in self.rules:
            rank=int(rule['group'])
            assert sizes.setdefault(rank,int(rule['size']))==int(rule['size'])
            assert rule['basis'] in ('Population','Series','Name mapping','Egg slip','Published number','Song','Linked preparation','Slip transcription','Hold')
            assert (rule['basis']=='Hold')==(not rule['target'])
            assert not rule['target'] or rule['target'] in ck.av
            assert rule['reason'] and set(rule['studies'].split())<=ev.refs.keys()
            for cat in rule['numbers'].split():
                assert cat not in self.cases
                self.cases[cat]=rule
        assert Counter(int(v['group']) for v in self.cases.values())==sizes
        total,groups,largest={PRIORITY:(554,61,36),FOLLOWUP:(401,95,25),QUEUE:(339,69,25),
                              RANKED481:(325,61,33),NAMED481:(6,1,0)}[path]
        assert len(self.cases)==total and len(sizes)==groups and set(range(1,largest+1))<=sizes.keys()

    def apply(self,g,r,scope,counts):
        cat=r['catalogNumber']
        if cat not in self.cases:return scope
        rule=self.cases[cat]
        assert cat not in self.source and not r['typeStatus'] and 'skinPass' not in g,cat
        named=self.stage=='named481'
        assert g['status']==('Unresolved' if named else 'Review') and g['n']==rule['recorded'],cat
        if named:
            assert g['n']=='Xiphorhynchus sp.' and scope=='Pending' and not g['t'] and not rule['target']
        assert not g.get('queue') or g['queue'][2]=='Hold'
        assert not {'Hybrid or intergrade','Type conflict','Type citation'}&set(g['flags'])
        assert not g.get('large') or g['large'][2]=='Hold'
        assert not g.get('priority') or g['priority'][2]=='Hold'
        assert not g.get('followup') or g['followup'][2]=='Hold'
        self.source[cat]=r
        basis,target=rule['basis'],rule['target']
        old=g.get('research',[scope,g['status'],g['t'],g['mode']])
        assert old[0]==scope and scope in ('Pending','Hold','Species only')
        self.trail[cat]=g[self.stage]=[int(rule['group']),int(rule['size']),basis,scope,g['t'],g['why']]
        counts[self.stage+'Basis'][basis]+=1
        stats=counts[self.stage+'Review']
        stats['examined']+=1
        stats['placed' if target else 'held']+=1
        if rule['slip_digest']:stats['slips']+=1
        if 'supported' in rule:
            self.results[cat]=g
            g['prior481']=[g['status'],g['mode'],g['refs'],g['dec'],g['also'],g['flags']]
            more=tuple(filter(None,rule['alternatives'].split('|')))
            assert all(n in self.ck.av for n in more)
            g['also']=tuple(dict.fromkeys((*g['also'],*more)))
        g['why']=rule['reason']
        if target:
            ar=self.ck.av[target]
            assert ar[1] in ('species','subspecies') and ar[19]
            if scope=='Species only':
                assert g['refinement'][3]=='Open' and not g.get('monotypic')
                assert ar[1]=='subspecies' and target.startswith(g['t']+' ')
                g['refinement']=[*g['refinement'][:3],basis]
                counts['subspecies']['skinSpeciesonly']-=1
                counts['subspecies']['skinResolved']+=1
                for key in ('subspeciesBasis','skinBasis'):
                    counts[key]['Open']-=1
                    counts[key][basis]+=1
            flags=['Source disagreement'] if 'Source disagreement' in g['flags'] else []
            if g['n']!=target:flags.append('Name')
            if short(target)!=short(g['n']):flags.append('Genus')
            if len(g['n'].split())!=len(target.split()):flags.append('Rank')
            if g['f']!=ar[3]:flags.append('Family')
            if g['o']!=ar[2]:flags.append('Order')
            if 'Structured fields' in g['flags']:flags.append('Structured fields')
            assert flags or ' '.join(filter(None,g['s']))==target
            g.update(t=target,status='Update' if flags else 'Match',flags=flags,
                     also=tuple(n for n in g['also'] if n!=target))
        elif cat in ('E6285','E6286'):
            g['also']=('Larus glaucoides kumlieni',)
        g['mode']='Research'
        result='Resolved' if target else 'Species only' if scope=='Species only' else 'Hold'
        g['research']=[result,*old[1:]]
        refs=tuple(dict.fromkeys((*g['refs'],*rule['studies'].split())))
        g['dec'],g['refs']=self.ev.links(g['n'],g['f'],g['o'],g['t'],g['also'],(),refs)
        if 'supported' in rule:
            assert set(g['prior481'][2])<=set(g['refs'])
            assert {i for i,n in g['prior481'][3]}<={i for i,n in g['dec']}
            counts[self.stage+'Ranks'].update(assessment(self.ck,self.ev,g,rule))
        if target:
            assert g['dec'] or g['refs']
            counts['researchBasis']['AviList decision' if g['dec'] else 'Study and checklist']+=1
        stats[g['status']]+=1
        return result

    def write(self,ledger,safe):
        assert self.cases.keys()==self.source.keys()
        base=SITE.parent/'local/egg-site/egg-reader'
        loc={}
        if any(rule['slip_digest'] for rule in self.rules):
            loc={cat:l['data'] for l in load(base/'catalogue.json')['locations'] for cat in l['keys']}
        scans={}
        for rule in self.rules:
            cats=rule['numbers'].split()
            frozen=json.dumps([self.source[c] for c in cats],sort_keys=True,ensure_ascii=False).encode()
            assert hashlib.sha256(frozen).hexdigest()==rule['ornis_digest'],cats[:2]
            if not rule['slip_digest']:continue
            for cat in cats:
                h=loc[cat]
                cards=load(base/'data'/h[:2]/(h+'.json'))[cat]['cards']
                scans[cat]=[s['revision'] for card in cards for s in card['scans']]
            signature=''.join(h for c in cats for h in scans[c])
            assert hashlib.sha256(signature.encode()).hexdigest()==rule['slip_digest'],cats
        assert (len(scans),sum(map(len,scans.values())))=={'priority':(18,19),'followup':(0,0),'queue':(25,36),'ranked481':(0,0),'named481':(0,0)}[self.stage]
        with ledger.open(encoding='utf-8-sig',newline='') as f:
            rows={v['Catalog number']:v for v in csv.DictReader(f) if v['Catalog number'] in self.cases}
        assert rows.keys()==self.cases.keys()
        with (ledger.parent/(self.stage+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            cols=['Catalog number','Preparation','Country','State or province','Locality','Collected',
                  'ORNIS name','Previous identifications','Current outcome','AviList comparison',
                  'Proposed change levels','Reason','Decisions','Study links','AviList v2026 row','Taxon ID','ORNIS']
            more={'Island':'island','Field notes':'fieldNotes','Disposition':'disposition'} if self.stage!='priority' else {}
            ranks=self.stage in ('ranked481','named481')
            prior=['Prior outcome','Prior method','Prior sources','Prior decisions','Prior alternatives','Prior flags']
            w.writerow(['Starting group','Starting size','Evidence','Prior result','Prior comparison','Prior reasoning',
                        *cols,'Egg slip','Scan revisions','Catalogue notes','Reproductive condition','Age',
                        'Collector','Field number','T number','Other numbers',*more,
                        *([*LEVELS,'Support row','Support name','Support ID',*prior] if ranks else [])])
            for cat in sorted(rows,key=lambda c:(self.trail[c][0],c[0],int(c[1:]))):
                src=self.source[cat]
                extra=[]
                if ranks:
                    g=self.results[cat]
                    extra=[*g['assessment'],*g['assessmentRow'],*g['prior481'][:2],
                           *[json.dumps(x,ensure_ascii=False) for x in g['prior481'][2:]]]
                w.writerow([*self.trail[cat],*[rows[cat][k] for k in cols],
                            'https://cmbirds.org/egg-reader/?e='+cat if cat in scans else '',
                            ' | '.join(scans.get(cat,[])),*[safe(clean(src[k])) for k in
                            ('occurrenceRemarks','reproductiveCondition','lifeStage','Collector','fieldNumber',
                             'TNumber','OtherCatalogNumbers',*more.values())],*extra])
