"""AviList-only name comparison. A candidate is not a determination."""
import re
from collections import defaultdict
from functools import lru_cache
from catalogue import ATLAS,load,read,bird_names

def binom(n):return ' '.join(n.split()[:2])
def stem(n):
    return re.sub(r'(?:us|um|a)$','',n) if len(n)>5 else n
def neat(n):return re.sub(r'\s+\([A-Z][a-z-]+\) ',' ',n)
def formula(n):return bool(re.search(r'\s(?:[x×X]|><|hybrid|intergrade)(?:\s|$)',n))
def short(n):return n.split()[0] if n else ''
def seq(n):return tuple(map(stem,n.lower().split()[1:]))

def proposed_levels(g,av):
    """Ranks that would change in either ORNIS field set. Only accepted proposals qualify."""
    if g['status']!='Update':
        return []
    target=av[g['t']]
    after=[target[2],target[3],*g['t'].split()]
    # Keep a multiword historical annotation such as "subsp. nov." in one field.
    recorded=[g['o'],g['f'],*g['n'].split(maxsplit=2)]
    structured=[g['o'],g['f'],*g['s']]
    assert len(after) in (4,5) and len(recorded) in (4,5) and len(structured)==5
    levels=[key for key,a,b,c in zip(('Order','Family','Genus','Species','Subspecies'),
            recorded+[''],structured,after+['']) if a!=c or b!=c]
    assert levels, g['n']
    return levels


class Checklist:
    def __init__(self):
        self.av=bird_names()
        self.pro=defaultdict(set)
        self.spp=defaultdict(set)
        self.ep=defaultdict(set)
        self.sub=defaultdict(set)
        self.old=defaultdict(set)
        self.case={k.lower():k for k in self.av}
        self.alias=load(ATLAS/'reference/avilist-aliases.json')['avilistNames']
        for n,r in self.av.items():
            if r[1] not in ('species','subspecies'):continue
            self.pro[neat(r[25]).lower()].add(n)
            self.ep[seq(n)].add(n)
            self.spp[n.split()[0],seq(n)[-1]].add(n)
            if r[1]=='subspecies':self.sub[binom(n)].add(n)
        for k in ['Eggs','Fluids','Types']:
            for a in read(k)['All names'][5:]:
                if a[2]=='Update' and a[4] in self.av and a[1]!=a[4]:
                    self.old[a[1]].add(a[4])

    def protonym(self,n):
        hits=self.pro.get(neat(n).lower(),set())
        if len(hits)==1:return next(iter(hits))
        if len({binom(x) for x in hits})==1:
            return binom(min(hits))

    @lru_cache(maxsize=None)
    def find(self,n,f):
        a=self.av
        p=binom(n)
        bits=n.split()
        if n=='No specimen':return '', 'Placeholder'
        if formula(n):return '', 'Mixed'
        if n in a and a[n][1] in ('species','subspecies'):return n,'Exact'
        if n.lower() in self.case and len(bits)>1:return self.case[n.lower()],'Case'
        if len(bits)<2 or not re.fullmatch('[A-Z][a-z-]+ [a-z-]+(?: [a-z-]+)?',n):
            return '', 'Open'
        alias=self.alias.get(n)
        if alias not in a:alias=None
        pro=self.protonym(n)
        if pro and (not alias or pro==alias or binom(pro)==binom(alias)):return pro,'Protonym'
        if len(self.old[n])==1:
            old=next(iter(self.old[n]))
            if not alias or old==alias:return old,'Earlier'
        if alias:return alias,'Alias'
        if len(bits)==3 and bits[1]==bits[2] and p in a and not self.sub[p]:
            return p,'Nominate'
        # A match on the endings is only a lead, never a replacement by itself.
        hits={x for x in self.ep[seq(n)] if a[x][3]==f}
        if len(hits)==1:return next(iter(hits)),'Transfer'
        if len(bits)==3:
            genus,sp,sub=bits
            hits={x for x in self.spp[genus,stem(sub)] if a[x][3]==f}
            if len({binom(x) for x in hits})==1 and sub!=sp:
                return max(hits,key=len),'Moved'
            if p in a:return p,'Species'
            q=self.alias.get(p) or self.protonym(p)
            if q in a:return binom(q),'Parent'
            hits={x for x in self.ep[seq(p)] if a[x][3]==f}
            if len(hits)==1:return next(iter(hits)),'Parent'
        return '', 'Missing'
