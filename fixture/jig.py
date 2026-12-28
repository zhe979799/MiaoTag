"""A5 主板烧录夹具。由单板 Pads.csv、CPL.csv 和 PCB 名义边界生成。
上针板用绝缘片材精钻。下托可打印，导柱孔后加工。用铜面基准定位，板边需加垫片微调。
"""
from pathlib import Path
import math,json,csv,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'case'))
import model as m,base
import ezdxf
import cadquery as cq
from base import box,pin
U,V=-8.5,-8.
thick=4.5
base_z=-6.8
floor=-3.25
seat=4.20
top=seat+thick
up=0.8
reach=4.30
dia=.60
guides=[(-4.4,2.20),(35.40,29.6)]
screws=[(-4.4,29.8),(35.40,-3.80)]
window=(7.2,4.2,25.5,21.8)
supports=[(.44,3.65,1.19,8.1),(2.68,18.15,4.46,21.00),(28.64,13.1,30.37,17.33),
          (17.86,.48,19.31,1.72),(18.91,22.71,20.92,24.28)]
bumpers=[(-1.95,4.,-.4,7.8),(-1.95,16.1,-.4,19.15),(16.32,-1.97,19.22,-.4),
         (31.4,10.12,33.,15.86),(20.04,26.4,23.7,27.95)]
nets=['BOOT','USB_5V','USB_DP','USB_DM','GND','VDD_EXT','DBG_TX','DBG_RX','RESET_N','PWRKEY']
def labels():
    source={r['Designator']:r for r in m.csvdata('Pads.csv') if r['Designator'].startswith('TP')}
    points={}
    for i,net in enumerate(nets,1):
        key='TP'+str(i)
        r=source[key]
        assert r['Net']==net and r['Layer']=='Top'
        points[key]=tuple(m.att(key))
    return points
def seat_blank(z,Z):return box(U,V,31-U,26-V,z,Z,3.)
def drill(z,Z):
    return [pin(x,y,1.65,z,Z) for x,y in screws]+[pin(x,y,1.53,z,Z) for x,y in guides]
def bridge(holes=True):
    cut=drill(seat-1,top+1)
    cut.append(box(*window,seat-1,top+1,1.5))
    if holes:
        for x,y in labels().values():cut.append(pin(x,y,dia/2,seat-1,top+1))
    return seat_blank(seat,top).cut(*cut).clean()
def tray():
    a=seat_blank(base_z,floor)
    blocks=[pin(x,y,3.22,floor-.15,seat) for x,y in (guides+screws)]
    blocks+=[box(*p,floor-.1,0,.185) for p in supports]
    blocks+=[box(*p,floor-.1,.48,.31) for p in bumpers]
    a=a.fuse(*blocks).clean()
    return a.cut(*drill(base_z-.1,seat+.1),
        box(1.91,22.01,11.17,35.,base_z-.2,0.,1.02)).clean()
def drilled_template():
    # 所有坐标保持和 PCB 一致，文件中仅有上板的闭合加工边界和圆孔。
    file=ezdxf.new('R2010',units=ezdxf.units.MM)
    space=file.modelspace()
    for k in ['CUT','TP','ALIGN','CLAMP']:file.layers.add(name=k,color=7)
    def rectangle(x,y,X,Y,r):
        q=math.sqrt(2)-1
        space.add_lwpolyline([(x+r,y,0),(X-r,y,q),(X,y+r,0),(X,Y-r,q),
             (X-r,Y,0),(x+r,Y,q),(x,Y-r,0),(x,y+r,q)],format='xyb',close=True,dxfattribs={'layer':'CUT'})
    rectangle(U,V,31-U,26-V,3.)
    rectangle(*window,1.5)
    for key,d,pts in [('TP',dia,labels().values()),('ALIGN',3.06,guides),('CLAMP',3.30,screws)]:
        for pt in pts:space.add_circle(pt,d/2,dxfattribs={'layer':key})
    file.set_modelspace_vport(height=55,center=(15.5,13.0))
    file.saveas(D/'Plate.dxf')
    with (D/'Pins.csv').open('w',encoding='utf-8-sig',newline='') as out:
        w=csv.writer(out)
        w.writerow(['位号','网络','板坐标 u','板坐标 v','上针板 X','上针板 Y','钻孔 mm','用途'])
        for i,(k,(x,y)) in enumerate(labels().items()):
            w.writerow([k,nets[i],x,y,round(x-U,4),round(y-V,4),dia,
                   '基本' if i<6 else '扩展调试'])
def probe(x,y,z):
    # 以采购验收包络代表弹针、针套和尾部。实际套管压入深度必须用高度规设定。
    tip=pin(x,y,.19,z,seat-.08)
    body=pin(x,y,.296,seat-.09,top+.86)
    rear=pin(x,y,.285,top+.83,11.9)
    return tip.fuse(body,rear).clean()
def parts(z):
    p={k:(q[0],q[1]) for k,q in m.components().items() if k!='GNSS' and k!='Pack'}
    board={'PCB':(m.pcb_blank() if z==.8 else box(0,0,31,26,0,z,1.75),'#135952')}
    for k,(u,v,w,h,t,bottom) in m.componentdata().items():
        if bottom>0:bottom=z
        board[k]=(box(u-w/2,v-h/2,u+w/2,v+h/2,bottom,bottom+t),p[k][1])
    data={**board,'Plate':(bridge(),'#CBDED7'),'Nest':(tray(),'#246158')}
    for i,(x,y) in enumerate(guides):data['Post'+str(i+1)]=(pin(x,y,1.50,base_z,base_z+18),'#B3B4AE')
    for k,(x,y) in labels().items():data[k]=(probe(x,y,z),'#D7A458')
    return data
def temporary(i,z):
    """夹具同轴样线，板坐标原点与成品相同。先跨过屏蔽焊盘再转弯。"""
    x,y=m.att('J'+str(i),'2')
    h=z+.47
    if i==3:
        path=[[(x,y,h),(x,y+1.46,h)],
              [(x,y+5.5,h),(32.,12.50,z+1.45),(36.5,12.50,z+1.45),(41.5,12.50,z+1.45)]]
    elif i==4:
        path=[[(x,y,h),(x,y+1.46,h)],
              [(x,y+5.46,h),(x,33.,z+1.50),(x,36.,z+1.50)]]
    elif i==5:
        path=[[(x,y,h),(x,y-1.46,h+.255*1.46)],
              [(x,y-5.06,h+.255*5.06),(-1.,14.15,z+1.88),(-5.,14.15,z+1.88),(-10.,14.15,z+1.88)]]
    else:
        raise KeyError(i)
    return m.conductor(path,.81)
def wired(z):
    """夹具台架用短线。NTC 线表示理线空间，测试电源不可模拟充电状态。"""
    data=parts(z)
    for n,col in enumerate(('#C65138','#2B3836','#D7A458'),1):
        x,y=m.att('J1',str(n))
        data['Lead'+str(n)]=(pin(x,y,.39,-10.,0.),col)
    for n,col in enumerate(('#DC8045','#5B9BCA','#F3ECDF'),3):
        data['Coax'+str(n)]=(temporary(n,z)[0],col)
    return data
def export_wired():
    base.D=D
    data=wired(.8)
    assert not m.interference(data)
    base.export_scene('Wired',data)
def release():
    base.D=D
    items=parts(.8)
    overlaps=m.interference(items)
    print('intersections',overlaps,flush=True)
    assert not overlaps,overlaps
    plate=items['Plate'][0]
    d=items['Nest'][0]
    for name,sh in [('Nest',d),('Plate',plate)]:
        assert sh.isValid() and len(sh.Solids())==1
        sh.exportStep(str(D/(name+'.step')))
    # 不将 0.6 mm 密孔交给普通打印机成型。打孔以 DXF 为准。
    base.publish_stl('Nest',d)
    base.export_scene('Jig',items)
    export_wired()
    drilled_template()
    print('PASS machining kit',len(items),'solids')
if __name__=='__main__':release()
