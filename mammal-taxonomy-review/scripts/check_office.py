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
follow_up='--b036' in sys.argv
preferred=follow_up or '--b035' in sys.argv
chosen='Preferred' if preferred else 'Approved'
independent=preferred or '--b034' in sys.argv
by_rank=independent or '--b033' in sys.argv
families=by_rank or '--b032' in sys.argv
evidence=families or '--b031' in sys.argv
wolves=evidence or '--b030' in sys.argv
montana=wolves or '--b029' in sys.argv
newdecisions=montana or '--b028' in sys.argv
latest=newdecisions or '--b027' in sys.argv
consolidated=latest or '--consolidated' in sys.argv
integrated='--b008' in sys.argv or ninth
if consolidated:
    work=work/('B036' if follow_up else 'B035' if preferred else 'B034' if independent else 'B033' if by_rank else 'B032' if families else 'B031' if evidence else 'B030' if wolves else 'B029' if montana else 'B028' if newdecisions else 'B027' if latest else 'consolidated')
    book=work/('CM_Mammal_Taxonomy_Review_B036.xlsx' if follow_up else 'CM_Mammal_Taxonomy_Review_B035.xlsx' if preferred else 'CM_Mammal_Taxonomy_Review_B034.xlsx' if independent else 'CM_Mammal_Taxonomy_Review_B033.xlsx' if by_rank else 'CM_Mammal_Taxonomy_Review_B032.xlsx' if families else 'CM_Mammal_Taxonomy_Review_B031.xlsx' if evidence else 'CM_Mammal_Taxonomy_Review_B030.xlsx' if wolves else 'CM_Mammal_Taxonomy_Review_B029.xlsx' if montana else 'CM_Mammal_Taxonomy_Review_B028.xlsx' if newdecisions else 'CM_Mammal_Taxonomy_Review_B027.xlsx' if latest else 'CM_Mammal_Taxonomy_Review_B026_Consolidated.xlsx')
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
        for name,cell,value in [('Review guide','A4',66463),('Review guide','B4',8136 if follow_up else 7940 if independent else 7383 if wolves else 7381 if montana else 7375 if latest else 7374),
            ('Review guide','C4',702 if by_rank else 610),('Review guide','D4',7684 if by_rank else 5682 if montana else 5683),('Review guide','E4',648 if by_rank else 556 if families else 560 if wolves else 561 if montana else 562 if newdecisions else 572 if latest else 610),
            ('Review guide','C6','CM 12048'),('Review guide','D6','Open findings'),
            ('Review guide','E6','Open sources'),('Summary','G387',7),('Teeth and Casts','D8','Pending')]:
            x=tabs.getByName(name).getCellRangeByName(cell)
            assert not x.Error and (x.Value if isinstance(value,int) else x.String)==value,(name,cell,x.String,x.Error)
            results[name+'!'+cell]=x.String
        if latest:
            for addr,nums in [('A22:E22',[54,2153,5531,6,160] if by_rank else [54,2153,3529,6,160] if families else [50,2017,3665,10,296] if wolves else [49,1980,3702,11,333] if montana else [48,1918,3765,12,396] if newdecisions else [38,1731,3952,22,583]),('B25:B32',[140,134 if montana else 135,74,65,53,41,38,37])]:
                values=tabs.getByName('Review guide').getCellRangeByName(addr).getDataArray()
                assert [v for row in values for v in row]==nums,values
                results[addr]=nums
            decisions=tabs.getByName('Decisions')
            for pid,owner in content['owners'].items():
                if owner['sheet']=='Decisions':
                    assert decisions.getCellRangeByName('D'+str(owner['row'])).String==owner['decision'],pid
            if follow_up:
                changes=tabs.getByName('Proposed changes')
                for n in (112,192,223,224,226,286,310,398,620,655,675):
                    assert changes.getCellRangeByName('H'+str(n)).String=='Pending'
                    assert changes.getCellRangeByName('Q'+str(n)).String==('Check first' if n==310 else 'Recommend adoption')
                assert 'Sifrhippus index' in changes.getCellRangeByName('K310').String
                assert 'CM 23749' in changes.getCellRangeByName('R223').String
                assert '299 records' in tabs.getByName('Summary').getCellRangeByName('C3').String
                refs=tabs.getByName('References')
                for n,ref in enumerate(content['refs'],2):
                    if ref[12]:
                        for j in range(12,16):
                            if ref[j]:
                                assert refs.getCellByPosition(j,n-1).String==ref[j][0],(n,j)
            assert tabs.getByName('Summary').getCellRangeByName('G57').Value==(53 if families else 49 if wolves else 48 if newdecisions else 38)
            if montana:
                assert tabs.getByName('Summary').getCellRangeByName('H57').Value==(54 if families else 50 if wolves else 49)
                if wolves:
                    assert decisions.getCellRangeByName('D2126').String==chosen
                    assert decisions.getCellRangeByName('U2126').String=='CMVP-B001-O1006'
                    changes=tabs.getByName('Proposed changes')
                    assert changes.getCellRangeByName('H128').String==chosen and changes.getCellRangeByName('D128').Value==37
                    assert changes.getCellRangeByName('H90').String=='Pending'
                    if families:
                        for row in (64,280,281,491):
                            assert changes.getCellRangeByName(f'H{row}').String==chosen
                            assert 'Mioclaenidae' in changes.getCellRangeByName(f'G{row}').String
                        for row in (65,90,114,284,465,500):
                            assert changes.getCellRangeByName(f'H{row}').String=='Pending'
                        if independent:
                            assert 'ANSP 11614' in changes.getCellRangeByName('K90').String
                            assert 'historical name only' in tabs.getByName('Review guide').getCellRangeByName('C31').String
                            def previous(proposal,topic,col,needle):
                                key=changes.getCellRangeByName('B'+str(proposal)).String
                                n,=[j for j,row in enumerate(content['details'],2) if row[:2]==[key,topic]]
                                assert needle in tabs.getByName('Finding details').getCellRangeByName(col+str(n)).String
                            previous(90,'Name review','E','29 dire wolf')
                        else:
                            assert '29 dire wolf' in changes.getCellRangeByName('K90').String
                assert decisions.getCellRangeByName('D184').String=='Pending'
                assert decisions.getCellRangeByName('D5101').String==chosen
                assert decisions.getCellRangeByName('N5101').Value==62
                assert tabs.getByName('Proposed changes').getCellRangeByName('H25').String==chosen
                assert tabs.getByName('Proposed changes').getCellRangeByName('D25').Value==62
            if wolves:
                if independent:
                    previous(465,'Earlier recommendation for this proposal','F','UCMP 44777')
                    previous(465,'Name review','E','MCZ VPM-21006')
                    assert 'MCZ VPM-21006' in changes.getCellRangeByName('R465').String
                    assert 'Cynodontomys' in changes.getCellRangeByName('K465').String
                else:
                    assert ('UCMP 44777' if evidence else 'strong inner cusp') in changes.getCellRangeByName('R465').String
                    assert ('MCZ VPM-21006' if families else 'MCZ VPM-21004' if evidence else 'Arctodontomys nuptus') in changes.getCellRangeByName('K465').String
                cave=next(n for n,r in enumerate(content['index'],2) if r[0]=='CM 12625')
                overview=tabs.getByName('Consolidated findings')
                assert overview.getCellRangeByName('D'+str(cave)).String==chosen+' change'
                assert overview.getCellRangeByName('F'+str(cave)).String=='Genus · Canis → Aenocyon'
                detail=next(n for n,r in enumerate(content['details'],2) if r[:3]==['CM 12625','Specimen comparison','Current'])
                study=tabs.getByName('Finding details')
                assert '12625a' in study.getCellRangeByName('E'+str(detail)).String
                assert 'C4' in study.getCellRangeByName('F'+str(detail)).String
                results['dire_wolf']={'approval':'Decisions!D2126','records':37,'comparison_row':cave,'details_row':detail}
        def inspect_values(tab,col,expected):
            addr=col+'2:'+col+str(len(expected)+1)
            rows=tabs.getByName(tab).getCellRangeByName(addr).getDataArray()
            for n,(ref,v) in enumerate(zip(expected,rows),2):
                assert (ref or '')==(v[0] or ''),(tab,n,col,ref,v)
        for tab,key,cols in [('Consolidated findings','index','AEHOPQRSTU' if by_rank else 'AEH'),('Proposed changes','proposals','BHIKLMPQR' if independent else 'BHILPQR' if newdecisions else 'BHIL'),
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
