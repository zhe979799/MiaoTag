"""三弧面无电样检具。只检查局部圆弧，不能当三种完整项圈使用。单位 mm。"""
from model import *
H0=27.60
P0=21.60
depth0=40.0
wall0=1.85
arcs={240:0.,260:120.,220:-120.}
def r(n):return n/(2*pi)
def crest(n):return P0+r(n)-math.sqrt(r(n)**2-H0**2)
def rot(a,x,y):
    u=radians(a)
    return (x*cos(u)+y*sin(u),y*cos(u)-x*sin(u))
def face():
    w=cq.Workplane('XY').moveTo(-H0,P0)
    for n,a in arcs.items():
        if a:w=w.lineTo(*rot(a,-H0,P0))
        w=w.threePointArc(rot(a,0,crest(n)),rot(a,H0,P0))
    prism=w.close().extrude(depth0).edges('|Z').fillet(6.0)
    inner=prism.faces('<Z').wires().toPending().offset2D(-wall0).val()
    center=inner.Center()
    assert inner.isValid() and abs(center.z)<1.e-5,center
    hole=cq.Solid.extrudeLinear(inner,[],V(0,0,depth0+2.)).translate((0,0,-1))
    result=prism.val().cut(hole).clean()
    assert 12800.<result.Volume()<19000.,result.Volume()
    return result

def spin(obj,a):return obj.rotate(origin,(0,0,1),-a)
def legend(n):
    # 数字从打印底面读取。四周通空，接触面无刻线或凸台。
    high=crest(n)
    y=high-5.65
    rim=pin(0.,crest(n)-r(n),r(n)-.76,-1.,3.)
    tab=box(-8.3,y-3.62,8.3,high-1.31,0,2.15,1.52).intersect(rim)
    grooves=[box(-.37,high-2.44,.37,high-.42,-.1,.58)]
    for i,d in enumerate(str(n)):
        x=-(i-1)*4.33
        for code,seg in enumerate(((-1.44,1.93,1.44,2.60),(-1.46,0,-.81,2.4),
            (-1.46,-2.4,-.81,0),(-1.44,-2.60,1.44,-1.93),
            (.81,-2.4,1.46,0),(.81,0,1.46,2.4),(-1.42,-.32,1.42,.32))):
            if str(code) not in {'2':'01643','4':'5612','6':'056423','0':'012345'}[d]:continue
            l,b,h,t=seg
            grooves.append(box(x+l,y+b,x+h,y+t,-.1,.58))
    return tab,grooves
def build():
    result=face()
    for n,a in arcs.items():
        tab,holes=legend(n)
        result=result.fuse(spin(tab,a))
        for hole in holes:result=result.cut(spin(hole,a))
        result=result.clean()
    assert result.isValid() and len(result.Solids())==1
    return result

def place(obj,n):
    # 数字一侧朝 +Y，弧面位于 +Z。装配采用参考圆最高点不动的同一坐标系。
    return spin(obj,-arcs[n]).rotate(origin,(1,0,0),90).translate((0.,depth0/2,neck-crest(n)))

if __name__=='__main__':
    shape=build()
    info=publish_stl('Arc-stand',shape)
    print('crest and r',[(n,round(crest(n),4),round(r(n),4)) for n in arcs])
    trial=cq.importers.importStep(str(CASE/'Trial.step')).val()
    export_scene('Try',{'Trial':(trial,'#A2D0B9'),'Grip':(keep(),'#04604E'),'Belt':(band(),'#58968A'),
                        'Stand':(place(shape,240),'#DDA764')})
