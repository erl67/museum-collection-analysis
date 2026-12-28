"""Optional independent desktop reader test. Run with LibreOffice's python.exe."""
from pathlib import Path
import hashlib, json, subprocess, sys, time, uuid
import uno
from com.sun.star.beans import PropertyValue

root=Path(__file__).resolve().parents[1]
work=root/'.work'
work.mkdir(exist_ok=True)
import csv
with (root/'CM_Mammal_Identifications.csv').open(encoding='utf-8-sig',newline='') as f:
    ids=list(csv.DictReader(f))
book=next(root.glob('outputs/*/CM_Mammal_Taxonomy_Review.xlsx'))
ninth='--b009' in sys.argv
consolidated='--consolidated' in sys.argv
integrated='--b008' in sys.argv or ninth
if consolidated:
    work=work/'consolidated'
    book=work/'CM_Mammal_Taxonomy_Review_B026_Consolidated.xlsx'
elif ninth:
    work=work/'B009'/'excel'
    book=book.with_name('CM_Mammal_Taxonomy_Review_B009.xlsx')
elif integrated:
    work=work/'B008'
    book=work/'CM_Mammal_Taxonomy_Review_B008.xlsx'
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
    expected=['Specimens','Taxonomy Review','Ambiguous Records','Summary']
    if consolidated:
        expected=['Specimens','Review guide','Consolidated findings','Proposed changes','Finding details',
            'References','Specimen finder','Taxonomy Review','Ambiguous Records','Summary','Decisions','Holotype Review',
            'Age Review','Related Records','Type Follow-up','Literature Review','Evidence Review','Source Review',
            'Publication Checks','Other Specimens','Priority Records','Unresolved Names','Further Evidence','Verdigre Age',
            'Specimen Rechecks','Verdigre Evidence','Detailed Review','Evidence Follow-up','Specimen Tests',
            'Specimen Evidence','Change Levels','Cast Sources','Family Review','Family Specimens','Atlas Links',
            'Conflict Review','Teeth and Casts']
    if ninth:
        expected.extend(['Decisions','Holotype Review'])
    elif integrated:
        expected.append('Curator Review')
    assert list(tabs.ElementNames)==expected
    doc.calculateAll()
    results=dict(tabs=list(tabs.ElementNames),opening_sheet=doc.CurrentController.ActiveSheet.Name)
    print(results,flush=True)
    for index in range(len(expected)):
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
    if integrated:
        current=tabs.getByName(expected[4])
        for n in [2,2630,2631,4129,4130,4852,4853,5100]:
            assert current.getCellRangeByName('D'+str(n)).String=='Pending'
            assert current.getCellRangeByName('U'+str(n)).String.startswith('CMVP-B')
            assert current.getCellRangeByName('V'+str(n)).String.startswith('CMI-')
            scope='Group' if n<=4129 else ('Alternative' if n<=4852 else 'Specimen only')
            assert current.getCellRangeByName('F'+str(n)).String==scope
        report=root/'validation_B009.json' if ninth else work/'checks.json'
        totals=json.loads(report.read_text(encoding='utf-8'))['summary']
        if ninth:
            totals.update(C71=71,C72=47,C73=33,C74=28,C75=179,G71=179,G75=179)
            h=tabs.getByName('Holotype Review')
            with (root/'research/B009/B009_review.csv').open(encoding='utf-8-sig',newline='') as f:
                rows=list(csv.DictReader(f))
            for i,row in enumerate(rows,2):
                for col,key in [('A','catalogNumber'),('C','comparison'),('D','curator_decision'),
                                ('H','reference_id'),('W','finding_id'),('X','specimen_id'),('Y','identification_id')]:
                    cell=h.getCellRangeByName(col+str(i))
                    assert not cell.Error and cell.String==row[key],(i,key,cell.String)
            results['reopened_findings']=len(rows)
        for addr,v in totals.items():
            cell=summary.getCellRangeByName(addr)
            assert not cell.Error and cell.Value==v,(addr,cell.String,cell.Formula)
            results['Summary!'+addr]=cell.Value
        assert current.getCellRangeByName('V2').String=='CMI-ed1987c752efa4f7a559'
        assert current.getCellRangeByName('G2').Value==1
        assert r.getCellRangeByName('G1').String=='Proposed scientific name'
        assert r.getCellRangeByName('U2').String=='Unresolved'
    if consolidated:
        content=json.loads((work/'tables.json').read_text(encoding='utf-8'))
        for name,cell,value in [('Review guide','A4',66463),('Review guide','B4',7374),
            ('Review guide','C4',610),('Review guide','D4',5683),('Review guide','E4',610),
            ('Review guide','C6','CM 12048'),('Review guide','D6','Open findings'),
            ('Review guide','E6','Open sources'),('Summary','G387',7),('Teeth and Casts','D8','Pending')]:
            x=tabs.getByName(name).getCellRangeByName(cell)
            assert not x.Error and (x.Value if isinstance(value,int) else x.String)==value,(name,cell,x.String,x.Error)
            results[name+'!'+cell]=x.String
        def inspect_values(tab,col,expected):
            addr=col+'2:'+col+str(len(expected)+1)
            rows=tabs.getByName(tab).getCellRangeByName(addr).getDataArray()
            for n,(ref,v) in enumerate(zip(expected,rows),2):
                assert (ref or '')==(v[0] or ''),(tab,n,col,ref,v)
        for tab,key,cols in [('Consolidated findings','index','AEH'),('Proposed changes','proposals','BHIL'),
                            ('Finding details','details','GH'),('References','refs','DEHIJKL'),('Specimen finder','finder','ABCD')]:
            for col in cols:
                vals=[row[ord(col)-65]for row in content[key]]
                inspect_values(tab,col,[v[0] if isinstance(v,list) else v for v in vals])
            print(tab,'values verified after independent recalculation',flush=True)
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
