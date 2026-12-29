"""Evidence-based name comparisons. Counts bind each opinion to one original determination."""
import twentieth
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]/'private'

AMP="""CRYPTOBRANCHUS ALLEGANIENSIS|30|h22aCryptobranchusalleganiensis a:Cryptobranchus|12|(Sonnini de Manoncourt & Latreille, 1801)|||The eastern animals can retain the binomial under SSAR and Frost. A later nominate determination in most entries adds precision beyond the filed species.|Do not add a race or use a measurement to assign a drainage lineage.
CRYPTOBRANCHUS ALLEGANIENSIS BISHOPI|4|h22aCryptobranchusalleganiensis a:Cryptobranchus|12|Grobman, 1943|||SSAR retains bishopi at subspecies rank. Frost discusses split treatments but keeps one species in the genus. Both CM releases use the same trinomial for the Missouri material.|The Ozark lineages are not equivalent to a single sampled population. Keep the filed rank pending analysis of the drainage and vouchers.
HYPEROLIUS SP|100|a:Hyperolius||Rapp, 1842|||Frost retains Hyperolius for African reed frogs. Both CM releases stop at this genus. Keep that level of identification.|No species is implied. Review calls, sex, colours in life and the voucher before naming a species.
EURYCEA SP|77|a:Eurycea||Rafinesque, 1822|||The eastern North American genus remains available and CM has made no more precise determination. Retain the genus identification.|Do not identify larvae or mixed series to species from the locality.
FEJERUARYA SP|100|a:Fejervarya|||?||The recorded generic field spells Fejeruarya. The later spelling Fejervarya belongs to a narrower genus after separation of Minervarya. The Indian series cannot all be placed by spelling alone.|Review the older frog determinations and diagnostic characters before choosing either genus.
PLATYMANTIS MYERSI|71|a:Cornufermyersi dorsalis|||?||The later name Cornufer myersi refers to a Solomon Islands frog. These are Philippine records, including a renumbered Taylor series. The apparent genus match by epithet is unsafe.|Reconcile the earlier Philippine name and tags. Compare the dorsalis group without assigning a replacement from geography.
LIMNONECTES LEYTENSIS|37|a:Limnonectesleytensis||(Boettger, 1893)|||Frost retains this species of Limnonectes in the southern Philippines. The later CM release agrees, including the renumbered 1917 series. Set the Polillo records aside.|A reused number on another frog is not evidence of a new determination. Check individual islands against segregate species.
ELEUTHERODACTYLUS JOHNSTONEI|56|a:Eleutherodactylusjohnstonei||Barbour, 1914|||The species remains in Eleutherodactylus. The account records introductions in the Caribbean. The distribution history does not require a name change.|A collection on an island does not establish native status. Check calls and toe characters against other introduced frogs.
ELEUTHERODACTYLUS GOSSEI|86|a:Eleutherodactylusgossei||Dunn, 1926|||Dunn’s combination remains current. The account distinguishes native Jamaican occurrences from the historical Bermuda introduction, accounting for both origins here.|Do not treat the Bermuda vouchers as evidence of a surviving population.
ELEUTHERODACTYLUS NUBICOLA|74|a:Eleutherodactylusnubicola||Dunn, 1926|||Frost retains this Jamaican montane species in its original genus. CM also retains nubicola throughout the group.|Check elevation and calls before extending the name to any lowland material.
ELEUTHERODACTYLUS URICHI|11|a:Pristimantisurichi||(Boettger, 1894)|Pristimantis urichi|G=Pristimantis,F=Craugastoridae|Frost places the Trinidad and Tobago frog in Pristimantis within Craugastoridae. The CM release uses this combination. The older genus survives on exchange records.|The epithet is unchanged. A loan or an exchange of part of a lot does not change the name of its other members.
ELEUTHERODACTYLUS FITZINGERI|73|a:Craugastorfitzingeri||(Schmidt, 1857)|Craugastor fitzingeri|G=Craugastor,F=Craugastoridae|Frost traces the name to Craugastor and includes Panama and northwestern Colombia in its range. The later CM combination agrees except that Putumayo lies outside the range given.|Keep the species epithet outside the held record. Review diagnostic skin and digital characters separately for each population.
SCINAX NASICA|86|a:Scinaxnasicus||(Cope, 1862)|Scinax nasicus|S=nasicus|The specialist account uses the masculine ending in Scinax. The publisher now uses nasicus throughout this group.|This changes the ending only. It does not resolve population structure across the southern lowlands.
SCINAX FUSCOVARIA|57|a:Scinaxfuscovarius||(Lutz, 1925)|Scinax fuscovarius|S=fuscovarius|Frost records the historical feminine form and uses fuscovarius with Scinax. The later name agrees for all four countries.|Correct the ending while retaining the distinction from other widespread tree frogs.
SCINAX FUSCOVARIUS|38|a:Scinaxfuscovarius||(Lutz, 1925)|||The Bolivian series already uses the ending accepted in Scinax. Bolivia is included in the specialist account.|Keep it separate from records needing the spelling correction.
SCINAX ACUMINATA|36|a:Scinaxacuminatus||(Cope, 1862)|Scinax acuminatus|S=acuminatus|The Paraguayan series uses a feminine ending. Frost and the later CM determination use acuminatus in Scinax.|Propose the spelling adjustment only. It supplies no evidence for changes among related species.
SCINAX FUSCOMARGINATA|23|a:Scinaxfuscomarginatus||(Lutz, 1925)|Scinax fuscomarginatus|S=fuscomarginatus|The specialist account and CM agree on fuscomarginatus for the combination in Scinax. The account includes Brazil and Paraguay.|Correct the ending only. Calls and morphology are needed for identification within the complex.
SCINAX NEBULOSA|23|a:Scinaxnebulosus|||?||The combination would take nebulosus, but Frost restricts that species to the eastern Brazilian Amazon. The CM material is from Suriname.|Revisit Guianan comparisons before applying a spelling correction that would imply acceptance of the species.
SMILISCA BAUDINII|85|a:Smiliscabaudinii a:Dendropsophusmicrocephalus|9|(Duméril & Bibron, 1841)|||Frost and SSAR retain Smilisca baudinii. Its range includes the Mesoamerican material. One conflicting determination in Belize is considered separately.|Use the double i spelling. Review small animals against sympatric tree frogs.
HYPOPACHUS VARIOLOSUS|84|a:Hypopachusvariolosus|5|(Cope, 1866)|||Both specialist lists use variolosus in Hypopachus. The broad Mesoamerican account includes these Central American and Mexican series.|Separate adults and larvae when checking diagnostic colour pattern and calls.
LEPTODACTYLUS LABIALIS|84|a:Leptodactylusfragilis|5|(Brocchi, 1877)|Leptodactylus fragilis|S=fragilis|Heyer’s correction, summarized by Frost, applies fragilis to the Mesoamerican frog historically called labialis. The actual name labialis belongs in the synonymy of mystacinus. SSAR and the later CM entries support fragilis here.|This resolves a historical misapplication for the series of known origin. Check the unlocalized entry separately.
LEPTODACTYLUS MELANONOTUS|76|a:Leptodactylusmelanonotus||(Hallowell, 1861)|||Frost recognizes melanonotus in Leptodactylus from Mexico through Central America. Both CM releases retain that species.|Test any proposed split against calls and the specimen characters before narrowing the identification.
LEPTODACTYLUS PODICIPINUS|80|a:Leptodactyluspodicipinus|||?||The accepted species covers the southern lowlands and parts of Amazonia. The Guyana entries need separate comparison with other members of the group.|Check the northern material and old determinations. Do not extend a southern identification throughout the series.
LEPTODACTYLUS CHAQUENSIS|66|a:Leptodactylusmacrosternum||Miranda-Ribeiro, 1926|Leptodactylus macrosternum|S=macrosternum|Frost includes chaquensis in the synonymy of macrosternum. The combined distribution includes Paraguay, northern Argentina and Bolivia. CM retains the older usage.|Apply the synonymy to this historical name. Compare vouchers with latrans where the two occur together.
PHYSALAEMUS PUSTULOSUS|83|w16s185||(Cope, 1864)|Engystomops pustulosus|G=Engystomops,F=Leptodactylidae|Frost places this túngara frog in Engystomops and treats Leiuperinae within Leptodactylidae. The genus agrees with the later CM combination.|Retain pustulosus. The family decision follows the subfamily treatment and makes no call-based identification.
BUFO REGULARIS|82|h22aSclerophrysregularis h22aSclerophryspusilla||(Reuss, 1833)|Sclerophrys regularis|G=Sclerophrys|Frost places regularis in Sclerophrys. This accounts for the later generic change. The Angolan record called pusilla is held separately.|The African series may conceal other determinations. Limit the proposal to genus where the epithet is retained.
BUFO ARENARUM|80|a21Rhinellaarenarum||(Hensel, 1867)|Rhinella arenarum|G=Rhinella|The southern South American toad retains the epithet arenarum in Rhinella. The later determination agrees across the series.|Keep regional variation and any subspecific allocation separate.
BUFO BOREAS BOREAS|76|a:Anaxyrusboreas|1–2|(Baird & Girard, 1852)|Anaxyrus boreas|G=Anaxyrus,I=-|SSAR recognizes the western toad in Anaxyrus but sets the traditional subspecies aside while their boundaries are investigated. Frost accepts boreas at species level.|Remove only the unsupported lower rank. Check isolated populations separately against named segregates.
BUFO TYPHONIUS|86|a:Rhinellaalata a:Rhinellamargaritifera|||?||Later CM identifications separate alata and margaritifera. Frost distinguishes the western and eastern groups, with a restricted range for margaritifera.|Compare crests, tympanum and morphology across the former broad complex. Do not substitute one name throughout.
HYLA PUNCTATA|79|a:Boanapunctata||(Schneider, 1799)|Boana punctata|G=Boana|Frost includes the former Hyla combination under Boana punctata. The later publisher determination also moves the genus.|Keep the epithet and compare any peripheral populations with diagnostic calls.
HYLA GRATIOSA|64|a:Dryophytesgratiosus|4|(LeConte, 1856)|Dryophytes gratiosus|G=Dryophytes,S=gratiosus|SSAR explicitly changes the adjectival ending with the move to Dryophytes. Frost agrees. CM continues to use Hyla gratiosa.|The two rank changes together represent one recombination. No population has been reassigned.
RANA BLAIRI|74|a:Lithobatesblairi|6|(Mecham, Littlejohn, Oldham, Brown & Brown, 1973)|Lithobates blairi|G=Lithobates|Frost and SSAR recognize the plains leopard frog in Lithobates. CM retains Rana. The species epithet stays the same.|Treat this as a generic choice. No call or genetic evidence was used to diagnose hybrids.
RANA PALMIPES|74|a:Lithobatespalmipes||(Spix, 1824)|Lithobates palmipes|G=Lithobates|Frost traces the Rana combination to Lithobates palmipes. The country list includes Trinidad and Tobago as well as the mainland series.|The genus changes under this classification. Check individual records west of the Andean divide separately.
PSEUDACRIS BRIMLEYI|74|a:Pseudacrisbrimleyi|7|Brandt & Walker, 1933|||SSAR retains Pseudacris rather than dividing the chorus frogs into narrower genera. Frost includes the Atlantic coastal states represented here.|The species spelling and combination can stand. Distinguish calls from those of other coastal chorus frogs.
PSEUDACRIS CLARKII|63|a:Pseudacrisclarkii|7|(Baird, 1854)|||The central plains species is retained with the double i in both specialist sources. Later CM determinations agree.|Do not assign an origin to unlocalized material from the range account.
ACRIS GRYLLUS DORSALIS|65|a8gryllus|1|(LeConte, 1825)|Acris gryllus|I=-|SSAR lists the southern cricket frog without named subspecies. Frost places dorsalis under gryllus. Use the species for the Florida series.|Keep the original race available in the history. Do not infer a lineage from Florida provenance.
LEPTOPELIS OCELLATUS|72|a:Leptopelisocellatus||(Mocquard, 1902)|||The specialist account includes southern Cameroon and retains the species in Leptopelis, family Arthroleptidae. The later CM name agrees.|Review any extralimital records against other forest tree frogs.
UPERODON SYSTOMA|64|a:Uperodonsystoma||(Schneider, 1799)|||The accepted combination retains systoma and includes both India and Sri Lanka. The generic expansion of Uperodon does not displace this name.|Confirm morphology before reassigning any small burrowing frogs.
POLYPEDATES MACULATUS|58|a:Polypedatesmaculatus||(Gray, 1830)|||Frost retains the South Asian species under Polypedates. The later CM release retains the epithet.|Recheck outlying localities and members of the historical leucomystax complex separately.
ODONTOPHRYNUS AMERICANUS|59|a:Odontophrynusamericanus|||?||The specialist account limits americanus more narrowly than the broad southern South American identification in these records. CM retains one determination across several countries.|Check ploidy, calls and identification history against other members of the complex before applying restricted names.
PLETHODON CHLOROBRYONIS|80|a:Plethodonchlorobryonis|18|Mittleman, 1951|||The coastal slimy salamander is a recognized species in both lists. Frost includes southeastern Virginia. The original and later CM names agree.|Check contact with other slimy salamanders before assigning any particular animal to a lineage.
PLETHODON MISSISSIPPI|75|a:Plethodonmississippi|19|Highton, 1989|||Both accounts retain Highton’s species. The distribution includes parts of Alabama and Mississippi. CM uses the same name in both releases.|Population boundaries and hybrid ancestry need independent evidence.
EURYCEA LONGICAUDA MELANOPLEURA|60|as12longicauda|15|(Cope, 1894)|||SSAR explicitly retains the dark-sided form under longicauda. The two CM releases agree on this rank and spelling throughout the interior series.|Keep the trinomial under this treatment without inferring genetic purity.
AMBYSTOMA TIGRINUM NEBULOSUM|67|a:Ambystomamavortium|10–11|Hallowell, 1853|Ambystoma mavortium nebulosum|S=mavortium|SSAR recognizes the western tiger salamander and retains nebulosum under it. The later CM determination agrees outside a recorded cross.|Move the species epithet only. Leave the hybrid entry out of the subspecies comparison.
AMBYSTOMA TIGRINUM MAVORTIUM|52|a:Ambystomamavortium|10–11|Baird, 1850|Ambystoma mavortium mavortium|S=mavortium|The western species now bears the epithet mavortium. SSAR retains a nominate form. CM uses that trinomial except on a Colorado record.|The original subspecies epithet stays in place. Do not infer a different subspecies for the Colorado exception.
AMBYSTOMA TIGRINUM DIABOLI|6|a:Ambystomamavortium|10–11|Dunn, 1940|Ambystoma mavortium diaboli|S=mavortium|SSAR retains diaboli within the western species. The later North Dakota series uses the same combination.|Preserve the historical lower rank. Genetic structure within the western species remains under study.
AMBYSTOMA TIGRINUM MELANOSTICTUM|80|a:Ambystomamavortium|10–11||?||SSAR treats melanostictum within mavortium. CM later identifies some of these western tiger salamanders as crosses and some under other subspecies.|Restrict the proposed combination to consistent determinations. Review mixing and introductions separately.""".splitlines()

REP="""DRYADOPHIS MELANOLOMUS MELANOLOMUS|93|r:Mastigodryasmelanolomus||(Cope, 1868)|Mastigodryas melanolomus melanolomus|G=Mastigodryas|The specialist synonymy explicitly links the Dryadophis trinomial to Mastigodryas. The nominate form is retained, as in the later CM release.|Change the genus only. Reassess subspecific boundaries from scale counts before narrowing individual records.
SONORA SEMIANNULATA EPISCOPA|85|r:Sonoraepiscopa|51|(Kennicott in Baird, 1859)|Sonora episcopa|S=episcopa,I=+|The specialist database and SSAR recognize episcopa as a species. CM also uses the binomial for this southern plains series.|Promote the existing epithet. This does not assign other forms of semiannulata.
LAMPROLEPIS SMARAGDINA|84|r:Lamprolepissmaragdina||(Lesson, 1829)|||The emerald tree skink retains this combination across the western Pacific under the species account. Both CM versions stop at species.|Do not infer a particular island subspecies or an introduction from the name.
PHRYNOSOMA MODESTUM|82|r:Phrynosomamodestum|31|Girard in Baird & Girard, 1852|||SSAR places modestum in the subgenus Doliosaurus while retaining Phrynosoma as the genus. This agrees with the specialist account.|No subgenus needs adding. Check head armature before any individual reassignment.
LEPIDODACTYLUS LUGUBRIS|82|r:Lepidodactyluslugubris||(Duméril & Bibron, 1836)|||The mourning gecko remains in Lepidodactylus. The account accommodates the wide Pacific series and the later CM determination agrees.|Species-level retention supplies no clonal, parental or ploidy assignment.
ADELPHICOS QUADRIVIRGATUS|82|r:Adelphicosquadrivirgatum||Jan, 1862|Adelphicos quadrivirgatum|S=quadrivirgatum|The original quadrivirgatus appears in the synonymy. The specialist heading and the later CM determination agree on the corrected ending quadrivirgatum.|The spelling change is independent of species boundaries within Adelphicos.
LACERTA LEPIDA LEPIDA|81|r:Timonlepidus||(Daudin, 1802)|Timon lepidus lepidus|G=Timon,S=lepidus,I=lepidus|The specialist list explicitly retains the nominate form under Timon. Change both adjectival endings to agree with the genus. The later comparison lacks a name on one record.|Keep the unmatched entry separate. This does not test a specimen against other Iberian forms.
HEMIDACTYLUS TURCICUS|81|r:Hemidactylusturcicus||(Linnaeus, 1758)|||The Mediterranean house gecko remains in Hemidactylus. The later CM release agrees except for three Ecuadorian geckos assigned to a different genus.|Keep introductions separate from native range evidence. Compare toe structure for the discordant animals.
CLONOPHIS KIRTLANDI|79|r:Clonophiskirtlandii|39|(Kennicott, 1856)|Clonophis kirtlandii|S=kirtlandii|SSAR and the specialist account use kirtlandii. The later CM determination restores the double i in all entries.|A spelling correction only. It does not alter the identity of an outlying population.
EMYDOIDEA BLANDINGII|77|r:Emydoideablandingii|57|(Holbrook, 1838)|||SSAR and the reptile account both retain Emydoidea for Blanding’s turtle. The alternative broader Emys does not require a change under this treatment.|Retain the spelling with double i. This is a generic choice independent of any field identification.
TERRAPENE CAROLINA MAJOR|77|r:Terrapenecarolina|62|(Agassiz, 1857)|||SSAR retains major for the Gulf Coast box turtle beneath carolina. Both CM releases keep that combination.|The rank is retained as a checklist treatment. Confirm shell morphology and ancestry in areas of intergradation.
COLUBER CONSTRICTOR FLAVIVENTRIS|76|rd20Coluberconstrictor|39|Say in James, 1822|||SSAR lists the yellow-bellied racer under constrictor. The later binomial on part of the series is less precise but does not identify a competing form.|Retain the filed rank under SSAR. Review the boundaries of the form independently.
LAMPROPELTIS GETULA HOLBROOKI|76|r:Lampropeltisholbrooki|44|Stejneger, 1902|Lampropeltis holbrooki|S=holbrooki,I=+|SSAR and the specialist list recognize the speckled kingsnake as holbrooki at species rank, matching the later release.|Use the former subspecies name at species rank. Check any putative contact-zone animal independently.
CROTALUS ADAMANTEUS|76|r:Crotalusadamanteus|40|Palisot de Beauvois, 1799|||The eastern diamondback keeps its original combination in both accounts. Both CM exports use the same binomial.|A stable name supplies no locality for specimens without one.
CROTALUS SCUTULATUS|68|r:Crotalusscutulatus|41|(Kennicott, 1861)|||Both specialist accounts recognize scutulatus. The binomial is sufficient for the US and Mexican records under this treatment.|Keep the subspecies unspecified. Do not infer venom phenotype from the label.
ASPIDURA TRACHYPROCTA|74|r:Aspiduratrachyprocta||Cope, 1860|||The Sri Lankan species retains Cope’s combination under the specialist account. Both CM releases agree.|Check diagnostic scales before allocating any individual to another Aspidura.
NERODIA TAXISPILOTA|73|r:Nerodiataxispilota|48|(Holbrook, 1838)|||SSAR and the specialist list place the brown watersnake in Nerodia and use taxispilota. The later release concurs.|Check pattern and scales against other southern watersnakes for any individual question.
MALACLEMYS TERRAPIN|72|r:Malaclemysterrapin|60–61|(Schoepff, 1793)|||Both accounts recognize terrapin and list geographic forms below species. The recorded binomial can stand with that variation unresolved.|A coastal locality alone is insufficient to add a race, especially for animals of uncertain origin.
THAMNOPHIS SIRTALIS PARIETALIS|71|rd20Thamnophissirtalis|53–54|(Say in James, 1822)|||SSAR lists parietalis under sirtalis. The later release uses the same name for the central and western series.|Retain the conventional trinomial without equating its range to a single genetic lineage.
THAMNOPHIS SIRTALIS|70|rd20Thamnophissirtalis|53–54|(Linnaeus, 1758)|||Both lists recognize the common gartersnake at the recorded species rank. No subspecies was specified in this comparison.|Do not infer a nominate determination merely from an eastern state.
GAMBELIA WISLIZENII WISLIZENII|71|w16s96|28|(Baird & Girard, 1852)|Gambelia wislizenii|I=-|SSAR lists the long-nosed leopard lizard without named races. Most later CM entries use the binomial and the remainder repeat the epithet.|Remove the redundant rank under SSAR. Check western material independently against sila.
ACANTHODACTYLUS BOSKIANUS|70|r:Acanthodactylusboskianus||(Daudin, 1802)|||The accepted species includes the North African countries represented here. The account lists regional races but the two exports stop at species.|Do not narrow the identification from a country or add an origin to an unlocalized animal.
ACANTHODACTYLUS SCUTELLATUS SCUTELLATUS|59|r:Acanthodactylusscutellatus||(Audouin, 1827)|||The specialist account explicitly retains the nominate race. The Tunisian and Israeli entries carry the same name in the two releases.|Check sand lizard characters and precise range before accepting any finer allocation.
CHAMAELEO OWENII|69|r:Triocerosoweni||(Gray, 1831)|Trioceros oweni|G=Trioceros,S=oweni|The Cameroonian series bears an older generic combination and a double i. The specialist heading and later CM release use Trioceros oweni.|Change the combination and spelling only. Do not assign other three-horned chameleons by province.
LAPEMIS CURTUS|69|r:Hydrophiscurtus||(Shaw, 1802)|Hydrophis curtus|G=Hydrophis|The specialist synonymy places the former Lapemis name in Hydrophis. CM follows this combination while retaining curtus.|Compare Australian material with any narrower treatment of the complex before proposing species changes.
TROPIDOCLONION LINEATUM|68|r:Tropidoclonionlineatum|54|(Hallowell, 1856)|||SSAR retains lineatum without races. The specialist distribution covers the central US and the CM determination agrees.|Retain the binomial without resurrecting older geographic forms.
SCELOPORUS SMARAGDINUS|68|r:Sceloporussmaragdinus||Bocourt, 1873|||The specialist account accepts smaragdinus and includes the Guatemalan highlands. Both CM versions agree.|Check the eastern series against other members of the group before any redetermination.
SCELOPORUS VANDENBURGHIANUS|65|r:Sceloporusvandenburgianus h22rSceloporusgraciosus|34||?||SSAR and the later CM name retain the southern sagebrush lizard as a subspecies of graciosus. The Reptile Database uses a distinct species. These accounts disagree about rank.|Check the extra h and the evidence for intergradation before adopting the SSAR trinomial for this series.
SCELOPORUS MAGISTER|61|r21Sceloporusmagister|34|Hallowell, 1854|||SSAR recognizes magister and several forms below it. The specialist database and the later CM release retain the species.|No distribution or subspecies is inferred for material with poor provenance.
SCELOPORUS UNDULATUS UNDULATUS|85|r21Sceloporusundulatus r21Sceloporusconsobrinus|33–36||?||The eastern fence lizard remains undulatus, but the historical nominate name spans both eastern and western records. Most later entries drop the repeated rank.|Separate the eastern comparison. Review the more westerly animals against consobrinus and other former populations.
SPHENOMORPHUS STEEREI|66|r:Parvoscincussteerei||(Stejneger, 1908)|Parvoscincus steerei|G=Parvoscincus|The Philippine skink is placed in Parvoscincus. The later CM entries agree. Earlier exchange records use the historical genus.|Retain the epithet. Check each island population against segregates before making any species replacement.
SPHENOMORPHUS VARIEGATUS|30|r:Sphenomorphusvariegatus||(Peters, 1867)|||The specialist account retains variegatus in Sphenomorphus and includes the Sulu Archipelago. CM agrees.|The generic transfer of steerei does not extend to this series. Reconcile any exchanged tags separately.
LIPINIA QUADRIVITTATA QUADRIVITTATA|26|r:Lipiniaquadrivittata||(Peters, 1867)|Lipinia quadrivittata|I=-|The Philippine species is retained without a nominate race in the current account. The later CM export uses this binomial.|Remove only the repeated epithet. Recheck island tags before resolving split lots.
DRACO QUADRASI|13|r:Dracoquadrasi||Boettger, 1893|||The account recognizes quadrasi at species rank and includes Sibuyan. The older volans combination in exchange material is relevant to the history.|Keep the current name. Test former lot letters, collector initials and the original description independently.
DRACO BIMACULATUS|17|r:Dracobimaculatus||Günther, 1864|||The two-spotted flying lizard retains bimaculatus in Draco. Mindanao is explicitly included in the specialist account.|No change to the species follows from movement of a specimen between museums.
DRACO SPILOPTERUS SPILOPTERUS|65|r:Dracospilopterus||(Wiegmann, 1834)|Draco spilopterus|I=-|The specialist account uses spilopterus without a nominate subspecies. All later CM entries drop the repeated rank.|Check individual island assignments against other Philippine flying lizards separately.
AMEIVA AUBERI SECTA|11|r:Pholidoscelisauberi||(Schwartz in Schwartz & McCoy, 1970)|Pholidoscelis auberi sectus|G=Pholidoscelis,I=sectus|The specialist list places the Isla de la Juventud form in Pholidoscelis and adopts sectus in the accepted trinomial. The CM update changes the genus but retains secta.|The account also uses secta in historical and range text. Follow the subspecies list for the proposed ending and verify boundaries against nigriventris.
AMEIVA UNDULATA|68|r:Holcosusundulatus|||?||The combination Holcosus undulatus appears in the later CM export. The specialist treatment restricts the species to part of Mexico while most of these records are Central American.|Revisit the former geographic forms and scale characters before assigning the separate species.
CRICOSAURA TYPICA|6|r:Cricosauratypica||Gundlach, 1863|||The specialist account recognizes the Cuban night lizard under this combination and places it in Xantusiidae. The two exports agree.|Check collectors and custody independently of the stable species name.
ANOLIS HOMOLECHIS|33|r:Anolishomolechis que21||(Cope, 1864)|Anolis homolechis|F=Anolidae|Follow the documented priority of Anolidae for the Cuban anole. The specialist species account and the CM binomial agree.|Change the family only. No race is assigned from the island.
ANOLIS ROQUET|9|r:Anolisroquet que21||(Bonnaterre, 1789)|Anolis roquet|F=Anolidae|The Martinique series retains roquet in Anolis. The family follows the priority treatment of de Queiroz.|The proposal does not infer an infraspecific name from the collecting station.
ANOLIS LIVIDUS|12|r:Anolislividus que21||Garman, 1887|Anolis lividus|F=Anolidae|The specialist account recognizes the Montserrat species and follows Anolidae. The family name has priority over Dactyloidae.|Family only. Keep any tag comparisons with other institutions separate.
ANOLIS SP|77|que21 r:Anolishomolechis r:Anolisroquet|||Anolis sp.|F=Anolidae|De Queiroz’s family priority result applies above species rank. Both CM exports leave the anoles at genus. Use Anolidae with the existing genus determination.|Keep the identification open at species level. The named accounts illustrate the family treatment and do not identify these animals.
REGINA ALLENI|25|r:Liodytesalleni|46|(Garman, 1874)|Liodytes alleni|G=Liodytes|The striped swamp snake is placed in Liodytes by SSAR and the specialist account. The publisher’s newer determination agrees.|Change only the genus. The former Regina label remains relevant to older museum records.
OXYRHABDIUM MODESTUM|19|r:Oxyrhabdiummodestum||(Duméril, 1853)|Oxyrhabdium modestum|F=Cyclocoridae|The specialist database places the Philippine genus in Cyclocoridae. Both CM releases retain the binomial.|Family only. A historical Colubridae placement does not create a second species.
TROPIDOPHIS PARDALIS|36|r:Tropidophispardalis|||?||The specialist account limits pardalis to Cuba and nearby islands. This series includes Bahamian material under the same name.|Separate the island groups before diagnosing the dwarf boas. Do not extend the Cuban identification to the Bahamas.
SPHAERODACTYLUS CINEREUS|38|r:Sphaerodactyluscinereus r:Sphaerodactyluselegans|||?||The current cinereus account is Haitian. Some CM records are Cuban or Floridian, and a Cuban tag occurs under elegans in Chicago.|Review island assignments and juvenile colour pattern. Separate the Haitian comparison from possible historical misidentifications.
MICRURUS CORALLINUS CORALLINUS|5|r:Micruruscorallinus|||?||The current species account drops the nominate race and does not account for the entire Colombian, Bolivian and Brazilian series under one concept.|Compare ring patterns, head markings and provenance before changing rank or species.
MICRURUS SPIXII|7|r:Micrurusspixii r:Micrurusobscurus|||?||The specialist treatment separates obscurus and restricts Bolivian spixii. The Chicago comparison preserves princeps under spixii in the original fields.|Recheck the regional determination and colour rings. An interpreted species assignment is not a specimen diagnosis.
RHINOCHEILUS LECONTEI TESSELLATUS|63|r:Rhinocheiluslecontei|50|Baird & Girard, 1853|Rhinocheilus lecontei|I=-|SSAR recognizes lecontei without geographic races. The specialist account and later CM binomial agree.|Keep tessellatus in the history. No colour morph is inferred.
MASTICOPHIS FLAGELLUM TESTACEUS|65|r:Masticophisflagellum|46|(Say in James, 1822)|||The western coachwhip retains testaceus under flagellum in both accounts. The subsequent CM release agrees.|Keep the recorded race. Check limits and intergradation where populations meet.
CNEMIDOPHORUS TIGRIS MUNDUS|64|r21Aspidoscelistigris|26|(Camp, 1916)|Aspidoscelis tigris mundus|G=Aspidoscelis|SSAR and the specialist database retain mundus under tigris in Aspidoscelis. CM likewise transfers the genus for this California series.|The subspecies is retained as recorded. This is independent of any hybrid or lineage assignment.
CNEMIDOPHORUS TIGRIS|62|r21Aspidoscelistigris|26|(Baird & Girard, 1852)|Aspidoscelis tigris|G=Aspidoscelis|The tiger whiptail moves to Aspidoscelis under both accounts. CM later uses the same binomial.|Retain species resolution. The separate California comparison does not supply a subspecies here.
CNEMIDOPHORUS INORNATUS HEPTAGRAMMUS|99|r:Aspidoscelisinornatus|24–25||?||SSAR places heptagrammus beneath arizonae. The specialist inornatus account and mixed later CM determinations cannot establish the same subspecies throughout Mexico and the southwestern US.|Revisit species limits and the paululus assignments before adopting one combination.
XANTUSIA VIGILIS VIGILIS|59|r:Xantusiavigilis|37|Baird, 1859|Xantusia vigilis|I=-|SSAR and the specialist account list vigilis at species level without the nominate subdivision. The original entry retains the historical rank.|Remove only the repeated rank within the recorded identification. Check separate lineages and nearby species in the desert night lizard complex.
BITIS NASICORNIS|59|r:Bitisnasicornis||(Shaw & Nodder, 1792)|||The specialist account retains the rhinoceros viper in Bitis. The later CM record uses the same species throughout.|Do not infer a country for material with missing origin.
IGUANA IGUANA|66|r:Iguanaiguana|||?||The archive combines localized continental and island entries with many animals of unspecified origin. Historical boundaries of the green iguana complex have changed.|Check the diagnostic characters of the northern and insular forms before choosing a narrower application.
UTA STANSBURIANA STANSBURIANA|68|r21Utastansburiana|37|(Baird & Girard, 1852)|||SSAR explicitly retains the nominate side-blotched lizard. The later CM binomial is less precise but supplies no alternative subspecies.|Keep the historical treatment under SSAR. Review individual contact populations separately.""".splitlines()


def key(k):
    return 'h23'+k.replace(':','') if ':' in k else k

def sources(cite):
    urls={}
    for stem in ('h23a','h23b','h23c','h23e','h23f','h23g','h23r','h23j'):
        for line in (BASE/(stem+'.urls')).read_text(encoding='utf8').splitlines():
            f,url=line.split('|')
            urls[Path(f).stem]=url
    used={key(k) for row in AMP+REP for k in row.split('|')[2].split() if ':' in k}
    for k in sorted(used|{'h23aStauroisnubilus','h23aRhinellahorribilis','h23aDesmognathuscampi','h23aDesmognathuscatahoula','h23aDesmognathusanicetus'}):
        t=(BASE/(k+'.txt')).read_text(encoding='utf8')
        name=' '.join(t.splitlines()[0].split()[:1 if k[4:] in {'Eurycea','Hyperolius','Fejervarya','Cryptobranchus'} else 2])
        assert name.replace(' ','')==k[4:] and name in urls[k].replace('-',' ').replace('/',' '),k
        if k.startswith('h23a'):
            cite(k,'Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.',urls[k],name+', name history, distribution and comment')
        else:
            cite(k,'Uetz, P. et al., eds. The Reptile Database. '+name+'.',urls[k],name+', classification, synonymy and geographic scope')

def refs_for(refs,keys,page):
    return refs('ipt',*(key(k) for k in keys.split()),*([('ss pp. ' if '–' in page else 'ss p. ')+page] if page else []))

def names(add,refs,NO,PRO,HOLD):
    ranks={'S':'Species','G':'Genus','F':'Family','I':'Subspecies'}
    for row in AMP+REP:
        label,n,keys,page,author,target,edits,reason,limit=row.split('|')
        delta={}
        for change in edits.split(',') if edits else []:
            rank,value=change.split('=')
            delta[ranks[rank]]={'-':'Species only','+':'Raised to species'}.get(value,value)
        assert bool(delta)==(target not in ('','?')),label
        status=HOLD if target=='?' else PRO if delta else NO
        add(label,int(n),status,reason,limit,refs_for(refs,keys,page),author,target if delta else '',delta)



EXCEPTIONS=[
 ('117837 117838 117839','HEMIDACTYLUS TURCICUS','Phyllodactylus reissi','The Ecuadorian series was redetermined by Germán Chávez in August 2025. Compare digital pads and the determination label before moving the specimen to another genus.'),
 ('91035','SMILISCA BAUDINII','Dendropsophus microcephalus','The August 1982 Belize entry has a new identification in a different genus. Compare body size, toe discs and the original determination slip.'),
 ('40549','BUFO REGULARIS','Sclerophrys pusilla','The Angolan voucher changes species as well as genus in the later release. Compare the parotoid glands and markings against both accounts.'),
 ('39328','AMBYSTOMA TIGRINUM MAVORTIUM','Ambystoma mavortium nebulosum','The Colorado record includes an earlier utahense determination. The later CM release uses nebulosum. Check annotations for this collecting event alongside CM 44843.'),
 ('44843','AMBYSTOMA TIGRINUM NEBULOSUM','Ambystoma mavortium mavortium x m. nebulosum','CM now records a cross between the nominate form and nebulosum. Check the Busack material. Do not use the pure subspecies comparison.'),
 ('53303','LACERTA LEPIDA LEPIDA','','The comparison for this June 1970 record contains no later scientific name. Reconcile the original identification and the Andalusian station before assigning the nominate form.'),
 ('50641','ELEUTHERODACTYLUS FITZINGERI','Craugastor fitzingeri','The Putumayo record is outside the northwestern Colombian distribution given by Frost. Check the side of the Andes and the identification before extending the combination.'),
 ('81800','LEPTODACTYLUS LABIALIS','Leptodactylus fragilis','The ARL entry lacks an origin. Check the original label before deciding which historical application of labialis is involved.'),
 ('84608 84609 84610 84611','LIMNONECTES LEYTENSIS','Limnonectes leytensis','Polillo lies outside the islands specified for leytensis in Frost. Verify the old number, island and comparison with other Philippine fanged frogs.'),
 ('84602','LIMNONECTES LEYTENSIS','Limnonectes leytensis','The renumbering identifies former A3385. CM questions the island of origin. Confirm provenance before accepting the identification.'),
 (' '.join(map(str,range(116094,116105))),'STAUROIS NATATOR','Staurois natator','The 1987 Ross series is from Palawan, which Frost assigns to nubilus. Both CM releases say natator. Check the USNM field series and diagnostic characters before proposing a different species.')]
HOLDS={c:(label,later) for ids,label,later,_ in EXCEPTIONS for c in ids.split()}

def amend(result,groups,opinion,refs,NO):
    def group(label):
        gid,=[i for i in result if groups[i]['name']==label]
        return gid
    g=group('STAUROIS NATATOR')
    result[g]=opinion(NO,'Frost retains Staurois natator on Mindanao. The 1982 catalogue and the individual old-number entries place the disputed horned frog citations on separate records now numbered 84517–84520.',
        'Retain the Mindanao determination. Check the eleven Palawan animals separately against nubilus. Review the duplicate flags independently of the species name.',
        refs('w16s71','h23aStauroisnubilus','ann51 McCoy & Censky (1982), p. 321','ipt'),'(Günther, 1858)')
    o=result[group('CRYPTOBRANCHUS ALLEGANIENSIS ALLEGANIENSIS')]
    o['why']='SSAR retains the eastern nominate hellbender. Frost discusses several proposed lineages and provisionally keeps the entire complex under one species. Both treatments retain alleganiensis.'
    o['refs'].update(refs('h23aCryptobranchus'))

def cases(item,refs,opinion,HOLD,PRO,out):
    keyed={row.split('|')[0]:row.split('|')[2:4] for row in AMP+REP}
    keyed['STAUROIS NATATOR']=('w16s71 h23aStauroisnubilus','')
    for ids,label,later,why in EXCEPTIONS:
        src=refs_for(refs,*keyed[label])
        for c in ids.split():
            related=''
            txt=why
            if c=='84611':
                related='3394'
                txt+=' Former A3394 here is a 1909 frog. The stejnegeri holotype CM 3394 was collected in 1912.'
                src=refs('ipt','h23aLimnonectesleytensis','cm p. 247, holotype 3394')
            item(c,'Identification conflict',txt,src,related=related,
                 specific=opinion(HOLD,'Exclude this entry from the general name decision.',
                                  'Resolve the conflicting evidence for this animal before applying a name.',src))
    for n in range(84612,84617):
        old=n-81217
        txt=f'CM explicitly records former A{old} for this September 1917 frog. The 1912 horned frog under current number {old} belongs to a different series.'
        if n==84615:txt+=' The renumbering also reports the 1917 animal missing.'
        item(n,'Number collision',txt,refs('base21','ipt','ann51 McCoy & Censky (1982), p. 321, separate stejnegeri renumbering'),related=old)
    both=refs('wh Appendix A1, p. 459, Plethodon jordani','adams23','ipt','a8metcalfi','ss p. 19')
    for c,tag in [(15808,1553),(17724,2095),(17725,2096),(17726,2097)]:
        item(c,'Voucher comparison',f'Wiens and Hoverman list this number as jordani. Adams and colleagues explicitly list it as metcalfi. The later CM determination for NBG {tag} agrees with the latter usage.',both,
            specific=opinion(PRO,'The numbered comparison and later catalogue agree with the restricted metcalfi treatment in northwestern South Carolina.',
                'Restrict the change to this record. The later analysis may reuse earlier measurements and does not establish a second examination.',both,'Brimley, 1912','Plethodon metcalfi',{'Species':'metcalfi'}))
    item('143110','Identification conflict','Wiens and Hoverman use jordani. Adams and colleagues list this exact number as metcalfi, but the later publisher entry for JAF 1621 still says jordani. Check the original determination and individual before choosing a species.',both)
    for n in (135409,135424,135427,135428):
        later='shermani' if n==135409 else 'metcalfi'
        src=refs('wh Appendix A1, p. 459, Plethodon jordani','ipt','a8'+later,'ss p. 19')
        msg=f'Wiens and Hoverman list CM {n} as jordani. The later CM release uses {later}.'
        if str(n) in out:
            out[str(n)]['text']+=' '+msg
            out[str(n)]['refs'].update(src)
        else:item(n,'Voucher comparison',msg+' Check the original field determination before applying the split.',src)
    for n in (135326,135329,135359,135360,135361,135384,135385,135386,135389,135392):
        item(n,'Voucher comparison','The same CM number appears under mississippi in both morphological datasets. Both CM releases retain that name. The studies may draw on the same measurements.',
             refs('wh Appendix A1, p. 459, Plethodon mississippi','adams23 Appendix 3, p. 30, Plethodon mississippi','ipt'))

def extra_sources(cite):
    cite('adams23','Adams, D. C., C. M. Berns, K. H. Kozak & J. J. Wiens (2009). Are rates of species diversification correlated with rates of morphological evolution? Proceedings of the Royal Society B.',
         'https://pmc.ncbi.nlm.nih.gov/articles/PMC2839962/','Electronic supplement, Appendix 3, p. 30, Plethodon metcalfi')
    cite('pa23','Pennsylvania Natural Heritage Program. Vernal pool amphibians.',
         'https://naturalheritage.dcnr.pa.gov/VernalPool_Amphibians.aspx','Northern and southern leopard frog accounts, distribution and identification')
    cite('pa23wap','Pennsylvania Game Commission and Fish and Boat Commission. Wildlife Action Plan, Appendix 1.4, amphibian and reptile accounts.',
         'https://www.pa.gov/content/dam/copapwp-pagov/en/wildlife-action-plan/documents/2025%20pa%20wap%20appendix%201.4_amphibians%20and%20reptiles_species%20accounts-final.pdf#page=131','pp. 130–136, Lithobates pipiens')


US='United States'
WEST={'Erie','Crawford','Mercer','Lawrence','Beaver','Washington','Greene','Allegheny','Butler','Warren','Westmoreland','Indiana'}
COUNTIES={
    'PLETHODON RICHMONDI':{'Virginia':{'Buchanan','Wise','Smyth','Tazewell','Russell','Grayson','Washington'},
                           'Kentucky':{'Floyd','Letcher'}},
    'PSEUDACRIS FERIARUM':{'Pennsylvania':{'Adams','Cumberland','Franklin','Perry','Huntingdon'},
                           'Maryland':{'Montgomery','Howard','Washington'},'Virginia':{'Cumberland','Rockingham'},
                           'West Virginia':{'Hardy'},'South Carolina':{'Greenville'}},
    'DESMOGNATHUS FUSCUS CONANTI':{'Alabama':{'Lamar','Fayette','Tuscaloosa','Franklin','Lawrence'},
                                  'Mississippi':{'Tishomingo'},'Tennessee':{'Decatur','Perry','Lauderdale','Giles','Lincoln'}}}
SCOPES={
    'ANOLIS SAGREI ORDINATUS':({'Bahamas'},None,'Anolis sagrei ordinatus'),
    'PSEUDACRIS FERIARUM':({US},None,'Pseudacris feriarum'),
    'PLETHODON RICHMONDI':({US},None,'Plethodon richmondi'),
    'DESMOGNATHUS FUSCUS CONANTI':({US},None,'Desmognathus conanti'),
    'LEPTODACTYLUS PODICIPINUS':({'Paraguay','Argentina','Brazil'},None,'Leptodactylus podicipinus'),
    'TROPIDOPHIS PARDALIS':({'Cuba'},None,'Tropidophis pardalis'),
    'SPHAERODACTYLUS CINEREUS':({'Haiti'},None,'Sphaerodactylus cinereus'),
    'BUFO MARINUS':({'Guyana','Suriname','Bolivia'},{'Santa Cruz','Beni','Nickerie','Saramacca','Upper Takutu-Upper Essequibo'},'Rhinella marina'),
    'AMBYSTOMA TIGRINUM MELANOSTICTUM':({US},{'Montana','Wyoming'},'Ambystoma mavortium melanostictum'),
    'SCELOPORUS UNDULATUS HYACINTHINUS':({US},{'West Virginia','Virginia','Pennsylvania','Delaware','Maryland','New Jersey','North Carolina','South Carolina'},'Sceloporus undulatus hyacinthinus'),
    'SCELOPORUS UNDULATUS UNDULATUS':({US},{'Florida','Georgia','South Carolina','North Carolina'},'Sceloporus undulatus')}

def within(label,v,later,flags):
    if label=='RANA PIPIENS':
        if v['stateProvince']!='Pennsylvania' or v['county'] not in WEST or v['country']!=US or later!='Rana pipiens':return False
    elif label in SCOPES:
        countries,regions,expected=SCOPES[label]
        if later!=expected or v['country'] not in countries or (regions and v['stateProvince'] not in regions):return False
        if label in COUNTIES and v['county'] not in COUNTIES[label].get(v['stateProvince'],()):return False
        if label=='ANOLIS SAGREI ORDINATUS' and not v['island'].strip():return False
    else:return False
    if v['typeStatus'] or v['identificationQualifier'] or v['previousIdentifications'].strip():return False
    if any(x in flags for x in ('status lead','class differs','unflagged type','mixed lead')):return False
    notes=' '.join(v[k] for k in ('occurrenceRemarks','identificationRemarks','organismRemarks','eventRemarks','locality'))
    return not twentieth.RISK.search(notes) and not any(x in notes.upper() for x in (
        'HATCHED','INTRODUCED','TRANSPORT','AQUARIUM','PET SHOP','BREEDING COLONY','PURCHASE','SHIPPED','DEALER','SUPPLY','SPHENOCEPHALA','KAUFFELDI','RAISED','BAIT','BREEDER','PROPAGAT','TADPOLE'))

def portions(current,opinion,refs,NO,PRO):
    frog=current['RANA PIPIENS']
    frog['refs'].update(refs('pa23','pa23wap'))
    frog['why']='SSAR and Frost use Lithobates pipiens. The state accounts also support that usage in western Pennsylvania. Retain the epithet for the consistent northern and western Pennsylvania determinations.'
    def limit(label,author,sources,why,caveat,target='',**changes):
        assert label not in current
        current[label]=opinion(PRO if changes else NO,why,caveat,refs('ipt',*sources),author,target,changes)
    limit('PSEUDACRIS FERIARUM','(Baird, 1854)',['ss p. 8','a8feriarum','kalmi'],
          'Both catalogues retain feriarum for this inland series within the range given by Frost, away from the Delmarva range of kalmi.',
          'Exclude coastal and ambiguous records. Check any call or genetic evidence of hybridization independently.')
    limit('PLETHODON RICHMONDI','Netting & Mittleman, 1938',['ss p. 19','rich','em'],
          'Both releases retain richmondi in these southwestern Virginia and eastern Kentucky counties within its restricted range.',
          'Keep the original type series separate. This comparison does not extend to the Ohio Valley or across the contact with electromorphus.')
    limit('DESMOGNATHUS FUSCUS CONANTI','Rossman, 1958',
          ['ss pp. 12–14','as20Desmognathusconanti','h23aDesmognathuscampi','h23aDesmognathuscatahoula','h23aDesmognathusanicetus'],
          'CM now uses conanti at species rank. The selected lowland counties of Alabama, Mississippi and Tennessee fall within the restricted range east of the Mississippi and outside the three segregates.',
          'Exclude Arkansas, Gulf Coast and eastern Tennessee records. No genomic assignment or exclusion of individual hybrids follows from this rank change.',
          'Desmognathus conanti',Species='conanti',Subspecies='Species only')
    limit('ANOLIS SAGREI ORDINATUS','Duméril & Bibron, 1837',['sixord','ss p. 72','que21'],
          'For named Bahamian islands follow the synonymy of ordinatus under sagrei reported for Poe and colleagues. Both releases retain the epithet sagrei. Use Anolidae under family name priority.',
          'The later catalogue retains the subspecies. Nicholson and colleagues recognize ordinatus as a species. Preserve the island and original rank for comparison without extrapolating from introduced populations in Florida.',
          'Anolis sagrei',Family='Anolidae',Subspecies='Species only')
    limit('LEPTODACTYLUS PODICIPINUS','(Cope, 1862)',['h23aLeptodactyluspodicipinus'],
          'Frost retains podicipinus across Paraguay, adjacent Argentina and parts of Brazil. The two CM releases agree in this part of the series.',
          'Leave Guyana and Venezuela out. Check calls and diagnostic characters before altering an individual record.')
    limit('TROPIDOPHIS PARDALIS','(Gundlach, 1840)',['h23rTropidophispardalis'],
          'The Cuban series has a consistent determination within the specialist account for pardalis.',
          'No application to Bahamian or unlocalized material is implied.')
    limit('SPHAERODACTYLUS CINEREUS','Wagler, 1830',['h23rSphaerodactyluscinereus'],
          'The Haitian material retains cinereus in both exports within the modern island distribution.',
          'Exclude Cuban and Florida records. Preserve species rank without inferring a race.')
    limit('BUFO MARINUS','(Linnaeus, 1758)',['a21Rhinellamarina','h23aRhinellahorribilis'],
          'The Bolivian lowland and Guianan comparison falls on the eastern side of the marina and horribilis split. CM subsequently uses Rhinella marina.',
          'Exclude introduced populations and poorly localized records. No application to western or Central American populations is implied.',
          'Rhinella marina',Genus='Rhinella',Species='marina')
    limit('AMBYSTOMA TIGRINUM MELANOSTICTUM','(Baird in Cooper, 1859)',['ss pp. 10–11','h23aAmbystomamavortium'],
          'SSAR lists melanostictum within the western species. Later Montana and Wyoming determinations that retain this subspecies agree.',
          'Exclude other named forms, mixed populations and reported crosses. A taxonomic combination does not demonstrate ancestry.',
          'Ambystoma mavortium melanostictum',Species='mavortium')
    for label in ('SCELOPORUS UNDULATUS HYACINTHINUS','SCELOPORUS UNDULATUS UNDULATUS'):
        limit(label,'(Bosc & Daudin in Sonnini de Manoncourt & Latreille, 1801)',['ss pp. 33–36','r21Sceloporusundulatus','r21Sceloporusconsobrinus'],
              'SSAR lists the eastern fence lizard as undulatus without the former geographic races. Both releases retain the species for this eastern subset.',
              'Remove only the lower rank. This comparison omits western records and does not assign animals to species from the former subspecies alone.',
              'Sceloporus undulatus',Subspecies='Species only')
    return current
