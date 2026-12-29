"""H025. Compare filed ranks separately from names on recipient labels."""
from pathlib import Path
import twentieth
from names24 import update

BASE=Path(__file__).resolve().parents[1]/'private'

AMP="""BUFO AMERICANUS CHARLESMITHI|47|Anaxyrusamericanus 1|(Bragg, 1954)|Anaxyrus americanus charlesmithi;G=Anaxyrus|SSAR retains Bragg’s dwarf form within americanus. The later CM combination agrees with that treatment.|Move the genus only. The subspecies follows the filed identification, without ruling out intergradation.
BUFO DEBILIS INSIDIOR|47|Anaxyrusdebilis 2|(Girard, 1854)|Anaxyrus debilis insidior;G=Anaxyrus|Frost accepts debilis in Anaxyrus. SSAR explicitly retains insidior and the later catalogue uses that combination.|Leave the subspecies as filed. SSAR does not independently delimit the Mexican series.
BUFO MICROSCAPHUS MICROSCAPHUS|38|Anaxyrusmicroscaphus 2|(Cope, 1867)|Anaxyrus microscaphus;G=Anaxyrus,I=-|Frost places the southwestern toad in Anaxyrus. SSAR uses the species without a nominate race. The Utah and Arizona origins fit that concept.|Use Frost’s publication year here. SSAR dates it to 1866 and CM still uses a trinomial. Check contact with other toads separately.
CHIROMANTIS RUFESCENS|46|Chiromantisrufescens|(Günther, 1869)||The Cameroon records fall in the West and Central African forest range and retain the same binomial in both releases.|Keep the nominal identification. Compare webbing and markings before assigning a narrower population.
ELEUTHERODACTYLUS COQUI|46|Eleutherodactyluscoqui|Thomas, 1966||Frost retains the Puerto Rican species and dates the description to 1966 despite the earlier imprint. The later CM name agrees.|No new locality or population assignment follows from this comparison.
ELEUTHERODACTYLUS CUNDALLI|39|Eleutherodactyluscundalli|Dunn, 1926||The two CM releases agree on Dunn’s Jamaican species, retained by Frost.|Check western Jamaican provenance and diagnostic characters if revisiting the identification.
Hyla chrysoscelis|46|Dryophyteschrysoscelis Dryophytesversicolor 4||?|The later record explicitly allows either of two gray treefrogs. SSAR and Frost place both in Dryophytes.|Retain the alternative identifications for the Virginia series. Ploidy or a linked call would help separate them.
RANA SEPTENTRIONALIS|45|Lithobatesseptentrionalis 7|(Baird, 1854)|Lithobates septentrionalis;G=Lithobates|SSAR and Frost place the northern mink frog in Lithobates. The later CM usage retains Rana for the same species.|Use the new combination without revising the species or assigning a subspecies.
RANA GRYLIO|40|Lithobatesgrylio 7|(Stejneger, 1901)|Lithobates grylio;G=Lithobates|Both working references retain grylio in Lithobates. Frost includes an introduction on Andros, consistent with CM 76258.|Retain the identification even where introduced. Do not infer a native distribution from the island record.
BUFO SPINULOSUS|44|Rhinellaspinulosa||?|Frost restricts spinulosa to a small part of the Andes. The later Rhinella spinulosa entries include Argentina, beyond that account.|Compare the Argentine material with segregates and review elevations and diagnoses in Bolivia before proposing any species.
ENSATINA ESCHSCHOLTZII ESCHSCHOLTZII|44|Ensatinaeschscholtzii 15|Gray, 1850||SSAR still lists the nominate form in the Ensatina complex. The later catalogue keeps the same trinomial.|Retain the filed name provisionally. Check the Oregon material and contact zones before using these records as population assignments.
SIREN LACERTINA|44|Sirenlacertina 20|Österdam, 1766||Both checklists retain the greater siren. The predominantly Florida series keeps the same determination.|Preserve species rank. Compare costal grooves and proportions when distinguishing smaller sirens.
PHRYNOGLOSSUS LAEVIS|43|Occidozygalaevis|(Günther, 1858)||The heading uses Phrynoglossus but the separate genus field already says Occidozyga. That field, the later name and Frost’s Philippine account agree.|Reconcile the display string with the filed ranks. Retain laevis provisionally across islands pending examination.
ARTHROLEPTIS POECILONOTUS|42|Arthroleptispoecilonotus|Peters, 1863||The current nominal range includes Cameroon and Congo. Both releases retain poecilonotus.|Retain the binomial in its broad sense. Test narrower assignments in this complex against calls or linked vouchers.
PSEUDACRIS NIGRITA|42|Pseudacrisnigrita 8|(LeConte, 1825)||SSAR and Frost recognize the southern chorus frog. Its coastal distribution agrees broadly with the southeastern records.|Keep the recorded species. Compare calls and check western localities before delimiting contact with related forms.
AFRIXALUS FULVOVITTATUS|41|Afrixalusfulvovittatus||?|Frost explicitly treats the Cameroon and Congo part of the distribution with lower confidence than western populations.|Retain the old string pending a diagnostic comparison of the Central African material.
CYNOPS ENSICAUDA|41|Cynopsensicauda|(Hallowell, 1861)||The Japanese sword-tailed newt retains its combination in Frost and both CM releases.|The Amami and Okinawa populations need island data for finer comparisons. No lower rank is proposed.
RANA SAHARICA|41|Pelophylaxsaharicus|(Boulenger, 1913)|Pelophylax saharicus;G=Pelophylax,S=saharicus|Frost places the Maghreb water frog in Pelophylax with masculine agreement. The later CM name agrees in Morocco and Tunisia.|The ending changes with the genus. No biological redetermination is implied.
MICROHYLA BUTLERI|40|Microhylabutleri|Boulenger, 1900||The Pahang series retains butleri within Microhyla. The specialist account includes peninsular Malaysia.|Retain the species name. Distinguishing cryptic lineages would require voucher-linked evidence.
RANA TEMPORARIA TEMPORARIA|40|Ranatemporaria|Linnaeus, 1758||Rana remains the working genus for this European frog. The later CM names preserve the nominate form in both countries.|Retain the recorded usage. Frost’s species account does not independently settle subspecies boundaries in Austria.
RHINODERMA RUFUM|40|Rhinodermarufum|(Philippi, 1902)||Frost retains the Chilean taxon provisionally and flags uncertainty about its status. Both catalogue releases use rufum.|Keep the name of the historical material. No inference about present survival follows.
CONRAUA CRASSIPES|39|Conrauacrassipes|(Buchholz & Peters, 1875)||Frost retains crassipes in Conrauidae and includes southern Cameroon. The later CM name agrees.|Retain the binomial without refining the origin or inferring a genetic lineage.
ELACHISTOCLEIS OVALIS|39|Elachistocleisovalis||?|Frost treats ovalis as a name of uncertain application. Its historical use across several countries does not define a modern population.|Recheck ventral pattern, calls and locality against individually diagnosed species. Preserve the original name as history.
LEPTOPELIS NOTATUS|39|Leptopelisnotatus Leptopelisboulengeri|(Peters, 1875)||The forest range of notatus includes Cameroon. The later catalogue agrees for most records. Two conflicting entries are treated individually.|No new assignment to a sympatric species follows from range alone.
LYSAPSUS LIMELLUS|39|Pseudislimellum|(Cope, 1862)|Pseudis limellum;G=Pseudis,S=limellum|Frost includes the former Lysapsus in Pseudis and uses limellum. The later catalogue has the same ending but retains Lysapsus.|Follow Frost for this combination. Preserve the competing genus in the comparison and check basin-level identifications separately.
PSEUDACRIS STRECKERI STRECKERI|39|Pseudacrisstreckeri 8|Wright & Wright, 1933|Pseudacris streckeri;I=-|SSAR lists streckeri at species rank without a nominate race. The later series agrees and is mostly from Texas and Oklahoma.|Remove the redundant third word. Do not extend this treatment to the separate illinoensis series.""".splitlines()


REP="""TERRAPENE ORNATA ORNATA|48|Terrapeneornata 63|(Agassiz, 1857)|Terrapene ornata;I=-|SSAR reviews the weak distinction from luteola and lists ornata without subspecies. The specialist account also uses a binomial.|CM retains a trinomial. Collapse only the third rank and preserve the original geographic label.
AMEIVA AMEIVA|47|Ameivaameiva Ameivaatrigularis||?|The old giant ameiva concept included forms since separated. This group includes Paraguay and records without usable origins.|Revisit regional identity and scale characters before accepting the restricted species across this set.
ANOLIS CRISTATELLUS|47|Anoliscristatellus anold|Duméril & Bibron, 1837|Anolis cristatellus;F=Anolidae|Use Anolidae following de Queiroz. The specialist treatment retains cristatellus and includes Puerto Rico and the Virgin Islands. The later CM records match.|The offshore populations do not require a new rank for these binomials.
MICRURUS DIASTEMA|47|Micrurusdiastema Micrurusapiatus||?|The specialist accounts separate apiatus in parts of Guatemala from the older composite diastema. Shared country names cannot resolve that split.|Compare locality, ventral counts and ring pattern for the Guatemalan and Belizean series.
OXYBELIS FULGIDUS|47|Oxybelisfulgidus|(Daudin, 1803)||The current green vinesnake account retains fulgidus in Mexico and Central America. Both CM lists agree.|Do not apply revisions of brown vinesnakes to the green animals on name similarity.
BOTHROPS ASPER|46|Bothropsasper|(Garman, 1883)||The Mexican and Belizean material is consistent with the specialist concept of asper. The later record retains it.|Keep the binomial without assigning geographic lineages.
CEMOPHORA COCCINEA COPEI|46|Cemophoracoccinea 38–39|Jan, 1863||SSAR lists copei under coccinea. Both CM versions retain it in the eastern series.|Keep the existing rank. Pattern and contact with the nominate form remain identification questions.
HOLBROOKIA PROPINQUA PROPINQUA|46|Holbrookiapropinqua 29|Baird & Girard, 1852||SSAR and the specialist account retain the nominate form, consistent with the Texas series.|No extension to the Mexican form piperata is implied.
LAMPROPHIS OLIVACEUS|46|Boaedonolivaceus|(Duméril, 1856)|Boaedon olivaceus;F=Lamprophiidae,G=Boaedon|The specialist classification moves the olive house snake to Boaedon in Lamprophiidae. The Central and West African series now uses that genus at CM.|This changes the classification of the recorded species. It does not diagnose adjacent forest populations.
NERODIA CYCLOPION|46|Nerodiacyclopion 47|(Duméril, Bibron & Duméril, 1854)||SSAR and the reptile account list cyclopion at species level. Both releases agree for this predominantly western Gulf series.|Retain species rank without extending it to the Florida green watersnake.
NERODIA FASCIATA CONFLUENS|46|Nerodiafasciata 47|(Blanchard, 1923)||SSAR retains confluens within fasciata, consistent with the lower Mississippi and Texas records.|Keep the third rank on the existing identification. Set aside the conflicting Florida record.
AHAETULLA NASUTA|45|Ahaetullanasuta||?|The current account separates much of the mainland material historically included with the Sri Lankan species.|Check the Indian series for the diagnostic snout, scales and colour of the regional segregates.
BRACHYMELES BOULENGERI BOULENGERI|45|Brachymelesboulengeri||?|Several former races now have separate treatments. Three later CM identifications stop at Brachymeles.|Check the islands, digit counts and original determinations before replacing the old nominate form.
CNEMIDOPHORUS DEPPII DEPPII|45|Aspidoscelisdeppii|(Wiegmann, 1834)|Aspidoscelis deppii deppii;G=Aspidoscelis|The reptile account retains nominate deppii within Aspidoscelis, matching CM’s later combination.|Transfer the genus only. Verify local race boundaries separately.
CROTALUS DURISSUS TZABCAN|45|Crotalustzabcan|Klauber, 1952|Crotalus tzabcan;S=tzabcan,I=+|The Mexican series now bears Klauber’s epithet at species rank in the specialist account and CM’s later catalogue.|Raise this named form only. No change is inferred for other durissus populations.
ELGARIA COERULEA|45|Elgariacoerulea|(Wiegmann, 1828)||The specialist account retains the northern alligator lizard in Elgaria. California is within its range and both releases agree.|Retain species rank for the name comparison. Unlocalized material cannot establish a range.
EUNECTES MURINUS|45|Eunectesmurinus||?|Almost all records lack country information. The green anaconda account discusses the dispute over lineage boundaries.|Preserve murinus as filed and recover origins before considering northern and southern allocations.
ANOLIS OPHIOLEPIS|44|Anolisophiolepis Anolisbremeri anold|Cope, 1861|Anolis ophiolepis;F=Anolidae|Use Anolidae following de Queiroz. The specialist account explicitly includes Isla de la Juventud in the range of ophiolepis. The consistent Cuban names can stand.|Review the conflicting Cuban identification and the Florida provenance individually.
CYRTOPODION SCABER|44|Cyrtopodionscabrum|(Heyden, 1827)|Cyrtopodion scabrum;S=scabrum|The specialist account traces the original scaber and uses scabrum in Cyrtopodion. CM now uses that spelling, including for the introduced Texas series.|Change the ending only. No inference about native origin is intended.
HYDROPHIS FASCIATUS|44|Hydrophisfasciatus Hydrophisatriceps||?|The specialist accounts include the Philippines for both fasciatus and atriceps, historically combined.|Check head markings, body proportions and scale counts before accepting a narrower determination.
LAMPROPELTIS TRIANGULUM ELAPSOIDES|44|Lampropeltiselapsoides 44|(Holbrook, 1838)|Lampropeltis elapsoides;S=elapsoides,I=+|SSAR and the specialist account recognize the scarlet kingsnake at species rank. CM’s later names agree.|Use the named form for this rank change. Keep the explicit intergrade separate.
MASTICOPHIS FLAGELLUM FLAGELLUM|44|Masticophisflagellum 46|(Shaw, 1802)||Both references retain the nominate coachwhip in Masticophis, consistent with the later catalogue.|Retain the filed subspecies. Compare contact populations before drawing range limits.
UTA STANSBURIANA|44|Utastansburiana|Baird & Girard, 1852||The Great Basin and California records retain the species binomial used in the specialist account.|No island or mainland subspecies is inferred from this name.
COLEONYX VARIEGATUS|43|Coleonyxvariegatus|(Baird, 1858)||The specialist account accepts the western banded gecko under the filed name and includes Arizona. The later catalogue agrees.|This is a name check only for animals without origin data. No narrower rank is assigned.
COPEOGLOSSUM NIGROPUNCTATUM|43|Copeoglossumnigropunctatum|(Spix, 1825)||Both catalogue versions already use the specialist combination for this South American skink.|Keep the current epithet and genus. No population or reproductive character is inferred.
CROTALUS SCUTULATUS SCUTULATUS|43|Crotalusscutulatus 41|(Kennicott, 1861)||SSAR retains nominate scutulatus although most later CM entries stop at species.|The shorter later names alone are insufficient to erase a recognized subspecies. Retain the historical precision provisionally.
LAMPROPELTIS GETULA CALIFORNIAE|43|Lampropeltiscaliforniae 44|(Blainville, 1835)|Lampropeltis californiae;S=californiae,I=+|Both references elevate californiae from the old getula complex. The later catalogue agrees throughout this named series.|Transfer the recorded name only. Verify ancestry separately in Arizona and in animals without wild provenance.
NERODIA SIPEDON PLEURALIS|43|Nerodiasipedon 48|(Cope, 1892)||SSAR retains pleuralis as a subspecies of sipedon. The later records use the same trinomial.|Keep the rank pending evidence from pattern and scale counts in contact areas.
RHINOCHEILUS LECONTEI LECONTEI|43|Rhinocheiluslecontei 50|Baird & Girard, 1853|Rhinocheilus lecontei;I=-|The current SSAR list and reptile account use species rank without a nominate subdivision. CM retains the older trinomial.|Preserve the recorded geographic form in history. Do not reassign individual colour variants.
SCELOPORUS MINOR|43|Sceloporusminor|Cope, 1885||The specialist account accepts minor as a species in Mexico and the later CM determinations agree.|Retain the specific name. Distinguishing local races would require examination.
THAMNOPHIS SAURITUS SACKENII|43|Thamnophissaurita 53|(Kennicott, 1859)|Thamnophis saurita sackenii;S=saurita|SSAR recognizes sackenii within saurita. The revised species spelling is also used by CM.|Correct the species ending only. Keep the Louisiana identification separate for diagnostic review.
GEKKO GECKO GECKO|42|Gekkogecko|(Linnaeus, 1758)||The reptile account recognizes nominate gecko and both releases retain it for these Philippine entries.|Retain the existing rank. The catalogue cannot distinguish wild from transported origins by name.
NERODIA ERYTHROGASTER TRANSVERSA|42|Nerodiaerythrogaster 47|(Hallowell, 1852)||SSAR’s ninth edition reinstates transversa and the specialist database lists it. The later CM binomial is less precise.|Keep the original rank provisionally. The Alabama result discussed by SSAR cannot define Mexican subspecies boundaries.
SCELOPORUS GRACIOSUS GRACILIS|42|Sceloporusgraciosus 34|Baird & Girard, 1852||The specialist list and SSAR recognize gracilis. The later series mostly retains this usage.|Review the two Washington animals independently because their later names lack the third rank.
AMEIVA UNDULATA PARVA|41|Holcosusparvus Holcosusundulatus|(Barbour & Noble, 1915)|Holcosus parvus;G=Holcosus,S=parvus,I=+|The Guatemalan form parva is treated as the species Holcosus parvus. CM uses Holcosus but keeps parvus subordinate to undulatus.|Follow the specialist rank for the named form. Verify the scalation and original station independently.
DRYMARCHON CORAIS MELANURUS|41|Drymarchonmelanurus 42|(Duméril, Bibron & Duméril, 1854)|Drymarchon melanurus;S=melanurus,I=+|The specialist account includes Mexico and Central America in melanurus. SSAR and the later records recognize species rank.|Raise the named form without assigning any new infraspecific taxon.""".splitlines()

REP+="""HEMIDACTYLUS SP|41|Hemidactylustriedrus|||Both CM releases stop at the same recognized gekkonid genus. Even the Indian material could include several species.|Retain the genus only. Do not import the comparison species into any of these records.
HEMIDACTYLUS TRIEDRUS|41|Hemidactylustriedrus||?|The current account restricts the range in India. The earlier geographic concept included additional lineages.|Check tubercle arrangement, pore counts and regional origin before assigning a segregate.
SAURODACTYLUS MAURITANICUS BROSSETI|41|Saurodactylusbrosseti|Bons & Pasteur, 1957|Saurodactylus brosseti;S=brosseti,I=+|The specialist account places the name-bearing locality in southwestern Morocco and recognizes brosseti as a species. CM now uses that rank in the Agadir series.|Use the named form. Check the original sites and diagnostic characters before allocating recently split populations.
THAMNOPHIS SAURITUS SEPTENTRIONALIS|41|Thamnophissaurita 53|Rossman, 1963|Thamnophis saurita septentrionalis;S=saurita|SSAR retains Rossman’s northern form under saurita. Both the specialist account and the later catalogue use this species spelling.|Correct the ending while retaining the original subspecies.
BUNGARUS FASCIATUS|40|Bungarusfasciatus||?|The specialist range includes the principal Thai series but the origins span widely separated regions and include poorly localized material.|Compare western South Asian provenance and banding independently from the Southeast Asian series.
CARETTA CARETTA|40|Carettacaretta 55|(Linnaeus, 1758)||The loggerhead binomial is recognized by SSAR and the specialist account. Both CM versions agree.|Retain the name without inferring a nesting population from a stranding or preparation site.
ELAPHE CLIMACOPHORA|40|Elapheclimacophora|(Boie, 1826)||The Japanese ratsnake retains Elaphe in the specialist account. The later CM identification agrees.|Retain the name without assigning origin to entries lacking country information.
LYCODON AULICUS|40|Lycodonaulicus Lycodoncapucinus||?|The specialist account for capucinus includes the Philippines. The historical aulicus series combines Philippine and South Asian material.|Examine head scales and pattern before reidentifying the older Philippine series, including the LSU transfer.
MALPOLON MONSPESSULANUS MONSPESSULANUS|40|Malpolonmonspessulanus Malpoloninsignitus|(Hermann, 1804)|Malpolon monspessulanus monspessulanus;F=Psammophiidae|Move the family to Psammophiidae. The specialist account recognizes the nominate form in Iberia and southern France, consistent with the principal series.|Keep the North African origins out of this comparison and verify the separate species limits there.
SCELOPORUS VARIABILIS VARIABILIS|40|Sceloporusvariabilis||?|The specialist account omits the nominate rank and restricts the species more narrowly than this multinational series.|Check the Nicaraguan and Honduran entries against the regional segregates before collapsing the third rank.
AMEIVA AMEIVA MELANOCEPHALA|39|Ameivaatrigularis Ameivaameiva|Garman, 1887|Ameiva atrigularis;S=atrigularis,I=-|The specialist synonymy places the Venezuelan name melanocephala under atrigularis. The later records use that species.|Apply the synonymy to the named form only. Examine the Guárico records independently of this nomenclatural comparison.
ANOLIS CRASSULUS|39|Anoliscrassulus anold|Cope, 1864|Anolis crassulus;F=Anolidae|Use Anolidae following de Queiroz. The specialist account retains Cope’s name for Guatemala, the source of the principal series.|The two Honduran determinations fall outside the listed countries and are held for review.
ANOLIS LIMIFRONS|39|Anolislimifrons Anolisapletophallus||?|The later release splits this series between limifrons and the Panamanian apletophallus. Both have specialist accounts.|Compare the eight changed entries with the original vouchers and diagnostic characters before extending either name.
ATRETIUM SCHISTOSUM|39|Atretiumschistosum|(Daudin, 1803)||The specialist account retains schistosum in Atretium for Sri Lanka and India. Both catalogue versions agree.|Follow the database’s broad colubrid family with natricine placement. Do not infer a narrower origin.
CONOPHIS LINEATUS CONCOLOR|39|Conophislineatus|(Cope, 1867)||The specialist account recognizes concolor under lineatus and both CM releases use it for this Mexican series.|Keep the original rank. Verify striping independently for ambiguous material.
FARANCIA ABACURA REINWARDTII|39|Faranciaabacura 42|Schlegel, 1837||SSAR retains reinwardtii under abacura. The western Gulf series uses that treatment in both releases.|No new assignment is made in zones of contact with eastern populations.
GOPHERUS POLYPHEMUS|39|Gopheruspolyphemus 58|(Daudin, 1802)||Both references recognize polyphemus and include Florida. The later catalogue agrees.|Use SSAR’s date. The reptile account dates the name to 1801. Avoid inferring provenance for unlocalized animals.
LAMPROPELTIS GETULA SPLENDIDA|39|Lampropeltissplendida Lampropeltiscaliforniae 44–45|(Baird & Girard, 1853)|Lampropeltis splendida;S=splendida,I=+|The desert kingsnake is recognized as a species. The later catalogue agrees for 37 records.|Exclude the two contrasting Arizona identifications. The proposal concerns the named form and does not diagnose admixture.
PHRYNOSOMA PLATYRHINOS|39|Phrynosomaplatyrhinos|Girard, 1852||Both lists use the specialist binomial for the desert horned lizard.|Keep the filed name without assigning a subspecies to poorly localized material.
SYMPHIMUS MAYAE|39|Symphimusmayae|(Gaige, 1936)||The specialist treatment retains mayae in Symphimus and includes the Yucatán region. Both versions agree on the name.|This preserves the Mexican series without assigning a finer population.
CROTAPHYTUS COLLARIS|38|Crotaphytuscollaris|(Say, 1822)||The specialist spelling is Crotaphytus collaris. Almost all later records agree, many without locality data.|Retain the filed name and separate the anomalous West Virginia record. No range is inferred from unlocalized material.
ELAPHE OBSOLETA LINDHEIMERI|38|Pantherophisobsoletus Pantherophisalleghaniensis 48–49||?|The old Texas ratsnake name includes material on both sides of the Mississippi. The later release also uses spiloides for one animal.|Compare the western subset separately. Do not transfer the mixed Louisiana series as a unit.
ALSOPHIS VUDII VUDII|20|Cubophisvudii|(Cope, 1862)|Cubophis vudii vudii;G=Cubophis|The specialist account retains the nominate form in Cubophis. The later Bahamian determinations agree.|Change the genus only. The Bimini attribution on the possible LSU recipient requires a separate island check.
CHARINA REINHARDTII|27|Calabariareinhardtii|(Schlegel, 1851)|Calabaria reinhardtii;G=Calabaria|The specialist account places the African species in Calabaria, as in the later catalogue.|Use the broad boid classification for consistency. The account also notes Calabariidae as an alternative.
ANILIUS SCYTALE|10|Aniliusscytale|(Linnaeus, 1758)||The South American coral pipesnake retains its binomial in the reptile account and both catalogue versions.|Retain species rank without assigning a subspecies from the Bolivian locality.
LIOPHIS MILIARIS|20|Erythrolamprusmiliaris|(Linnaeus, 1758)|Erythrolamprus miliaris;G=Erythrolamprus|The specialist account accepts miliaris in Erythrolamprus. The later CM release uses this genus across the southern series.|This is a recombination. Keep the historical Liophis usage on exchange records.
OXYRHOPUS RHOMBIFERA|1|Oxyrhopusrhombifer|Duméril, Bibron & Duméril, 1854|Oxyrhopus rhombifer;S=rhombifer|The specialist spelling is rhombifer. CM’s later entry and the LSU comparison have the same ending.|Correct the epithet only. The precise locality wording remains a separate custody question.
WAGLEROPHIS MERREMI|35|Xenodonmerremii|(Wagler, 1824)|Xenodon merremii;G=Xenodon,S=merremii|The specialist account uses Xenodon with the double-i spelling of merremii. The later catalogue agrees.|Recombine the recorded species and correct its spelling. A genus-only recipient entry cannot verify a species.
HYPSIRHYNCHUS FEROX|10|Hypsirhynchusferox|Günther, 1858||The Hispaniolan racer retains ferox in Hypsirhynchus. Both catalogue versions agree.|Keep the recorded binomial. Check island provenance for any locality correction.
EPICRATES FORDII|17|Chilabothrusfordii|(Günther, 1861)|Chilabothrus fordii;G=Chilabothrus|The specialist account and later CM records use Chilabothrus for the Haitian boa.|Retain the double-i ending in the CM ranks. Do not import a recipient spelling.
ERYTHROLAMPRUS AESCULAPII|15|Erythrolamprusaesculapii Erythrolamprusbizona||?|Bizona and aesculapii are separate in the current accounts. A likely LSU counterpart to a Colombian specimen carries the former name.|Review the Colombian labels and diagnostic band pattern individually before proposing a redetermination.
PHILODRYAS SP|1|Philodryasolfersii|||The two CM releases identify only Philodryas. The specialist account recognizes the genus and includes olfersii, a possible recipient determination.|Retain genus rank. There is insufficient evidence for a species identification.""".splitlines()


AMP+="""PLETHODON VENTRALIS|38|Plethodonventralis 19|Highton, 1997||Frost and SSAR retain the southern zigzag salamander. The range includes northern Alabama and the French Broad valley of western North Carolina.|Retain ventralis. Check upland limits before distinguishing other zigzag salamanders.
HYLA VERSICOLOR|37|Dryophytesversicolor Dryophyteschrysoscelis 4||?|The later determinations allow either gray treefrog. The two modern accounts distinguish diploid and tetraploid species in Dryophytes.|Preserve the alternatives. Check linked calls or ploidy before retaining versicolor alone.
SCAPHIOPUS HOLBROOKII|37|Scaphiopusholbrookii 9|(Harlan, 1835)||The eastern spadefoot remains holbrookii in both authorities. Virginia is within its range.|Retain the binomial. Treat historical hurterii separately.
SPEA INTERMONTANA|37|Speaintermontana 9|(Cope, 1883)||The western series agrees in both records with the recognized Great Basin spadefoot.|No assignment to an adjacent desert species is inferred.
AMBYSTOMA SP|36|Ambystoma 10|Tschudi, 1838||The family and genus are consistent with Frost. The later catalogue also stops at Ambystoma.|Leave species blank, including for larvae and populations with possible hybrid ancestry.
BUFO MAURITANICUS|36|Sclerophrysmauritanica|(Schlegel, 1841)|Sclerophrys mauritanica;G=Sclerophrys,S=mauritanica|Frost places this North African toad in Sclerophrys. The feminine ending agrees with the later catalogue.|The changed ending follows the genus. Keep the same species concept.
COLOSTETHUS NUBICOLA|36|Silverstoneianubicola|(Dunn, 1924)|Silverstoneia nubicola;G=Silverstoneia|Frost follows the segregation of Silverstoneia from the old broad Colostethus. Both CM records indicate the same Panamanian species.|Recombine only. Compare related mainland forms if the identification is questioned.
HYLA PULCHELLA PULCHELLA|36|Boanapulchella|(Duméril & Bibron, 1841)|Boana pulchella;G=Boana,I=-|The Brazilian series is now catalogued at species rank in Boana. Frost accepts that binomial.|Retire the nominate rank here. Verify the original collecting sites in the wider group separately.
PHILAUTUS SP|36|Philautus||?|The revised concept of Philautus no longer accommodates the full historical South Asian usage. The later records still stop at genus.|Check the Indian and Sri Lankan labels against regional shrub frog revisions. No species is supplied.
PHYSALAEMUS FUSCOMACULATUS|36|Physalaemusbiligonigerus|(Cope, 1861)|Physalaemus biligonigerus;F=Leptodactylidae,S=biligonigerus|Frost lists historical usage of fuscomaculatus under biligonigerus in Leiuperinae of Leptodactylidae. The later catalogue agrees on the binomial.|Use the later species interpretation conditionally. Check the Brazilian origins against the history of confusing applications of this name.
Dendropsophus microcephalus|35|Dendropsophusmicrocephalus Rhinellamarina|(Cope, 1886)||Frost retains this lowland treefrog from Mexico through Central America into South America. The later determinations mostly agree.|Check the Belize entry with a cross-family discrepancy individually.
EPIPEDOBATES PICTUS|35|Ameeregapicta|(Tschudi, 1838)|Ameerega picta;G=Ameerega,S=picta|Frost places the original painted poison frog in Ameerega with feminine picta. CM now uses the same combination.|Follow the documented recombination. Do not infer population identity throughout the complex.
SCAPHIOPUS HOLBROOKII HURTERII|35|Scaphiopushurterii Scaphiopusholbrookii 9|Strecker, 1910|Scaphiopus hurterii;S=hurterii,I=+|Both authorities recognize the western form as a species. The later catalogue agrees.|Apply to the named form only. Compare individual animals near the eastern range limit.
SMILISCA PHAEOTA|35|Smiliscaphaeota|(Cope, 1862)||Frost retains phaeota through Panama into Colombia and both CM releases use the same name.|Retain the recorded combination. No subspecies is inferred.
BUFO VIRIDIS VIRIDIS|34|Bufotesboulengeri Bufotesviridis||?|CM now separates the old green toad series into three names. The North African and eastern European groups cannot share a single replacement.|Compare the Tunisian material with boulengeri and evaluate eastern European contact zones separately.
HYLA PICTA|34|Tlalocohylapicta|(Günther, 1901)|Tlalocohyla picta;G=Tlalocohyla|Frost recognizes the Mexican treefrog in Tlalocohyla and traces the old Hyla name. Later CM usage agrees.|Move the genus while retaining the epithet and family.
AMBYSTOMA LATERALE|33|Ambystomalaterale 10|Hallowell, 1856||The northern series retains the blue-spotted salamander name recognized in SSAR and Frost.|Retain the nominal species without inferring ploidy or excluding unisexual lineages.
PLEURODEMA BRACHYOPS|33|Pleurodemabrachyops|(Cope, 1869)|Pleurodema brachyops;F=Leptodactylidae|Frost places Pleurodema in Leptodactylidae, subfamily Leiuperinae, and reports introductions on Bonaire.|Move the family only. An island record need not represent a native population.
SCINAX STAUFFERI|33|Scinaxstaufferi Smiliscabaudinii|(Cope, 1865)||The lowland Central American species remains in Scinax. The later record agrees apart from one Belize animal.|Review the individual discrepancy against the neighboring field numbers.
BUFO FERNANDEZAE|32|Rhinelladorbignyi|(Duméril & Bibron, 1841)|Rhinella dorbignyi;G=Rhinella,S=dorbignyi|Frost places fernandezae in the synonymy of dorbignyi. The later museum records use Rhinella but preserve the former species distinction.|Follow the synonymy as a name comparison. Preserve the original distinction for work on contact and call variation.
HOPLOBATRACHUS CRASSUS|32|Hoplobatrachuscrassus|(Jerdon, 1853)||The species is retained by Frost for both India and Sri Lanka. The later name agrees.|Use the filed binomial. Check diagnostic characters separately from those of tigerinus.
PHYLLOMEDUSA HYPOCONDRIALIS|32|Pithecopushypochondrialis Pithecopusazureus|(Daudin, 1800)|Pithecopus hypochondrialis;F=Phyllomedusidae,G=Pithecopus|Frost places the Guianan and Amazonian species in Pithecopus and Phyllomedusidae. The later name agrees for the northern series.|Hold the Bolivian and Paraguayan material apart for comparison with azureus. No change to the original spelling is implied by case alone.
PHYSALAEMUS ALBONOTATUS|32|Physalaemusalbonotatus|(Steindachner, 1864)|Physalaemus albonotatus;F=Leptodactylidae|Frost places this Paraguayan and Argentine species in the leiuperine subfamily within Leptodactylidae.|Move the family only. The later species identification agrees.""".splitlines()

REP+="""GONATODES ALBOGULARIS FUSCUS|38|Gonatodesalbogularis|(Hallowell, 1855)||The specialist account retains fuscus. Most later CM records preserve it for this Central American series.|Do not infer rejection of a recognized race from four shortened binomials.
HOLBROOKIA MACULATA MACULATA|38|Holbrookiamaculata 29|Girard, 1851||SSAR retains the nominate form. The later entries alternate between that rank and species alone.|Preserve the historical assignment. Verify the more southern populations before drawing race boundaries.
UMA EXSUL|38|Umaexsul|Schmidt & Bogert, 1947||Both releases match the recognized Coahuila dune lizard. The specialist range includes the state recorded throughout this series.|Retain exsul without assigning a particular dune system.
AMPHIESMA STOLATA|37|Amphiesmastolatum|(Linnaeus, 1758)|Amphiesma stolatum;S=stolatum|The specialist account and later CM entries use the neuter ending in Amphiesma.|Correct agreement only. Retain the natricine in the broad colubrid family used here.
ARIZONA ELEGANS|37|Arizonaelegans|Kennicott, 1859||The specialist account retains elegans on both sides of the Mexican border. The later CM name agrees.|No finer geographic form is proposed.
DIPSOSAURUS DORSALIS|37|Dipsosaurusdorsalis 27|(Baird & Girard, 1852)||The binomial agrees with SSAR and the specialist account, including the Arizona range.|Keep this species-only group separate from records carrying a nominate race.
LAMPROPELTIS TRIANGULUM AMAURA|37|Lampropeltistriangulum Lampropeltisgentilis 44–45||?|The old milk snake name spans the Texas and Louisiana region where the revised concepts need comparison. Later CM entries stop at triangulum.|Check each population against the limits of gentilis. A shorter label cannot decide the split.
LATICAUDA COLUBRINA|37|Laticaudacolubrina|(Schneider, 1799)|Laticauda colubrina;F=Elapidae|The specialist account places sea kraits in the elapid subfamily Laticaudinae. The later binomial agrees.|Change the family only. The comparison does not identify a marine population.
LEPTOPHIS PICTUS|37|Dendrelaphispictus Dendrelaphismarenae||?|The historical combination is now Dendrelaphis pictus in the catalogue. The specialist treatments separate marenae in the Philippines.|Compare island and diagnostic scale characters before applying either name.
MABUYA MACULILABRIS|37|Trachylepismaculilabris|(Gray, 1845)|Trachylepis maculilabris;G=Trachylepis|The African skink retains maculilabris in Trachylepis. The later museum names agree.|Transfer only the genus. No segregate is inferred from the collection country.
OPHISAURUS ATTENUATUS ATTENUATUS|37|Ophisaurusattenuatus 29|Baird in Cope, 1880||SSAR retains the western subspecies. The later binomials alone do not contradict that nomenclature.|Review the three explicit changes to eastern longicaudus separately. Follow SSAR on authorship.
Opipeuter xestus|37|Proctoporusxestus|(Uzzell, 1969)|Proctoporus xestus;G=Proctoporus|Both Bolivian departments occur in the specialist account of Proctoporus xestus. CM now uses that combination.|Use the genus transfer without inferring separate departmental lineages.
PODARCIS MURALIS MURALIS|37|Podarcismuralis||?|An agreement between catalogue versions does not test the nominate assignment in Iberian versus central European populations.|Check the Spanish origins against the regional treatment and evaluate introductions before changing rank.
POLYCHRUS ACUTIROSTRIS|37|Polychrusacutirostris|Spix, 1825||The specialist account retains the South American species and genus. Both releases agree.|No new subspecies or assignment to a local population is proposed.
SEMINATRIX PYGAEA PYGAEA|37|Seminatrixpygaea 51|(Cope, 1871)||SSAR cites genomic support for returning pygaea from Liodytes to Seminatrix. The specialist account also retains the nominate form.|Retain the original genus despite the later Liodytes combination. Check race limits within Florida independently.
ELAPHE GUTTATA EMORYI|36|Pantherophisemoryi Pantherophisguttatus 48|(Baird & Girard, 1853)|Pantherophis emoryi;G=Pantherophis,S=emoryi,I=+|Both references recognize the Great Plains ratsnake as emoryi in Pantherophis. The later catalogue agrees for 34 entries.|Hold the two later guttatus identifications apart. Do not assign a new geographic race.
GEOPHIS RHODOGASTER|36|Geophisrhodogaster|(Cope, 1868)||Guatemala is within the specialist range. The revised catalogue retains the same earth snake name.|Preserve the existing species pending diagnostic evidence for any narrower assignment.
MASTICOPHIS FLAGELLUM|36|Masticophisflagellum 46|(Shaw, 1802)||Both authorities retain flagellum in Masticophis. The Mexican and US series remains at species rank.|Do not extend the separate nominate comparison to these binomials.
PALMATOGECKO RANGEI|36|Pachydactylusrangei|(Andersson, 1908)|Pachydactylus rangei;G=Pachydactylus|The specialist account places the Namib web-footed gecko in Pachydactylus. Both CM versions identify rangei.|Change only the genus for the Namibian series.
PHILOTHAMNUS HETERODERMUS|36|Philothamnusheterodermus|(Hallowell, 1857)||The Central African series retains the specialist binomial in both releases.|Keep the name provisionally. Check individual scale counts against related green snakes.
PSEUDEMYS PENINSULARIS|36|Pseudemyspeninsularis 61|Carr, 1938||SSAR and the reptile account accept peninsularis as a species. The series is principally Floridian.|Review the Alabama record separately. Retaining the name does not establish origins for unlocalized animals.
SCELOPORUS VARIABILIS TEAPENSIS|36|Sceloporusteapensis|Günther, 1890|Sceloporus teapensis;S=teapensis,I=+|The specialist treatment recognizes the former teapensis subspecies as a species in Mexico and Belize. The later names agree.|Raise this named form only. Keep other variabilis records separate.
TERRAPENE ORNATA|36|Terrapeneornata 63|(Agassiz, 1857)||SSAR recognizes ornata without dividing the plains populations. Both catalogue entries already use the binomial.|Retain species rank without adding the nominate subspecies.
BITIS GABONICA|35|Bitisgabonica|(Duméril, Bibron & Duméril, 1854)||The specialist account recognizes gabonica in Central Africa, including the principal Congo series.|Retain the filed name as a comparison only for animals lacking precise origins.
BOGERTOPHIS SUBOCULARIS|35|Bogertophissubocularis 38|(Brown, 1901)||SSAR and the specialist account agree on Bogertophis subocularis. The Mexican material retains this name.|Use SSAR’s 1901 date. The specialist account gives 1902. No subspecies is inferred.
LAMPROPELTIS CALLIGASTER CALLIGASTER|35|Lampropeltiscalligaster 44|(Harlan, 1827)|Lampropeltis calligaster;I=-|The prairie kingsnake is listed without a nominate subspecies following the separation of the mole kingsnakes. CM retains the trinomial.|Remove the third rank only for the named prairie form.
MABUYA CARINATA|35|Eutropiscarinata|(Schneider, 1801)|Eutropis carinata;G=Eutropis|The specialist treatment transfers the South Asian keeled skink to Eutropis. Later CM usage agrees.|Change genus only. Check the island material for any subsequent redetermination independently.
MICROLOPHUS PERUVIANUS|35|Microlophusperuvianus||?|The specialist range includes western Peru. All sixteen Chilean records were reduced to genus in the later catalogue.|Compare the Chilean material with local species before accepting peruvianus for the whole series.
SONORA SEMIANNULATA|35|Sonorasemiannulata|Baird & Girard, 1853||The reptile account retains the groundsnake name across the southwestern states represented here. The later records agree.|Keep species rank. Colour variants alone do not diagnose subspecies.
THAMNOPHIS ORDINOIDES|35|Thamnophisordinoides 53|(Baird & Girard, 1852)||The Pacific Northwest range and retained binomial agree with SSAR and the specialist account.|Keep the filed species without assigning local morphs.
AMEIVA ATRIGULARIS|34|Ameivaatrigularis|Garman, 1887||The specialist account anchors atrigularis in Trinidad and the later CM series already uses the species name.|Retain this combination separately from former melanocephala material.
BRADYPODION PUMILUM|34|Bradypodionpumilum|(Gmelin, 1789)||Both releases retain the Cape dwarf chameleon in Bradypodion. The named Cape records are compatible with this usage.|Preserve species rank. Do not infer a precise Cape locality for South Africa-only records.
CAIMAN CROCODILUS|34|Caimancrocodilus|(Linnaeus, 1758)||The specialist account retains the spectacled caiman under this binomial. The later name agrees.|Most entries lack origin data. The comparison does not validate locality or race.
MEGATYPHLOPS MUCRUSO|34|Afrotyphlopsdinga Afrotyphlopsschlegelii|(Peters, 1854)|Afrotyphlops dinga;G=Afrotyphlops,S=dinga|The reptile account places mucruso in the synonymy of dinga and cites Trape and Collet for priority. CM adopts Afrotyphlops but keeps mucruso.|Follow the specialist treatment provisionally. Verify the first-reviser history separately from the order of names on the printed pages.
NINIA SEBAE|34|Niniasebae|(Duméril, Bibron & Duméril, 1854)||The Central American series agrees with the retained specialist name for this coffee snake.|No lower rank is added from colour pattern or country.
OPHISAURUS ATTENUATUS LONGICAUDUS|34|Ophisaurusattenuatus 29|McConkey, 1952||Both references recognize longicaudus and the later records retain it for the eastern series.|Keep the recorded third rank. No inference is made for western labels changed in the later catalogue.
OXYBELIS AENEUS AURATUS|34|Oxybelisaeneus Oxybelispotosiensis||?|The specialist account restricts aeneus to Amazonia. The later binomial cannot be carried directly to the Mexican vouchers.|Check diagnostic scalation and the original auratus usage before assigning a Mexican segregate.
SCELOPORUS OLIVACEUS|34|Sceloporusolivaceus 35|Smith, 1934||SSAR retains the species and the reptile account includes Texas and Mexico. Both catalogue versions agree.|Keep the existing rank without subdividing the border populations.
TYPHLOPS PUSILLUS|34|Typhlopspusillus|Barbour, 1914||The Hispaniolan account retains pusillus in Typhlops, consistent with the Haitian series.|Retain the name. No mainland genus transfer applies.
CROTALUS MOLOSSUS|33|Crotalusmolossus 40|Baird & Girard, 1853||SSAR and the specialist account retain molossus for the black-tailed rattlesnake. The later records agree.|Preserve the species identification without assigning races to unlocalized material.
HEMIDACTYLUS BROOKII ANGULATUS|33|Hemidactylusangulatus Hemidactylusmabouia|Hallowell, 1854|Hemidactylus angulatus;S=angulatus,I=+|The specialist database recognizes angulatus as a species in Africa. Thirty later determinations agree.|Keep the three divergent later identifications separate from the change in rank.
KINOSTERNON SONORIENSE|33|Kinosternonsonoriense 59|LeConte, 1854||The Arizona and New Mexico material carries the species recognized by both authorities.|Retain the binomial. Stream or drainage provenance would be needed for a finer assignment.
STENOCERCUS CADUCUS|33|Stenocercuscaducus|(Cope, 1863)||The specialist treatment and later museum determinations retain caducus in Stenocercus for this predominantly Bolivian series.|Preserve the nominal species without subdividing the South American populations.
THAMNOPHIS BUTLERI|33|Thamnophisbutleri 52|(Cope, 1889)||Michigan and Ohio are in the accepted Great Lakes range. Both authorities and the later catalogue retain butleri.|Retain species rank. Confirm diagnostic stripes and scales for suspected intermediates.
ANOLIS OPALINUS|32|Anolisopalinus anold|Gosse, 1850|Anolis opalinus;F=Anolidae|The reptile account retains the Jamaican species. The working family follows de Queiroz’s treatment of Anolidae.|Replace the family only and keep Dactyloidae in the original classification.
ELAPHE SCALARIS|32|Zamenisscalaris|(Schinz, 1822)|Zamenis scalaris;G=Zamenis|The Iberian and French ladder snakes are now placed in Zamenis by the specialist account and CM.|Transfer genus only. Retain the specific epithet.
HAPSIDOPHRYS SMARAGDINUS|32|Hapsidophryssmaragdina|(Schlegel, 1837)|Hapsidophrys smaragdina;S=smaragdina|The specialist account lists the historical smaragdinus spelling and accepts smaragdina in Hapsidophrys. The later CM record keeps the former ending.|Correct the ending without a redetermination of the green snake.
HELODERMA SUSPECTUM|32|Helodermasuspectum 28|Cope, 1869||The Arizona material and both name records agree with SSAR and the specialist account for the Gila monster.|No geographic race is inferred for animals without origins.""".splitlines()


AMP.append('Dendropsophus microcephalus|3|Dendropsophusmicrocephalus|(Cope, 1886)||This separately filed series already uses the specialist treefrog combination. The later names agree.|Preserve the modern identification separately from the older Belize discrepancies.')
REP.append('ELAPHE OBSOLETA SPILOIDES|31|48–49 Pantherophisalleghaniensis Pantherophisquadrivittatus bur24||?|The historical gray ratsnake label includes several later alternatives within Pantherophis. SSAR uses alleghaniensis for the central lineage, while earlier work used it for the eastern lineage.|Reconcile the meaning of each later name and the locality before choosing a species. Keep the genus-only entries separate.')
DUSKY='DESMOGNATHUS QUADRAMACULATUS'
SNAP='MACROCLEMYS TEMMINCKII'
COMMON='CHELYDRA SERPENTINA'
RAT='ELAPHE OBSOLETA QUADRIVITTATA'
WEST='ELAPHE OBSOLETA LINDHEIMERI'
FROG='RANA PIPIENS'
EXTRA='Desmognathuskanawha Desmognathusmavrokoilius Macrochelyssuwanniensis Chelydraserpentina Pantherophisquadrivittatus Lithobatespipiens Xenodonpulcher Xenodonsemicinctus Lankascincustaylori Graptemysouachitensis Desmognathusauriculatus Desmognathusvaltos Desmognathusvalentinei'
KEYS={}
def sources(cite,existing):
    urls={v[1]:k for k,v in existing.items()}
    used={k for row in AMP+REP for k in row.split('|')[2].split() if k[0].isupper()}|set(EXTRA.split())
    for letter in 'ihfedcba':
        for line in (BASE/('h25'+letter+'.urls')).read_text(encoding='utf8').splitlines():
            f,u=line.split('|')
            code=Path(f).stem
            k=code[4:]
            p=BASE/(code+'.txt')
            if k not in used or k in KEYS or not p.exists():continue
            title=p.read_text(encoding='utf8').splitlines()[0].split(' | ')[0]
            assert title.replace(' ','').replace('"','').startswith(k) and k in u.replace('-','').replace('/',''),(k,title)
            if code[3]=='a':
                desc='Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.'
                loc=u.split('/')[-1].replace('-',' ')+', synonyms, distribution and comment'
            else:
                desc='Uetz, P. et al., eds. The Reptile Database. '+title+'.'
                loc=title+', classification, synonymy and range'
            if u not in urls:
                cite(code,desc,u,loc)
                urls[u]=code
            KEYS[k]=urls[u],loc
    assert not used-KEYS.keys(),used-KEYS.keys()
    cite('wvu25','West Virginia Division of Natural Resources. Salamanders of West Virginia.',
         'https://wvdnr.gov/wp-content/uploads/2024/08/Pub_SalamanderBook_DNR_WILD_reference.pdf#page=12',
         'p. 15, distribution maps and diagnostic comparison of the two-lined salamanders')
    cite('slim25','Maryland Department of Natural Resources. Northern Slimy Salamander.',
         'https://dnr.maryland.gov/wildlife/Pages/plants_wildlife/herps/Caudata.aspx?CaudataName=Northern+Slimy+Salamander+%28Plethodon+glutinosus%29',
         'Plethodon glutinosus, identification and range map')
    cite('vah25','Virginia Herpetological Society. Kanawha Black-bellied Salamander.',
        'https://virginiaherpetologicalsociety.com/amphibians/salamanders/black-bellied-salamander/index.php',
        'Historical versus current distribution, New River drainage')

def links(refs,keys):
    def one(k):
        if k[0].isupper():return ' '.join(KEYS[k])
        if k[0].isdigit():return ('ss pp. ' if '–' in k else 'ss p. ')+k
        if k=='anold':return 'anold pp. 211–212, priority of Anolidae'
        if k=='tt':return 'tt pp. 126–127, 431 and 464, treatment of apalachicolae'
        return k
    return refs('ipt',*(one(k) for k in keys.split()))

def names(add,refs,NO,PRO,HOLD):
    for row in AMP+REP:
        label,n,keys,author,spec,reason,limit=row.split('|')
        target,changes=update(spec)
        add(label,int(n),PRO if changes else HOLD if spec else NO,reason,limit,links(refs,keys),author,target,changes)

MAP='GRAPTEMYS OUACHITENSIS'
SLIM='PLETHODON GLUTINOSUS'
TWO='EURYCEA BISLINEATA'
SOUTH='DESMOGNATHUS AURICULATUS'
def within(label,v,later,flags):
    if label not in (SNAP,COMMON,DUSKY,RAT,WEST,FROG,MAP,SLIM,TWO,SOUTH):return False
    if v['typeStatus'] or v['identificationQualifier'] or v['previousIdentifications'].strip():return False
    if any(x in flags for x in ('status lead','class differs','unflagged type','mixed lead')):return False
    t=' '.join(v[k] for k in ('occurrenceRemarks','identificationRemarks','organismRemarks','eventRemarks','locality')).upper()
    state,country,county=v['stateProvince'],v['country'],v['county']
    us=country=='United States'
    if label in (SNAP,COMMON,MAP):
        # Incubation is compatible with a name-only comparison. Exclude mixed parentage,
        # farms, inferred stock, missing provenance and geographically ambiguous labels.
        if not us or any(x in t for x in ('HYBRID','INTERGRAD','MIXED','PARENT','TRANSPORT','FARM',' X ',
              'DEALER','PET SHOP','PURCHASE','DOUBTFUL','CROSS','MISIDENT','ROSSIGNONII','SUWANNEE')):return False
        if label==MAP:
            return later=='Graptemys ouachitensis' and 'LAB HATCHLING' in t and (state=='Wisconsin' and county=='Vernon'
                or state=='Arkansas' and county in ('Independence','Prairie','Jackson'))
        if label==COMMON:
            return later=='Chelydra serpentina' and (state=='Florida' and county=='Franklin' and 'FORT GADSDEN' in t
                or state=='Missouri' and county in ('Washington','Buchanan')) and 'HATCHLING' in t
        return later=='Macrochelys temminckii' and (state=='Florida' and county in ('Franklin','Gulf','Franklin, Gulf')
            and 'APALACHICOLA RIVER' in v['locality'] or state in ('Alabama','Mississippi','Arkansas') and bool(county))
    if twentieth.RISK.search(t) or any(x in t for x in ('HATCH','INTRODUCED','TRANSPORT','AQUARIUM','PET SHOP',
            'COLONY','PURCHASE','SHIPPED','DEALER','SUPPLY','RAISED','BAIT','BREEDER','PROPAGAT','SUSPECT','PARENT',' X ')):return False
    if label==FROG:
        return later=='Rana pipiens' and (country=='Canada' and state=='Nova Scotia' or us and state in
            ('New York','Massachusetts','Connecticut','Iowa','Washington')) and 'TADPOLE' not in t
    if not us:return False
    if label==TWO:
        return state=='West Virginia' and county in ('Hancock','Brooke','Ohio','Marshall','Monongalia','Preston','Marion',
            'Tucker','Barbour','Randolph','Grant','Hardy','Mineral','Hampshire','Morgan','Berkeley','Jefferson','Pendleton',
            'Harrison','Taylor','Wetzel') and later=='Eurycea bislineata' and 'CIRRIGERA' not in t and 'WILDERAE' not in t
    if label==SLIM:
        return state=='Maryland' and county in ('Garrett','Allegany','Harford','Frederick','Washington','Carroll') and later=='Plethodon glutinosus'
    if label==SOUTH:
        return state=='Florida' and county in ('Liberty','Jackson','Calhoun','Washington','Alachua','Nassau') and later=='Desmognathus auriculatus'
    if label==DUSKY:
        return later=='Desmognathus quadramaculatus' and (state=='Virginia' and county in ('Giles','Montgomery') or
            state=='West Virginia' and county in ('Monroe','Mercer','Fayette'))
    if label==RAT:
        return later=='Pantherophis alleghaniensis' and (state=='Florida' and county in
            ('Palm Beach','Alachua','Marion','Lake','Miami-Dade','Pasco','Hendry','Broward','Orange','Volusia')
            or state=='Georgia' and county in ('Chatham','Bryan','Glynn') or state=='South Carolina' and county in
            ('Berkeley','Beaufort','Charleston','Jasper','Colleton'))
    return later=='Pantherophis obsoletus' and (state=='Texas' or state=='Louisiana' and
            county in ('West Baton Rouge','Vermilion','Natchitoches','Saint Landry','Rapides'))

def portions(current,opinion,refs,NO,PRO):
    def part(label,keys,author,spec,reason,limit):
        assert label not in current
        target,changes=update(spec)
        current[label]=opinion(PRO if changes else NO,reason,limit,links(refs,keys),author,target,changes)
    current[MAP]['refs'].update(links(refs,'Graptemysouachitensis'))
    current[MAP]['limit']='Include the Arkansas and Wisconsin laboratory hatchlings for comparison of the name only. The specialist account retains species rank despite the subspecies alternative. Do not infer wild origin. Leave Louisiana aside.'
    current[TWO]['refs'].update(links(refs,'wvu25'))
    current[TWO]['limit']='Include selected northern and eastern West Virginia counties outside the mapped southern range. Keep contact areas open. Check costal grooves and the extent of the tail stripes before redetermination.'
    current[SLIM]['refs'].update(links(refs,'slim25'))
    current[SLIM]['why']='The modern northern slimy salamander account and the state treatment support retaining glutinosus in the selected Maryland series as well as Pennsylvania, New York, Ohio and West Virginia.'
    part(SOUTH,'13–14 Desmognathusauriculatus Desmognathusvaltos Desmognathusvalentinei','(Holbrook, 1838)','',
         'Both CM releases use auriculatus in this northern Florida subset within the restricted coastal plain range. The working accounts separate valtos and valentinei.',
         'Retain the recorded identification provisionally. Do not extend this result to Virginia, Georgia or the western Gulf. Reassess historical specimens against the revised diagnoses.')
    part(SNAP,'60 tt Macrochelyssuwanniensis','(Harlan, 1835)','',
         'The filed genus already reads Macrochelys, matching the later binomial. TTWG retains Apalachicola material under temminckii while discussing evidence that could separate it.',
         'Keep the filed ranks. Reconcile Macroclemys in the display name separately. Limit this comparison to named Apalachicola River records and selected western counties. Incubation does not establish wild provenance.')
    part(DUSKY,'14 Desmognathuskanawha Desmognathusmavrokoilius vah25','Pyron & Beamer, 2022',
         'Desmognathus kanawha;S=kanawha','The original black-bellied identification and the New River area agree with kanawha in the revised complex. SSAR lists it separately from mavrokoilius.',
         'Conditional on the original black-bellied identification. Exclude Mount Rogers and other border populations. Check the linked voucher and drainage before accepting a species change.')
    part(RAT,'48–49 Pantherophisquadrivittatus Pantherophisalleghaniensis bur24','(Holbrook, 1836)',
         'Pantherophis quadrivittatus;G=Pantherophis,S=quadrivittatus,I=+',
         'SSAR uses quadrivittatus for the yellow ratsnake. The selected southeastern records combine the named form with the earlier eastern use of alleghaniensis in the later catalogue.',
         'Use this interpretation only for the selected coastal and peninsular series. Exclude mixed names and do not assume lineage purity.')
    part(WEST,'48–49 Pantherophisobsoletus bur24','(Say in James, 1822)',
         'Pantherophis obsoletus;G=Pantherophis,S=obsoletus,I=-',
         'SSAR retains obsoletus for the western species. Texas and selected Louisiana records west of the Mississippi also carry the western binomial in the later release.',
         'Leave the other Louisiana entries and the Mississippi comparison open. No assignment of ancestry is implied.')
    current[COMMON]['refs'].update(links(refs,'Chelydraserpentina'))
    current[COMMON]['limit']='Include the named Florida and Missouri hatchling series for comparison of the recorded binomial only. Exclude mixed parentage, rossignonii and unknown origins. No wild origin is inferred.'
    current[FROG]['refs'].update(links(refs,'Lithobatespipiens'))
    return current


# The labels and later determinations below are checked against both snapshots at build time.
EXCEPTIONS=[
 ('60260','ELAPHE GUTTATA EMORYI','Pantherophis guttatus','PSF 31 from Arkansas is now identified as guttatus. Check the 1975 identification and diagnostic pattern before choosing a species.'),
 ('69046','ELAPHE GUTTATA EMORYI','Pantherophis guttatus','The remarks explicitly record emoryi crossed with guttata for DEH 3378. Retain the mixed identification despite the single later name.'),
 ('91033','Dendropsophus microcephalus','Rhinella marina','Vitt’s LJV 1526 now has the toad name used for 91032. The later history mentions both a toad and a treefrog. The field number is unchanged. Compare 91033, 91035 and 91037 against the 24 August 1982 field list before moving any identification.'),
 ('91037','SCINAX STAUFFERI','Smilisca baudinii','Vitt’s LJV 1530 now carries the name of 91036. The field number is unchanged. Check the successive changes at 91033, 91035 and 91037 on the 24 August 1982 list.'),
 ('95995','PSEUDEMYS PENINSULARIS','Pseudemys peninsularis','The Alabama entry for CMFS 34921 is outside the peninsular range. Verify the original state and drainage and compare other cooters.'),
 *[(c,'OPHISAURUS ATTENUATUS ATTENUATUS','Ophisaurus attenuatus longicaudus',f'The later record moves {tag} to eastern longicaudus. Check the original scale and tail characters before retaining either race.') for c,tag in [('119949','D-207-84'),('119950','D-208-84'),('40456','JDJ 12')]],
 *[(c,'HEMIDACTYLUS BROOKII ANGULATUS','Hemidactylus '+sp,f'CM now identifies {tag} as {sp}. Check lamellae and tubercles before assigning this animal to angulatus.') for c,tag,sp in [('53631','CG 4374','mabouia'),('53634','CG 4386','mabouia'),('64438','DEH 9202','brookii')]],
 *[(c,'PHYLLOMEDUSA HYPOCONDRIALIS','Pithecopus azureus',f'Freed’s PSF {tag} from Paraguay now carries azureus. Compare flank pattern and the original determination before selecting a species.') for c,tag in [('145966',4210),('145967',4211)]],
 *[(c,'PHYLLOMEDUSA HYPOCONDRIALIS','Pithecopus hypochondrialis','The Bolivian origin is consistent with the separate azureus account despite the later use of hypochondrialis. Check the diagnostic pattern on the original voucher.') for c in ('2563','2564','2565','4357')],
 ('P868','ANOLIS OPHIOLEPIS','Anolis bremeri insulaepinorum','Link’s May 1910 island specimen now bears a different species and subspecies. Compare scalation with bremeri before accepting that change.'),
 ('P910','ANOLIS OPHIOLEPIS','Anolis ophiolepis','CM records a Florida origin and a transfer to Harvard for this Cuban taxon. Verify the origin and exchange number independently.'),
 ('8902','LEPTOPELIS NOTATUS','Leptopelis boulengeri','Schmidt’s 1935 determination note and the later boulengeri identification need comparison. Both species occur in Cameroon.'),
 ('50757','LEPTOPELIS NOTATUS','Leptopelis notatus','The Vienna 466 entry combines Brazil with an African genus and an earlier determination as eiselti. Check the original label and loan number.'),
 ('S7472','CROTAPHYTUS COLLARIS','Crotophytus collaris','A 1934 egg-laying record gives West Virginia, outside the usual range. Verify provenance and the later spelling Crotophytus before interpreting the record.'),
 ('19325','LAMPROPELTIS GETULA SPLENDIDA','Lampropeltis californiae x splendida','The later Arizona determination explicitly records a cross. Keep the possible hybrid distinct from the nearby californiae entry 19326.'),
 ('19326','LAMPROPELTIS GETULA SPLENDIDA','Lampropeltis californiae','The later Arizona record specifies californiae. Recheck its banding independently of the reported hybrid 19325 at the same station.'),
 ('15096','LAMPROPELTIS TRIANGULUM ELAPSOIDES','Lampropeltis elapsoides','CM explicitly discusses an intergrade with temporalis. Retain that uncertainty despite the later use of a single species.'),
 ('145214','NERODIA FASCIATA CONFLUENS','Nerodia fasciata confluens','This disarticulated Florida specimen is well east of the principal confluens series. Verify the donor’s locality and the original determination.'),
 ('21107','THAMNOPHIS SAURITUS SACKENII','Thamnophis saurita sackenii','The Louisiana entry needs a comparison with other ribbon snakes before retaining a peninsular subspecies. Check the original label and stripe pattern.'),
 *[(c,'ANOLIS CRASSULUS','Anolis crassulus','The current account omits Honduras. Verify the La Esperanza identification following the separation of montane populations.') for c in ('59118','59119')],
 *[(c,'SCELOPORUS GRACIOSUS GRACILIS','Sceloporus graciosus','The 14 June 1941 Washington entry now stops at species. Check the original race determination and locality against the nominate form.') for c in ('20315','20316')],
 *[(c,'MALPOLON MONSPESSULANUS MONSPESSULANUS','Malpolon monspessulanus monspessulanus','Tunisia occurs in both broad accounts. The restricted nominate range omits it. Check the original specimen against insignitus.') for c in ('56759','56773')],
 ('S7230','MALPOLON MONSPESSULANUS MONSPESSULANUS','Malpolon monspessulanus monspessulanus','A purchased Moroccan animal lacks a precise origin. Both recognized subspecies occur in Morocco. Verify the supplier’s label.')]
HOLDS={c:(label,later) for c,label,later,_ in EXCEPTIONS}
HOLDS['147712']=('ALSOPHIS VUDII VUDII','Cubophis vudii vudii')
def cases(item,opinion,refs,HOLD):
    keys={row.split('|')[0]:row.split('|')[2] for row in AMP+REP}
    for c,label,_,reason in EXCEPTIONS:
        src=links(refs,keys[label])
        item(c,'Identification conflict',reason,src,specific=opinion(HOLD,
             'This record needs a separate check before the group assessment can apply.',
             'Keep its original identification visible until the discrepancy is resolved.',src))

