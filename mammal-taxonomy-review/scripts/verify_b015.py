"""Verify the B015 coverage counts independently of the publication and screen builders."""
from collections import Counter, defaultdict
from csv import DictReader
import json

import other_specimens as other
import research_b015 as pub
from research_b009 import DB, digest, require
from research_b010 import raw
from workbook_b015 import BOOK, REPORT, crosscheck


def records(file):
    with file.open(encoding='utf-8-sig', newline='') as f:
        return list(DictReader(f))


def verify():
    report = json.loads(REPORT.read_text(encoding='utf8'))
    for file, key in [(BOOK, 'workbook_sha256'), (DB, 'original_database'),
                      (pub.OUT, 'B015_sha256'), (other.OUT, 'other_supplement'),
                      (other.LIST, 'other_checks'), (other.GROUPS, 'other_groups')]:
        require(digest(file) == report[key], file.name + ' has changed since assembly')
    with pub.readonly(DB) as db:
        source = raw(db)
        earlier = {r[0] for r in db.execute('select specimen_id from individual_checks')}
    with pub.readonly(other.OUT) as db:
        require(db.execute('pragma integrity_check').fetchone()[0] == 'ok'
                and not list(db.execute('pragma foreign_key_check')), 'Supplement check')
        screen = {v['specimen_id']: dict(v) for v in db.execute('select * from screen')}
        mentions = [v[0] for v in db.execute('select specimen_id from published_mentions')]
        require(db.execute('select count(*) from unmatched').fetchone()[0] == 2, 'Unmatched')
        require(db.execute('select count(*) from citations').fetchone()[0] == 875, 'Citations')
        require(db.execute("select count(*) from findings where decision='Pending' and notes is null").fetchone()[0] == 726, 'Decisions')
    counts = Counter(mentions)
    require(len(mentions) == 582 and len(counts) == 578, 'Printed occurrences')
    require(sorted(source[k]['cat'] for k,n in counts.items() if n > 1)
            == ['21241', '23794', '86717', '86784'], 'Repeated numbers')
    require(set(screen) == {k for k,v in source.items() if not v['flag']}, 'All blank flags')
    by_group = defaultdict(set)
    for sid, row in screen.items():
        s = source[sid]
        by_group[s['gid']].add(sid)
        require((row['identification_id'],row['opinion_id'],row['catalogue'],row['original_name'],
                 row['name_status'],row['earlier_individual_check'],row['printed_number']) ==
                (s['gid'],s['op'],s['cat'],s['nam'],s['status'],int(sid in earlier),int(sid in counts)), sid)
    verify_data = other.read()
    held = set(verify_data['held'])
    checked = set(verify_data['matches'])
    eligible = set(screen) - held
    plain = eligible - checked
    require(len(eligible) == 66072 and len(plain) == 65346 and not checked & held, 'Coverage')
    require(set(counts) <= checked and len(eligible & earlier) == 4701 and len(checked & earlier) == 34,
            'Overlap with historical checks')
    require(len(plain - earlier) == 60679, 'Outstanding records')
    missing = {k for k in plain - earlier if source[k]['status'] == 'Unresolved'}
    require(len(missing) == 753 and len({source[k]['gid'] for k in missing}) == 148, 'Unresolved queue')
    new = records(other.LIST)
    require(len(new) == 726 and {v['specimen_id'] for v in new} == checked, 'Finding CSV')
    for item in new:
        sid = item['specimen_id']
        row = verify_data['matches'][sid]
        for field, key in [('finding_id','id'),('decision','decision'),('identification_id','gid'),
                           ('opinion_id','op'),('published_name','published'),('published_part','part'),
                           ('category','result'),('evidence','finding'),('proposal','follow')]:
            require(item[field] == row[key], sid + ' ' + key)
        require(item['links'] == ' | '.join(c[1] for c in row['refs']) and
                item['other_specimens'] == ' | '.join(row['related']) and
                item['original_name'] == source[sid]['nam'] and item['catalogue'] == source[sid]['cat'], sid)
    outstanding = plain - earlier
    groups = records(other.GROUPS)
    require(len(groups) == len(by_group) == 3996 and {g['identification_id'] for g in groups} == by_group.keys(),
            'Identification CSV')
    for group in groups:
        keys = by_group[group['identification_id']]
        for label, subset in [('blank_type',screen.keys()),('prior_type_set',held),
                              ('other_records',eligible),('new_checks',checked),
                              ('earlier_individual_checks',earlier),('published_number_matches',counts.keys()),
                              ('remaining_without_individual_check',outstanding)]:
            require(int(group[label]) == len(keys & subset), group['identification_id'] + ' ' + label)
    print('Verified all 66,127 unflagged keys, 3,996 groups, 726 findings, 578 printed numbers and 875 source links.')
    print('No individual check recorded for 60,679 records, including 753 in 148 unresolved groups.')


if __name__ == '__main__':
    verify()
    crosscheck()
