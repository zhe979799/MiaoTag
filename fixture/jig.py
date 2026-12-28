"""A7 核心板烧录夹具。由单板 Pads.csv、CPL.csv 和 PCB 名义边界生成。
上针板用绝缘片材精钻。下托可打印，导柱孔后加工。用铜面基准定位，板边需加垫片微调。
"""
from pathlib import Path
import math,json,csv,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'design/CAD'))
import assembly as m,base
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
    source={r['Designator']:r for r in m.csvdata('Core','Pads.csv') if r['Designator'].startswith('TP')}
    points={}
    for i,net in enumerate(nets,1):
        key='TP'+str(i)
        r=source[key]
        assert r['Net']==net and r['Layer']=='Top'
        points[key]=m.pads['Core'][key,'1']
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
        box(-9.,13.88,3.85,17.72,base_z-.2,0.,.79)).clean()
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
def parts(z,wires=False):
    # 夹具坐标系为核心板顶视，和将其翻面放入整机的坐标不同。
    comp=m.components()
    def face(s):return s.rotate((0,0,0),(1,0,0),180).translate((0,26,z))
    raw=box(0,0,31,26,0,z,1.75)
    holes=[pin(*m.pads[m.C]['J7',k],.350,-.1,z+.1) for k in ['1','2']]
    b={'Core':(face(comp[m.C][0]) if z==.8 else raw.cut(*holes),'#135952')}
    for k,(board,x,y,h,w,l,t) in m.parts.items():
        if board!=m.C:continue
        item,c=comp[k]
        b[k]=(face(item).translate((0,0,.8-z if h>=.8 else 0.)),c)
    data={**b,'Plate':(bridge(),'#CBDED7'),'Nest':(tray(),'#246158')}
    for i,(x,y) in enumerate(guides):data['Guide'+str(i+1)]=(pin(x,y,1.50,base_z,base_z+18),'#B3B4AE')
    for k,(x,y) in labels().items():
        if not wires or int(k[2:])<=6:data[k]=(probe(x,y,z),'#D7A458')
    if wires:
        for i in [3,4,5]:
            x,y=m.pads['Core']['J'+str(i),'2']
            a=m.Strand('RF'+str(i),[x,y,z+.51],'#a55938')
            a.vec=-m.YX
            if i==3:a.line(15.)
            elif i==4:a.line(1.64).turn(m.XZ,4.15,math.pi/2).line(11.)
            else:
                a.line(1.70).shift([x,y-5.84,z+1.53]).turn(-m.XZ,4.15,math.pi/2).line(10.)
            assert min(a.bends,default=5.)>=4.1
            data[a.name]=(a.geom(),a.color)
        for i in (1,2):
            x,y=m.pads['Core']['J7',str(i)]
            stem=pin(x,y,.20,-.79,z+.34)
            sleeve=pin(x,y,.425,-13,-.74)
            data[f'Test{i}']=(stem.fuse(sleeve).clean(),'#c45236' if i==1 else '#52605B')
    return data
def checks():
    distances=[]
    for z in [.70,.80,.90]:
        for wired in [False,True]:
            items=parts(z,wired)
            conflicts=base.interference(items)
            print('check',z,wired,len(items),conflicts,flush=True)
            assert not conflicts
            stroke=reach-seat+z
            assert .79999<=stroke<=1.0001
            if z==.80 and wired:
                a=m.build(items,'A7Fixture')
                a.export(str(D/'Jig-fit.step'))
                back=cq.Assembly.load(str(D/'Jig-fit.step'))
                assert len(back.toCompound().Solids())==len(items)
            distances.append(dict(thickness=z,wired=wired,compression=round(stroke,3),collisions=conflicts))
    return distances
def release():
    a=checks()
    b=tray();cap=bridge()
    assert cap.isValid() and len(cap.Solids())==1
    cap.exportStep(str(D/'Plate.step'))
    nest=base.publish_stl('Nest',b,D)
    drilled_template()
    doc=ezdxf.readfile(D/'Plate.dxf')
    assert doc.units==ezdxf.units.MM and not doc.audit().errors
    holes=[e for e in doc.modelspace() if e.dxftype()=='CIRCLE' and e.dxf.layer=='TP']
    assert len(holes)==10
    for h,(x,y) in zip(holes,labels().values(),strict=True):
        assert math.dist((x,y),(h.dxf.center.x,h.dxf.center.y))<.001 and abs(h.dxf.radius-.30)<.0001
    pitch=min(math.dist(p,q) for p,q in m.combinations(labels().values(),2))
    assert pitch>1.09
    result=dict(nest=nest,checks=a,min_pitch_mm=round(pitch,4),min_web_mm=round(pitch-dia,4))
    (D.parent/'validation/Jig.json').write_text(json.dumps(result,indent=2)+'\n')
    print('PASS guide plate, support heights and holes')
if __name__=='__main__':release()
