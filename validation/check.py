"""离线核对交付包。检查源数据之间的对应关系，不能代替 EDA、板厂或设备测试。"""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import csv, json, math, re, sys, zipfile
from hashlib import sha256
from openpyxl import load_workbook
import pymupdf

root = Path(__file__).resolve().parents[1]
if not __debug__:
    sys.exit("请关闭 Python 的 -O 优化选项")

def read(name):
    return (root/name).read_text(encoding='utf-8-sig')

def report(name):
    return json.loads(read('validation/'+name+'.json'))

def rows(name):
    with (root/name).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))

def electronics():
    for suf in ('.eprj3','.esch2','.epcb2'):
        files=list((root/'EDA').rglob('*'+suf))
        assert len(files)==2, files
        for p in files:
            text=p.read_text(encoding='utf-8-sig')
            assert text and not re.search(r'/Users/|/home/|file://|\\Users\\',text),p
    main=report('Main/eda-a5')
    assert not main['drc'] and not main['erc'] and main['rat']['total']==0
    assert not report('USB/erc') and not report('USB/drc') and report('USB/rat')['total']==0
    for board,count,pads in [('Main',48,252),('USB',6,22)]:
        folder='hardware/'+board+'/'
        bom=rows(folder+'BOM.csv')
        cpl=rows(folder+'CPL.csv')
        refs=[k.strip() for r in bom for k in r['Designator'].split(',')]
        assert len(refs)==len(set(refs))==len(cpl)==count
        assert set(refs)=={r['Designator'] for r in cpl}
        assert all(int(r['Quantity'])==len(r['Designator'].split(',')) for r in bom)
        points={(r['Designator'],r['Pin']):r['Net'] for r in rows(folder+'Pads.csv')}
        assert len(points)==pads, (board,len(points))
        [cam]=(root/folder).glob('*-CAM.zip')
        with zipfile.ZipFile(cam) as z:
            assert z.testzip() is None
            assert sum(k.startswith('Drill_PTH') for k in z.namelist())==1
            assert sum(k.endswith(('.GTL','.GBL','.G1','.G2')) for k in z.namelist())==(4 if board=='Main' else 2)
        if board=='Main':
            assert Counter(r['Layer'] for r in cpl)=={'Top':17,'Bottom':31}
            mp=points
        else:
            assert {r['LCSC Part #'] for r in bom}=={'C52750851','C25905','C172424'}
            assert next(r['Comment'] for r in bom if r['Designator']=='R201,R202')=='5.1k 1%'
    # 主板表以 NC 表示未联网的独立焊盘，网表则用空字符串。
    for label,reference in (('Main',mp),('USB',points)):
        expected={k:('' if n=='NC' else n) for k,n in reference.items()}
        for doc in ('sch','pcb'):
            parts=report(label+'/'+doc)['components']
            nets={(r['props']['Designator'],i):p['net'] for r in parts.values() for i,p in r['pinInfoMap'].items()}
            assert len(parts)==(8 if label=='USB' else 72) and nets==expected,(label,doc)
        assert {(k,p):n for k,items in report(label+'/pins') for p,n,*_ in items}==expected,label
    for name,pins in [('J201','A1 B9 A5 B5 B4 A12'),('R201','1 2'),('R202','1 2')]:
        expected={'J201':'GND DOCK5 CC1 CC2 DOCK5 GND','R201':'CC1 GND','R202':'CC2 GND'}[name]
        assert [points[name,p]for p in pins.split()]==expected.split()
    for k,n in enumerate(('CC1','CC2','DOCK5'),1):
        assert [points['D20'+str(k),p] for p in ('1','2')]==[n,'GND']
    assert all(points['J201','S'+str(i)]=='GND' for i in range(1,5))
    assert mp['J2','1']==points['TP201','1']=='DOCK5'
    assert mp['J2','2']==points['TP202','1']=='GND'
    for name in ['MoonC','Mini']:
        group=[r for r in rows('case/Harness.csv') if r['机型']==name]
        assert len(group)==8
        for r in group:
            assert r['主板网络']==mp[tuple(r['主板焊盘'].split('.'))]
            if r['导线'] in ('In5','InG'):
                assert r['主板网络']==points[tuple(r['另一端'].split('.'))]
    cam=report('USB/Gerber')
    assert len(cam['plated_slots_0.50x1.20'])==4 and len(cam['via_points_mm'])==2
    for r in cam['checks_px_per_mm'].values():
        assert r['top_paste_islands']==16 and not r['silk_overlap_pixels']
        assert r['connectivity_pads']==Counter(points.values())
    for k,r in report('USB/Silkscreen')['results'].items():
        if k.endswith('DRL'):assert r['commands_unchanged']
        else:assert (r['different_pixels']>0)==(k=='GBO')
    print('PASS  EDA, nets, J2, BOM/CPL, two CAM archives and inspection records')

def geometry():
    for name,bb,h,stack in [('MoonC',[47.73,33.61,16.54],14.4828,'stack'),('Mini',[34.56,35.87,22.04],20.2628,'mini-stack')]:
        r=report(name)
        assert r['worn_bbox_mm']==bb and abs(r['radial_mm']-h)<.0002
        assert not r['nominal']['collisions'] and r['nominal']['test_grip12']
        assert all(o['watertight'] for o in r['meshes'].values())
        assert report('readback')[name]['main_CPL_verified']==48
        align=report('Alignment')[name]
        assert align['usb_contact_count']==6 and len(align['usb_body_CPL_error_mm'])==6
        assert len(align['main_wire_error_mm'])==8 and len(align['sub_wire_error_mm'])==2
        assert all(max(v.values())<.002 for v in align.values() if isinstance(v,dict))
        checks=report(stack)
        assert {(p['main_t'],p['usb_t']) for p in checks}=={(.7,.7),(.7,.9),(.9,.7),(.9,.9)}
        assert all(not p['interference_mm3'] and p['pack_t']==8.22 and p['expansion_all_sides']==.20 for p in checks)
        motion=report('motion-'+name)['offset_intersection_mm3']
        assert len(motion)==16 and not any(motion.values())
        stand={(r['inner_mm'],r['band_mm']):r for r in report('Stand') if r['name']==name}
        assert len(stand)==6 and all(abs(stand[240,w]['radial_mm']-h)<.001 for w in (10,12))
    assert any(r['main_mm']==[.7,.9] and r['lower_bound_mm']>=.179 for r in report('RF4-bound'))
    for pdf in root.rglob('*.pdf'):
        with pymupdf.open(pdf) as doc:
            assert len(doc) and not doc.needs_pass
            if pdf.name=='Scale.pdf':
                assert len(doc)==2 and abs(doc[0].rect.width*25.4/72-210)<.01
                lines=[abs(i[1]-i[2])*25.4/72 for path in doc[0].get_drawings() for i in path['items'] if i[0]=='l']
                assert min(abs(v-100) for v in lines)<.002
    print('PASS  STEP inspection records, 8 tolerance cases, 32 travel samples, 12 gauges and A4 scale')

def budget():
    path=root/'design/Budget.xlsx'
    calc=load_workbook(path,data_only=True)
    src=load_workbook(path)
    assert len(calc.worksheets)==11
    cells=0
    for s in src.worksheets:
        for row in s:
            for c in row:
                cache=calc[s.title][c.coordinate]
                assert cache.data_type!='e', (s.title,c.coordinate)
                if c.data_type=='f':
                    assert cache.value is not None, (s.title,c.coordinate)
                    cells+=1
    assert calc['单台']['B18'].value==4 and calc['批费']['B12'].value==300
    sheet=calc['选型']
    for i in range(9,23):
        n=sheet['B'+str(i)].value
        q=6*math.ceil(max(12,n)/6)
        total=(60.1617*q+69*n)*1.05+2.5*max(30-q,0)+962+300
        assert abs(sheet['E'+str(i)].value-total)<.001 and abs(sheet['F'+str(i)].value-total/n)<.001
    print('PASS  workbook,',cells,'cached formulas, 14 lot calculations')

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=[]
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if name=='id':self.ids.add(value)
            if name in ('href','src') and value:self.links.append(value)

def documents():
    parsers={}
    for p in root.rglob('*.html'):
        parser=Links()
        parser.feed(p.read_text(encoding='utf-8'))
        parsers[p]=parser
    checked=0
    errors=[]
    for p in list(parsers)+list(root.rglob('*.md')):
        refs=parsers[p].links if p in parsers else re.findall(r'\]\(([^)\s]+)\)',p.read_text(encoding='utf-8'))
        for link in refs:
            if link.startswith(('http:','https:','mailto:','data:','blob:')):continue
            u=urlsplit(link)
            target=(p.parent/unquote(u.path)).resolve() if u.path else p
            if not target.is_relative_to(root) or not target.exists() or (target in parsers and u.fragment and unquote(u.fragment) not in parsers[target].ids):
                errors.append((str(p.relative_to(root)),link[:128]))
            checked+=1
    assert not errors,errors
    print('PASS ',checked,'local links and destinations')

def digests():
    for line in read('SHA256SUMS').splitlines():
        digest,rel=line.split('  ',1)
        p=(root/rel).resolve()
        assert p.is_relative_to(root) and digest==sha256(p.read_bytes()).hexdigest(),rel
    print('PASS  SHA-256 manifest')

if __name__=='__main__':
    electronics()
    geometry()
    budget()
    documents()
    if '--hash' in sys.argv:digests()
