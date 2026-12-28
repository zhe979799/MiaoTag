"""由两份贴片坐标和钻孔构建实物空间限界。"""
from spec import *
def usb(plug=False):
 x=ux;c=center
 items={}
 for i,dx in enumerate([-4.32,4.32]):
  for j,y in enumerate([1.42,5.22]):
   a=x+dx
   lug=box(a-.107,y-.40,a+.107,y+.40,surf-1.,surf,.075)
   fillet=box(a-.44,y-.72,a+.44,y+.72,power-.42,power,.407).cut(box(a-.125,y-.42,a+.125,y+.42,power-.3,power+.3,.08))
   items[f'Tab{i}{j}']=(lug,'#b6bcbc')
   items[f'Joint{i}{j}']=(fillet,'#a6b6b0')
 sh=capsule(x,face,face+6.50,c,8.78,3.00,1.49)
 cavity=capsule(x,face-.12,face+6.35,c,8.34,2.56,1.277)
 items['J201']=(sh.cut(cavity),'#b4c1c6')
 items['Tongue']=(capsule(x,0.,face+6.35,c,6.58,.61,.258),'#253538')
 for i,dx in enumerate([-2.75,-1.52,-.5,.5,1.52,2.75]):
  items[f'Pin{i}']=(box(x+dx-.16,face+6.50,x+dx+.16,face+7.,surf,surf+.19,.044),'#cea06a')
 if plug:
  items['Plug']=(capsule(x,face-16.,face-.09,c,13.60,7.60,3.32),'#d8e2de')
  # 独立插拔限界规。外层模拟插头金属外套，内层给舌片留槽。
  q=face-.09
  tip=capsule(x,q,face+6.03,c,8.20,2.38,1.182)
  liner=capsule(x,q-.16,face+6.25,c,7.58,1.76,.872)
  insert=capsule(x,q,face+6.01,c,7.58,1.76,.872)
  slot=capsule(x,q-.20,face+6.25,c,6.98,.94,.45)
  items['PlugMetal']=(tip.cut(liner),'#929e9e')
  items['PlugLiner']=(insert.cut(slot),'#5f6869')
  items['Strain']=(yrod(x,face-22,face-16,c,2.73),'#859797')
  items['Cable']=(yrod(x,face-42,face-22,c,1.64),'#d9dfdc')
 return items
def blank(b):
 t=0 if b==C else power
 a=box(0,0,31.,26. if b==C else 12.6,t,t+pcb,1.75 if b==C else 1.05)
 holes=[pin(x,y,.350,t-.1,t+pcb+.1) for x,y in links]
 if b==C:
  holes.extend([pin(12.29,26-11.14,.4,-.1,1.),pin(3.99,26-2.14,.50,-.1,1.)])
 else:
  holes.extend([box(x-.25,y-.60,x+.25,y+.60,t-.1,t+pcb+.1,.2499) for x in [ux-4.32,ux+4.32] for y in (1.42,5.22)])
 return a.cut(*holes).clean()
def components(plug=False):
 d={C:(blank(C),'#126065'),P:(blank(P),'#138376')}
 for r,(b,x,y,z,w,h,t) in parts.items():
  if r=='J201':continue
  clr={'U1':'#b9c6ca','U2':'#263238','J6':'#b8ab82','D1':'#324245','BZ1':'#243539','LED1':'#eb6a48'}.get(r,'#c9ad7c' if r.startswith('C') else '#3b5052')
  a=box(x-w/2,y-h/2,x+w/2,y+h/2,z,z+t,.045 if h<1 or w<1 else .13)
  d[r]=(a,clr)
 d.update(usb(plug))
 for i,(x,y) in enumerate(links,1):
  p=pin(x,y,.20,-.34,surf+.34)
  for j,z in enumerate([-.22,surf]):
   p=p.fuse(pin(x,y,.54,z,z+.22))
  d['Post'+str(i)]=(p.clean(),'#efb957' if i==1 else '#adb1b2')
 return d
def patch():
 a=box(*GN,surf+.17,surf+.17+4.50,.51)
 return corner(a,'>Z',.20)
def lte():
 x,X,Y,r=lte_left,lte_right,lte_back,lte_R
 z,Z=lte_z,lte_z+8.2
 l,h=x+r,X-r
 t=.16;arcY=Y-r
 land=(36.8-(h-l)-pi*r)/2
 assert land>0
 a=box(l,Y-t,h,Y+t,z,Z)
 for u,sg in [(l,-1),(h,1)]:
  limits=sorted([u,u+sg*(r+1.)])
  bend=pin(u,arcY,r+t,z,Z).cut(pin(u,arcY,r-t,z-.1,Z+.10)).intersect(box(limits[0],arcY,limits[1],Y+1,z-1,Z+1))
  tab=box(u+sg*r-t,arcY-land,u+sg*r+t,arcY,z,Z)
  a=a.fuse(bend,tab).clean()
 return a
def antenna():
 return {
  'GNSS':(patch(),'#d9c8a1'),
  'Backing':(box(3.77,1.30,13.53,11.06,surf,surf+.17,.54),'#c7c3a9'),
  'Radio24':(box(radio_x,radio_y,radio_x+.45,radio_y+16.20,radio_z,radio_z+8.2,.10),'#3db08e'),
  'LTE':(lte(),'#d59149')}
def battery(t=cell_nom):
 x=pack_c-cell_x/2;X=x+cell_x
 z=cell_top-t
 a=box(x,fy,X,fy+cell_y,z,cell_top,.66)
 c=fil(a,'%Line and (not |Z)',.48)
 sheet=box(x+.11,fy+.11,X-.11,fy+cell_y-.11,z-.12,z,.65)
 p={'Pack':(c,'#9eafbb'),'Guard':(sheet,'#c9ceb8')}
 for i,u in enumerate((6.88,22.34)):
  p['PackBond'+str(i)]=(box(u-2.2,15.40,u+2.2,28.56,cell_top,ceiling,.84),'#e3cd9e')
 return p
def report(a):
 for name,(s,c) in a.items():assert s.isValid() and len(s.Solids())==1,name
 print('items',len(a),'hits',interference(a))
if __name__=='__main__':
 a=components(True)|antenna()|battery(limit)
 print(pinpos(C,'J4',2),pinpos(C,'J3',2))
 report(a)
 q=[(a[p][0].distance(a[r][0]),p,r) for p,r in combinations(parts,2) if p!='J201' and r!='J201']
 print('min distance',sorted(q)[:6])
 print('U1',sorted(q for q in q if 'U1' in q)[:3])
