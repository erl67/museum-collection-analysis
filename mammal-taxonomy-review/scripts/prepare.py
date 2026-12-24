"""Build the frozen CM Vertebrate Paleontology mammal review from the December CSV."""
from __future__ import annotations
import argparse
import csv
import gzip
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / '.work'
SOURCE = Path(r'G:\My Drive\ornis\GBIF\CM_Vertebrate_Paleontology.csv')
SOURCE_HASH = '52be1e7e1165890e38e111f60f99b38293c3471049ba850cf1adefcf24f2da29'
ATLAS = ROOT.parents[1] / 'museum-atlas'
BASE = 'https://cmbirds.org/atlas/paleo'
GBIF = 'https://www.gbif.org/occurrence/'
WIKI = 'https://en.wikipedia.org/wiki/Special:Search'
OUTPUT = ROOT / 'outputs' / '01a2a508-4cc1-7ab0-8ac9-2a95a8bbec98'
BOOK = OUTPUT / 'CM_Mammal_Taxonomy_Review.xlsx'
DATABASE = ROOT / 'CM_Mammal_Research.sqlite'
SPEC = 'CM_Mammal_Specimens.csv'
REVIEW = 'CM_Mammal_Identifications.csv'
AMBIG = 'CM_Mammal_Ambiguous.csv'
ORIGINAL = 'verbatimScientificName higherClassification identificationQualifier verbatimIdentification verbatimTaxonRank'.split()
GBIF_FIELDS = ('scientificName class order family genus specificEpithet infraspecificEpithet '
               'taxonRank taxonKey acceptedTaxonKey').split()
RESEARCH = ['accepted_scientific_name','accepted_genus','accepted_family','accepted_order','taxonomic_status',
            'historical_names_and_synonyms','nature_of_change','taxonomic_authority','supporting_publication',
            'doi','additional_references','evidence_summary','conflicting_taxonomic_opinions','confidence','review_status']
RETURN = ['opinions','opinion_specimens','publications','opinion_references','historical_names','name_references','conflicts']
# One reason per row, even when several pieces of evidence prompt the same decision.
DETAILS = {
    'class_conflict': 'Museum Mammalia conflicts with the GBIF class. Check the original identification.',
    'reverse_conflict': 'GBIF reports Mammalia under another museum class. Check the source label and the class assignment.',
    'questioned': 'The museum marks Mammalia with a question mark. GBIF does not preserve that uncertainty in class.',
    'indet': 'The museum gives INDET. The same Pteropodidae name recurs across unlike preparations. Confirm on the label.',
    'mixed': 'A mixed or associated lot mentions mammals. Check whether the number includes mammal material.',
    'broad': 'The source class is broad, blank or unknown. Check the catalogue or preparation before assigning a class.',
    'tetrapod': 'The museum gives only TETROPODA and TETRAPOD. Verify the Amphibia assignment against the label.',
    'mention': 'Check the material and context of the mammal reference before including this number.',
}
# From the complete scan of identification and preparation text. Do not infer a class
# from a neighbouring object or a tooth mark on a named reptile.
CONTEXT = {'1471': 'associated_fragments', '8702': 'gnaw_marks_only'}
TEXT_FIELDS = ('higherClassification verbatimScientificName scientificName acceptedScientificName '
               'previousIdentifications identificationRemarks occurrenceRemarks preparations associatedTaxa '
               'organismRemarks verbatimIdentification taxonRemarks vernacularName').split()
MENTION = re.compile(r'\b(?:MAMM\w*|RODENT\w*|MARSUPIAL\w*|HORSES?|MASTODONS?|BATS?|PRIMATES?|'
                     r'RABBIT|DEER|ELEPHANT|MOUSE|MICE|RAT|SHREW|DOG|BEAR|CAT|BISON|WHALE|HUMAN|'
                     r'MONOTREM\w*|THERIAN\w*|CAMELS?|CANIS|TAMIAS|BOVID\w*|UNGULATE\w*)\b', re.I)
HIGHER = set(('Mammalia Marsupialia Artiodactyla Carnivora Cetacea Chiroptera Cimolesta Condylarthra '
              'Creodonta Dermoptera Edentata Erinaceomorpha Insectivora Lagomorpha Mesonychia '
              'Multituberculata Pantodonta Pantolesta Perissodactyla Pholidota Primates Proboscidea '
              'Proteutheria Rodentia Taeniodonta').split())


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def records(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rd = csv.reader(f, strict=True)
        head = next(rd)
        check(len(head) == len(set(head)) == 231, 'Unexpected columns')
        for i, row in enumerate(rd, 2):
            yield i, dict(zip(head, row, strict=True))


def atlas_index(data):
    group_map = json.loads((data / 'records.json').read_bytes())['paleontology']['groups']
    cards, counts = {}, Counter()
    for key, group in group_map.items():
        for name in group['files']:
            path = data / 'paleontology' / name
            check(digest(path)[:24] in name, f'Atlas chunk checksum failed for {name}')
            strings, rows, *_ = json.loads(gzip.decompress(path.read_bytes()))
            for number, x, y, obj, *_ in rows:
                gbif = str(obj['gbif'] if isinstance(obj, dict) else obj)
                check(gbif not in cards, 'Duplicate Atlas occurrence')
                cards[gbif] = (number, 'paleontology-' + key)
                counts[key] += 1
        check(counts[key] == group['count'], 'Atlas group mismatch')
    check(len(set(c[0] for c in cards.values())) == len(cards), 'Duplicate Atlas number')
    return cards


def link_for(row, cards):
    key = row['gbifID']
    if key not in cards:
        return '', GBIF + key
    number, layer = cards[key]
    check(row['catalogNumber'] == number, 'Atlas card identity mismatch ' + key)
    return layer, BASE + '?' + urlencode({'layer':layer,'record':number})


def original_id(row):
    parts = ['CM-VP-v1', *(row[c] for c in ORIGINAL)]
    data = json.dumps(parts, ensure_ascii=False, separators=(',',':')).encode('utf-8')
    return 'CMI-' + hashlib.sha256(data).hexdigest()[:20]


def screen(row):
    top = row['higherClassification'].split('|')[0].strip().upper()
    gbif = row['class'].strip().upper()
    check((gbif == 'MAMMALIA') == (row['classKey'] == '6224G'), 'Unexpected classKey')
    if top == 'MAMMALIA':
        if gbif and gbif != top:
            return 'ambiguous', 'class_conflict'
        return 'included', 'agreement' if gbif else 'class_blank'
    if top == 'MAMMALIA?':
        return 'ambiguous', 'questioned'
    if top == 'INDET':
        return 'ambiguous', 'indet'
    if gbif == 'MAMMALIA':
        return 'ambiguous', 'reverse_conflict'
    if 'ETC' in row['higherClassification'] or row['catalogNumber'] in ('1160','12984'):
        return 'ambiguous', 'mixed'
    if top == 'TETROPODA':
        return 'ambiguous', 'tetrapod'
    if top in ('VERTEBRATA','CHORDATA','UNKNOWN','UNIDENTIFIED','INCERTAE') or (not top and not gbif):
        return 'ambiguous', 'broad'
    if row['catalogNumber'] in CONTEXT:
        return 'excluded', CONTEXT[row['catalogNumber']]
    if MENTION.search(' '.join(row[c] for c in TEXT_FIELDS)):
        return 'ambiguous', 'mention'
    return 'excluded', 'other_class'


def scope_note(row):
    text = row['preparations'].upper()
    notes = []
    if not row['class']:
        notes.append('GBIF class blank')
    if not row['verbatimScientificName']:
        notes.append('No verbatim name')
    if re.search(r'RODENT GNAWED TURTLE|BONE WITH RODENT GNAW', text):
        notes.append('Rodent trace on another object')
    elif re.search(r'\b(?:BIRDS?|TURTLE|FISH|REPTILE)\b', text) or re.search(r' ETC| & ', row['higherClassification']):
        notes.append('Possible mixed lot')
    if 'COPROLIT' in text:
        notes.append('Coprolite mentioned')
    return '. '.join(notes)


def name_fields(row):
    """Mechanical name forms used for orientation only. No accepted names inferred."""
    _, order, family, label = (s.strip() for s in row['higherClassification'].split('|'))
    name = row['verbatimScientificName']
    genus = epithet = third = level = query = ''
    if not name:
        form = 'No name'
    elif name in HIGHER or name.endswith('idae') and ' ' not in name:
        form = 'Class' if name == 'Mammalia' else ('Family form' if name.endswith('idae') else 'Other higher name')
        level, query = 'Higher', name
    else:
        genus, *parts = name.split()
        check(re.fullmatch('[A-Z][a-z]+',genus), 'Unrecognized first token ' + name)
        level, query, form = 'Genus', genus, 'Genus only'
        if genus in HIGHER:
            genus, query, level, form = '', name, 'Name', 'Uncertain combination'
        elif '/' in name or '&' in name or ' or ' in name:
            form = 'Alternatives'
        elif parts:
            words = [w for w in parts if w not in ('cf','nr','near','aff','cg')]
            if words and words[0] not in ('sp','n','new','large','indet') and re.fullmatch('[a-z]+', words[0]):
                epithet = words[0]
                query, level, form = genus + ' ' + epithet, 'Species', 'Binomial form'
                if len(words) == 2 and words[1] != 'sp' and re.fullmatch('[a-z]+', words[1]):
                    third, form = words[1], 'Trinomial form'
            else:
                form = 'Genus with notation'
    url = WIKI + '?' + urlencode({'search':query}) if query else ''
    return dict(name_form=form, name_genus=genus, name_epithet=epithet, third_epithet=third,
                museum_order=order, museum_family=family, museum_label=label,
                wiki_level=level, wiki_query=query, wiki_url=url)


def csv_write(path, fields, rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


def json_write(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n',encoding='utf-8')


def insert(conn, table, data):
    sql = 'INSERT INTO ' + table + '(' + ','.join('"'+k+'"' for k in data) + ') VALUES (' + ','.join('?'*len(data)) + ')'
    conn.execute(sql,tuple(data.values()))


def store_source(conn, head, kept, blank, distinct):
    # Factor columns that are constant (including unused columns) without losing text.
    changing = []
    expressions = []
    for pos, col in enumerate(head,1):
        conn.execute('INSERT INTO source_columns VALUES (?,?,?,?,?)',
                     (pos,col,blank['included'][col],blank['ambiguous'][col],len(distinct[col])))
        initial = kept[0][col]
        if any(row[col] != initial for row in kept):
            changing.append(col)
            expressions.append('"' + col + '"')
        else:
            expressions.append("'" + initial.replace("'","''") + "' AS " + '"' + col + '"')
    columns = ','.join('"' + c + '" TEXT NOT NULL' for c in changing)
    conn.execute('CREATE TABLE source_values (source_row INTEGER PRIMARY KEY REFERENCES screening,'+columns+')')
    sql = 'INSERT INTO source_values VALUES (' + ','.join('?'*(len(changing)+1)) + ')'
    conn.executemany(sql, ((row['source_row'], *(row[c] for c in changing)) for row in kept))
    conn.execute('CREATE VIEW source_records AS SELECT source_row,'+','.join(expressions)+' FROM source_values')


def prepare(source, atlas):
    check(digest(source) == SOURCE_HASH, 'Input is not the reviewed snapshot. Recheck decisions before processing a new release.')
    WORK.mkdir(exist_ok=True)
    OUTPUT.mkdir(exist_ok=True, parents=True)
    templates = ROOT / 'return_templates'
    templates.mkdir(exist_ok=True)
    if DATABASE.exists():
        with sqlite3.connect(DATABASE.as_uri()+'?mode=ro',uri=True) as old:
            check(all(not old.execute(f'SELECT 1 FROM {t} LIMIT 1').fetchone() for t in RETURN),
                  'Database has research results. Use a separate build folder.')
    index = atlas_index(atlas / 'dist/data')
    precise = atlas / '.local/atlas-precise/data'
    if precise.is_dir():
        check(index == atlas_index(precise), 'Atlas editions disagree')
    index_hash = hashlib.sha256(json.dumps(index,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    db_tmp = WORK / 'phase1.tmp'
    # Build in a disposable empty SQLite file, then promote only the checked database.
    db_tmp.write_bytes(b'')
    db = sqlite3.connect(db_tmp)
    db.executescript((ROOT/'scripts/schema.sql').read_text(encoding='utf-8'))
    ids, ledger, kept, pending = {}, [], [], []
    count = Counter()
    reasons = defaultdict(Counter)
    distinct = defaultdict(set)
    blank = defaultdict(Counter)
    ids_count, types = Counter(), Counter()
    cat_counts = Counter()
    atlas_missing = []
    for i,row in records(source):
        if i == 2:
            head = list(row)
        cat, gid = row['catalogNumber'],row['gbifID']
        cat_counts[cat] += 1
        check(cat and gid.isdigit() and row['occurrenceID'], 'Missing identifier')
        sid = 'CMVP-' + gid
        disposition, reason = screen(row)
        count[disposition] += 1
        reasons[disposition][reason] += 1
        layer, link = link_for(row,index)
        if not layer:
            atlas_missing.append(cat)
        screen_row = dict(source_row=i,specimen_id=sid,gbifID=gid,occurrenceID=row['occurrenceID'],
                          catalogNumber=cat,museum_class=row['higherClassification'].split('|')[0].strip(),
                          gbif_class=row['class'],disposition=disposition,reason=reason)
        ledger.append(screen_row)
        insert(db,'screening',screen_row)
        if disposition == 'excluded':
            continue
        for col, val in row.items():
            if not val:
                blank[disposition][col] += 1
            elif disposition == 'included':
                distinct[col].add(val)
        iid = original_id(row)
        location = dict(atlas_layer=layer,catalogue_url=link)
        if disposition == 'included':
            if iid not in ids:
                data = dict(identification_id=iid, **{c:row[c] for c in ORIGINAL}, **name_fields(row))
                insert(db,'identifications',data)
                ids[iid] = dict(data, **{c:row[c] for c in GBIF_FIELDS})
            check(all(row[f] == ids[iid][f] for f in ORIGINAL+GBIF_FIELDS),'Inconsistent group or key collision '+iid)
            ids_count[iid] += 1
            types[iid] += bool(row['typeStatus'])
            details = dict(specimen_id=sid,identification_id=iid,scope_note=scope_note(row),**location)
            insert(db,'specimens',details)
            kept.append(dict(row,source_row=i,**details))
        else:
            details = dict(specimen_id=sid,candidate_id=iid,detail=DETAILS[reason],**location)
            insert(db,'ambiguous_records',details)
            pending.append(dict(row,source_row=i,reason=reason,**details))

    check(len(ledger) == len(index)+len(atlas_missing) == 84309,'Unexpected source or Atlas coverage')
    check(len(atlas_missing)==25 and all(cat_counts[c]>1 for c in atlas_missing),'Unexpected Atlas exceptions')
    check(set(index) <= {s['gbifID'] for s in ledger}, 'Atlas has unlinked GBIF IDs')
    check(sum(ids_count.values()) == len(kept), 'Unlinked specimens')
    check(not (set(ids) & {r['candidate_id'] for r in pending}), 'Candidate overlaps main set')
    def tax_sort(row):
        return (row['museum_family'] or '~', row['name_genus'] or '~', row['verbatimScientificName'] or '~',
                row['higherClassification'],row['identificationQualifier'],row['identification_id'])
    review = sorted(ids.values(),key=tax_sort)
    position = {r['identification_id']:i for i,r in enumerate(review)}
    for r in review:
        k = r['identification_id']
        r.update(specimen_count=ids_count[k],type_count=types[k])
        r.update(dict.fromkeys(RESEARCH,''))
    kept.sort(key=lambda r:(position[r['identification_id']],len(r['catalogNumber']),r['catalogNumber'],r['source_row']))
    pending.sort(key=lambda r:(r['reason'],r['higherClassification'],r['verbatimScientificName'],r['source_row']))
    store_source(db,head,kept+pending,blank,distinct)
    metadata = {'source_sha256':SOURCE_HASH, 'source_file':SOURCE.name, 'source_rows':str(len(ledger)),
                'atlas_key_sha256':index_hash, 'version':'CM-VP-v1','id_fields':json.dumps(ORIGINAL)}
    db.executemany('INSERT INTO metadata VALUES (?,?)',metadata.items())
    for t in RETURN:
        cols = [r[1] for r in db.execute('PRAGMA table_info('+t+')')]
        csv_write(templates/(t+'.csv'),cols,[])
    db.commit()
    check(db.execute('PRAGMA integrity_check').fetchone()[0]=='ok' and not db.execute('PRAGMA foreign_key_check').fetchall(),'DB integrity')
    check(dict(db.execute('SELECT identification_id,specimen_count FROM identification_counts')) == ids_count,'Database counts differ')
    db.close()
    db_tmp.replace(DATABASE)
    spec_extra = ['specimen_id','identification_id','source_row','scope_note','atlas_layer','catalogue_url']
    amb_extra = ['specimen_id','candidate_id','source_row','reason','detail','atlas_layer','catalogue_url']
    rev_cols = ['identification_id','verbatimScientificName','higherClassification','identificationQualifier',
                'specimen_count','type_count','name_form','museum_order','museum_family','museum_label',
                'name_genus','name_epithet','third_epithet','wiki_level','wiki_query','wiki_url',
                'verbatimIdentification','verbatimTaxonRank'] + GBIF_FIELDS + RESEARCH
    csv_write(ROOT/SPEC,head+spec_extra,kept)
    csv_write(ROOT/AMBIG,head+amb_extra,pending)
    csv_write(ROOT/REVIEW,rev_cols,review)
    csv_write(ROOT/'screening.csv',list(ledger[0]),ledger)
    profile = [dict(position=i,field=c,included_blank=blank['included'][c],ambiguous_blank=blank['ambiguous'][c],
                    included_distinct_nonblank=len(distinct[c])) for i,c in enumerate(head,1)]
    csv_write(ROOT/'source_columns.csv',list(profile[0]),profile)
    exceptions = [r for r in kept+pending if not r['atlas_layer']]
    csv_write(ROOT/'atlas_exceptions.csv',['specimen_id','gbifID','occurrenceID','catalogNumber',
              'verbatimScientificName','typeStatus','source_row','catalogue_url'],exceptions)
    def breakdown(field, rows):
        return dict(sorted(Counter(r[field] or '(blank)' for r in rows).items()))
    metrics = dict(metadata, count=count, source_columns=len(head), reasons=reasons,
                   unique_identifications=len(ids), distinct_names=len(distinct['verbatimScientificName']),
                   distinct_catalogues=len(distinct['catalogNumber']), source_catalogues=len(cat_counts),
                   flagged_included=sum(bool(r['scope_note']) for r in kept),
                   candidate_groups=len({r['candidate_id'] for r in pending}),
                   rank_specimens=breakdown('taxonRank',kept),rank_ids=breakdown('taxonRank',review),
                   form_specimens=breakdown('name_form',[ids[r['identification_id']] for r in kept]),
                   form_ids=breakdown('name_form',review), links=breakdown('wiki_level',review),
                   atlas_cases=breakdown('atlas_layer',kept),ambiguous_atlas=breakdown('atlas_layer',pending),
                   atlas_cards=len(index),precise_checked=precise.is_dir(),
                   blank={c:blank['included'][c] for c in head},distinct={c:len(distinct[c]) for c in head},
                   qualifiers=breakdown('identificationQualifier',kept), type_status=breakdown('typeStatus',kept))
    json_write(ROOT/'summary.json',metrics)
    print(json.dumps({k:v for k,v in metrics.items() if k not in ('blank','distinct')},indent=2))
    json_write(WORK/'workbook.json',dict(header=head, review=review,first=kept[:16],ambiguous=pending,
               book=str(BOOK), research=RESEARCH, gbif=GBIF_FIELDS,details=DETAILS,
               sample_links=[dict(layer=key,number=r['catalogNumber'],gbif=r['gbifID'],url=r['catalogue_url'])
                             for key,r in atlas_sample(kept)]))
    print('Database size',DATABASE.stat().st_size)


def atlas_sample(records_):
    samples = {}
    for r in records_:
        layer = r['atlas_layer']
        if not layer:
            continue
        samples.setdefault(layer,r)
        if ' ' in r['catalogNumber']:
            samples.setdefault('suffix',r)
        if r['catalogNumber'] in ('181','1159'):
            samples[r['catalogNumber']] = r
    return list(samples.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=SOURCE)
    parser.add_argument('--atlas',type=Path,default=ATLAS)
    args = parser.parse_args()
    prepare(args.source.resolve(),args.atlas.resolve())
