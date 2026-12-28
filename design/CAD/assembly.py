"""整机与公差核对用单独实体，每根跨板柱与线束保持可选。"""
from leads import *
from PIL import ImageColor
import hashlib
def solder(w):
 d={}
 for j in [1,2,3]:
  x,y=pinpos(P,'J1',j)
  pad=box(x-.65,y-.84,x+.65,y+.88,power-.345,power,.20)
  d[f'BatteryTin{j}']=(pad.cut(w[f'Lead{j}'][0]),'#c6cfcc')
 for j in [3,4,5]:
  s=w[f'RF{j}'][0];x,y=pinpos(C,f'J{j}',2);z=-.38
  # 锡量是包络，需按线材和实际剥皮尺寸调整。交接处为同轴中心线端点。
  metal=box(x-.34,y-.27,x+.34,y+.29,z,0,.13)
  d[f'CoreTin{j}']=(metal.cut(s),'#e5af72')
  x1,v=pinpos(C,f'J{j}',1)
  body=box(x-.83,v-.52,x+.83,v+.52,-.472 if j==5 else -.42,0,.21)
  d[f'ReturnTin{j}']=(body.cut(s),'#c6cfcc')
 return d
def bond():
 # LTE 直段背胶和辐射面厚度单独列出，2.4 GHz 的厚度则包含背胶。
 return {'LteBond':(box(3.12,lte_back+.16,28.33,B-wall,lte_z+.30,lte_z+7.90,.04),'#d4c79c')}
def model(t=cell_nom,plug=False,band=10,logo=True):
 w=make_leads()
 return stack(t,plug,logo,band)|w|solder(w)|bond()
def build(objs,tag='MiaoTagA8'):
 assembly=cq.Assembly(name=tag)
 for name,(shape,c) in objs.items():
  rgb=[(i/255.0) for i in ImageColor.getrgb(c)]
  assembly.add(shape,name=name,color=cq.Color(*rgb))
 return assembly
if __name__=='__main__':
 a=model(limit,True,12,False)
 print('count',len(a),flush=True)
 report(a)
 p=check_leads(a,{k:a[k] for k in strands()})
 print('hits',[(k,j,i) for k,v in p.items() for _,j,i in v if i>0],flush=True)
