"""Audit links in both completed reader copies against the local Paleo Atlas."""
from collections import Counter
from contextlib import closing
import sqlite3
import argparse
import base64
import gzip
from hashlib import sha256
import json
import re
from urllib.parse import parse_qs, urlsplit

from atlas_links import DATA, ROOT, destinations, restored

DIST = ROOT.parent.parent / 'ericlaslo-website/dist'
HANDOFF = DATA.parents[1] / '.local/qa/reviews/mammal-return-links.md'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def payload(html):
    found = re.findall(rb'<script id="payload" type="application/octet-stream">([^<]+)</script>', html)
    require(len(found) == 1, 'Missing or repeated data')
    return found[0]


def audit():
    local = (ROOT / 'review/index.html').read_bytes()
    hosted = (DIST / 'research/vp/mammals/index.html').read_bytes()
    packed = payload(local)
    require(packed == payload(hosted), 'Prepare the latest validated mammal page first')
    data = json.loads(gzip.decompress(base64.b64decode(packed, validate=True)))
    keys = {name: data['keys'].index(name) for name in ('sid','cat','layer','url')}
    manifest = json.loads((DATA / 'records.json').read_bytes())['paleontology']
    shared = manifest['sharedNumbers']
    cards = destinations()
    numbers = Counter(cat for sid, cat in cards)
    exceptions = restored()
    # The museum occurrence URN is independent of the displayed number.
    # For example the CM 1159 holotype has an occurrence ID ending in 41159.
    db = ROOT / 'CM_Mammal_Research.sqlite'
    with closing(sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)) as conn:
        source = {(sid, cat): oid for sid, cat, oid in conn.execute(
            'select s.specimen_id,r.catalogNumber,r.occurrenceID from specimens s '
            'join screening using(specimen_id) join source_records r using(source_row)')}
    seen, links, repeated, repaired = set(), set(), set(), set()
    suffixes = 0
    for row in data['rows']:
        sid, cat, layer, link = (row[keys[k]] for k in ('sid','cat','layer','url'))
        occurrence = source.pop((sid,cat))
        gbif = sid.removeprefix('CMVP-')
        require(sid not in seen and link not in links, 'Repeated destination for ' + sid)
        seen.add(sid)
        links.add(link)
        suffixes += int(bool(re.fullmatch(r'\d+ [A-Za-z]+', cat)))
        layer = data['strings'][layer]
        require(cards.get((sid,cat)) == (layer,link), 'Atlas mismatch for ' + sid)
        target = urlsplit(link)
        require((target.scheme,target.netloc,target.path,target.fragment) ==
                ('https','cmbirds.org','/atlas/paleo',''), 'Unexpected route for ' + sid)
        params = dict(layer=[layer], record=[cat])
        if numbers[cat] > 1:
            require(shared.get(gbif) == occurrence, 'Shared catalogue mismatch for ' + sid)
            params['gbif'] = [gbif]
            repeated.add((sid,cat))
        require(parse_qs(target.query, keep_blank_values=True, strict_parsing=True) == params, sid)
        if (sid,cat) in exceptions:
            repaired.add('../../..' + target.path + '?' + target.query)
    require(not source and len(seen) == 66463 and len(data['groups']) == 4128, 'Unexpected review coverage')
    require(len(exceptions) == len(repaired) == 18 and exceptions <= repeated, 'Check restored cards')
    require(repeated - exceptions == {('CMVP-1271968507','1159')}, 'Check additional shared records')
    if HANDOFF.is_file():
        expected = re.findall(r'\x60(\.\./\.\./\.\./atlas/paleo\?[^\x60]+)\x60', HANDOFF.read_text('utf-8'))
        require(len(expected) == 18 and repaired == set(expected), 'Check the Atlas handoff')
    return dict(standalone_sha256=sha256(local).hexdigest(), prepared_sha256=sha256(hosted).hexdigest(),
                embedded_base64_sha256=sha256(packed).hexdigest(),
                paleo_manifest_sha256=sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest(),
                paleo_cards=len(cards), paleo_shared_numbers=sum(n > 1 for n in numbers.values()),
                groups=len(data['groups']), specimens=len(seen), distinct_card_urls=len(links),
                gbif_fallbacks=0, shared_numbers=len({cat for sid,cat in repeated}),
                occurrence_specific_links=len(repeated), suffixed_numbers=suffixes,
                restored_cards=len(repaired), handoff_checked=HANDOFF.is_file())


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--report',action='store_true',help='Update the local presentation report')
    args = cli.parse_args()
    result = json.dumps(audit(), indent=2) + '\n'
    if args.report:
        (ROOT / 'review_links_validation.json').write_text(result, encoding='utf8', newline='\n')
    print(result, end='')
