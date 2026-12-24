"""Check a proposed research return entirely in memory. No findings are saved or applied."""
from pathlib import Path
import argparse, csv, json, sqlite3

ROOT=Path(__file__).resolve().parents[1]
TABLES=['opinions','publications','opinion_references','historical_names','name_references',
        'opinion_specimens','conflicts']


def setup():
    db=sqlite3.connect(':memory:')
    db.executescript('''
        PRAGMA foreign_keys=ON;
        CREATE TABLE identifications(identification_id TEXT PRIMARY KEY);
        CREATE TABLE specimens(specimen_id TEXT PRIMARY KEY,identification_id TEXT NOT NULL REFERENCES identifications,
                               UNIQUE(specimen_id,identification_id));
    ''')
    script=(ROOT/'scripts'/'schema.sql').read_text(encoding='utf-8')
    db.executescript(script[script.index('CREATE TABLE opinions ('):])
    with (ROOT/'CM_Mammal_Identifications.csv').open(encoding='utf-8-sig',newline='') as f:
        counts={r['identification_id']:int(r['specimen_count']) for r in csv.DictReader(f)}
    db.executemany('INSERT INTO identifications VALUES (?)',[(k,) for k in counts])
    context=ROOT/'specimen_context.csv'
    if not context.is_file():
        context=ROOT/'CM_Mammal_Specimens.csv'
    with context.open(encoding='utf-8-sig',newline='') as f:
        db.executemany('INSERT INTO specimens VALUES (?,?)',((r['specimen_id'],r['identification_id']) for r in csv.DictReader(f)))
    actual=dict(db.execute('SELECT identification_id,count(*) FROM specimens GROUP BY identification_id'))
    if counts!=actual or len(counts)!=4128 or sum(counts.values())!=66463:
        raise ValueError('Input keys or group counts are incomplete')
    return db


def validate(db,folder):
    other={p.name for p in folder.glob('*.csv')}-{t+'.csv' for t in TABLES}
    if other:
        raise ValueError(f'Use a folder containing just return tables. Unexpected files {sorted(other)}')
    if not (folder/'opinions.csv').is_file():
        raise ValueError('Missing opinions.csv')
    counts={}
    for t in TABLES:
        path=folder/(t+'.csv')
        if not path.is_file():
            continue
        columns=[row[1] for row in db.execute('PRAGMA table_info('+t+')')]
        with path.open(encoding='utf-8-sig',newline='') as f:
            reader=csv.reader(f,strict=True)
            if next(reader,None)!=columns:
                raise ValueError(f'{t}.csv headers differ from the template')
            n=0
            for j,row in enumerate(reader,2):
                if not row:
                    continue
                if len(row)!=len(columns):
                    raise ValueError(f'{t}.csv record {j} has the wrong field count')
                values=[v if v.strip() else None for v in row]
                try:
                    db.execute('INSERT INTO '+t+' VALUES ('+','.join('?'*len(values))+')',values)
                except sqlite3.IntegrityError as e:
                    raise ValueError(f'{t}.csv record {j}, key {row[0]!r}. {e}') from e
                n+=1
        counts[t]=n
    return counts


def test(db):
    # All test rows exist only in RAM. No specimen, source, or research file is edited.
    (a,b)=[r[0] for r in db.execute('SELECT identification_id FROM identifications LIMIT 2')]
    sid=db.execute('SELECT specimen_id FROM specimens WHERE identification_id=?',(a,)).fetchone()[0]
    db.executemany('INSERT INTO opinions(opinion_id,identification_id) VALUES (?,?)',[('a',a),('b',a),('c',b)])
    db.executemany('INSERT INTO publications(reference_id,citation) VALUES (?,?)',[('s1','fixture'),('s2','fixture')])
    db.executemany('INSERT INTO opinion_references VALUES (?,?,?,NULL)',[('a','s1','primary'),('a','s2','additional')])
    db.executemany('INSERT INTO historical_names(name_id,opinion_id,name,relationship) VALUES (?,?,?,?)',
                   [('h1','a','fixture','historical'),('h2','a','fixture','synonym')])
    db.execute("INSERT INTO name_references VALUES ('h1','s1',NULL)")
    db.execute("INSERT INTO conflicts VALUES ('f',?,'a','b','fixture')",(a,))
    db.execute("INSERT INTO opinion_specimens VALUES ('a',?,?)",(a,sid))
    for sql,params in [
        ("INSERT INTO opinion_specimens VALUES ('c',?,?)",(b,sid)),
        ("INSERT INTO conflicts VALUES ('g',?,'a','c','fixture')",(a,)),
        ("INSERT INTO opinion_references VALUES ('a','missing','primary',NULL)",()),
        ("INSERT INTO opinions(opinion_id,identification_id) VALUES ('d','unknown')",()),
        ("INSERT INTO opinions(opinion_id,identification_id) VALUES ('a',?)",(a,))]:
        try:
            db.execute(sql,params)
        except sqlite3.IntegrityError:
            continue
        raise AssertionError('Invalid link accepted')
    print('Positive and negative relationship tests passed')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',nargs='?',type=Path,help='Folder containing normalized CSV results')
    parser.add_argument('--self-test',action='store_true')
    args=parser.parse_args()
    if not args.self_test and not args.folder:
        parser.error('Provide a folder or --self-test')
    db=setup()
    try:
        if args.folder:
            print(json.dumps(validate(db,args.folder),indent=2))
        if args.self_test:
            test(db)
    finally:
        db.close()
