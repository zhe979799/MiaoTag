"""核对随包相对路径、图纸页、生产资料和前后版本。禁止在公开包中放私有配置。"""
from pathlib import Path
import json,re,zipfile,csv,html
import pymupdf as fitz
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
from PIL import Image
D=Path(__file__).resolve().parent
R=D.parent
def project():
    d=json.loads((D/'eda-a5.json').read_text())
    assert d['erc']==d['drc']==[] and d['rat']==dict(items=[],hasMore=False,total=0)
    for n in ['drc','erc','rat']:assert json.loads((D/(n+'.json')).read_text())==d[n]
    for e in ['MiaoTag.esch2','MiaoTag_A5.epcb2']:
        src,=(R/'EDA').rglob(e)
        assert d[e]['error']==d[e]['warning']==0
        assert d[e]['byCode']=={'REF_UNVERIFIABLE':1}
        assert b'||' in src.read_bytes()
    prj=R/'EDA/MiaoTag-A5/MiaoTag-A5.eprj3'
    assert json.loads(prj.read_text())['content'].endswith('EVT A5 Rev 5')
    assert (prj.parent/'sch/Tracker/Tracker.ecfg').is_file()
    for f,rows in {'hardware/BOM':24,'hardware/CPL':48,'hardware/Accessories':9,'hardware/Do-not-place':5,
                   'hardware/Stencil':213,'hardware/Pads':252,'fixture/Pins':10,'case/Harness':6}.items():
        with (R/(f+'.csv')).open(encoding='utf-8-sig') as csvfile:
            items=list(csv.reader(csvfile))
        assert len(items)==rows+1 and all(len(i)==len(items[0]) for i in items),(f,len(items))
        if f=='hardware/Do-not-place':
            dnp={n for row in items[1:] for n in row[0].split(',')}
            assert all(len(r[0].split(','))==int(r[1]) for r in items[1:])
            assert dnp=={pre+str(i) for pre,lo,hi in [('C',9,14),('J',1,5),('TP',1,13)] for i in range(lo,hi+1)}
    for n,z in (('hardware/Gerber-A5-CAM.zip',13),('hardware/Gerber-A5.zip',None),('design/Budget.xlsx',None)):
        with zipfile.ZipFile(R/n) as package:
            assert not package.testzip()
            if z:assert len(package.namelist())==z
    print('PASS project and saved EDA checks, assembly lists, contacts, CAM and workbook containers')
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.urls=[];self.anchors=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if a.get('id'):self.anchors.add(a['id'])
        for k in ['href','src','poster']:
            if k in a and a[k]:self.urls.append(a[k])
def links():
    n=0;web={}
    for f in R.rglob('*.html'):
        if any(x.startswith('.') for x in f.relative_to(R).parts):continue
        doc=Page()
        doc.feed(f.read_text())
        web[f]=doc
    paths=list(web)+[f for f in R.rglob('*.md') if all(not b.startswith('.') for b in f.relative_to(R).parts)]
    for f in paths:
        if f in web:urls=web[f].urls
        else:urls=re.findall(r'\]\(([^ )]+)\)',f.read_text())
        for a in urls:
            u=urlsplit(html.unescape(a))
            if u.scheme in ('https','http','data','mailto','blob'):continue
            assert not u.scheme and not u.netloc and not u.path.startswith('/'),(f,a)
            orig=f.parent/unquote(u.path) if u.path else f
            dest=orig.resolve()
            assert dest.is_relative_to(R) and dest.exists(),(f,a)
            if dest.is_file():assert dest.stat().st_size and dest.name in {s.name for s in dest.parent.iterdir()},(f,a)
            if u.fragment and dest in web:assert u.fragment in web[dest].anchors,(f,a)
            n+=1
    assert len(web)==5 and n>90
    print('PASS',len(web),'HTML documents and',n,'local Markdown / HTML links')
def documents():
    docs={'hardware/Schematic':1,'hardware/RF':1,'hardware/Fab':1,'hardware/Stencil':1,'hardware/Assembly':2,
          'fixture/Setup':2,'case/Scale-100':1,'case/Ends':1,'case/Fit-card':1,'case/Pack':1,'case/Patterns':2,
          'design/Guide':9,'design/Budget':11}
    for name,num in docs.items():
        with fitz.open(R/(name+'.pdf')) as d:
            assert not d.needs_pass and not d.is_repaired and len(d)==num,name
            for p in d:
                assert p.rect.width>500 and p.rect.height>500,name
                assert not p.get_pixmap(matrix=fitz.Matrix(.12,.12),colorspace=fitz.csGRAY).is_unicolor,(name,p.number)
            if name in {'case/Fit-card','case/Scale-100'}:
                assert abs(d[0].rect.width*25.4/72-210)<.01
    png=list((R/'visuals').glob('*.png'))+list((R/'hardware').glob('*.png'))
    for f in png:
        with Image.open(f) as i:
            assert i.width>300 and i.height>300
            i.verify()
    print('PASS',len(docs),'PDF files,',sum(docs.values()),'pages including A4 print templates,',len(png),'PNG images')
def public():
    private={'device.lua','access.json','server_ca.crt','.env','.DS_Store','auth.json'}
    for folder in ['firmware','receiver','fixture','EDA','case','design','validation','hardware','visuals']:
        for p in (R/folder).rglob('*'):
            assert not p.is_symlink(),p
            if p.is_file():
                assert p.name not in private and p.suffix not in ('.key','.crt','.pfx','.pem','.soc'),p
                if p.suffix in ['.py','.lua','.html','.tpl','.csv','.md','.txt','.json']:
                    t=p.read_text()
                    assert not re.search(r'-----BEGIN [A-Z ]*PRIVATE KEY-----\s+[A-Za-z0-9+/]{12,}',t),p
                    if Path.home().as_posix().startswith('/Users/'):
                        assert str(Path.home())+'/' not in t,p
    current=re.search(r'VERSION\s*=\s*["\x27]([^"\x27]+)',(R/'firmware/main.lua').read_text())[1]
    for f in [R/'README.md',R/'firmware/README.md']:assert current in f.read_text()
    print('PASS no private configuration files, version',current)
if __name__=='__main__':
    project();links();documents();public()

