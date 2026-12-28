"""从 EDA 原始输出抽取板厂评审包。保持每个文件逐字节不变，合并重复的过孔钻带。"""
from pathlib import Path
import zipfile,json,math,csv,sys,re
import ezdxf
H=Path(__file__).resolve().parent
P=H.parent
raw=H/'Gerber-A5.zip'
dest=H/'Gerber-A5-CAM.zip'
plated='Drill_PTH_Through.DRL'
nonplated='Drill_NPTH_Through.DRL'
via='Drill_PTH_Through_Via.DRL'
layers='GTL G1 G2 GBL GTO GBO GTS GBS GTP GBP GKO'.split()
backup={'PCB下单必读.txt','FlyingProbeTesting.json','Gerber_DrillDrawingLayer.GDD',via}
def drill(data):
    text=data.decode('ascii')
    assert 'METRIC,LZ,0000.00000' in text and 'G90' in text
    slots={};dots=[];typ=None
    for s in text.splitlines():
        if s.startswith('T'):
            if 'C' in s:
                k,v=s.split('C');slots[k]=float(v)
            else:typ=slots[s]
        elif s.startswith('X'):
            x,y=s[1:].split('Y')
            dots.append((float(x),float(y),typ))
    return dots

def stack():
    pcb=P/'EDA/MiaoTag-A5/pcb/MiaoTag_A5.epcb2'
    plies={}
    for line in pcb.read_text().splitlines():
        if not line.startswith('{"type":"LAYER_PHYS"'):continue
        tag,doc=line.split('||')
        record=json.loads(doc[:-1])
        layer=json.loads(json.loads(tag)['id'])[1]
        if layer in [1,2,15,16,361,362,363]:
            plies[layer]=(record['zIndex'],record['thickness']*.0254,record['material'])
    order=sorted(plies,key=lambda k:plies[k][0])
    assert order==[1,361,15,362,16,363,2]
    heights=[plies[i][1] for i in order]
    assert abs(sum(heights)-.8)<.0002
    assert all(abs(x-y)<.0001 for x,y in zip(heights,[.035,.0994,.0152,.5008,.0152,.0994,.035]))
    return heights

def pcb(build=False):
    with zipfile.ZipFile(raw) as z:
        assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
        hold={k:z.read(k) for k in z.namelist() if k not in backup}
        assert len(hold)==13 and set(z.namelist())-set(hold)==backup
        assert {f.split('.')[-1] for f in hold if f not in (plated,nonplated)}==set(layers)
        pth=drill(hold[plated]);npth=drill(hold[nonplated])
        # 同孔径、同位置、同格式且加工段完全一致，才允许去掉第二个文件。
        duplicate=z.read(via)
        assert pth==drill(duplicate) and len(pth)==len(set(pth))==81
        assert hold[plated].replace(b';Layer: PTH_Through',b';Layer: PTH_Through_Via')==duplicate
        assert all(d==.30 for u,v,d in pth)
        assert npth==[(12.29,11.14,.8),(3.99,2.14,1.)]
        gko=hold['Gerber_BoardOutlineLayer.GKO'].decode()
        assert '%FSLAX45Y45*%' in gko and '%MOMM*%' in gko
        points=[(int(u)/1e5,int(v)/1e5) for u,v in re.findall(r'G0[12]X(\d+)Y(\d+)',gko)]
        assert points==[(1.75,0),(0,1.75),(0,24.25),(1.75,26),(29.25,26),(31,24.25),(31,1.75),(29.25,0),(1.75,0)]
        assert re.findall(r'G02X\d+Y\d+I(-?\d+)J(-?\d+)',gko)==[
              ('0','175000'),('175000','0'),('0','-175000'),('-175000','0')]
        cad=ezdxf.readfile(H/'Outline.dxf')
        assert not cad.audit().errors and cad.units==4 and len(cad.modelspace())==1
        border=cad.modelspace()[0]
        assert border.closed and len(border)==8
        for i,(u,v,b) in enumerate(border.get_points('xyb')):
            assert math.dist(points[i],(u,v))<.0001
            assert abs(b-(-math.tan(math.pi/8) if i%2==0 else 0))<.0003
        assert abs(border.dxf.const_width-.1016)<.0001
    if build:
        with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
            for name,data in hold.items():z.writestr(name,data)
    with zipfile.ZipFile(dest) as z:
        assert z.testzip() is None and len(z.namelist())==len(hold)
        assert {key:z.read(key) for key in z.namelist()}==hold
    heights=stack()
    print('PASS CAM 11 Gerber layers and 2 drills match original bytes, duplicate via file identical except header.')
    print('PASS 31 x 26 mm R1.75 outline matched DXF centreline. PCB stack total %.5f mm.'%sum(heights))
    return pth,npth,heights

def sheet(pth,npth,thick):
    sys.path.insert(0,str(P/'design'))
    import paper as p
    from paper import mm,t,line,rect,ink,mid,edge,cream,terra,jade,pale
    c=p.pdf(H/'Fab.pdf','喵迹 A5  /  Rev 5  /  单板制板与贴装评审')
    p.masthead('单板询价   /   Rev 5','制板与贴装要求','01    /    01')
    t(14,38,'四层 FR-4    /    两面贴装    /    成品板厚 0.80 ± 0.10 mm    /    建议沉金    /    单拼位数据，不接受 V 割',9.25,mid)
    line(14,43,196,43)
    t(14,53,'01    孔位与外形',11.7,jade,'B')
    t(122,53,'顶视    /    3 : 1',8.5,mid,'B','r')
    x,y,s=24.,142.,3.
    rect(x,y-26*s,31*s,26*s,pale,1.75*s,jade,.35)
    def dot(x,y,r,color,out=None):
        c.setFillColor(p.HexColor(color))
        if out:p.style(out,.26)
        c.circle(x*mm,(297-y)*mm,r*mm,fill=1,stroke=int(bool(out)))
    for u,v,d in pth:dot(x+u*s,y-v*s,d*s/2,ink)
    for u,v,d in npth:
        X,Y=x+u*s,y-v*s
        dot(X,Y,d*s/2,'#FFFFFF',terra)
        line(X-2.6,Y,X+2.6,Y,terra,.13);line(X,Y-2.6,X,Y+2.6,terra,.13)
        line(X-1.,Y-1.6,X-5.4,Y-6.8,terra)
        t(X-5.4,Y-8.1,'Ø%.2f'%d,8.,terra,'B','c')
    line(x-5,y-78,x-5,y,mid)
    for y0 in (y,y-78):line(x-6,y0,x,y0,mid)
    c.saveState();c.translate(16.8*mm,194*mm);c.rotate(90)
    c.setFillColor(p.HexColor(mid));c.setFont('B',8.25);c.drawCentredString(0,0,'26.00');c.restoreState()
    line(x,y+4.3,x+93,y+4.3,mid)
    for x0 in (x,x+93):line(x0,y+5.3,x0,y,mid)
    t(x+46.5,y+8.6,'31.00',8.25,mid,'B','c')
    t(x,y+9.4,'0, 0',7.8,mid,'R','c')
    t(131,53,'02    工程名义叠层',11.7,jade,'B')
    cumulative=0.
    for k,(tag,h) in enumerate(zip(('GTL','FR-4','G1','FR-4','G2','FR-4','GBL'),thick)):
        H0=h*72.
        rect(131,61.+cumulative,17,H0,'#CF8349' if k%2==0 else '#DDEAE1',0)
        line(148,61.+cumulative+H0/2,158,65+8.5*k,mid,.13)
        t(160,66+8.5*k,tag,8.15,ink,'B' if k%2==0 else 'R')
        t(196,66+8.5*k,'%.4f'%h,8.2,mid,'R','r')
        cumulative+=H0
    for i,msg in enumerate(['不含阻焊。图示单位为 mm。','G1 为参考地，G2 含信号和地。','RF 目标 50 Ω，外层名义线宽 0.155。','请回传叠层、阻抗和板厚确认。']):
        t(131,128.6+i*5.9,msg,8.35,mid,width=65)
    y=159
    for i,opts in enumerate([
        ('类别','数量','孔径与位置   /   顶面左下角为原点','要求'),
        ('金属化通孔','81','Ø0.30   ·   Drill_PTH_Through.DRL','两面盖油，禁止重复钻孔'),
        ('非金属化定位','2','Ø0.80 (12.29, 11.14)      Ø1.00 (3.99, 2.14)','Drill_NPTH_Through.DRL'),
        ('成品外形','1','31.00 × 26.00   ·   四角 R1.75   ·   GKO 中心线','铣边，外形公差按 ±0.20 复核')]):
        rect(14,y+i*8.5,182,8.5,jade if i==0 else pale if i%2 else '#F8FAF8',0)
        for j,(label,X,W) in enumerate(zip(opts,(16.5,46,65,144),(28,15,77,51))):
            t(X,y+5.43+i*8.5,label,8.45,'#FFFFFF' if i==0 else ink,'B' if i==0 or j==0 else 'R',width=W)
    t(14,204,'03    询价时请逐项确认',11.7,jade,'B')
    notes=[
      ('文件','Gerber-A5-CAM.zip、BOM.csv、CPL.csv 和双面装配图。只用一套单板数据，由板厂设计拼板与工艺边。'),
      ('工艺','优先评估 2 列 3 行，间隔 2、四周各 5，约 74 × 92。铜距边约 0.31。复查桥位、孔距铜、铣槽与分板应力。'),
      ('物料','24 种 48 件，顶面 17 件、底面 31 件。U1 客供 Air8000A 全功能版。单列客供要求、备损、替换与起订量。'),
      ('方向','CPL 坐标按顶面看，底面勿自行镜像。核对 U1、U2、Q1、Q2、D1、LED1 与 J6 极性、1 脚和贴片原点。'),
      ('钢网','先底后顶。请评估 U1 局部加厚至 0.20 mm 和二次回流，详见 Stencil.pdf。J1–J5、C9–C14、TP 不贴。'),
      ('首件','确认锡膏开窗与 X 光抽检范围，回传首件照片和上电前短路检查。三根同轴、三线电包和整机总装另计。'),
      ('报价','分别给出最少试贴拼数、96 台及 120 台价格。单列 PCB、拼板、钢网、工程、料次、客供、物料、运费与税。')]
    for i,(tag,msg) in enumerate(notes):
        y=214+i*8.65
        line(14,y+3,196,y+3,edge,.15)
        t(14,y,tag,9.,ink,'B');t(31,y,msg,8.5,mid,width=164)
    line(14,281,196,281)
    t(14,287,'本页仅供工艺评审和询价，请勿开料。尺寸以标注和 CAM 审核为准。',8.15,mid)
    t(196,287,'mm    /    EVT',8.15,mid,'B','r')
    c.showPage();c.save()
if __name__=='__main__':
    assert set(sys.argv[1:])<={'--build'}
    generate='--build' in sys.argv
    data=pcb(generate)
    if generate:sheet(*data)
