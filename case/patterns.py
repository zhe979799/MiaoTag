"""从结构名义尺寸生成平面辅料、贴装基准和线束表，重新读取 DXF 验证面积和轮廓。"""
from pathlib import Path
import sys,json,math,csv
import ezdxf
from ezdxf import units
from ezdxf.math import Vec3
from ezdxf.bbox import extents
from model import CASE,rests,adhesives,antennas,components,paths,rotxyz,contact,att,bxyz,packZ,right,pw,ph,pt,pcbxyz,plane
sys.path.insert(0,str(CASE.parent/'design'))
import paper as p
from paper import rect,t,line,tick,jade,pale,mid,ink,terra,cream,edge,path
meta=json.loads((CASE/'fit.json').read_text())
assert packZ==meta['packZ'] and plane==meta['pcbZ']
fixtures=adhesives()
aerials=antennas()
wires=meta['wires']
def dxf(name,shapes):
    doc=ezdxf.new('R2010',units=units.MM)
    m=doc.modelspace()
    a=math.tan(math.pi/8)
    for k,(x,y,w,h,r) in shapes.items():
        doc.layers.add(k,color=7)
        X,Y=x+w,y+h
        pts=[(x+r,y,0),(X-r,y,a),(X,y+r,0),(X,Y-r,a),(X-r,Y,0),(x+r,Y,a),(x,Y-r,0),(x,y+r,a)] if r else [(x,y,0),(X,y,0),(X,Y,0),(x,Y,0)]
        m.add_lwpolyline(pts,format='xyb',close=True,dxfattribs={'layer':k})
    doc.set_modelspace_vport(height=50,center=(16,13))
    dest=CASE/(name+'.dxf')
    doc.saveas(dest)
    check=ezdxf.readfile(dest)
    assert check.units==units.MM and not check.audit().has_errors
    ms=check.modelspace()
    assert len(ms)==len(shapes)
    for e in ms:
        k=e.dxf.layer
        x,y,w,h,r=shapes[k]
        assert e.closed
        b=extents([e])
        assert b.extmin.isclose((x,y,0),abs_tol=1.e-7) and b.extmax.isclose((x+w,y+h,0),abs_tol=1.e-7)
        assert sum(p.dxftype()=='ARC' for p in e.virtual_entities())==(4 if r else 0)
        vol=(w*h-(4-math.pi)*r*r)*{'PSA':.14,'Foam':.37,'Patch':.15,'LTE':.32,'Radio':.45}[name.split('-')[0]] if name!='FPC-outline' else w*h*(.32 if k=='LTE' else .45)
        solid=(fixtures if k in fixtures else aerials)[k][0]
        assert abs(solid.Volume()-vol)<1.e-5,(k,vol,solid.Volume())
    print('PASS',dest.name,len(ms),'closed profiles')
psa={f'PSA{i+1}':(u+.09,v+.09,U-u-.18,V-v-.18,.26) for i,(u,v,U,V) in enumerate(rests)}
foam={'Foam1':(-3.66,-8.45-1.89,7.32,3.78,.8),'Foam2':(-3.66,8.45-1.89,7.32,3.78,.8)}
patch={'GNSS_PSA':(10.90,8.55,9.20,8.90,.51)}
# 中性层展开。角度映射到各自的中面，圆心相同，粘贴面曲率不可按中面代替。
fpc={'LTE':(-.014*51.54-18.4,-14.51,36.8,8.20,0),'Radio24':(math.radians(meta['bt_deg'])*51.485-4.10,-2.,8.20,16.20,0)}
names={'Lead1':'J1.1   /   BAT +','Lead2':'J1.2   /   GND','Lead3':'J1.3   /   NTC','RF3':'J3.2   /   4G LTE','RF4':'J4.2   /   2.4 GHz','RF5':'J5.2   /   GNSS'}
def flatwire(k):
    dest=wires[k]['to_mm']
    th=math.atan2(dest[0],dest[2])
    return [th*(51.54 if k=='RF3' else 51.485),dest[1]]
def checkwire():
    with (CASE/'Harness.csv').open('w',encoding='utf-8-sig',newline='') as file:
        o=csv.writer(file)
        o.writerow(['导线','板端','U mm','V mm','面','外径 mm','中心线 mm 非裁切长','最小弯曲半径 mm','板端直段 mm','终点X mm','终点Y mm','终点Z mm','目标局部系','局部 X 或 u 或弧长 mm','局部 Y 或 v mm','局部高度或半径 mm'])
        for key,a in wires.items():
            n=int(key[-1]);lead=key.startswith('Lead')
            u,v=att('J1' if lead else 'J'+str(n),n if lead else 2)
            b=bxyz(a['from_mm'])
            assert max(abs(b[0]-u),abs(b[1]-v))<.001
            z=a['to_mm']
            if lead:
                end=rotxyz(-right,*z)-[0,0,packZ]
                frame='Pack'
                assert max(abs(end-[-pw/2,-13.68+(n-1)*1.23,1.05]))<.0001
            elif key=='RF5':
                end=bxyz(z);frame='PCB'
            else:
                end=flatwire(key)+[math.hypot(z[0],z[2])]
                frame='LTE' if key=='RF3' else 'Radio24'
                x,y,w,h,r=fpc[frame]
                assert x<end[0]<x+w and y<end[1]<y+h
            o.writerow([key,names[key].split()[0],u,v,'B' if lead else 'T',a['od_mm'],a['length_mm'],a['Rmin_mm'],a['land_mm'],*z,frame,*[round(t,4) for t in end]])
def sheet(x,y,boxes,scale=1,board=False,battery=False,show=None):
    if board:rect(x,y-26*scale,31*scale,26*scale,None,1.75*scale,mid,.13)
    if battery:rect(x-pw/2*scale,y-ph/2*scale,pw*scale,ph*scale,None,.65*scale,mid,.13)
    for k,(a,b,w,h,r) in boxes.items():
        rect(x+a*scale,y-(b+h)*scale,w*scale,h*scale,None,r*scale,ink,.11)
        if show:show(k,x+(a+w/2)*scale,y-(b+h/2)*scale)
def table(x,y,widths,labels,rows,gap=7.3,sz=8.4):
    for i,row in enumerate([labels]+rows):
        yy=y+i*gap
        if not i or i%2==0:rect(x,yy,sum(widths),gap,pale if i else jade,.2)
        xx=x
        for j,val in enumerate(row):
            t(xx+2.5,yy+gap/2+1.07,str(val),sz,('#FFFFFF' if not i else ink),'B' if not i or not j else 'R',width=widths[j]-4.)
            xx+=widths[j]
def info(x,y,rows,limit=180,sz=8.7):
    for i,v in enumerate(rows):t(x,y+5.8*i,v,sz,mid,width=limit)
def printguide():
    doc=p.pdf(CASE/'Patterns.pdf','喵迹 A5  /  胶片、天线占位和线束基准')
    p.masthead('适配辅料     /     实际尺寸','定位胶与绝缘片','01    /    02')
    t(14,39,'A4 纵向，关闭自动缩放。先核准两向标尺，再按 DXF 试切。仅黑色小轮廓为切边。',9,mid)
    line(14,45,196,45)
    sections=[(14,'01   /   底面固定胶','PSA-014.dxf','0.14 mm'),(81,'02   /   电池承托','Foam-037.dxf','0.37 mm'),(143,'03   /   陶瓷下垫','Patch-015.dxf','0.15 mm')]
    for x,a,b,c in sections:
        t(x,55,a,10.5,jade,'B');t(x,62,b+'   ·   '+c,8.1,mid)
    sheet(23,99,psa,board=True)
    sheet(102,86,foam,battery=True)
    sheet(150,99,patch,board=True)
    t(23,105,'U →      V ↑',8,mid)
    t(102,105,'X →      Y ↑',8,mid,'R','c')
    t(150,105,'U →      V ↑',8,mid)
    t(14,116,'底面沿主板坐标透视，不翻面。左右和上下以坐标为准。电池局部原点在包底中心，陶瓷绝缘贴在 U1 的屏蔽面。',8.4,mid,width=181)
    allcuts=psa|foam|patch
    table(14,125,[36,21,21,21,21,21,41],['标记','左下 X','左下 Y','长 X','宽 Y','圆角','安装面'],[
        [k,*['%.2f'%v for v in vals],'PCB 底' if k.startswith('PSA') else '电池底' if k.startswith('Foam') else 'U1 顶'] for k,vals in allcuts.items()])
    info(14,209,['表中单位均为 mm。底面胶与两片泡棉的厚度均指装配后的厚度。切割与覆膜方向由加工方核实。',
        '平面定位依靠胶片和限位块。贴装前核对极性、SIM 插入路径、支撑面平整度和所有小元件的实际高度。',
        '泡棉只作托底，禁止靠压迫电池吸收装配误差。边缘塌陷、起皱或顶盖有压痕均需返工。'])
    tick(14,248,50);t(14,240,'水平校验   50 mm',8.5,mid,'B')
    tick(183,224,50,True);t(179,248,'垂直校验  50 mm',8.5,mid,'B','r')
    t(14,264,'PSA 1–6   /   6 片       Foam 1–2   /   2 片       GNSS_PSA   /   1 片',9,ink,'B')
    p.foot('只切非导电辅料。已按不同厚度分别出图。不含顶盖周圈胶和 FPC 自带背胶。')
    doc.showPage()
    p.masthead('天线与线束     /     实际尺寸','盖内天线和引线','02    /    02')
    t(14,39,'矩形是总外形上限。请勿按矩形自制天线，也不能裁剪现成天线。橙色点标示同轴末端投影。',9,terra)
    line(14,45,196,45)
    t(14,55,'01   /   曲面展开',10.5,jade,'B')
    x,y=44,80
    line(x-26,y,x+26,y,edge,.15,True);line(x,y-18,x,y+18,edge,.15,True)
    sheet(x,y,fpc)
    for k in ['RF3','RF4']:
        u,v=flatwire(k)
        rect(x+u-.45,y-v-.45,.9,.9,terra,.45)
    t(20,102,'弧长 →        Y ↑',8.2,mid)
    info(83,59,['J3   4G    36.80 × 8.20    R51.54     −0.802°','J4   2.4 G    8.20 × 16.20    R51.485      %.2f°'%meta['bt_deg'],
         '中面展开，0° 位于壳顶，正角朝电池。','两片分别预留 0.13、0.12 mm 非金属背胶。','J5 天线为 10 × 10 × 4.50 有源组件，贴 U1 上方。',
         '同轴长度按中心线，不含工艺余量。','FPC-outline.dxf 只供核对供应商图纸。'],111)
    line(14,110,196,110)
    t(14,120,'02   /   线束定位',10.5,jade,'B')
    table(14,126,[41,22,22,20,23,28,26],['板端与用途','线外径','线长','弯曲 R','终点 X','终点 Y','终点 Z'],
        [[names[k],'%.2f'%v['od_mm'],'%.3f'%v['length_mm'],'%.3f'%v['Rmin_mm'],*['%.3f'%q for q in v['to_mm']]] for k,v in wires.items()],7.65)
    info(14,190,['终点使用整机 XYZ 坐标。详细坐标与板端直段见 Harness.csv，完整路径见 Moon-fit.step。',
        '线径与曲率按模型核定，量产前要用供应商允许的静态半径、阻抗、额定电流和真实焊点尺寸复核。'])
    t(14,211,'03   /   三路馈线中心线长度对照',10.5,jade,'B')
    for i,k in enumerate(['RF3','RF4','RF5']):
        z=222+9.5*i
        t(14,z+1.1,names[k],8.5,mid)
        L=wires[k]['length_mm']
        line(54,z,54+L,z,ink,.81)
        for xx in (54,54+L):line(xx,z-1.8,xx,z+1.8,mid,.15)
        t(86,z+1.1,'%.3f mm'%L,8.5,mid)
    tick(136,239,50);t(136,226,'水平校验   50 mm',8.5,mid,'B')
    info(14,257,['先装无电验证件，检查同轴和过缝路径。若必须弯折、压紧或拉伸才能闭合，立即退回调整。',
        '禁止把带电主板作为比对纸样。三路馈线均在壳内，外壳无天线穿孔。'])
    p.foot('J1 线材和天线的实际下料长度均须在装配检具上签样后确定。')
    doc.showPage();doc.save()
if __name__=='__main__':
    for name,items in [('PSA-014',psa),('Foam-037',foam),('Patch-015',patch),('FPC-outline',fpc)]:dxf(name,items)
    checkwire()
    printguide()
    print('PASS 9 adhesives / 2 antenna envelopes / 6 conductors')
