"""Read the current validated checkpoint. No new decisions or source edits."""
import argparse
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run():
    p = argparse.ArgumentParser(description=__doc__)
    focused = {'paratypes': "f.kind='Paratype to check'",
               'partial_transfers': "f.kind='Transfer evidence'",
               'transfers': "f.kind='Transfer to check'",
               'flagged_transfers': "f.kind='Transfer to check' and b.typ<>''",
               'disputes': "f.kind like '%conflict' and b.typ<>''",
               'type_disputes': "f.kind in ('Type conflict','Type-series conflict')"}
    p.add_argument('scope', choices=['groups', 'missing', 'revisit', 'flagged', *focused], nargs='?', default='missing',
                   help='Unassessed groups, unchecked records, repeat checks, open transfers, or disputed findings')
    p.add_argument('--type', choices=['holotype', 'syntype', 'paratype', 'unflagged'])
    p.add_argument('--group', help='Exact CMHI key')
    p.add_argument('--limit', type=int, default=12)
    p.add_argument('--offset', type=int, default=0)
    args = p.parse_args()
    if min(args.limit, args.offset) < 0:
        p.error('Use nonnegative limits and offsets.')
    if args.type and args.scope == 'groups':
        p.error('Select a record scope for individual type flags.')
    v = json.loads((ROOT / 'validation.json').read_bytes())
    folder = ROOT / 'private'
    edition = folder / v['version'] / 'assessment.sqlite'
    db = sqlite3.connect(edition.as_uri() + '?mode=ro', uri=True)
    db.execute("attach database ? as baseline", ((folder / 'herps.sqlite').as_uri() + '?mode=ro',))
    db.execute('pragma query_only=on')
    if db.execute('select edition, reviewed from revision').fetchall() != [(v['version'], v['date'])]:
        raise ValueError('Checkpoint and validation disagree.')
    # Keep group coverage, individual checks and outstanding follow-ups distinct.
    if args.scope == 'groups':
        sql = """select q.priority, c.gid, c.n, c.types, json_extract(c.original,'$.scientificName') as name
                 from crosswalk c join queue q on c.gid=q.gid and q.scope='identification'
                 where c.status='Unreviewed'"""
        order = 'q.priority,c.n desc,c.gid'
        expected = v['group_status']['Unreviewed']
    else:
        sql = """select coalesce(q.priority,case when g.qualifier<>'' then 4 else 5 end) as priority,
                        r.gid, r.sid, r.cat, r.gbif, coalesce(nullif(b.typ,''),'unflagged') as designation,
                        g.name, coalesce(json_extract(f.restricted_opinion,'$.status'),json_extract(p.opinion,'$.status'),json_extract(u.opinion,'$.status'),c.status) as status,
                        coalesce(f.kind,'') as finding, c.n
                 from record r join baseline.records b on (r.sid,r.gid,r.cat,r.gbif,r.occ)=(b.sid,b.gid,b.cat,b.gbif,b.occ)
                 join baseline.groups g on g.gid=r.gid join crosswalk c on c.gid=r.gid
                 left join finding f on f.sid=r.sid left join included i on i.sid=r.sid
                 left join portion p on p.gid=i.gid left join selected s on s.sid=r.sid
                 left join subset u on u.gid=s.gid left join queue q on q.sid=r.sid
                 where """
        sql += {'missing': 'f.sid is null', 'revisit': "q.scope='follow-up' and f.sid is not null",
                'flagged': "q.scope='record' and f.sid is null", **focused}[args.scope]
        if args.scope in focused:
            order = """case b.typ when 'holotype' then 0 when 'syntype' then 1 when 'paratype' then 2 else 3 end,
                       case f.kind when 'Type conflict' then 0 when 'Type-series conflict' then 1 else 2 end,
                       c.n desc,r.gid,r.cat,r.sid"""
            expected = v['focused_worklist'][args.scope]
        else:
            order = 'priority,c.n desc,r.gid,r.sid'
            expected = (v['records'] - sum(v['individual_checks'].values()) if args.scope == 'missing'
                        else v['queue']['record' if args.scope == 'flagged' else 'follow-up'])
    params = []
    if args.type:
        sql += ' and b.typ=?'
        params.append('' if args.type == 'unflagged' else args.type)
    if args.group:
        sql += ' and c.gid=?'
        params.append(args.group)
    total = db.execute('select count(*) from (' + sql + ')', params).fetchone()[0]
    if not params and total != expected:
        raise ValueError(f'Expected {expected}, found {total}. Check source and queue.')
    print(v['version'], args.scope, total, 'matches, offset', args.offset)
    if args.limit and total:
        cur = db.execute(sql + ' order by ' + order + ' limit ? offset ?', [*params, args.limit, args.offset])
        print(*(item[0] for item in cur.description), sep='\t')
        for row in cur:
            print(*row, sep='\t')
    db.close()


if __name__ == '__main__':
    run()
