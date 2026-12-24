"""Optional independent desktop reader test. Run with LibreOffice's python.exe."""
from pathlib import Path
import hashlib, json, subprocess, time, uuid
import uno
from com.sun.star.beans import PropertyValue

root=Path(__file__).resolve().parents[1]
work=root/'.work'
work.mkdir(exist_ok=True)
import csv
with (root/'CM_Mammal_Identifications.csv').open(encoding='utf-8-sig',newline='') as f:
    ids=list(csv.DictReader(f))
book=next(root.glob('outputs/*/CM_Mammal_Taxonomy_Review.xlsx'))
pipe='cmvp_'+uuid.uuid4().hex
profile=(work/'office-preview').as_uri()
proc=subprocess.Popen([str(Path(uno.__file__).with_name('soffice.com')),
  '-env:UserInstallation='+profile,'--headless','--invisible','--norestore','--nodefault','--nolockcheck',
  '--nofirststartwizard','--accept=pipe,name='+pipe+';urp;StarOffice.ComponentContext'],
  creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
doc=desktop=None
def prop(k,v):
    p=PropertyValue()
    p.Name=k
    p.Value=v
    return p
try:
    ctx=uno.getComponentContext()
    resolver=ctx.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver',ctx)
    for _ in range(100):
        try:
            remote=resolver.resolve('uno:pipe,name='+pipe+';urp;StarOffice.ComponentContext')
            break
        except Exception:
            time.sleep(.15)
    else:
        raise RuntimeError('Local office reader could not start in isolation')
    desktop=remote.ServiceManager.createInstanceWithContext('com.sun.star.frame.Desktop',remote)
    doc=desktop.loadComponentFromURL(book.as_uri(),'_blank',0,tuple(prop(k,v) for k,v in
      [('Hidden',True),('ReadOnly',True),('Silent',True),('MacroExecutionMode',0),('UpdateDocMode',0)]))
    if doc is None or not doc.isReadonly():
        raise RuntimeError('Read-only workbook open failed')
    tabs=doc.getSheets()
    assert list(tabs.ElementNames)==['Specimens','Taxonomy Review','Ambiguous Records','Summary']
    doc.calculateAll()
    results=dict(tabs=list(tabs.ElementNames),opening_sheet=doc.CurrentController.ActiveSheet.Name)
    print(results,flush=True)
    for index in range(4):
        sheet=tabs.getByIndex(index)
        cursor=sheet.createCursor()
        cursor.gotoEndOfUsedArea(True)
        print(sheet.Name,cursor.RangeAddress.EndRow+1,cursor.RangeAddress.EndColumn+1,flush=True)
    s=tabs.getByName('Specimens')
    r=tabs.getByName('Taxonomy Review')
    for n in [2,1701,1702,33232,65531,65532,66464]:
        a=s.getCellRangeByName('A'+str(n))
        orig=s.getCellRangeByName('Y'+str(n)).String
        assert a.String==orig and orig and 'HYPERLINK' in a.Formula and not a.Error,(n,a.Formula,a.String,orig)
        results['A'+str(n)]=a.String
    for n in [2,2000,4129]:
        cell=r.getCellRangeByName('E'+str(n))
        level=ids[n-2]['wiki_level']
        assert cell.String==(level+' search' if level else '') and not cell.Error
    summary=tabs.getByName('Summary')
    for addr,v in {'C6':84309,'C7':66463,'C8':126,'C9':17720,'C11':0,'G6':4128,
                   'C25':66463,'D25':4128,'G25':66463,'H25':4128,'C35':126,'C41':66463}.items():
        c=summary.getCellRangeByName(addr)
        print(addr,c.String,flush=True)
        assert not c.Error and c.Value==v,(addr,c.String,c.Formula)
        results['Summary!'+addr]=c.Value
    results['workbook_sha256']=hashlib.sha256(book.read_bytes()).hexdigest()
    (work/'office.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print('Independent read-only open and recalculation passed',flush=True)
finally:
    if doc:
        doc.close(True)
    if desktop:
        desktop.terminate()
    try:
        proc.wait(timeout=12)
    except subprocess.TimeoutExpired:
        proc.terminate()
