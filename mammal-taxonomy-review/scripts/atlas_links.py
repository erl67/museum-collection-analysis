"""Read only the active public Paleo Atlas catalogue. Never match on name."""
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT.parent.parent / 'museum-atlas/dist/data'
BASE = 'https://cmbirds.org/atlas/paleo?'


def destinations(data=DATA):
    """Index all VP cards, including nonmammals that can share a CM number."""
    manifest = json.loads((data/'records.json').read_bytes())['paleontology']
    cards, counts = {}, Counter()
    for group, meta in manifest['groups'].items():
        n = 0
        for file in meta['files']:
            buf = (data/'paleontology'/file).read_bytes()
            if not hashlib.sha256(buf).hexdigest().startswith(file.split('.')[0]):
                raise ValueError(f'Atlas chunk checksum failed for {file}')
            for number, _, _, extra, *_ in json.loads(gzip.decompress(buf))[1]:
                gbif = extra if isinstance(extra, str) else extra['gbif']
                if not gbif or gbif in cards:
                    raise ValueError(f'Nonunique GBIF key {gbif}')
                cards[gbif] = number, 'paleontology-' + group
                counts[number] += 1
                n += 1
        if meta['count'] != n:
            raise ValueError(f'Incomplete layer {group}')
    shared = {key for key, (num, _) in cards.items() if counts[num] > 1}
    if set(manifest['sharedNumbers']) != shared:
        raise ValueError('Check the shared-number index in the Paleo Atlas')
    links = {}
    for gbif, (number, layer) in cards.items():
        args = dict(layer=layer, record=number)
        if gbif in shared:
            args['gbif'] = gbif
        links['CMVP-' + gbif, number] = (layer, BASE + urlencode(args))
    return links


def restored():
    with (ROOT/'atlas_exceptions.csv').open(encoding='utf-8-sig', newline='') as f:
        return {(r['specimen_id'], r['catalogNumber']) for r in csv.DictReader(f)}
