"""喵迹 A7。单位 mm。X 沿带，Y 从充电边向后，Z 从猫颈向外。"""
from base import *
import numpy as np
from math import sqrt,pi,sin,cos,hypot
C='Core';P='Power'
pads={c:getpad(c) for c in (C,P)}
def pinpos(b,ref,i):
 x,y=pads[b][ref,str(i)]
 return (x,26-y) if b==C else (x,y)
# L1 核心板朝颈，L1 电源板朝外。CAD 保留板间的标称设计尺寸，不随 EDA 的 0.1 mil 导出误差移动。
pcb=.80
power=4.92
surf=power+pcb
center=surf+1.50
joint=center
ux=22.95
face=-1.18
px=2.58
links=[(px,11.),(px,9.40)]
for j,(x,y) in enumerate(links,1):
 assert max(math.dist(pinpos(b,r,j),(x,y)) for b,r in ((C,'J7'),(P,'J8')))<.003
# 外壁、内壁、包络
wall=.86
L=-1.99;R=33.48;F=-1.12;B=33.14;rim=3.48
base=-3.72;top=12.70
floor=base+wall;ceiling=top-wall
strap_h=1.68
strap_w=13.20
foot=base-strap_h-.93
mid=16.01
fy=13.58
cell_x=29.14;cell_y=17.8;cell_nom=7.72;limit=8.22
pack_c=15.5
cell_top=11.52
GN=(3.65,1.18,13.65,11.18)
# LTE 位于后壁。2.4 GHz 贴在右壁。天线尺寸为带背胶的采购限界，不是辐射图案。
lte_R=2.70;lte_left=-.25;lte_right=31.70;lte_back=32.03;lte_z=-1.63
radio_x=32.17;radio_y=4.75;radio_z=-1.63
# SMT 外接包络 (X, Y, Z)，含焊料高度余量。未指定的 0402 按统一包络。
DIM={'U1':(22.4,22.4,2.50),'J6':(10.50,12.55,1.50),'U2':(6.10,5.00,1.85),'D1':(5.3,2.85,2.15),
     'Q2':(2.70,3.10,1.25),'Q1':(2.70,3.10,1.25),'BZ1':(9.50,9.20,2.10),'LED1':(1.65,.85,.90),'C4':(1.7,.95,.90),
     'C1':(2.15,1.35,1.45),'C2':(2.15,1.35,1.45),'C3':(3.40,1.80,1.90),'C7':(3.40,1.80,1.90),
     'D2':(1.74,.91,.80),'L1':(1.14,.65,.68),'J201':(8.78,6.50,3.00)}
def compdata():
 d={}
 for b in [C,P]:
  for row in csvdata(b,'CPL.csv'):
   ref=row['Designator'];x,y=(float(row['Mid '+ax].replace('mm','')) for ax in 'XY')
   if b==C:y=26.-y
   w,h,t=DIM.get(ref,(1.22,.75,.66) if ref.startswith('D') else (1.12,.64,.65))
   if int(float(row['Rotation']))%180:w,h=h,w
   above=(row['Layer']=='Top')==(b==P)
   z=(0. if b==C else power)+(pcb if above else -t)
   d[ref]=(b,x,y,z,w,h,t)
 assert len(d)==53
 return d
parts=compdata()
def capsule(x,y,Y,z,w,t,r):
 return fil(box(x-w/2,y,x+w/2,Y,z-t/2,z+t/2),'|Y',r)
def yrod(x,y1,y2,z,r):
 return cq.Solid.makeCylinder(r,y2-y1,V(x,y1,z),V(0,1,0))
def opbox(z,Z):return box(L-4,F-5,R+4,B+5,z,Z)
def corner(a,e,r):
 return cq.Workplane(obj=a).faces(e).edges().fillet(r).val()
def shell_z(v):return v.BoundingBox().zmin,v.BoundingBox().zmax
def pads_csv(f):
 rows=[['board','ref','X_mm','Y_mm','Z_bottom_mm','W_mm','L_mm','H_mm']]
 rows.extend([[b,r,*map(lambda n:round(n,4),(x,y,z,w,h,t))] for r,(b,x,y,z,w,h,t) in parts.items()])
 with open(f,'w',encoding='utf-8-sig',newline='')as h:csv.writer(h).writerows(rows)
