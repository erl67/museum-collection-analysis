"""H022. Individually chosen name treatments and limits for historical series."""
from pathlib import Path
import twentieth

BASE=Path(__file__).resolve().parents[1]/'private'

# CM grouping and count | evidence keys | printed SSAR page(s) | authority
# | proposed name (? holds) | rank deltas | comparison | voucher limits
# a: and r: refer to complete, archived species accounts read for this edition.
AMP="""XENOPUS LAEVIS PETERSI|26|a:Xenopuspetersii||Barboza du Bocage, 1895|Xenopus petersii|S=petersii,I=+|Frost traces the spelling petersi in the laevis combination and the restoration of petersii at species rank by Channing. The later CM name agrees.|Use the original double i. Check ploidy and morphology before extending this result to any other laevis series.
PTYCHADENA BUNODERMA|28|a:Ptychadenabunoderma||(Boulenger, 1907)|||Frost retains the species in Ptychadena and includes central and northwestern Angola. The specific epithet survives the transfer from Rana.|Keep the original determination. Confirm ridge pattern and toe webbing for any doubtful animals.
PHRYNOBATRACHUS PARVULUS|13|a:Phrynobatrachusparvulus||(Boulenger, 1905)|||Frost recognizes the small upland puddle frog in Phrynobatrachus and includes Angola. The earlier Arthroleptis combination does not require a change here.|Compare the small adults with juveniles of larger species before reidentification.
PHRYNOBATRACHUS NATALENSIS|182|a:Phrynobatrachusnatalensis||(Smith, 1849)|||The savanna species remains in Phrynobatrachus in the working account. The broad historical determination can stand at species level.|The name may cover more than one lineage. No population or individual was assigned to a narrower lineage.
RANA ANGOLENSIS|103|a:Amietiaangolensis a:Amietianutti a:Amietiadelalandii|||?||The former broad Rana name spans three treatments in Amietia. Frost limits angolensis chiefly to Angola. CM now distinguishes nutti and delalandii in this group.|Check older stations and diagnoses separately where the later species changes. A country name cannot distinguish the three.
ANEIDES AENEUS|256|a:Aneidesaeneus a:Aneidescaryaensis|11|(Cope & Packard, 1881)|||The split of caryaensis in the Hickory Nut Gorge leaves aeneus as a valid Appalachian species. Retain the filed combination outside the two individually marked conflicts.|Check population evidence in the southern mountains. Do not assign a gorge endemic by county.
AMBYSTOMA JEFFERSONIANUM|146|a:Ambystomajeffersonianum|10|(Green, 1827)|||Both accounts retain jeffersonianum. Unisexual associates do not invalidate that name for the bisexual species. The discordant Maine record is separate.|Neither the name nor an egg mass establishes a genetic contribution. Check ploidy and parental markers for uncertain animals.
AMBYSTOMA TALPOIDEUM|110|a:Ambystomatalpoideum|11|(Holbrook, 1838)|||Frost and SSAR recognize the mole salamander under this spelling in Ambystoma. The later CM determination is consistent.|Retain the species across life stages. Larval characters and reproductive maturity require separate evidence.
AMBYSTOMA TIGRINUM TIGRINUM|160|a:Ambystomatigrinum|11||?||The nominate name is now treated as the eastern species tigrinum. Historical series can include other tiger salamanders and transported bait animals.|Check the western records and breeding history separately before dropping the subspecies for the full series.
PSEUDACRIS BRACHYPHONA|255|a:Pseudacrisbrachyphona a:Pseudacriscollinsorum|7–8|(Cope, 1889)|||SSAR follows the separation of collinsorum using call and lineage evidence. The northern mountain chorus frog retains brachyphona. The later feriarum determination is treated separately.|Keep the recorded species for comparison. Check any southern contact populations against original calls and vouchers.
PSEUDACRIS TRISERIATA|168|a:Pseudacristriseriata a:Pseudacrismaculata|8|(Wied-Neuwied, 1838)|||Both accounts distinguish triseriata and maculata. The filed species is still recognized in the Great Lakes region and CM keeps it separate from the maculata series.|A chorus or call alone can be ambiguous. Review range margins against the original voucher and call series.
PSEUDACRIS MACULATA|125|a:Pseudacrismaculata a:Pseudacristriseriata|8|(Agassiz, 1850)|||The boreal chorus frog retains species rank apart from triseriata. Preserve this explicit species determination in the comparative register.|Verify eastern contact populations and any older Arizona identifications with calls and diagnostic material.
PSEUDACRIS OCULARIS|106|a:Pseudacrisocularis|8|(Holbrook, 1838)|||SSAR and Frost use the same combination for the little grass frog. Frost distinguishes the earlier ambiguous Hyla ocularis usage and credits Holbrook.|SSAR credits Bosc and Daudin, 1801. Follow Frost provisionally for authorship and leave CM’s author field intact.
SCAPHIOPUS COUCHII|155|a:Scaphiopuscouchii|9|Baird, 1854|||The original Scaphiopus combination remains accepted on both sides of the US–Mexico border. Preserve the double i.|Do not transfer this species to Spea by association with other spadefoots. Check diagnostic foot characters in doubtful lots.
SPEA BOMBIFRONS|101|a:Speabombifrons|9|(Cope, 1863)|||Frost and SSAR retain the plains spadefoot under Spea. The older generic combination accounts for the author parentheses.|Check possible hybrids with other spadefoots separately, especially larvae from mixed pools.
BUFO QUERCICUS|123|a:Anaxyrusquercicus|3|(Holbrook, 1840)|Anaxyrus quercicus|G=Anaxyrus|The oak toad was named in Bufo. SSAR and Frost place the same coastal plain species in Anaxyrus.|Only the genus changes. Check small juveniles separately from other toads.
BUFO PUNCTATUS|118|a:Anaxyruspunctatus|3|(Baird & Girard, 1852)|Anaxyrus punctatus|G=Anaxyrus|The red-spotted toad retains punctatus under the North American genus Anaxyrus. Frost also covers the Mexican material.|Maintain the recorded species. A change in genus does not settle hybrid ancestry.
BUFO AMERICANUS|145|amphib|1|(Holbrook, 1836)|Anaxyrus americanus|G=Anaxyrus|Both accounts move the American toad from Bufo to Anaxyrus. The original determination stops at species.|CM subsequently supplies the nominate subspecies. Do not add that precision without population evidence.
BUFO BUFO SPINOSUS|77|a:Bufospinosus||Daudin, 1803|Bufo spinosus|S=spinosus,I=+|The western form formerly included in bufo has species rank in Frost. The explicit spinosus identification and later CM treatment agree.|Retain the epithet at species rank. Check hybrid ancestry in the French contact zone separately.
BUFO VALLICEPS|304|a:Inciliusvalliceps a:Inciliusnebulifer|5||?||Frost treats nebulifer separately from the more southerly valliceps. CM now divides this material between those and additional species.|Use the old determination to document the complex. Check each proposed species replacement against the voucher rather than translating every Gulf record alike.
BUFO REGULARIS REGULARIS|113|a:Sclerophrysregularis a:Sclerophryspusilla|||?||Frost separates the central and southern African pusilla from regularis. The two combinations in Sclerophrys have distinct geographic concepts.|Review parotoids and call or genetic data for southern records before changing a species. The 70 later pusilla entries are leads.
HYLA MERIDIONALIS|153|a:Hylameridionalis||Boettger, 1874|||Frost retains Hyla for this Mediterranean tree frog and includes Iberian and Moroccan populations. The original combination stands.|Do not apply New World tree frog transfers to this series. Check population boundaries in the Maghreb separately.
PLEURODELES WALTL|127|a:Pleurodeleswaltl||Michahelles, 1830|||The Iberian ribbed newt retains the original combination and the spelling waltl in Frost. The Spanish records continue under it in CM.|Do not normalize the ending to waltli. Keep eggs and divided preservation lots traceable to their source.
Pelophylax perezi|141|a:Pelophylaxperezi||(López-Seoane, 1885)|||Frost recognizes the Iberian water frog as a species apart from ridibundus. Retain the filed binomial except for the separately flagged Alytes lot.|This leaves hybrid ancestry open. Check parental markers where an intermediate form is suspected.
PELODYTES IBERICUS|127|a:Pelodytesibericus||Sánchez-Herraíz, Barbadillo-Escrivá, Machordom & Sanchíz, 2000|||Frost recognizes ibericus in southwestern Spain apart from the other Iberian parsley frogs. The later determination preserves that species.|Check marginal populations against calls and proportions. Collection before the description does not date the identification.
SALAMANDRA SALAMANDRA BEJARAE|18|a:Salamandrasalamandra||Wolterstorff, 1934|||Frost documents bejarae from its maculosa combination through subsequent salamandra usage. Retain CM’s population designation as historical information within the accepted species.|The account is at species rank. Treat the boundary of bejarae and any intergradation as open.
EURYCEA LUCIFUGA|138|a:Eurycealucifuga|15|Rafinesque, 1822|||Both accounts recognize lucifuga in its original genus. A cave association is compatible with the name but does not determine it.|Use pigmentation and tail pattern for doubtful identifications with long-tailed salamanders.
PLETHODON HUBRICHTI|119|a:Plethodonhubrichti|19|Thurow, 1957|||The Peaks of Otter species remains in Plethodon. The same epithet in the Red Hills salamander belongs to a different genus and author.|Verify Virginia ridge assignments against the original records before making population claims.
PLETHODON CYLINDRACEUS|124|a:Plethodoncylindraceus a:Plethodonglutinosus|18|(Harlan, 1825)|||The contemporary slimy salamander treatment distinguishes cylindraceus from glutinosus. Retain the explicit Virginia determination.|Do not extend this diagnosis to every slimy salamander in Virginia. Review contact material against the diagnostic population studies.
CRYPTOBRANCHUS ALLEGANIENSIS ALLEGANIENSIS|119|a:Cryptobranchusalleganiensis|12|(Sonnini de Manoncourt & Latreille, 1801)|||SSAR includes the eastern nominate hellbender. Frost treats bishopi separately. The name alleganiensis applies to the eastern species in either treatment.|Keep the explicit subspecies under SSAR. Do not infer an Ozark allocation or a watershed lineage.
CHIROPTEROTRITON PRISCUS|112|a:Chiropterotritonpriscus||Rabb, 1956|||Frost retains Rabb’s species in the original genus for the northeastern Mexican highlands. CM retains this narrower determination.|Check the original elevation and proportions before associating an older specimen with a newly delimited montane population.
ELEUTHERODACTYLUS PANTONI|104|a:Eleutherodactyluspantoni||Dunn, 1926|||The Jamaican species remains in Eleutherodactylus under the island treatment. Mainland generic transfers do not apply here.|Retain the species determination. A particular population or vocal form would need its own evidence.
RANA AREOLATA AREOLATA|122|a:Lithobatesareolatus|6|(Baird & Girard, 1852)|Lithobates areolatus areolatus|G=Lithobates,S=areolatus,I=areolatus|SSAR retains the nominate crawfish frog. Transfer to Lithobates entails agreement of both adjectival epithets. CM retains the broader genus Rana.|This changes the combination and endings only. Check the boundary with the northern subspecies separately.
RANA VIRGATIPES|91|a:Lithobatesvirgatipes|7|(Cope, 1891)|Lithobates virgatipes|G=Lithobates|Frost and SSAR place the Atlantic coastal plain carpenter frog in Lithobates. The epithet remains unchanged in this combination.|CM uses Rana. Preserve that treatment alongside the proposal and check call-only associations individually.
HYLA PULCHELLA|113|a:Boanapulchella||(Duméril & Bibron, 1841)|Boana pulchella|G=Boana|Frost traces the southern South American tree frog from Hyla through Hypsiboas to Boana. Retain the epithet of the filed species.|Review the northern edge of the series against other members of the pulchella group.
HYLA RANICEPS|88|a:Boanaraniceps||(Cope, 1862)|Boana raniceps|G=Boana|The revision of the former Hyla groups places raniceps in Boana. CM’s subsequent usage agrees at species rank.|Change only the genus. Recheck larval material against associated adults.
HYLA CREPITANS|178|a:Boanacrepitans fue|||?||The current treatment limits crepitans to Brazil. Much northern South American usage belongs to the xerophylla complex. A simple change to Boana crepitans would hide this problem.|Check advertisement calls, dorsal markings and any voucher-linked revisions. Do not substitute xerophylla for an entire country.
LEPTODACTYLUS OCELLATUS|177|a:Leptodactyluslatrans|||?||The historical ocellatus concept does not translate uniformly to latrans. Frost limits latrans geographically and CM now assigns most of this group to bolivianus.|Examine the folds and other diagnostic characters before choosing among latrans, macrosternum and bolivianus.
HYLA GEOGRAPHICA|106|a:Boanageographica|||?||The combination Boana geographica has a narrower documented Amazonian distribution than many old Hyla records. CM retains the epithet throughout.|Review non-Amazonian vouchers and station evidence separately. Do not allocate the entire series by geography.
SCINAX RUBRA|111|a:Scinaxruber|||?||The accepted combination uses ruber. Frost restricts confident records to part of northern South America. CM’s use of ruber across the group cannot resolve that complex.|Retain the historical spelling for comparison until calls, vouchers and the documented range have been reconciled.
PHRYNOHYAS VENULOSA|105|a:Trachycephalustyphonius|||?||The older venulosa usage was associated with typhonius, but Frost limits confident application of the latter name to the Guianas. The archive spans several other regions.|Review the underlying species complex before adopting a single Trachycephalus name for these lots.
EUPHLYCTIS HEXADACTYLUS|119|a:Phrynodermahexadactylum|||?||Frost uses the neuter Phrynoderma hexadactylum. The account questions several Indian state records as well as the application of this name in Sri Lanka.|Restrict the new combination to supported material. Check the remaining localities against the revision.
RANA ERYTHRAEA|101|a:Hylaranaerythraea|||?||The current Hylarana account covers Southeast Asian populations. Frost includes Negros and Malaysia but does not document the Kerala series under that name.|Check the Kerala series for another ranid before recombining the entire group.
MANNOPHRYNE TRINITATIS|99|a:Mannophrynetrinitatis|||?||The modern concept is restricted to Trinidad. The later CM series includes a separate Allobates assignment and still contains mainland trinitatis identifications.|Separate the island records from mainland material before using any narrower treatment.
EURYCEA QUADRIDIGITATA|99|a:Euryceaquadridigitata|15||?||Frost’s account reflects the revision of the dwarf salamander complex. The older determination extends west of the documented coastal plain species.|Review the western series for other dwarf salamanders. Check costal grooves and original vouchers before restricting an identification.""".splitlines()


REP="""RAMPHOTYPHLOPS BRAMINUS|272|r:Indotyphlopsbraminus r:Pseudoindotyphlopsporrectus||(Daudin, 1803)|Indotyphlops braminus|G=Indotyphlops|Use the specialist account’s Indotyphlops combination for the widespread parthenogenetic blindsnake. It discusses Virgotyphlops as an alternative. CM independently separates two porrectus records.|Hold the two Hahn specimens apart. Confirm head shields and scale counts on any doubtful Asian material.
UTA STANSBURIANA ELEGANS|245|r21Utastansburiana|37|Yarrow, 1882|||Both treatments retain elegans as a western subspecies. A later binomial in part of this series removes detail without supplying a competing subspecies.|Keep the original precision for comparison. Review the contact zone and island provenance before applying a narrower population name.
CROTAPHYTUS COLLARIS COLLARIS|157|r21Crotaphytuscollaris|27|(Say, 1822)|||The database explicitly includes the nominate form of collaris. SSAR uses the species alone. Retain the historical subspecies under the former treatment.|The shorter later names do not demonstrate intergradation or identify another race. Compare markings and scalation for such claims.
ANOLIS GINGIVINUS|156|r:Anolisgingivinus que21||Cope, 1864|Anolis gingivinus|F=Anolidae|The Anguilla Bank species retains Cope’s original combination. Apply the family Anolidae following the priority analysis of de Queiroz and the specialist account.|Family nomenclature alone changes. Keep individual island records distinct.
ANOLIS SAGREI SAGREI|235|sixord que21||Duméril & Bibron, 1837|Anolis sagrei sagrei|F=Anolidae|Use Anolidae following de Queiroz. Preserve the nominate population designation as recorded, with the six later bremeri determinations separated.|This proposal addresses the family only. Investigate historical introductions and population boundaries separately.
ANOLIS TROPIDONOTUS|103|r:Anolistropidonotus r:Anoliswilsoni que21||Peters, 1863|Anolis tropidonotus|F=Anolidae|The family placement follows de Queiroz. The species tropidonotus survives the separation of wilsoni. Exclude the Honduran records with the competing determination.|This changes only the family. Test scale and dewlap characters before any species replacement.
HOLBROOKIA MACULATA APPROXIMANS|203|r:Holbrookiaapproximans r:Holbrookiamaculata|29||?||The database treats approximans as a Mexican species and discusses the older US reports. The historical trinomial thus has two potential readings in this series.|Separate the records CM now retains as maculata from the Mexican approximans leads. Do not elevate a subspecies throughout.
CNEMIDOPHORUS TESSELATUS|153|r:Aspidoscelistesselatus|26|(Say, 1822)|Aspidoscelis tesselatus|G=Aspidoscelis|Both treatments place the checkered whiptail in Aspidoscelis. The debate over dixoni concerns population limits within the hybrid complex.|Recombine the filed name only. Do not infer clonal lineage, ploidy or status of parental forms.
CNEMIDOPHORUS SEXLINEATUS VIRIDIS|137|w16s147|25|(Lowe, 1966)|Aspidoscelis sexlineatus viridis|G=Aspidoscelis|SSAR includes viridis as a legacy designation under the six-lined racerunner in Aspidoscelis. Retain that precision in the new combination.|The prairie series is distinct from records identified only to species. Verify intergrades separately.
CNEMIDOPHORUS SONORAE|120|r9sonorae|25|(Lowe & Wright, 1964)|Aspidoscelis sonorae|G=Aspidoscelis|SSAR recognizes the unisexual Sonoran spotted whiptail in Aspidoscelis. The historical species epithet remains applicable.|Keep sonorae apart from similar spotted whiptails. The name does not establish clonal membership.
CNEMIDOPHORUS TIGRIS TIGRIS|101|r21Aspidoscelistigris|26|(Baird & Girard, 1852)|Aspidoscelis tigris tigris|G=Aspidoscelis|The tiger whiptail and its nominate form are both listed in Aspidoscelis. The later CM entry preserves the same subspecific identification.|The limits against marmoratus and other tigris forms remain a population question. Change the genus alone.
CNEMIDOPHORUS SEPTEMVITTATUS SCALARIS|121|r:Aspidoscelisscalaris|||?||The specialist treatment recognizes scalaris as a species in Aspidoscelis. CM subsequently distributes the older trinomial between scalaris and gularis.|Verify the markings, scale counts and contact populations for the gularis series before assigning the whole group.
CNEMIDOPHORUS LEMNISCATUS LEMNISCATUS|103|r:Cnemidophoruslemniscatus|||?||The South American species remains in Cnemidophorus. Several later CM names, including gaigei and duellmani, show why the old nominate series cannot move together.|Check island provenance, sex and scale characters before separating members of the complex. Keep these apart from the northern Aspidoscelis transfers.
EUMECES INEXPECTATUS|152|r:Plestiodoninexpectatus r:Plestiodonlaticeps|32|(Taylor, 1932)|Plestiodon inexpectatus|G=Plestiodon|The North American five-lined skink is placed in Plestiodon by both treatments. Segregate two later laticeps determinations from the generic update.|Inspect the median subcaudals and head scales for the two exceptions and any doubtful juvenile.
EUMECES LATICEPS|99|r:Plestiodonlaticeps|32|(Schneider, 1801)|Plestiodon laticeps|G=Plestiodon|Both treatments use Plestiodon for the broad-headed skink. The epithet stays laticeps through the change from historical Eumeces.|Do not add animals now called laticeps from other groups without a diagnostic comparison.
MABUYA MULTIFASCIATA|98|r:Eutropismultifasciata||(Kuhl, 1820)|Eutropis multifasciata|G=Eutropis|The Asian sun skink is retained as multifasciata in Eutropis under the specialist treatment, including the widespread island populations.|Check species boundaries and introduced status separately. Do not extend this change to African Mabuya.
MABUYA MULTICARINATA|100|r:Eutropismulticarinata|||?||The current Eutropis account restricts multicarinata to a portion of its former island range. The Marinduque and Luzon series require particular attention.|Check the recent Philippine revision, original island labels and meristic characters before applying any new species.
THAMNOPHIS SAURITUS SAURITUS|148|r:Thamnophissaurita|53|(Linnaeus, 1766)|Thamnophis saurita saurita|S=saurita,I=saurita|The original Coluber saurita spelling is used at both ranks in the current nominate ribbonsnake combination. SSAR and the later CM entry agree.|Restore the two endings. This makes no new population assignment and does not merge proximus.
VIRGINIA VALERIAE VALERIAE|74|r:Virginiavaleriae|54|Baird & Girard, 1853|||Both accounts recognize the eastern nominate smooth earthsnake. The older species name and subspecies are retained.|Check boundaries with pulchra and elegans before transferring any vouchers between forms.
VIRGINIA VALERIAE ELEGANS|26|r:Virginiavaleriae|54|Kennicott, 1859|||SSAR retains the western population as elegans. The specialist account agrees at both ranks.|Verify geographic intergrades against dorsal pattern and scale characters. Keep the explicit subspecies.
VIRGINIA VALERIAE|20|r:Virginiavaleriae|54|Baird & Girard, 1853|||The species-level combination remains valid. Both treatments allow more than one subspecies within it.|The absence of a subspecies is meaningful. Do not add the nominate epithet from the species name alone.
VIRGINIA STRIATULA|111|r:Virginiastriatula|54|(Linnaeus, 1766)|||SSAR cites the genomic work of Nuñez and colleagues returning the rough earthsnake to Virginia. The Reptile Database also uses Virginia.|CM later uses Haldea. Retain the original generic placement under the newer relationship evidence.
CARPHOPHIS AMOENUS VERMIS|133|r:Carphophisvermis|38|(Kennicott, 1859)|Carphophis vermis|S=vermis,I=+|Both accounts recognize the western wormsnake at species rank. The explicit vermis identification permits promotion without selecting a population from an undivided amoenus series.|Review intergradation near the eastern limit before making a specimen-level identification.
FARANCIA ERYTROGRAMMA|128|r:Faranciaerytrogramma|42|(Palisot de Beauvois, 1802)|||The rainbow snake retains erytrogramma in Farancia. The epithet agrees in both treatments. Follow the specialist database for the year here. SSAR gives 1801.|Keep the species rank. A separate subspecies or population assignment requires diagnostic evidence.
OPHEODRYS VERNALIS VERNALIS|123|r21Opheodrysvernalis|48|(Harlan, 1827)|Opheodrys vernalis|I=-|Both lists use the species alone for the smooth greensnake. CM also drops the repeated epithet.|Preserve the historical subspecies in the source. Check any uncertain separation from aestivus by dorsal scale texture.
LAMPROPELTIS GETULA GETULA|142|r:Lampropeltisgetula|44|(Linnaeus, 1766)|Lampropeltis getula|I=-|SSAR discusses competing limits within the eastern kingsnake complex. The nominate population retains getula at species level across the treatments. CM uses that binomial.|Retire the repeated epithet for comparison. Do not treat this as support for lumping all other kingsnakes.
ELAPHE GUTTATA GUTTATA|123|r:Pantherophisguttatus|48|(Linnaeus, 1766)|Pantherophis guttatus|G=Pantherophis,S=guttatus,I=-|Both accounts place the red cornsnake in Pantherophis and distinguish emoryi. The former nominate form corresponds by name to guttatus at species rank.|This concerns the explicitly named form. Review western and possible contact records separately.
ELAPHE OBSOLETA OBSOLETA|575|r:Pantherophisobsoletus r:Pantherophisalleghaniensis|48–49||?||The old nominate black ratsnake is broader than modern Pantherophis obsoletus. The later catalogue mixes species, including an explicit alternative between alleghaniensis and spiloides.|Check the changing application of the eastern names, locality histories and genetic contact zones. A uniform species replacement is unsupported.
DIADOPHIS PUNCTATUS PUNCTATUS|132|rd20Diadophispunctatus|41|(Linnaeus, 1766)|||The southern nominate form is retained by both accounts. Keep CM’s explicit determination apart from the three later edwardsii assignments.|A binomial alone supplies no competing subspecies. Check collar and ventral markings for population changes.
DIADOPHIS PUNCTATUS ARNYI|129|rd20Diadophispunctatus|41|Kennicott, 1859|||The prairie population arnyi remains listed under punctatus. Keep the recorded rank except for the later regalis determination held separately.|Inspect the underside and neck ring in contact populations. A later species-only label does not identify an alternative subspecies.
NERODIA RHOMBIFER RHOMBIFER|127|repNerodiarhombifer|48|(Hallowell, 1852)|||The northern diamond-backed watersnake is listed at the nominate subspecies rank in SSAR and the specialist account.|Keep the explicit trinomial. Check any claimed intergrades separately from the general nomenclatural comparison.
NERODIA ERYTHROGASTER ERYTHROGASTER|105|w16s177|47|(Forster, 1771)|Nerodia erythrogaster|I=-|SSAR records historical subspecies but discusses the lack of support for a US subdivision. Follow the binomial used by the later CM release.|Retain colour descriptions and the filed population name. Do not infer a lineage from belly colour.
AGKISTRODON CONTORTRIX CONTORTRIX|101|r21Agkistrodoncontortrix|38|(Linnaeus, 1766)|Agkistrodon contortrix|I=-|Both accounts list the eastern copperhead as a species without the repeated subspecies. CM follows the same rank.|Check southwestern populations against laticinctus before any reassignment of an individual.
NATRIX MAURA|101|r:Natrixmaura||(Linnaeus, 1758)|||The specialist account retains the viperine water snake in Natrix, with Natricinae within its broader Colubridae. The CM family is compatible with that scheme.|Keep the binomial independent of local pattern variants and of treatments that elevate the subfamily.
GEOPHIS SEMIDOLIATUS|29|r:Geophissemidoliatus||(Duméril, Bibron & Duméril, 1854)|||The Mexican earth snake retains semidoliatus under Geophis. The specialist account places the dipsadine lineage within Colubridae.|Keep the family in that broad sense. Check scalation for any lookalike banded snakes.
STENORRHINA FREMINVILLII|123|r:Stenorrhinafreminvillei|||?||The specialist heading and later CM use freminvillei, but the synonymy records Freminvillii in the original description and recent authors still use the latter ending.|Compare the original spellings, any explicit emendation and prevailing usage under the Code before changing the suffix.
PELAMIS PLATURUS|102|r:Hydrophisplaturus||(Linnaeus, 1766)|Hydrophis platurus|F=Elapidae,G=Hydrophis|The specialist account includes the yellow-bellied sea snake in Hydrophis and the sea snake lineage within Elapidae. The species epithet is unchanged.|Change generic and family placement only. Do not assign an oceanic population or subspecies from drift records.""".splitlines()


MORE="""SCELOPORUS GRACIOSUS GRACIOSUS|100|r:Sceloporusgraciosus|34|Baird & Girard, 1852|||The northern sagebrush lizard retains the nominate subspecies in both sources. The CM series keeps this rank.|Check boundary populations separately from the explicit northern determination.
SCELOPORUS OCCIDENTALIS OCCIDENTALIS|136|r:Sceloporusoccidentalis|35|Baird & Girard, 1852|||SSAR discusses population structure and secondary contact but still lists the nominate western fence lizard. The specialist account agrees.|Do not infer a genetic cluster or assign island populations without provenance.
SCELOPORUS MERRIAMI AUSTRALIS|94|r:Sceloporusmerriami||Williams, Smith & Chrapliwy, 1960|||The database explicitly lists the southern subspecies australis. Its full treatment includes Mexico, beyond the geographic scope of the US checklist.|Preserve the filed rank. Verify boundaries with adjacent canyon lizard populations separately.
SCELOPORUS UNDULATUS TRISTICHUS|101|w16s195|36|Cope in Yarrow, 1875|Sceloporus tristichus|S=tristichus,I=+|The plateau form is treated as a species in both specialist treatments despite incomplete separation. CM continues to use the historical trinomial.|This elevates a recorded epithet. It does not diagnose hybrids or establish the origin of the freight interception.
CALLISAURUS DRACONOIDES VENTRALIS|119|r9draconoides|27|(Hallowell, 1852)|||The eastern zebra-tailed form is explicit in the specialist account and survives as a legacy subspecies in SSAR.|Keep the original label. Do not presume a distinct genetic lineage for undated or unlocalized material.
BASILISCUS VITTATUS|124|r:Basiliscusvittatus||Wiegmann, 1828|||The original binomial for the brown basilisk is retained in Corytophanidae. The Mexican and Central American records remain under the same name at CM.|Preserve the epithet. Confirm species by scalation and pattern for immature material.
ACANTHODACTYLUS ERYTHRURUS ERYTHRURUS|127|r:Acanthodactyluserythrurus||(Schinz, 1833)|||The database recognizes the nominate fringe-fingered form. The ending erythrurus is used in Acanthodactylus for the earlier Lacerta erythrura.|Keep this Spanish series distinguished from the North African forms. Check any suggested intergrades separately.
PODARCIS HISPANICA VAUCHERI|84|r:Podarcisvaucheri||(Boulenger, 1905)|Podarcis vaucheri|S=vaucheri,I=+|The account traces the epithet from a variety of Lacerta muralis through the hispanica combination to full species in Podarcis. Later CM agrees.|Only promote records explicitly filed as vaucheri. Verify any doubtful wall lizard from a contact area separately.
BLANUS CINEREUS CINEREUS|20|r:Blanuscinereus||(Vandelli, 1797)|Blanus cinereus|F=Blanidae,I=-|The current account places Blanus in Blanidae and treats mariae as a synonym of cinereus after reconsideration of the name-bearing specimen. It lists no nominate subspecies.|Use the species name without a repeated epithet. Check the distinction from other Iberian Blanus where material permits.
CHAMAELEO CHAMAELEON CHAMAELEON|44|r:Chamaeleochamaeleon||(Linnaeus, 1758)|||The specialist list distinguishes the nominate Mediterranean form within Chamaeleo. Both CM editions explicitly record it.|Keep the trinomial. Check introductions and population origins separately from the name.
CHAMAELEO CHAMAELEON|12|r:Chamaeleochamaeleon||(Linnaeus, 1758)|||The common chameleon remains in Chamaeleo. The spelling of the specific epithet differs intentionally from the genus.|The binomial does not establish a subspecies. Keep the separate nominate group distinct.
CHAMAELEO CRISTATUS|100|r:Trioceroscristatus||(Stutchbury, 1837)|Trioceros cristatus|G=Trioceros|The crested chameleon belongs to Trioceros in the specialist classification. The Cameroonian series retains cristatus in the later catalogue.|Only the genus changes. Preserve the original locality and field identifications.
GEHYRA MUTILATA|121|r:Gehyramutilata||(Wiegmann, 1834)|||The database continues to treat the variable stump-toed gecko under this combination, including transported populations.|Retain the species. Do not infer native origin or genetic uniformity across islands.
GEKKO GECKO|114|r:Gekkogecko||(Linnaeus, 1758)|||The Tokay account uses Gekko for the genus and gecko for the epithet. The two spellings are intentional.|The source does not distinguish subspecies. Check colour forms and trade provenance before adding precision.
COSYMBOTUS PLATYURUS|86|r:Hemidactylusplatyurus||(Schneider, 1797)|Hemidactylus platyurus|G=Hemidactylus|The flat-tailed house gecko is included in Hemidactylus. Two later catalogue entries still use Cosymbotus for the same species.|Retain the epithet and do not conflate this taxon with other transported house geckos.
TARENTOLA MAURITANICA|136|r:Tarentolamauritanica||(Linnaeus, 1758)|Tarentola mauritanica|F=Phyllodactylidae|The specialist hierarchy removes Tarentola from the former broad Gekkonidae. The Mediterranean species name is unchanged.|Only the family changes. Leave North African and Iberian population limits open.
THECADACTYLUS RAPICAUDA|100|r:Thecadactylusrapicauda||(Houttuyn, 1782)|Thecadactylus rapicauda|F=Phyllodactylidae|The turnip-tailed gecko belongs to Phyllodactylidae under the current treatment. This family placement survives the division of the southwestern lineage.|Restrict this to family placement. Check island provenance and species limits separately.
LEIOCEPHALUS INAGUAE|48|r:Leiocephalusinaguae||Cochran, 1931|Leiocephalus inaguae|F=Leiocephalidae|The Great Inagua species retains Cochran’s combination. The specialist account recognizes Leiocephalidae apart from Tropiduridae.|Only the family is revised. The early Worthington exchange is assessed separately from the species history.
NINIA SEBAE SEBAE|102|w16s178||(Duméril, Bibron & Duméril, 1854)|||The specialist account retains the nominate red coffee snake within sebae. CM continues to distinguish it from morleyi.|Keep the explicit subspecies. Do not infer natural range from intercepted produce.
ACRIS GRYLLUS GRYLLUS|135|a8gryllus a8crepitans|1|(LeConte, 1825)|Acris gryllus|I=-|SSAR and Frost list the southern cricket frog without the repeated nominate subspecies. CM still carries the historical rank.|Use the species alone. Check the contact with crepitans using calls and voucher morphology.
PHRYNOSOMA HERNANDEZI|140|r:Phrynosomahernandesi|31||?||The account uses hernandesi. CM now distinguishes that name, a brevirostris series and genus-only records. A spelling replacement across all 140 would conceal a loss of precision.|Check original determinations and the horned lizard revision before proposing a species for the genus-only records.
HEMIDACTYLUS MABOUIA|137|r:Hemidactylusmabouia|||?||The tropical house gecko retains mabouia under the specialist treatment, but the historical African complex is broader. CM has reduced twelve determinations to genus only.|Separate transported New World material from unresolved African identifications. Do not restore a species where evidence was withdrawn.
OXYBELIS AENEUS|105|r21Oxybelisaeneus|||?||The modern vine snake treatment divides the former widespread aeneus concept. Most of this series is Mexican despite the later CM retention of the old name.|Consult locality-specific diagnoses and scale data before applying the revised species limits.""".splitlines()

for form,n,author in [('coryi',67,'Schmidt, 1936'),('hodsdoni',51,'Schmidt, 1936'),
                      ('microcyon',70,'Schwartz, 1959'),('virescens',99,'Stejneger, 1901')]:
    MORE.append(f'LEIOCEPHALUS CARINATUS {form.upper()}|{n}|r:Leiocephaluscarinatus||{author}|Leiocephalus carinatus {form}|F=Leiocephalidae|The specialist treatment lists {form} under carinatus and places the curly-tailed lizards in Leiocephalidae.|Preserve the named island form. Only the family changes. Verify island provenance before any subspecies reassignment.')


MORE.extend("""HOPLOBATRACHUS TIGERINUS|109|a:Hoplobatrachustigerinus|||?||Frost retains tigerinus in Hoplobatrachus. The Indian material is consistent with that treatment. The listed range does not include Sri Lanka.|Check the two Sri Lankan records and the origin of the Pakistani material separately before accepting the full series.
NECTURUS MACULOSUS MACULOSUS|89|a:Necturusmaculosus|17|(Rafinesque, 1818)|Necturus maculosus|I=-|SSAR lists the mudpuppy as a species and discusses unresolved lineages in the Hiwassee drainage. Use the species rank in Frost for this predominantly Great Lakes and Ohio basin series.|The later CM records retain the nominate subspecies. Keep drainage evidence separate and check any proposed narrower identification.
Dendropsophus minutus|86|a:Dendropsophusminutus|||?||Frost discusses the 2025 application of goughi to northern lineages of this complex. The series includes both Guianan and southern material.|Check original calls, vouchers and lineage evidence before applying the narrower name. The CM binomial alone cannot separate the lineages.
HYLA BIVITTATA|43|a:Dendropsophusminutus||(Peters, 1872)|Dendropsophus minutus|G=Dendropsophus,S=minutus|Frost includes Boulenger’s Hyla bivittata of 1888 and its later use under minuta in the synonymy of minutus. The Paraguayan series retains that southern species concept in the later release.|Use this for the historical name comparison. It does not resolve population structure or extend the treatment to the northern complex.
HYLA NANA|96|a:Dendropsophusnanus|||?||Older nanus records encompass several similar species. Frost cautions about the pre-2021 usage. CM now assigns eight of these frogs to sanborni.|Compare calls and body proportions before transferring the historical nana entries to individual species of Dendropsophus.
AGKISTRODON PISCIVORUS LEUCOSTOMA|98|r:Agkistrodonpiscivorus|38|(Lacépède, 1789)|Agkistrodon piscivorus|I=-|The western cottonmouth epithet is in the synonymy of piscivorus. SSAR distinguishes conanti and does not retain leucostoma as a subspecies.|Retire the western population rank under this treatment. The later CM binomial does not diagnose introgression.
AGKISTRODON PISCIVORUS PISCIVORUS|32|r:Agkistrodonpiscivorus|38|(Lacépède, 1789)|Agkistrodon piscivorus|I=-|The nominate form retains the species epithet when conanti is treated separately. SSAR and CM now use the binomial.|Only the repeated epithet is removed. Check individual animals from contact areas before applying a lineage diagnosis.
AGKISTRODON PISCIVORUS CONANTI|24|r:Agkistrodonpiscivorus|38|Gloyd, 1969|Agkistrodon conanti|S=conanti,I=+|SSAR recognizes the Florida form at species rank based on lineage evidence. The recorded conanti epithet and the subsequent CM combination agree.|A name comparison does not prove pure ancestry. SSAR reports introgression in northern Florida. Recheck Georgia and contact-zone animals.
AGKISTRODON PISCIVORUS|72|r:Agkistrodonpiscivorus|38||?||This older species-only series includes Florida records and material without a state. Unlike the explicit nominate and conanti determinations, it cannot be divided reliably from its name.|Compare the original determinations and voucher histories with the two-species treatment. Do not infer ancestry at the Florida contact.
CALAMARIA GERVAISI|86|r:Calamariagervaisii||Duméril, Bibron & Duméril, 1854|Calamaria gervaisii|S=gervaisii|The specialist synonymy gives gervaisii in the 1854 description and documents later use of the single i. CM restores the double i in its Philippine series.|This is a spelling proposal. The historical uncertainty over the type locality supplies no reason to move individual collection sites.
GONATODES ANTILLENSIS|92|r:Gonatodesantillensis||(Lidth de Jeude, 1887)|||The specialist account retains antillensis in Gonatodes and includes both Bonaire and Curaçao. The two CM releases agree.|Retain the species name without assigning a further island form. The history of roquensis is a separate type question.
PITUOPHIS MELANOLEUCUS AFFINIS|92|r:Pituophiscatenifer|49|Hallowell, 1852|Pituophis catenifer affinis|S=catenifer|The Sonoran form was grouped with the pine snakes as melanoleucus. Both accounts now place affinis under catenifer.|Retain the explicit historical subspecies. Four later CM entries stop at species. Check their individual assignment before treating the rank as reconfirmed.
PITUOPHIS MELANOLEUCUS DESERTICOLA|53|r:Pituophiscatenifer|49|Stejneger, 1893|Pituophis catenifer deserticola|S=catenifer|The Great Basin subspecies deserticola belongs to the gophersnake catenifer under both treatments and in CM’s later series.|Keep the population epithet. Check intergrades near the range boundary separately from the change in parent species.
PITUOPHIS MELANOLEUCUS SAYI|76|r:Pituophiscatenifer|49|(Schlegel, 1837)|Pituophis catenifer sayi|S=catenifer|SSAR and the specialist list retain the bullsnake as sayi under catenifer instead of the broad historical melanoleucus.|One later record is at species rank only. Keep its earlier subspecies as a historical comparison subject to confirmation.
PORTHIDIUM YUCATANICUM|96|r:Porthidiumyucatanicum||(Smith, 1941)|||The account traces Trimeresurus yucatanicus through Bothrops to the neuter ending in Porthidium. The filed spelling already agrees.|Keep the explicit species for this Mexican series. No further population assignment is supported.
SISTRURUS CATENATUS CATENATUS|92|r:Sistruruscatenatus|51||?||The database explains the conservation of the eastern name. SSAR separates tergeminus from catenatus. The older nominate series includes an Oklahoma entry and records of uncertain provenance.|Check the western outlier and records without reliable origins before dropping the repeated epithet across the series.
SPHAERODACTYLUS MACROLEPIS PARVUS|91|r:Sphaerodactylusparvus r:Sphaerodactylusmacrolepis||King, 1962|Sphaerodactylus parvus|S=parvus,I=+|King’s parvus was described under macrolepis. The specialist treatment recognizes it as an Anguilla Bank species. CM retains this explicit epithet in its later binomial.|Elevate only the already named parvus form. Do not translate macrolepis records from other islands by analogy.
THAMNOPHIS PROXIMUS ORARIUS|95|r:Thamnophisproximus|53|Rossman, 1963|||Both lists retain orarius as the Gulf Coast subspecies of the western ribbonsnake. The Texas and Louisiana series remains under this determination.|Keep the named population. Recheck transitions to the adjacent inland forms separately.
THAMNOPHIS PROXIMUS PROXIMUS|24|r:Thamnophisproximus|53|(Say in James, 1822)|||The nominate form remains listed. Use the 1822 date in SSAR, which cites Woodman’s publication study, while the database gives 1823.|Keep the named subspecies distinct from orarius. Preserve the museum’s own authority fields unchanged.
THAMNOPHIS PROXIMUS|44|r:Thamnophisproximus|53|(Say in James, 1822)|||Both accounts retain proximus at species rank. Follow the corrected publication year in SSAR for the authorship.|Several subspecies are available. The original binomial does not select one of them.""".splitlines())

def key(k):
    return 'h22'+k.replace(':','') if ':' in k else k

def sources(cite):
    urls={}
    for stem in ('h22g','h22i','n22a','n22more','n22moreR','n22r'):
        for line in (BASE/(stem+'.urls')).read_text(encoding='utf8').splitlines():
            f,url=line.split('|')
            urls[Path(f).stem]=url
    used={key(k) for row in AMP+REP+MORE for k in row.split('|')[2].split() if ':' in k}
    for k in sorted(used|{'h22aPtychadenauzungwensis'}):
        t=(BASE/(k+'.txt')).read_text(encoding='utf8')
        name=' '.join(t.splitlines()[0].split()[:2])
        assert name.replace(' ','')==k[4:] and name in urls[k].replace('-',' ').replace('/',' '),k
        if k.startswith('h22a'):
            cite(k,'Frost, D. R. (2026). Amphibian Species of the World, version 6.2. American Museum of Natural History, New York.',urls[k],name+', name history, distribution and comment')
        else:
            cite(k,'Uetz, P. et al., eds. The Reptile Database. '+name+'.',urls[k],name+', classification, synonymy and geographic scope')

def refs_for(refs,keys,page):
    return refs('ipt',*(key(k) for k in keys.split()),*([('ss pp. ' if '–' in page else 'ss p. ')+page] if page else []))

def names(add,refs,NO,PRO,HOLD):
    ranks={'S':'Species','G':'Genus','F':'Family','I':'Subspecies'}
    for row in AMP+REP+MORE:
        label,n,keys,page,author,target,edits,reason,limit=row.split('|')
        delta={}
        for change in edits.split(',') if edits else []:
            rank,value=change.split('=')
            delta[ranks[rank]]={'-':'Species only','+':'Raised to species'}.get(value,value)
        assert bool(delta)==(target not in ('','?')),label
        status=HOLD if target=='?' else PRO if delta else NO
        add(label,int(n),status,reason,limit,refs_for(refs,keys,page),author,target if delta else '',delta)


# These records have been checked against both publisher releases. Keeping
# the competing determinations separate prevents inheritance of group edits.
EXCEPTIONS=[
 ('90629 90630','RAMPHOTYPHLOPS BRAMINUS','Pseudoindotyphlops porrectus',
  'The Hahn series from spring 1979 carries Wynn’s 2014 determination as porrectus in the later CM release. The species differ as well as the genera. Check the head shields and longitudinal scale count.'),
 ('134982 134983','ANEIDES AENEUS','Aneides caryaensis',
  'The later name is the Hickory Nut Gorge species. The regional evidence agrees with that account but does not establish the precise collecting site. Verify the Dennis collecting station and the determination.'),
 ('29183','AMBYSTOMA JEFFERSONIANUM','Ambystoma maculatum',
  'Harrison’s Maine specimen of 6 June 1950 now carries maculatum. The entry supplies no determiner or date for that revision. Check the spotted salamander diagnosis and tag before applying either identification.'),
 ('8591','PSEUDACRIS BRACHYPHONA','Pseudacris feriarum',
  'CM credits Tom Pauley with the feriarum determination in 2025. Trace the voucher from Netting’s July 1934 series and the evidence for that change before retaining brachyphona.'),
 ('28989','PSEUDACRIS BRACHYPHONA','Pseudacris brachyphona',
  'The northern Alabama record needs comparison with collinsorum. CM retains brachyphona. The 1949 preparation date does not establish a species under the split. Seek the voucher and any associated calls.'),
 ('60883','Pelophylax perezi','Alytes obstetricans',
  'The three formalin specimens carry Busack’s December 1983 Alytes determination in the later release. The competing names are in different families. Check all three tags, the preparation and the identification history together.'),
 ('136635 S9651','EUMECES INEXPECTATUS','Plestiodon laticeps',
  'The later CM entry uses laticeps, a species change beyond the generic transfer. Check median subcaudal width, supralabials and the Virginia voucher against the identification history.'),
 ('P753 P757 P772 P780 P817 P1087','ANOLIS SAGREI SAGREI','Anolis bremeri insulaepinorum',
  'The later identification for this Link specimen from Isla de la Juventud is bremeri insulaepinorum. Check that island series against the original tags and diagnostic scales. The family proposal cannot settle the species.'),
 ('29009 29367 59122 59123 64602 64603 64615 64616 64618 64620 64621 64623','ANOLIS TROPIDONOTUS','Anolis wilsoni',
  'CM subsequently separates this Honduran specimen as wilsoni, described in 2016. Confirm the original event and diagnostic scales against the revision before accepting that narrower species.'),
 ('137907','DIADOPHIS PUNCTATUS ARNYI','Diadophis punctatus regalis',
  'Price’s New Mexico snake of 30 September 1986 now bears regalis in CM. Verify the collar and ventral pattern before choosing between this and arnyi.'),
 ('143916 143917 143918','DIADOPHIS PUNCTATUS PUNCTATUS','Diadophis punctatus edwardsii',
  'CM now uses edwardsii for this member of Hulse’s 20 July 1989 series. Compare the neck ring and ventral spotting on each animal before accepting the subspecies.')]
HOLDS={c:(label,later) for ids,label,later,_ in EXCEPTIONS for c in ids.split()}

def cases(item,refs,opinion,HOLD):
    keyed={row.split('|')[0]:row.split('|')[2:4] for row in AMP+REP}
    for ids,label,later,reason in EXCEPTIONS:
        src=refs_for(refs,*keyed[label])
        for c in ids.split():
            text=reason
            if c=='136635':text+=' CM points to Young’s field measurements.'
            if c=='S9651':text+=' CM records an earlier determination by Davis in 1965.'
            item(c,'Identification conflict',text,src,
                 specific=opinion(HOLD,'This record is excluded from the group comparison.',
                                  'Resolve the competing identification in the specimen history first.',src))
    item('S8731','Transport history','CM reports arrival in a shipment of bananas. The Pennsylvania event records an interception. Do not use it as a wild population record or infer a source country from the cargo.',refs('base21','ipt','w16s178'))
    item(28735,'Transport history','CM reports discovery in a freight car carrying grapes from the west. The Pennsylvania record documents transport and cannot establish the animal’s original range.',refs('base21','ipt','w16s195'))

# A scope can only retain the explicit identification or update its combination
# or rank. A different species in the subsequent release always excludes it.
US='United States'
SCOPES={
 'PLETHODON GLUTINOSUS':(US,{'Pennsylvania','New York','Ohio','West Virginia'},'Plethodon glutinosus'),
 'PLETHODON WEHRLEI':(US,{'Pennsylvania','New York'},'Plethodon wehrlei'),
 'DESMOGNATHUS FUSCUS':(US,twentieth.NORTH['DESMOGNATHUS FUSCUS FUSCUS']-{'Québec'},'Desmognathus fuscus'),
 'ACRIS CREPITANS CREPITANS':(US,{'Virginia','Maryland','Pennsylvania','Delaware','New Jersey'},'Acris crepitans'),
 'HOPLOBATRACHUS TIGERINUS':('India',None,'Hoplobatrachus tigerinus'),
 'SISTRURUS CATENATUS CATENATUS':(US,{'Pennsylvania','Indiana','Michigan','Ohio','Wisconsin'},'Sistrurus catenatus'),
 'CHELYDRA SERPENTINA':(US,None,'Chelydra serpentina'),
 'GRAPTEMYS OUACHITENSIS':(US,{'Wisconsin','Minnesota','Indiana','Tennessee','Arkansas'},'Graptemys ouachitensis'),
 'AMBYSTOMA TIGRINUM TIGRINUM':(US,{'Delaware','New York','Maryland','New Jersey','Pennsylvania','Ohio','Indiana'},'Ambystoma tigrinum tigrinum'),
 'RANA ANGOLENSIS':('Angola',{'Bié','Malanje'},'Amietia angolensis'),
 'RANA ERYTHRAEA':({'Philippines','Malaysia'},{'NEGROS','NEGROS IS','TERENGGANU','Pahang','SARAWAK'},'Hylarana erythraea'),
 'EUPHLYCTIS HEXADACTYLUS':('India',{'Kerala','Tamil Nadu'},'Euphlyctis hexadactylus'),
 'MANNOPHRYNE TRINITATIS':('Trinidad and Tobago',None,'Mannophryne trinitatis'),
 'SCINAX RUBRA':({'Suriname','Guyana'},None,'Scinax ruber'),
 'HEMIDACTYLUS MABOUIA':('Anguilla',None,'Hemidactylus mabouia'),
 'BUFO VALLICEPS':({'Belize','Guatemala'},None,'Incilius valliceps'),
 'HOLBROOKIA MACULATA APPROXIMANS':(US,{'Arizona','New Mexico','Colorado'},'Holbrookia maculata'),
 'PHRYNOSOMA HERNANDEZI':(US,{'Arizona','New Mexico','Utah','Colorado'},'Phrynosoma hernandesi')}

def within(label,v,later,flags):
    if label not in SCOPES:return False
    countries,regions,expected=SCOPES[label]
    if later!=expected or v['country'] not in ({countries} if isinstance(countries,str) else countries):return False
    if regions and v['stateProvince'] not in regions:return False
    if label=='CHELYDRA SERPENTINA' and not v['stateProvince']:return False
    if v['typeStatus'] or v['identificationQualifier'] or v['previousIdentifications'].strip():return False
    if any(x in flags for x in ('status lead','class differs','unflagged type','mixed lead')):return False
    notes=' '.join(v[k] for k in ('occurrenceRemarks','identificationRemarks','organismRemarks','eventRemarks','locality'))
    return not twentieth.RISK.search(notes) and not any(x in notes.upper() for x in (
        'HATCHED','PARENT','HATCHLING','INTRODUCED','TRANSPORT','AQUARIUM','PET SHOP','ROSSIGNONII','SABINENSIS','MEXICAN','BREEDING COLONY'))

def portions(opinion,refs,NO,PRO):
    result={}
    def limit(label,author,sources,why,caveat,target='',**changes):
        result[label]=opinion(PRO if changes else NO,why,caveat,refs('ipt',*sources),author,target,changes)
    limit('PLETHODON GLUTINOSUS','(Green, 1818)',['ss pp. 18–19','h22aPlethodonglutinosus','h22aPlethodoncylindraceus'],
          'The northern slimy salamander retains glutinosus under the narrower treatment. Keep the matching name for the Pennsylvania, New York, Ohio and West Virginia comparison.',
          'Exclude earlier competing determinations and all later species replacements. This does not assign an animal to a genetic lineage.')
    limit('PLETHODON WEHRLEI','Fowler & Dunn, 1917',['ss pp. 18–19','a8wehrlei','kuch18'],
          'The northern species retains wehrlei in Pennsylvania and southwestern New York. The later release maintains that determination for this part of the series.',
          'Keep the Appalachian segregates, individually studied vouchers and records with earlier alternative identifications separate.')
    limit('DESMOGNATHUS FUSCUS','(Green, 1818)',['ss pp. 12–14','as20Desmognathusfuscus'],
          'Both treatments retain fuscus for the northern dusky salamander. These northern records are already at species rank and CM retains that determination.',
          'The southern mountains and competing identifications remain outside this comparison. Do not infer a genomic lineage.')
    limit('ACRIS CREPITANS CREPITANS','Baird, 1854',['ss p. 1','a8crepitans','a8gryllus'],
          'Frost and SSAR distinguish blanchardi and list the eastern cricket frog at species rank. Both CM releases preserve crepitans for this Mid-Atlantic subset.',
          'Retire the repeated epithet only. Keep possible hybrids and mixed lots separate.','Acris crepitans',Subspecies='Species only')
    limit('CHELYDRA SERPENTINA','(Linnaeus, 1758)',['ss p. 56','tt pp. 124–126, Chelydra'],
          'The common snapping turtle retains serpentina in the US under both specialist treatments. The same species remains in the later catalogue.',
          'This excludes the later rossignonii records, unknown states and indicated laboratory or hatchling material. No parental or source population is inferred.')
    limit('GRAPTEMYS OUACHITENSIS','Cagle, 1953',['ss pp. 58–59','tt p. 167, Graptemys ouachitensis'],
          'Keep the species used in both CM releases for the Mississippi drainage series outside the Sabine range. Both specialist lists retain ouachitensis.',
          'Leave Louisiana and uncertain provenance aside. Check head pattern and shell characters before any individual reassignment.')
    limit('AMBYSTOMA TIGRINUM TIGRINUM','(Green, 1825)',['ss p. 11','h22aAmbystomatigrinum'],
          'SSAR and Frost use tigrinum at species rank for the eastern tiger salamander. The later CM name retains the same epithet in these eastern series.',
          'Remove only the repeated rank. No change is extended to western tiger salamanders or unresolved origin.','Ambystoma tigrinum',Subspecies='Species only')
    limit('RANA ANGOLENSIS','(Barboza du Bocage, 1866)',['h22aAmietiaangolensis','h22aAmietianutti','h22aAmietiadelalandii'],
          'The Bié and Malanje series with unchanged species epithet fit the restricted angolensis account in Amietia. The subsequent CM determination agrees.',
          'Use Amietia in Pyxicephalidae. Keep the other African populations and changed species separate.','Amietia angolensis',Genus='Amietia',Family='Pyxicephalidae')
    limit('RANA ERYTHRAEA','(Schlegel, 1837)',['h22aHylaranaerythraea'],
          'Frost places erythraea in Hylarana and explicitly covers Negros and Malaysia. CM retains that epithet.',
          'Exclude the Kerala records. The generic proposal does not establish whether an individual was introduced.','Hylarana erythraea',Genus='Hylarana')
    limit('EUPHLYCTIS HEXADACTYLUS','(Lesson, 1834)',['h22aPhrynodermahexadactylum'],
          'Use the combination Phrynoderma hexadactylum for the southern Indian comparison. The ending agrees with the neuter genus. CM retains the Euphlyctis combination.',
          'Restrict this comparison to Kerala and Tamil Nadu. No identification is proposed for the Sri Lankan material.','Phrynoderma hexadactylum',Genus='Phrynoderma',Species='hexadactylum')
    limit('MANNOPHRYNE TRINITATIS','(Garman, 1888)',['h22aMannophrynetrinitatis'],
          'Frost places Mannophryne in Aromobatidae and restricts trinitatis to Trinidad. The island series retains this species in CM.',
          'No mainland material is included. Review mountain range provenance and diagnostic characters for individual placement.', 'Mannophryne trinitatis',Family='Aromobatidae')
    limit('SCINAX RUBRA','(Laurenti, 1768)',['h22aScinaxruber'],
          'Frost includes Guyana and Suriname in the documented range and uses ruber with Scinax. The later CM entry agrees with that ending.',
          'This spelling comparison excludes the broader Amazonian series.','Scinax ruber',Species='ruber')
    limit('HEMIDACTYLUS MABOUIA','(Moreau de Jonnès, 1818)',['h22rHemidactylusmabouia'],
          'Retain the tropical house gecko name for the Anguilla series with a consistent species identification.',
          'This does not establish a native population or identify the unresolved African material.')
    limit('BUFO VALLICEPS','(Wiegmann, 1833)',['h22aInciliusvalliceps','h22aInciliusnebulifer'],
          'The Belize and Guatemala records that retain valliceps fall within the Central American concept in Incilius. The later CM combination agrees.',
          'Only the genus changes. Exclude any later species replacement and the more northerly Gulf series.','Incilius valliceps',Genus='Incilius')
    limit('HOLBROOKIA MACULATA APPROXIMANS','Girard, 1851',['ss p. 29','h22rHolbrookiaapproximans','h22rHolbrookiamaculata'],
          'The current specialist account excludes US reports from approximans. CM keeps the species maculata for this southwestern US series without the disputed subspecies.',
          'Remove that rank without inferring another population. Keep the Mexican approximans entries separate.','Holbrookia maculata',Subspecies='Species only')
    limit('PHRYNOSOMA HERNANDEZI','Girard, 1858',['h22rPhrynosomahernandesi','ss p. 31'],
          'Both accounts use hernandesi. The later CM entry identifies the same species under that spelling for this southwestern series.',
          'Limit this spelling change to consistent determinations. Exclude the genus-only and brevirostris records.','Phrynosoma hernandesi',Species='hernandesi')
    limit('HOPLOBATRACHUS TIGERINUS','(Daudin, 1802)',['h22aHoplobatrachustigerinus'],
          'The Indian bullfrog retains tigerinus in Hoplobatrachus. The distribution in Frost includes the Indian series and the older Rana tigerina usage is accounted for.',
          'This comparison applies only to the consistent Indian records. Retain other origins for separate review.')
    limit('SISTRURUS CATENATUS CATENATUS','(Rafinesque, 1818)',['ss p. 51','h22rSistruruscatenatus'],
          'The eastern massasauga retains the name catenatus after segregation of the western species. CM subsequently uses that binomial in the Great Lakes comparison.',
          'Retire the repeated rank only. Keep ambiguous states, possible western material and disputed origins separate.','Sistrurus catenatus',Subspecies='Species only')
    assert result.keys()==SCOPES.keys()
    return result

