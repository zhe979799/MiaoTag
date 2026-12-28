"""从交付 ZIP 重建铜面连通分组，核对 IPC 焊盘、阻焊、锡膏、槽和探针。仅读数据。"""
from pathlib import Path
import csv, json, math, zipfile, re, io
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cairosvg, gerbonara, ezdxf, networkx as nx
here=Path(__file__).resolve().parent
res=65  # 独立于原先 60 px/mm 的渲染，单像素约 15 µm

def data(p):
    with p.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))

def drill(s):
    assert 'METRIC,LZ,0000.00000' in s and 'G90' in s
    tools={k:float(v) for k,v in re.findall(r'T(\d+)C([\d.]+)',s)}
    hits,slots=[],[]
    for line in s.splitlines():
        if line.startswith('T') and 'C' not in line:
            dia=tools[line[1:3]]
        if line.startswith('X'):
            pts=[list(map(float,q[1:].split('Y'))) for q in line.split('G85')]
            if len(pts)==1:
                hits.append([*pts[0],dia])
            else:
                assert len(pts)==2 and abs(math.dist(*pts)-.70)<1e-5 and dia==.5
                assert pts[0][0]==pts[1][0]
                slots.append([pts[0][0],round((pts[0][1]+pts[1][1])/2,3),dia])
    assert len(set(map(tuple,hits)))==len(hits)
    return hits,slots

def readback(name):
    folder=here.parent/'hardware'/name
    ref=json.loads((here/name/'CAM.json').read_text())
    W,H,R=(ref[k] for k in ['width_mm','height_mm','rim_mm'])
    with zipfile.ZipFile(folder/f'Gerber-A7-{name}-CAM.zip') as z:
        assert not z.testzip() and len(set(z.namelist()))==len(z.namelist())
        files={k:z.read(k).decode() for k in z.namelist()}
    holes,slots=drill(files.pop('Drill_PTH_Through.DRL'))
    npth=[] if name=='Power' else drill(files.pop('Drill_NPTH_Through.DRL'))[0]
    assert holes==ref['plated_round'] and slots==ref['plated_slot'] and npth==ref['unplated']
    ger={k.split('.')[-1]:v for k,v in files.items()}
    assert len(ger)==len(files) and set(ger)==set(('GTL GBL GTO GBO GTS GBS GTP GBP GKO'+(' G1 G2' if name=='Core' else '')).split())
    outline=[(int(x)/1e5,int(y)/1e5) for x,y in re.findall('G0[12]X([0-9]+)Y([0-9]+)',ger['GKO'])]
    doc=ezdxf.readfile(folder/'Outline.dxf')
    assert doc.units==4 and not doc.audit().errors
    edge=doc.modelspace()[0]
    assert edge.closed and len(edge)==8
    expected=[(R,0),(0,R),(0,H-R),(R,H),(W-R,H),(W,H-R),(W,R),(W-R,0),(R,0)]
    assert all(math.dist(p,q)<.0001 for p,q in zip(outline,expected,strict=True))
    assert all(math.dist(line[:2],pt)<.0001 for line,pt in zip(edge.get_points(),outline))
    pads={(p['Designator'],p['Pin']):p for p in data(folder/'Pads.csv')}
    paste={(p['ref'],p['pin']):p for p in data(folder/'Stencil.csv')}
    pos={k:(float(p['X (mm)']),float(p['Y (mm)'])) for k,p in pads.items()}
    def pixels(x,y):
        return int((H-y)*res),int(x*res)
    code={0:'Multi',1:'Top',(4 if name=='Core' else 2):'Bottom'}
    ipcs=set()
    for line in (folder/'IPC-D-356A.dat').read_text().splitlines():
        if line[:3] not in ('317','327'):continue
        a=re.match(r'3[12]7(\S+)\s+(\w+)\s*-(\w+)\s+.*?PA0(\d)X *(\d+)Y *(\d+)',line)
        if not a:continue
        net,des,pin,layer,x,y=a.groups()
        k=des,pin
        if des=='VIA':continue
        assert k not in ipcs and k in pads,(line,k)
        assert (net,code[int(layer)])==('N/C' if pads[k]['Net']=='NC' else pads[k]['Net'],pads[k]['Layer']),(k,net,pads[k])
        assert math.dist(pos[k],(int(x)*.00254,int(y)*.00254))<.003
        ipcs.add(k)
    assert ipcs==set(pads), set(pads)-ipcs
    def layer(tag):
        file=gerbonara.GerberFile.from_string(ger[tag])
        svg=file.to_svg(force_bounds=((0,0),(W,H)),fg='white',bg='black')
        png=cairosvg.svg2png(bytestring=str(svg).encode(),output_width=round(W*res),output_height=round(H*res))
        return np.array(Image.open(io.BytesIO(png)).convert('L'))>127
    graph=nx.Graph()
    probe_margin={}
    for l,tag in enumerate(['GTL','GBL']+(['G1','G2'] if name=='Core' else [])):
        cu=layer(tag)
        ids,_=ndi.label(cu,np.ones((3,3)))
        def region(x,y):
            v=int(ids[pixels(x,y)])
            assert v or l>=2,(tag,x,y)
            return (l,v) if v else None
        for x,y,d in holes+slots:
            island=region(x,y)
            if island:graph.add_edge(island,('barrel',x,y))
        if l>=2:continue
        face=tag[1]
        ma,ink,pa=[layer('G'+face+ext) for ext in 'SOP']
        openings,count=ndi.label(pa,np.ones((3,3)))
        assert count==ref['apertures'][face]['paste_openings']
        assert not (ink&ma).any()
        assert not (pa&~ndi.binary_dilation(ma,iterations=1)).any()
        contacts=set()
        for k,p in pads.items():
            if p['Layer'] not in ('Multi',('Top','Bottom')[l]):continue
            x,y=pos[k]
            at=pixels(x,y)
            assert ma[at] and cu[at] and bool(pa[at])==(k in paste),(name,k,face)
            graph.add_edge(region(x,y),('pad',*k,'NC_'+'_'.join(k) if p['Net']=='NC' else p['Net']))
            if k in paste:
                hole=pos[k]
                printed=paste[k]
                assert printed['face']==face
                assert math.dist(hole,(float(printed['X_mm']),float(printed['Y_mm'])))<.003
                assert openings[at] not in contacts
                contacts.add(openings[at])
            if k[0].startswith('TP') and l==0:
                i,j=at
                width=round(.9*res)
                sub=(cu&ma)[i-width:i+width+1,j-width:j+width+1]
                # 减一个像素作栅格保守量，再减探针半径。未计入实际装夹、蚀刻和探针偏心。
                net_radius=(ndi.distance_transform_edt(sub)[width,width]-1)/res
                probe_margin[k[0]]=round(float(net_radius-.19),3)
                assert probe_margin[k[0]]>0
        assert len(contacts)==count
        for x,y,d in holes:
            if d<.65:assert not ma[pixels(x,y)] and not pa[pixels(x,y)]
    nets={}
    for group in nx.connected_components(graph):
        names={u[3] for u in group if u[0]=='pad'}
        assert len(names)<=1,('short',names)
        if not names:continue
        n=names.pop()
        assert n not in nets,('open',n)
        nets[n]=sorted(u[1]+'.'+u[2] for u in group if u[0]=='pad')
    assert nets==ref['net_groups'] and sum(map(len,nets.values()))==len(pads)
    print('PASS',name,len(pads),'IPC pads,',len(nets),'copper groups,',len(paste),'isolated paste openings,',len(holes),'round PTH,',len(slots),'PTH slots,',len(npth),'NPTH')
    if probe_margin:print('Centered probe edge margins mm',probe_margin)

if __name__=='__main__':
    for board in ['Core','Power']:
        readback(board)
