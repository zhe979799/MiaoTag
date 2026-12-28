"""三弧面试装图。按实测 STL 截面直接排版。"""
from pathlib import Path
import json,sys,math
import trimesh
from shapely.geometry import Polygon
import numpy as np
CASE=Path(__file__).resolve().parent
sys.path.insert(0,str(CASE.parent/'design'))
import paper as p
from paper import t,path,line,rect,tick,ink,jade,mid,pale,cream,terra,edge,mm
values=json.loads((CASE.parent/'validation/arc.json').read_text())
def label():
    part=trimesh.load_mesh(CASE/'Arc-stand.stl')
    section=part.section(plane_normal=[0,0,1],plane_origin=[0,0,.215])
    rings=section.discrete
    def area(pts):return abs(np.sum(pts[:-1,0]*pts[1:,1]-pts[1:,0]*pts[:-1,1]))/2
    loops=sorted(rings,key=area,reverse=True)
    # 240 面朝上，从数字端看向试装架。
    strokes=[]
    for i,arr in enumerate(loops):
        pts=[(150+.5*part.extents[0]-x,81+.5*part.extents[1]-y) for x,y,z in arr]
        poly=Polygon(pts)
        fill=cream if i==0 else '#FFFFFF' if i==1 else cream if any(u.contains(poly) for u in strokes) else jade
        if i>1:strokes.append(poly)
        path(pts,fill,mid if i<2 else None,.16)
    t(150,78,'端面实际大小',10.6,jade,'B','c')
    t(150,85.2,'按 100% 打印',8.3,mid,'R','c')
    t(150,91,'数字面朝向自己',8.3,mid,'R','c')
    assert len(loops)>12
def page():
    doc=p.pdf(CASE/'Fit-card.pdf','喵迹 A5  /  三弧面试装检具')
    p.masthead('无电试装    /    Moon','三种弧度，一件试装架','01    /    01')
    t(14,38,'先比接触面、翘起和织带滑移。数字代表局部弧面的等效圆周长，不能拿来决定项圈的松紧。',9.3,mid)
    p.c.drawImage(str(CASE.parent/'visuals/Stand.png'),14*mm,(297-119.6)*mm,92*mm,77.28*mm,preserveAspectRatio=True)
    label()
    t(14,125,'240 mm 面   /   Trial + Grip + 短织带',8.2,mid)
    t(150,125,'68.45 × 68.09 × 40.00 mm    ·    壁厚 1.85 mm',8.2,mid,'R','c')
    line(14,131,196,131)
    t(14,141,'三处局部接触',11.5,jade,'B')
    t(196,141,'只作刚体几何比较，10 和 12 mm 软托结果相近',8.6,mid,'R','r')
    for i,row in enumerate(values['placements'][::2]):
        x=43+62*i
        n=row['circumference_mm'];r=n/(2*math.pi)
        shift=row['vertical_shift_mm']
        t(x,151,f'{n} mm     /     R{r:.2f}',9.9,ink,'B','c')
        y0=171.5
        p.chart('Moon',x,y0+p.N-shift,True)
        b=[(x+u,y0+r-math.sqrt(r*r-u*u)) for u in np.linspace(-26.5,26.5,156)]
        path(b+[(X,Y+1.85) for X,Y in reversed(b)],cream,None)
        path(b,None,terra,.25)
        t(x,192,'最大径向突出    %.2f mm'%row['outer_radial_mm'],8.7,jade,'B','c')
        t(x,198,['托边局部约翘起 0.16 mm','内弧基准，中心与边缘贴合','居中时约需抬高 0.14 mm'][i],8.1,mid,'R','c',56)
    line(14,205,196,205)
    for i,(tag,a,b) in enumerate([
        ('01   先校尺寸','Arc-stand.stl 用硬料，数字端平放。Trial.stl 为封闭试重件。Grip.stl 和 Grip12.stl 二选一，用柔性 TPU。','以 mm 导入，保持原比例，先检查弧面和扣柱无毛刺。用短织带，厚按 1.20 mm。'),
        ('02   再逐面试','将一组数字转正，机身对准该面的中心短线。沿弧面轻放。检查硬边、软托、扣柱和织带接触，勿硬压。','220 面较弯，260 面较平。外凸按参考圆半径量，未考虑毛发、张力、托架变形、体动或非圆截面。'),
        ('03   复称重量','量 Trial 与软托合计，目标约 18.8 g，10 mm 托的实心 PA12 样约 20.56 g。需按切片预估和秤重调填充。','这是台架用量具，不能给猫套戴。切勿装电池或松散配重，勿用于动物试戴。')]):
        y=215+17*i
        t(14,y,tag,9.5,jade,'B')
        t(47,y,a,8.45,ink,width=149)
        t(47,y+6,b,8.45,terra if i==2 else mid,width=149)
    tick(14,272,50)
    t(68,272,'横向校准    50 mm',8.2,mid)
    t(196,272,'三维对照    /    Try-fit.step',8.4,jade,'B','r')
    p.foot('右上端面和三组侧视图按原尺寸绘制，左上效果图已放大。用 A4 纸按实际大小打印。')
    doc.showPage();doc.save()
if __name__=='__main__':page()
