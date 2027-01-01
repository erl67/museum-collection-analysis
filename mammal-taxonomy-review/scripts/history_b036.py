"""Audit six local Carnegie publisher releases against the specimen and proposal study."""
import csv
import gzip
import io
import json
import re
import zipfile
from collections import Counter
from publisher_history_b018 import ZIP, DATES, EXCERPT, link
from research_b036 import DB, BASE, digest, ro, save, read

FIELDS = ('catalogNumber scientificName higherClassification identificationQualifier typeStatus '
          'preparations verbatimLocality fieldNumber formation earliestEpochOrLowestSeries '
          'latestEpochOrHighestSeries recordedBy verbatimEventDate').split()


def archive():
    investigated={r['sid'] for r in read(BASE/'findings.json')}
    proposals={r['gid'] for r in read(BASE/'assessment.json')}
    with ro(DB) as cat:
        targets={oid:(sid,n) for sid,g,n,oid in cat.execute("""SELECT s.specimen_id,s.identification_id,
                 r.catalogNumber,r.occurrenceID FROM specimens s JOIN screening USING(specimen_id)
                 JOIN source_records r USING(source_row)""") if sid in investigated or g in proposals}
    n_members=len(targets)
    for row in read(BASE/'original-checks.json').values():
        if row['catalogNumber'] in ('26467','25037','30723'):
            targets[row['occurrenceID']]=('Control-'+row['gbifID'],row['catalogNumber'])
    assert len(targets)==n_members+3
    with zipfile.ZipFile(ZIP) as z,z.open('resourcerelationship.txt') as f:
        pairs=[(a['resourceID'],a['relatedResourceID']) for a in csv.DictReader(
            io.TextIOWrapper(f,encoding='utf8'),delimiter='\t')
            if a['relationshipOfResource']=='sameAs' and a['relatedResourceID'] in targets]
    aliases=dict(pairs)
    assert len(aliases)==len(pairs) and not targets.keys() & aliases.keys()
    history={}
    suffix={}
    versions=json.loads(gzip.decompress(EXCERPT.read_bytes()))['versions']
    for i,k in enumerate(DATES):
        path=ZIP.parent.parent/'B018'/f'ipt4{i}.zip' if i!=5 else ZIP
        h=digest(path)
        assert h==versions[k]['sha256']
        evidence={}
        with zipfile.ZipFile(path) as z,z.open('occurrence.txt') as f:
            fields=f.readline().decode('utf8').strip().split('\t')
            col=fields.index('catalogNumber')
            suffix[k]=[]
            for total,line in enumerate(f,1):
                key=line.split(b'\t',1)[0].decode('utf8')
                item=targets.get(aliases.get(key,key))
                if not item and b'2263' not in line:
                    continue
                vals=line.decode('utf8').rstrip('\r\n').split('\t')
                if re.fullmatch(r'0*2263(?:\W*[A-Za-z]+)?',vals[col].strip()):
                    suffix[k].append((vals[col],key))
                if not item:
                    continue
                sid,num=item
                row=dict(zip(fields,vals))
                assert sid not in evidence and row['occurrenceID']==key
                assert row['catalogNumber'].lstrip('0').replace(' ','')==num.replace(' ',''),(sid,key,num)
                evidence[sid]=[key,*[row[c] for c in FIELDS]]
            assert total==versions[k]['records']
        history[k]=dict(date=DATES[k],source=link(k),records=total,sha256=h,data=evidence)
    assert len(history['4.5']['data'])==len(targets)
    summary=[]
    for oid,(sid,n) in sorted(targets.items()):
        values={v:r['data'][sid] for v,r in history.items() if sid in r['data']}
        variation=[key for i,key in enumerate(FIELDS,1) if len({r[i] for r in values.values()})>1]
        summary.append(dict(sid=sid,number=n,occurrence=oid,first=next(iter(values)),editions=len(values),
                            changed=' | '.join(variation),individual=int(sid in investigated)))
    result=dict(fields=['key',*FIELDS],scope=n_members,controls=3,versions=history,number2263=suffix)
    packed=json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
    out=BASE/'editions.json.gz'
    if out.exists():
        assert gzip.decompress(out.read_bytes())==packed
    else:
        out.write_bytes(gzip.compress(packed,mtime=0))
    save('edition-check.csv',summary)
    print(n_members,'unique study records plus 3 controls',Counter(r['first'] for r in summary))
    print('Changes',Counter(r['changed'] for r in summary))
    print('Suffixes', {k:[n for n,key in items] for k,items in suffix.items()})


if __name__=='__main__':
    archive()

