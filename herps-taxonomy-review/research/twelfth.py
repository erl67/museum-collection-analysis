"""H012. Published specimen columns, museum exchanges and historical type series."""
import json,sqlite3
from contextlib import closing
from seventh import accounts
from supplement import BASE

DROP='No separate subspecies'
ACCOUNTS={
    'as12longicauda':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Hemidactyliinae/Eurycea/Eurycea-longicauda',
    'as12welteri':'https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Plethodontidae/Plethodontinae/Desmognathus/Desmognathus-welteri',
    'as12clamitans':'https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Lithobates/Lithobates-clamitans',
    'ann12':'https://reptile-database.reptarium.cz/Cyrtodactylus/annulatus',
    'agu12':'https://reptile-database.reptarium.cz/Cyrtodactylus/agusanensis',
}
def sources(cite):
    accounts(cite,ACCOUNTS)
    cite('nz12','Ceríaco, L. M. P., I. Agarwal, M. P. Marques & A. M. Bauer (2020). A review of the genus Hemidactylus from Angola. Zootaxa 4746.','https://doi.org/10.11646/zootaxa.4746.1.1','pp. 48–51, paratypes on pp. 49–50 and table 5 on p. 51, checked in the indexed full text')
    cite('lbr12','Lobón-Rovira, J. et al. (2021). Between sand, rocks and branches. Vertebrate Zoology 71, 465–501.','https://doi.org/10.3897/vz.71.e64781','pp. 474–475, figure 4 and synonymy of hannahsabinae')
    cite('pj12','Taylor, E. H. (1915). New species of Philippine lizards. Philippine Journal of Science 10D.','https://archive.org/details/act3868.0010.00d.umich.edu/page/90/mode/1up','pp. 90–93, the two Gymnodactylus descriptions')
    cite('lz12','Taylor, E. H. (1922). The Lizards of the Philippine Islands. Bureau of Science 17.','https://archive.org/details/lizardsofphilipp00tayl/page/44/mode/1up','pp. 44–46 and 49–51, measurements, collecting history and variation')
    cite('wel12','Welton, L. J., C. D. Siler, A. Diesmos & R. M. Brown (2009). A new bent-toed gecko from southern Palawan Island and clarification of the taxonomic status of C. annulatus. Herpetologica 65, 328–343.','https://lwelton.weebly.com/uploads/2/2/5/3/22538000/c.tautbatorum.pdf','pp. 337–339 and 342, neotype CAS 133694 and appendix')
    cite('agwel12','Welton, L. J., C. D. Siler, C. W. Linkem, A. C. Diesmos & R. M. Brown (2010). Philippine bent-toed geckos of the Cyrtodactylus agusanensis complex. Herpetological Monographs 24, 55–85.','https://doi.org/10.1655/HERPMONOGRAPHS-D-10-00005.1','pp. 60, 64–65, 68–69 and 85, neotype and examined material')
    cite('mcg12','MacGuigan, D. J. et al. (2022). Genomic data clarify Aquarana systematics and reveal isolation-by-distance dominates phylogeography of the wide-ranging frog Rana clamitans. Ichthyology & Herpetology 110.','https://doi.org/10.1643/h2021129','pp. 602–617, conclusions reviewed through Frost and SSAR. Year checked in the author’s bibliography')
    for code,loc in [('A-25569','Type identification, alternate spelling, collector and date'),('A-28276','Collector number 61154, previous type identification and date')]+[
            ('R-'+str(n),'Carnegie exchange note, collector number '+tag+', type identification, date and parts')
            for n,tag in enumerate(['R559','R566','R551','R554','R636','R642'],20101)]:
        cite('hm12'+code[2:],'Harvard Museum of Comparative Zoology. MCZbase, Herpetology '+code+'.',
             'https://mczbase.mcz.harvard.edu/guid/MCZ%3AHerp%3A'+code,loc)

def names(add,refs,NO,PRO,HOLD):
    add('CYRTODACTYLUS ANNULATUS',42,NO,
        'Underwood’s transfer from Gymnodactylus is used in the current account. After the original was lost, Welton and colleagues designated CAS 133694, an adult male collected in May 1971. The replacement is separate from Taylor’s material.',
        'Compare preanal pores, fourth-toe lamellae, dorsal rows and banding against the redefined species. Verify the Sulu records independently of the Mindanao specimens.',
        refs('pj12 pp. 92–93','lz12 pp. 44–46','wel12','agwel12 p. 85, examined material','ann12','ipt'),'(Taylor, 1915)')
    add('CYRTODACTYLUS AGUSANENSIS',8,NO,
        'The modern revision restricts this species within a complex. The authors compared original material at Carnegie and Harvard and designated the male KU 320014, field ACD 3918, as neotype. The surviving older candidates were incomplete or poorly preserved.',
        'Verify dorsal pattern and pore characters on each voucher. The revision names five CM specimens individually. Check the three other catalogue histories separately.',
        refs('pj12 pp. 90–92','lz12 pp. 49–51','agwel12','agu12','ipt'),'(Taylor, 1915)')
    add('EURYCEA LONGICAUDA LONGICAUDA',864,NO,
        'SSAR retains the nominate subspecies. Tighe places Mittleman’s pernix in its synonymy. The 864 later determinations agree at that rank. Frost lists pernix under the species.',
        'Use this as a name assessment. Check characters and possible intergradation across series before changing any subspecies. The type evidence applies to one transferred animal.',
        refs('ss p. 15, Eurycea','tighe pp. 33–34, pernix','as12longicauda','ipt'),'(Green, 1818)')
    for label,n,old in [('RANA CLAMITANS MELANOTA',818,'melanota'),('RANA CLAMITANS CLAMITANS',28,'clamitans'),
                        ('RANA CLAMITANS',17,'melanota'),('Rana clamitans',78,''),('RANA CLAMITANS',1098,'')]:
        move={'Genus':'Lithobates'}
        if old:move['Subspecies']=DROP
        rank=('The name string omits the recorded melanota epithet, which is present in the subspecies field.' if n==17 else
              'The recorded subspecies is '+old+'.' if old else 'Use the recorded species rank without inferring a subspecies.')
        add(label,n,PRO,
            'SSAR and Frost recognize the green frog in Lithobates. Population structure does not support the historical two-race division. The genomic study uses Rana under a different generic convention. '+rank,
            'This updates the name as recorded. Verify mixed lots, historical range limits and possible confusion with okaloosae on morphology and provenance. Do not assign a population by locality.',
            refs('ss p. 6, L. clamitans and discussion of okaloosae','as12clamitans','mcg12','ipt'),'(Latreille, 1801)','Lithobates clamitans',move,
            alternative='CM 9.3 retains a subspecies on '+str(976 if n==1098 else n)+' of the '+str(n)+' records. The working checklist uses the species alone.')

def cases(item,refs,out,numbers):
    from evidence import opinion,PRO
    with closing(sqlite3.connect((BASE/'herps.sqlite').as_uri()+'?mode=ro',uri=True)) as con:
        h=json.loads(con.execute("select v from meta where k='verbatim'").fetchone()[0])
        records={c:dict(zip(h,s.split('\t'))) for c,s in con.execute("""
           select cat,verbatim from records where cat in ('S5724','S5932','5724','5932','39991','P2623','P2626')
           or (length(cat)=5 and (cat between '29121' and '29136' or cat between 'P1946' and 'P1953' or cat between 'P2482' and 'P2521'))""")}
    orig='Hemidactylus nzingae Ceríaco, Agarwal, Marques & Bauer, 2020'
    def gecko():
        return refs('nz12','nzg11','lbr12','nzing','angola p. 4, entry 5','fm18476','ipt')
    out['S5724'].update(kind='Unflagged paratype',original=orig,refs=gecko(),
        text='The original description names CM 5724, an adult male collected by the Boultons on 10 January 1931. Table 5 distinguishes it at 51.5 mm snout to vent with three pores per side and a broken tail. The historical station, date and collector match S5724. The province differs. CM leaves sex and stage blank. CM 9.3 supplies the paratype designation. Literal 5724 holds four salamanders.',
        specific=opinion(PRO,'The separate paratype column, original collecting data and later CM determination support nzingae. The authors’ correction concerned ANSP 32189 and three AMNH specimens. Lobón-Rovira and colleagues then placed hannahsabinae in synonymy with nzingae after finding variable markings and no corresponding genetic separation.',
            'Confirm the label, measurements and pore series against table 5 and reconcile the province. This change applies only to the retained gecko.',
            refs('nz12','nzg11','lbr12','nzing','ipt'),'Ceríaco, Agarwal, Marques & Bauer, 2020','Hemidactylus nzingae',{'Species':'nzingae'}))
    out['S5932'].update(kind='Unflagged paratype lead',refs=gecko(),original=orig,
        text='The publication explicitly designates FMNH 18476, a separate male of 46.6 mm snout to vent with four pores per side. FMNH records former number 5932 and the Boultons under muriceus. CM reports a 1933 exchange and zero remaining. The paper repeats the 10 January event of CM 5724, but both catalogues give 8 January for this animal. Neither CM release flags it. Verify the transfer tag, measurements and date before assigning the FMNH designation to this CM record.')
    item('5724','Number collision','Four salamanders collected by Clare in August 1916 cannot be the single Boulton gecko in table 5. The paper omits the S prefix on CM 5724.',refs('nz12','ipt'),related='S5724')
    item('5932','Number collision','This July 1932 frog is distinct from the Angolan gecko. The Field Museum uses 5932 as a field number on FMNH 18476. CM’s exchanged gecko has the S prefix.',refs('nz12','fm18476','ipt'),related='S5932')
    item('39991','Paratype transfer','The date, Indiana station, Mittleman credit and former number UIMNH 20672 agree. The Carnegie catalogue credits two collectors where CM gives one. Tighe traces the Illinois exchange to CM in 1965. The original allocation was given by institutions without individual numbers. MCZ A-25569 is the holotype. Harvard’s earlier type identification gives pernix while its current heading reads perdix. Check the original printed spelling.',
         refs('cm p. 239, paratype and former number','tighe pp. 33–34, transfer history','hm1225569','as12longicauda','ipt'),'Eurycea longicauda pernix Mittleman, 1942')
    for n in numbers('29121-29136'):
        d=records[str(n)]
        assert (d['eventDate'],d['verbatimElevation'],d['recordedBy'],d['sex'],d['individualCount'],d['preparations'])==('1948-06-13','4100 FT','BARBOUR, ROGER W','','1','whole animal in alcohol')
        item(n,'Paratype evidence','The CM catalogue and Tighe both include '+str(n)+' in the 16 Barbour paratypes. The 13 June 1948 collecting event and elevation match. USNM 129312 is the holotype, taken a day later at lower elevation. Tighe’s CMNH remark refers to the separately numbered Chicago series. Harvard confirms 61154 on its own paratype. Keep these transfers separate.',
             refs('cm p. 238, welteri','tighe p. 28, welteri','hm1228276','as12welteri','ipt'),'Desmognathus fuscus welteri Barbour, 1950')

    for n in numbers('1946-1953'):
        c='P'+str(n)
        d=records[c]
        assert d['eventDate']=='1913-06' and d['typeStatus']=='paratype'
        s='Taylor’s June 1913 series agrees with the collector, station and colony account. '
        extra=[]
        if n in (1946,1947,1948,1950,1952):
            label={1946:'male',1947:'juvenile',1948:'female',1950:'male',1952:'male'}[n]
            s+='The 1966 catalogue and the revision both name this paratype. Welton and colleagues report a '+label+' on p. 68. CM leaves sex and stage blank. Keep the 2008 neotype separate.'
            kind='Paratype evidence'
        elif n==1949:
            s+='Both the 1966 list and the 2010 examined series skip this positive-count entry. CM and the later release both designate it. Check Taylor’s tag and register. The shared remarks cannot identify which animal was found in a tree.'
            kind='Catalogue conflict'
        else:
            assert d['individualCount']=='0' and 'MCZ' in d['occurrenceRemarks']
            s+='CM records exchange to Harvard on 17 February 1925 and zero remaining. The 1966 list omits it. MCZ R-20105 and R-20106 bear the Carnegie exchange note and Taylor numbers R636 and R642. The revision examined R-20105. Check the transfer ledger before pairing either former number.'
            kind='Transfer to check'
            extra=['hm1220105','hm1220106']
        item(c,kind,s,refs('cm p. 253, agusanensis','pj12 pp. 90–92, original account','lz12 pp. 49–51, figure 4 and colony','agwel12','ipt',*extra),
            'Gymnodactylus agusanensis Taylor, 1915')
    explicit=set(numbers('2483 2485-2500 2502-2503 2507 2509-2521'))
    assert len(explicit)==33
    for n in numbers('2482-2521 2623 2626'):
        c='P'+str(n)
        d=records[c]
        assert bool(d['typeStatus'])==(n in explicit)
        assert d['recordedBy']=='TAYLOR, EDWARD H' and not d['sex'] and not d['lifeStage']
        extra=[]
        orig=''
        if n>2521:
            assert d['eventDate']=='1917-10'
            s='Taylor discusses the later 1917 Sulu material and illustrates variation in the pores. The month and archipelago in CM fit this later trip. This specimen postdates the original description. Check the island and characters against the revised species limits.'
            kind='Published comparison'
        else:
            assert d['eventDate']=='1912' and 'BUNAWAN' in d['locality']
            s='CM gives 1912. The July 1913 date applies to the original Bureau type. Taylor’s later account says he first collected this species at the same station nearly a year earlier. '
            if n in explicit:
                assert d['individualCount']=='1'
                orig='Gymnodactylus annulatus Taylor, 1915'
                s+='McCoy and Richmond list '+str(n)+' but give 1913. The original describes over 40 animals without these CM numbers. CM 9.3 misspells the genus and cites 13:237 instead of 10:92–93. Check the Taylor tag.'
                kind='Citation conflict'
                if n==2513:
                    s+=' The 1976 Hahn return note also needs reconciliation with the positive count.'
                    kind='Custody conflict'
            elif n in (2484,2504,2506,2508):
                assert d['individualCount']=='0' and 'MCZ' in d['occurrenceRemarks']
                s+='This is one of four unflagged transfers to MCZ on 17 February 1925. MCZ R-20101–20104 are 1912 paratypes bearing the Carnegie exchange note and Taylor numbers R559, R566, R551 and R554. Welton examined R-20102 and R-20104. No individual pairing is secure without the transfer list.'
                kind='Unflagged type-series lead'
                extra=['hm1220101','hm1220102','hm1220103','hm1220104']
            elif n in (2482,2505):
                assert d['individualCount']=='0' and 'ILLINOIS' in d['occurrenceRemarks']
                s+='CM reports a transfer to Illinois'+(' in 1965' if n==2505 else ' without a date')+' and zero remaining. The 1966 catalogue omits this number. Verify the recipient and former tag before inferring any paratype role.'
                kind='Unflagged type-series lead'
            else:
                assert n==2501 and d['individualCount']=='1'
                s+='The catalogue skips 2501 between two paratype ranges. CM retains one animal. Neither release supplies a designation. Check its original label before assigning any role.'
                kind='Unflagged type-series lead'
        item(c,kind,s,refs('pj12 pp. 92–93, annulatus','lz12 pp. 44–46, figures 1–2 and collecting dates','cm p. 253, annulatus','wel12','agwel12 p. 85, 1912 specimens','ipt',*extra),orig)

