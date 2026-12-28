"""回读最终交付目录。核对 EDA 导出、贴装、装配、价格表和文档入口。离线，只读。"""
from pathlib import Path
import csv,hashlib,html.parser,json,re,math,sys
from urllib.parse import unquote,urlsplit
import openpyxl

root=Path(__file__).resolve().parents[1]
def read(p):
    return json.loads((root/p).read_text(encoding='utf-8-sig'))

def table(p):
    with (root/p).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def assert_near(x,y,tol=.001):
    assert abs(x-y)<=tol,(x,y,tol)

def validate_board(name):
    eco=root/'EDA'/('MiaoTag-A7-'+name)
    assert read(eco/(eco.name+'.eprj3'))['name']==eco.name
    dest=root/'validation'/name
    hw=root/'hardware'/name
    fmt=read(dest/'format.json')
    for path in [eco/f'sch/{name}/A7_{name}.esch2',eco/f'pcb/A7_{name}.epcb2']:
        assert path.stat().st_size>5000
        flags=fmt[path.name]
        assert flags['error']==flags['warning']==0
        assert flags['byCode']=={'REF_UNVERIFIABLE':1}
    assert read(dest/'erc.json')==read(dest/'drc.json')==[]
    assert read(dest/'rat.json')==dict(items=[],hasMore=False,total=0)
    pads=table(hw/'Pads.csv')
    refs={(p['Designator'],p['Pin']):p['Net'] for p in pads}
    xy={(p['Designator'],p['Pin']):(float(p['X (mm)']),float(p['Y (mm)'])) for p in pads}
    for key in ['pcb','sch']:
        lib=read(dest/f'{key}.json')['components']
        nets={(d['props']['Designator'],k):val['net'] or 'NC' for d in lib.values() for k,val in d['pinInfoMap'].items()}
        assert nets==refs,(key,list(set(nets.items())^set(refs.items()))[:6])
    points={(d,k):(n or 'NC',x*.0254,y*.0254) for d,group in read(dest/'pins.json')for k,n,x,y in group}
    assert set(points)==set(refs)
    for k,(net,x,y) in points.items():
        assert net==refs[k] and math.dist((x,y),xy[k])<.0001,(k,net,x,y,xy[k])
    cpl={r['Designator']:r for r in table(hw/'CPL.csv')}
    omit={d for r in table(hw/'Do-not-place.csv')for d in r['Designator'].split(',')}
    bom=table(hw/'BOM.csv')
    installed={ref:r['Manufacturer Part'] for r in bom for ref in r['Designator'].split(',')}
    assert set(installed)==set(cpl)
    assert not set(cpl)&omit and set(cpl)|omit=={k[0]for k in refs}
    assert all(int(r['Quantity'])==len(r['Designator'].split(','))for r in bom)
    assert sum(int(r['Quantity']) for r in bom)==len(cpl)
    stencil=table(hw/'Stencil.csv')
    expected={(r,p) for r,p in refs if r in cpl and not (r=='J201' and p.startswith('S'))}
    assert {(r['ref'],r['pin'])for r in stencil}==expected and len(stencil)==len(expected)
    assert (len(cpl),len(pads),len(stencil))==((32,208,172)if name=='Core'else(21,64,55))
    for r in stencil:
        assert float(r['proposed_foil_mm'])==(.2 if r['ref']=='U1' else .1)
    mech={p['ref']:p for p in table('case/Assembly-placement.csv') if p['board']==name}
    assert set(mech)==set(cpl)
    for k,r in cpl.items():
        x,y=(float(r['Mid '+n].removesuffix('mm'))for n in ('X','Y'))
        if name=='Core':y=26-y
        q=mech[k]
        assert math.dist((x,y),(float(q['X_mm']),float(q['Y_mm'])))<.001
    for p in table('hardware/Interconnect.csv'):
        if p['板别']!=name:continue
        k=p['位号'],p['脚号']
        assert refs[k]==p['网络']
        x,y=xy[k]
        assert_near(x,float(p['装配X_mm']))
        assert_near(26-y if name=='Core' else y,float(p['装配Y_mm']))
    print('PASS',name,'native schematics, PCB netlist, pads, BOM, DNP, CPL and enclosure',len(refs),'pads',len(cpl),'parts')
    return installed

def interface():
    rows={(p['位号'],p['脚号']):p for p in table('hardware/Interconnect.csv')}
    for pin,net in [('1','VBAT'),('2','GND')]:
        a,b=[rows[j,pin]for j in ('J7','J8')]
        assert a['网络']==b['网络']==net
        for k in ['装配X_mm','装配Y_mm']:assert_near(float(a[k]),float(b[k]),.003)
    for p in table('fixture/Pins.csv'):
        q=rows[p['位号'],'1']
        assert q['网络']==p['网络']
        assert_near(float(p['上针板 X']),8.5+float(q['u_mm']))
        assert_near(float(p['上针板 Y']),8+float(q['v_mm']))
    env=read('validation/Envelope.json')
    assert env['with_bridges_mm']==[35.47,32.56,18.48] and not env['collisions']
    assert env['outer_shell_mm']==[35.47,32.56,15.99]
    assert env['band_fit']['240']['protrusion_over_inner_radius_for_1mm_tape']==19.271
    motion=read('validation/Motion.json')
    assert {k:len(v)for k,v in motion.items()}=={'USB':27,'Insert':17,'Close':12}
    assert not any(r['conflicts_mm3'] for seq in motion.values()for r in seq)
    step=read('validation/Step.json')
    assert len(step['assembly'])==110 and len(step['cpl_delta_mm'])==53
    assert not step['collisions'] and max(step['cpl_delta_mm'].values())<.001
    trial=read('validation/Trial.json')
    assert all(q['closed'] and not q.get('collisions') for q in trial.values())
    assert trial['Limit']['buzzer_gap_mm']==.31
    assert all(x['closed']for x in read('validation/Print.json').values())
    print('PASS two mirrored board links, 10 jig probes, STEP & fit reports including 56 motion samples')

def costs(parts):
    assert len(parts)==53 and len(set(parts.values()))==26
    w=openpyxl.load_workbook(root/'design/Budget.xlsx',data_only=True)
    costs=w['单台']
    assert_near(costs['B27'].value,sum(float(q['每台目标元'])for q in table('hardware/Accessories.csv')))
    assert_near(costs['D15'].value,62.1834)
    for sheet in w:
        assert all(c.data_type!='e' for row in sheet for c in row)
    assert_near(w['选型']['H11'].value,542.65029)
    assert_near(w['选型']['H20'].value,145.64924)
    assert_near(w['试制']['H7'].value,450.883)
    assert_near(w['压降']['G10'].value,read('design/Voltage.json')['samples'][-1]['board_mOhm'])
    assert_near(w['质量']['D21'].value,19.07269)
    for n,v in [(12,46.94779),(17,56.19747),(25,30.85318),(16,3.90975)]:
        assert_near(w['续航']['L'+str(n)].value,v)
    print('PASS 11 pricing & power worksheets, part and accessory totals, voltage model, runtime and weight examples')

class LocalLinkReader(html.parser.HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=[]
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k in ('href','src')and v:self.links.append(v)

def links():
    n=0
    for f in [*root.rglob('*.md'),*root.rglob('*.html')]:
        body=f.read_text()
        if f.suffix=='.html':
            q=LocalLinkReader()
            q.feed(body)
            urls=q.links
        else:urls=re.findall(r'\]\(([^)]+)\)',body)
        for u in urls:
            if u.startswith(('#','https:','http:','data:','blob:','mailto:')):continue
            link=(f.parent/unquote(urlsplit(u).path)).resolve()
            assert link.is_relative_to(root) and link.exists(),(f.name,u)
            n+=1
    print('PASS',n,'local document and page links')

def digest():
    check=root/'SHA256SUMS'
    if not check.exists():return
    checks=check.read_text().splitlines()
    for row in checks:
        sha,k=row.split('  ',1)
        p=(root/k).resolve()
        assert p.is_relative_to(root) and hashlib.sha256(p.read_bytes()).hexdigest()==sha,k
    print('PASS',len(checks),'recorded file hashes')

if __name__=='__main__':
    full=validate_board('Core')|validate_board('Power')
    interface()
    costs(full)
    links()
    digest()
