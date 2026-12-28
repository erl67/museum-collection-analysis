"""Index the primary identification proposals. No changes to the determinations or decisions."""
from research_b009 import require

RANKS=('Order','Family','Subfamily','Genus','Species','Subspecies')
LEVELS=(*RANKS,'Qualifier','Higher placement','Record type')
MULTIPLE='Multiple ranks'
# Blank targets are common even when nothing about the rank was proposed.
# These decisions about scope come from the corresponding opinion text.
OPEN_FAMILY=set("""
B003-O1108 B004-O0057 B004-O1149 B004-O3105 B005-O2020 B006-O1087 B006-O1183
B006-O2031 B006-O2077 B006-O2080 B007-O0072 B007-O1004 B007-O1067 B007-O2067
B007-O3003 B007-O3064 B007-O3121
""".split())
OPEN_ORDER={'B002-O3005','B005-O3121','B005-O3122','B007-O2054'}
COMPARISONS={'B003-O2039':'disjunctus','B004-O0210':'haysii','B006-O1036':'merriami',
             'B006-O2134':'siegfriedti','B006-O2192':'marginalis'}
EXTRA={
    'B006-O3101':('Qualifier','Neodiacodexis sp.','cf. Neodiacodexis sp.'),
    'B007-O0279':('Higher placement','Uncertain placement','Possible eutherian affinity'),
    'B007-O0292':('Record type','Daimonelix','Review as a burrow trace')
}
QUERY="""select g.identification_id id, g.opinion_id op,g.verbatimScientificName name,i.name_genus genus,i.name_epithet species,i.third_epithet sub,i.name_form form, g.museum_family fam,g.museum_order ord,i.museum_label label, g.higherClassification hc, g.identificationQualifier qual, g.specimen_count n,g.research_status status,g.proposed_scientific_name new, g.proposed_genus ng,g.proposed_family nf,g.proposed_order no,g.nature_of_change reason,g.taxonomic_status ts, g.evidence_summary why,g.scope_note lim from group_review g join identifications i using(identification_id) where g.research_status='Proposed change' order by g.opinion_id"""

def compare(x):
    k=x['op'].removeprefix('CMVP-')
    name=(x['new'] or '').split()
    genus,epithet=x['genus'],x['species']
    if x['form']=='Uncertain combination':
        genus,epithet=x['name'].split()
    details={}
    def add(rank,before,after):
        if after and (before or '').casefold()!=after.casefold():
            details[rank]=[before or 'Unspecified',after]
    for rank,src,dst,omit in [('Order','ord','no',OPEN_ORDER),('Family','fam','nf',OPEN_FAMILY)]:
        if k in omit:
            require(not x[dst] and x[src],k)
        add(rank,(x[src] or '').capitalize(),'Leave open' if k in omit else x[dst])
    if k in {'B005-O3005','B005-O3041'}:
        require(x['new'].endswith('inae'),k)
        add('Subfamily',None,x['new'])
    if k=='B007-O1164':
        add('Genus','Scalopoides?','Mioscalops? (comparison only)')
    else:
        add('Genus',genus,x['ng'])
    if k in COMPARISONS:
        require(epithet and 'cf' in x['name'] and len(name)==1,k)
        add('Species','cf. '+epithet,'cf. '+COMPARISONS[k]+' (comparison only)')
    elif k in {'B001-O0014','B006-O2162'}:
        add('Species',epithet,'Leave open' if k=='B001-O0014' else 'Leave open (compare iliffensis)')
    elif len(name)>1:
        require(name[0]==x['ng'] and len(name)<=3,k)
        add('Species',epithet,name[1])
    if x['sub'] or len(name)>2:
        add('Subspecies',x['sub'],name[2] if len(name)>2 else 'No separate subspecies')
    if k in EXTRA:
        add(*EXTRA[k])
    require(details and set(details)<=set(LEVELS),k)
    return details

def multiple(levels):
    return len(set(levels).intersection(RANKS))>1

def index(db):
    records=[dict(r) for r in db.execute(QUERY)]
    changes={x['id']:compare(x) for x in records}
    require(len(changes)==len(records)==605 and sum(r['n'] for r in records)==5678,'Proposal selection')
    keys={x['op'][5:] for x in records}
    require(OPEN_FAMILY|OPEN_ORDER|set(COMPARISONS)|set(EXTRA)<=keys,'Missing scoped opinion')
    require(set().union(*changes.values())==set(LEVELS),'Unexpected categories')
    return records,changes

def counts(records,changes):
    totals={}
    for key in (*LEVELS,MULTIPLE):
        selected=[x for x in records if (multiple(changes[x['id']]) if key==MULTIPLE else key in changes[x['id']])]
        totals[key]=[len(selected),sum(x['n'] for x in selected)]
    return totals
