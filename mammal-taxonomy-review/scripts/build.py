"""Bounded-memory XLSX build. No desktop Excel or third-party XLSX writer required."""
from concurrent.futures import ThreadPoolExecutor
from itertools import islice
from pathlib import Path
import argparse, csv, hashlib, json, re, subprocess, time, zipfile
import xml.etree.ElementTree as ET
from prepare import WORK, ROOT, SPEC, BOOK, check, digest

JS = ROOT/'scripts/workbook.mjs'
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
SHEET = 'xl/worksheets/sheet1.xml'


def run_node(args, *cmd):
    proc = subprocess.run([args.node,'--max-old-space-size=3700',JS,*cmd],
                          cwd=ROOT, capture_output=True, text=True, encoding='utf-8',errors='replace')
    if proc.returncode:
        raise RuntimeError(str(cmd)+'\n'+proc.stdout[-1500:]+'\n'+proc.stderr[-2000:])
    return proc.stdout


def export_block(args, payload):
    block, start, data, stamp = payload
    part = WORK/f'part-{block}.xlsx'
    cache = WORK/f'part-{block}.sha256'
    message = json.dumps(dict(rows=data,start=start),ensure_ascii=False,separators=(',',':'))
    fingerprint = hashlib.sha256((stamp+message).encode()).hexdigest()
    if args.resume and cache.is_file() and part.exists() and cache.read_text() == fingerprint+digest(part):
        return part
    request = WORK/f'rows-{block}.json'
    request.write_text(message,encoding='utf8')
    then = time.monotonic()
    run_node(args,'block',str(block))
    check(part.is_file(),'Missing block')
    cache.write_text(fingerprint+digest(part))
    print(f'Block {block}    {start+2}-{start+len(data)+1}    {time.monotonic()-then:.1f}s',flush=True)
    request.unlink()
    (WORK/f'part-{block}.xlsx.inspect.ndjson').unlink(missing_ok=True)
    return part


def blocks(args):
    # Changes to summary formatting need not invalidate exported source blocks.
    stamp = JS.read_text('utf8').split('} else if(mode===')[0] + digest(WORK/'workbook.json') + digest(ROOT/'summary.json')
    with (ROOT/SPEC).open('r',encoding='utf-8-sig',newline='') as f:
        source = csv.DictReader(f)
        start, n = 0, 0
        while data := list(islice(source,args.size)):
            for r in data:
                r['source_row'] = int(r['source_row'])
            yield n, start, data, stamp
            start += len(data)
            n += 1
    expected = json.loads((ROOT/'summary.json').read_text())['count']['included']
    check(start==expected,'Specimen input length mismatch')


def run_blocks(args):
    # Use short, isolated exports to avoid a single multi-gigabyte in-memory representation.
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        source=blocks(args)
        tasks=[]
        for data in source:
            tasks.append(pool.submit(export_block,args,data))
            if len(tasks)>=args.jobs*2:
                tasks.pop(0).result()
        for job in tasks:
            job.result()
    print('Completed all specimen rows',flush=True)


def parse_args():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--node',default='node')
    p.add_argument('--jobs',type=int,default=2)
    p.add_argument('--size',type=int,default=1700)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--only',choices=['blocks','layout','assemble','all'],default='all')
    return p.parse_args()


def compatible_styles(source, dest):
    # Style indexes are part of cell identity. Demand an identical prefix for
    # the shared styles used on the specimen blocks and the layout workbook.
    other = ET.fromstring(source.read('xl/styles.xml'))
    for el in ('fonts','fills','borders','cellXfs','numFmts'):
        a=other.find(NS+el)
        if a is None:
            continue
        b=dest.find(NS+el)
        check(b is not None and len(b)>=len(a), 'Missing layout style '+el)
        for i,node in enumerate(a):
            check(ET.tostring(node)==ET.tostring(b[i]), f'Style mismatch {el} {i}')


def assemble(args):
    """Combine independently exported sheet blocks into one new OPC package.

    Only row addresses change during placement. Formulas in the specimen blocks
    are literal links. All sheet properties, styles, values, formula caches and
    table definitions are supplied by the JS builder. No edits to exported files.
    """
    expected=json.loads((ROOT/'summary.json').read_text())['count']['included']
    dest=WORK/'assembled.xlsx'
    row_ref=re.compile(rb'(<x:(?:row|c) r="[A-Z]*)([0-9]+)"')
    with zipfile.ZipFile(WORK/'layout.xlsx') as layout, zipfile.ZipFile(
            dest,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as final:
        styles=ET.fromstring(layout.read('xl/styles.xml'))
        for item in layout.namelist():
            if item!=SHEET:
                final.writestr(item,layout.read(item))
        layout_xml=layout.read(SHEET)
        start=layout_xml.index(b'</x:row>')+len(b'</x:row>')
        with final.open(SHEET,'w') as stream:
            stream.write(layout_xml[:start])
            for block,offset,rows,stamp in blocks(args):
                path=WORK/f'part-{block}.xlsx'
                msg=json.dumps(dict(rows=rows,start=offset),ensure_ascii=False,separators=(',',':'))
                finger=hashlib.sha256((stamp+msg).encode()).hexdigest()
                check((WORK/f'part-{block}.sha256').read_text()==finger+digest(path),f'Stale block {block}')
                with zipfile.ZipFile(path) as part:
                    compatible_styles(part,styles)
                    xml=part.read(SHEET)
                    data=xml.split(b'</x:row>',1)[1].split(b'</x:sheetData>',1)[0]
                    check(b' t="s"' not in data and b' t="e"' not in data,'Invalid cell encoding')
                    check(data.count(b'<x:f>')==len(rows)==data.count(b'<x:f>HYPERLINK('),'Unexpected formula')
                    check(data.count(b'<x:row ')==len(rows),'Wrong row count')
                    # A block's first record is always at local row 2.
                    shift={str(i).encode():str(i+offset).encode() for i in range(2,len(rows)+2)}
                    if offset:
                        data=row_ref.sub(lambda m:m[1]+shift[m[2]]+b'"',data)
                    stream.write(data)
                if block%10==0:
                    print('Placed',offset+len(rows),'specimens',flush=True)
            check(offset+len(rows)==expected,'Missing final block')
            stream.write(layout_xml[layout_xml.index(b'</x:sheetData>'):])
    BOOK.parent.mkdir(exist_ok=True,parents=True)
    dest.replace(BOOK)
    print('Workbook',BOOK,BOOK.stat().st_size)


if __name__=='__main__':
    args=parse_args()
    if args.only in ('blocks','all'):
        run_blocks(args)
    if args.only in ('layout','all'):
        print(run_node(args,'layout'))
    if args.only in ('assemble','all'):
        assemble(args)
