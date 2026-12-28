"""A6 Moon C. Local PCB normal is Z, front of port is +Y. Unit: millimetre."""
from dims import *
import sys,os
import model as m
from base import cq,box,fil,pin,size,V,hit,interference,possible
from PIL import ImageColor
m.joint=49.86
# Face the mark towards the connector edge of the housing.
from base import motif as original_motif
m.motif=lambda r:[s.rotate((0,0,0),(0,0,1),180) for s in original_motif(r)]
from functools import lru_cache
from time import monotonic
out=A6/'case'
def mount(s): return m.turn(s.translate((0,0,plane)),m.left)
def capsule(x,y1,y2,z,w,t,r):
 a=box(x-w*.5,y1,x+w*.5,y2,z-t*.5,z+t*.5)
 return fil(a,'|Y',r)
def yrod(x,y1,y2,z,r):return cq.Solid.makeCylinder(r,y2-y1,V(x,y1,z),V(0,1,0))
def port(plug=True):
 C=T+1.50
 # Six contacts and four anchoring lugs. CAD is a mating / space envelope.
 b=box(X-6.50,B,X+6.50,P,Z,T,.58)
 items={}
 for i,side in enumerate([-1,1]):
  x=X+side*4.32
  for j,travel in enumerate([2.60,6.40]):
   y=F-travel
   b=b.cut(box(x-.25,y-.6,x+.25,y+.6,Z-.2,T+.2,.249))
   items['ShellLeg%d%d'%(i,j)]=(box(x-.107,y-.40,x+.107,y+.40,T-1.0,T,.077),'#b6bcbc')
   items['Solder%d%d'%(i,j)]=(box(x-.44,y-.72,x+.44,y+.72,Z-.42,Z,.4).cut(box(x-.125,y-.42,x+.125,y+.42,Z-.3,Z+.3,.08)),'#a6b6b0')
  items['Rd%d'%i]=(box(X+side*1.01-.54,P-8.9,X+side*1.01+.54,P-8.3,T,T+.51,.07),'#363c3c')
  items['ESD%d'%i]=(box(X+side*.91-.55,P-7.45,X+side*.91+.55,P-6.79,T,T+.6,.05),'#2d4146')
  items['Link%d'%i]=(box(X+side*5.01-.86,P-8.82,X+side*5.01+.86,P-7.02,T,T+.03,.07),'#e7b774')
 items['ESD2']=(box(X+3.01-.55,P-7.45,X+3.01+.55,P-6.79,T,T+.6,.05),'#334346')
 items['USB-PCB']=(b.clean(),'#17796b')
 wall=capsule(X,F-6.50,F,C,8.78,3.00,1.493)
 cavity=capsule(X,F-6.35,F+.12,C,8.34,2.56,1.277)
 items['USB-C']=(wall.cut(cavity),'#b4c1c6')
 items['Tongue']=(capsule(X,F-6.35,F-1.18,C,6.58,.61,.258),'#28363e')
 for i,dx in enumerate([-2.75,-1.52,-.5,.5,1.52,2.75]):
  items[f'Pin{i}']=(box(X+dx-.16,F-7.0,X+dx+.16,F-6.50,T,T+.19,.044),'#cea06a')
 if plug:
  # Non-normative cable gauge. Envelope only, no electrical qualification.
  items['CableHead']=(capsule(X,F+.09,F+16.,C,13.6,7.6,3.32),'#e6e7da')
  items['CableNeck']=(yrod(X,F+16,F+22,C,2.73),'#b8c4bd')
  items['USB-Lead']=(yrod(X,F+22,F+47,C,1.64),'#e2e6dd')
  g=capsule(X,F-6.20,F+.09,C,8.18,2.36,1.179)
  bore=capsule(X,F-6.35,F+.08,C,7.56,1.78,.88)
  items['PlugMetal']=(g.cut(bore),'#a7b2b8')
 return items
def opening(space=.305):
 return capsule(X,F-2.5,F+2.,T+1.5,8.78+space*2,3.+space*2,1.499+space)
def shell():
 b=m.skin().intersect(m.ring(m.joint-m.seam/2)).clean()
 b=b.fuse(*(m.catch(*a)for a in m.lugs)).fuse(*m.standoffs())
 relief=box(X-7.07,P-.80,X+7.07,P+.385,Z-.30,T+.20,.26)
 return b.cut(mount(relief),mount(opening())).clean()
def cover():
 a=m.crown()
 c=opening()
 # Rear feet, bonding rails and the front pocket carry the cable insertion load.
 endstop=[];glue={}
 for n in [-1,1]:
  xc=X+n*5.68
  land=box(xc-.56,9.75,xc+.56,15.18,T+.14,10.,.22)
  endstop.append(mount(land).intersect(m.raw(.43)))
  glue['BondUSB%d'%n]=(mount(box(xc-.49,9.83,xc+.49,15.10,T,T+.14,.16)),'#cadaca')
  a0=X+n*5.85
  if n<0:stop=box(a0-.57,B-.96,a0+.33,B-.38,Z+.10,9.3,.22)
  else:stop=box(a0-.36,B-.96,a0+.49,B-.38,Z+.10,9.3,.22)
  endstop.append(mount(stop).intersect(m.raw(.44)))


 a=a.fuse(*endstop).cut(mount(c)).clean()
 assert a.isValid() and len(a.Solids())==1,(a.isValid(),len(a.Solids()))
 return a,glue
def cable_data(path='r7.json'):
 a=m.paths()
 adj=json.loads((D/path).read_text())
 for k,points in adj.items():a[k]=[np.round(absolute(g),9).tolist() for g in points]
 return a
def shapes(path='r7.json',all_parts=True):
 arr={**m.components(),**m.antennas(),**m.adhesives()}
 info={}
 for k,v in cable_data(path).items():
  if not all_parts and k not in ['In5','InG','RF5']:continue
  d=.81 if k.startswith('RF') else .42 if k.startswith('In') else .72
  s,meta=m.conductor(v,d)
  info[k]=meta
  clr={'Lead1':'#bc5b53','Lead2':'#394043','Lead3':'#e5b74d','In5':'#c45047','InG':'#2b3739'}
  arr[k]=(s,clr.get(k,'#343f44'))
 arr.update({k:(mount(v),t) for k,(v,t) in port().items()})
 arr['Cap']=(None,'#f3ecda')
 cap,g=cover()
 arr['Cap']=(cap,'#f3ecda')
 arr.update(g)
 arr['Spacer']=(mount(box(X-2.92,6.66,X+2.92,10.78,3.30,Z,.55)),'#cfdfd5')
 arr['Shell']=(shell(),'#185952')
 arr['Grip']=(m.keep(),'#64998c')
 arr['Belt']=(m.band(),'#31796c')
 return arr,info
def main():
 import json
 start=monotonic()
 path=sys.argv[1] if len(sys.argv)>1 else 'r7.json'
 full,wiredata=shapes(path)
 print('geometry seconds',int(monotonic()-start),len(full),flush=True)
 for k,(a,c) in full.items():
  assert a.isValid() and len(a.Solids())==1 and a.Volume()>0,k
 sels={*port(),'In5','InG','RF5','Cap','Shell','BondUSB-1','BondUSB1','Spacer'}
 hits=interference(full,sels)
 print('interference',hits,flush=True)
 for k in ['USB-PCB','USB-C','In5','InG','RF5','CableHead','PlugMetal','Solder00','Solder10','Solder01','Solder11']:
  b=full[k][0]
  near=sorted((round(b.distance(full[z][0]),4),z) for z in ['U1','PCB','GNSS','In5','InG','RF5','Lead1','Lead2','Lead3','Cap','Shell','Pack','USB-C','USB-PCB','LTE','Radio24','Tongue','ESD1','ESD2','Pin0'] if k!=z)
  print(k,near[:6],flush=True)
 print('volumes',[(q,round(full[q][0].Volume(),3)) for q in ['Cap','Shell','USB-PCB']])
if __name__=='__main__':main()
