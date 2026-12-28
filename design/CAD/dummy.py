"""无源试装量块。双板量块已并入胶垫和两支架。电池量块含绝缘片和胶条。"""
from make import *
def dryrun():
 trial=D/'trial';trial.mkdir(exist_ok=True)
 # 用单实体表达板间距离，在正面保留封闭的 USB 外壳，不可能插入真线。
 a=components(False)|antenna()|fixture()
 x=box(0,0,31.,26.,0,.8,1.75)
 u=box(0,0,31.,12.6,power,surf,1.05)
 # 简化不影响限界的小型贴片件，避免打印锐边和易脱落的端子。
 refs=['U1','J6','BZ1','C3','C7','C4','U2','Q1','Q2','D1','C1','C2','Frame','Block','GNSS','Backing']
 solids=[a[n][0] for n in a if n in refs or n.startswith(('RailBond','Film'))]
 # 模拟件把框内封闭空腔填实，避免密封粉末腔。
 solids.append(box(23.12,1.38,25.54,10.02,pcb,power,.40))
 socket=capsule(ux,face,face+6.5,center,8.78,3.0,1.49)
 gusset=box(ux-2.80,.30,ux+2.80,4.9,surf-.11,center,.30)
 # 连接处并为 1.0 mm 圆柱，保持中心线和距板高度，不作为任何接线依据。
 posts=[pin(p,q,.50,-.34,surf+.34) for p,q in links]
 card=x.fuse(u,socket,gusset,*solids,*posts).clean()
 result={'Stack':publish_stl('A8-Dummy-Stack',card,trial)}
 cap,cover=shells(True)
 for t,n in [(cell_nom,'Cell'),(limit,'Limit')]:
  b=battery(t)
  vol=b['Pack'][0].fuse(b['Guard'][0],b['PackBond0'][0],b['PackBond1'][0]).clean()
  group={'Stack':(card,''),'Cell':(vol,''),'Base':(cap,''),'Lid':(cover,'')}
  hits=interference(group)
  assert not hits,hits
  result[n]=publish_stl('A8-Dummy-'+n,vol,trial)
  result[n]['collisions']=hits
  # 厚度包含上盖粘胶 0.32 + 底部绝缘 0.12，不另外贴胶。
  assert abs(size(vol)[2]-t-.44)<1e-5
  # 电池靠后，因此与挡条的水平间隙不随电池的厚度改变。
  result[n]['frame_gap_mm']=round(a['Frame'][0].distance(vol),4)
  result[n]['buzzer_gap_mm']=round(a['BZ1'][0].distance(vol),4)
  assert abs(result[n]['frame_gap_mm']-.28)<1e-4
  assert abs(result[n]['buzzer_gap_mm']-(.31+limit-t))<1e-4
 emit(VALID/'Trial.json',result)
if __name__=='__main__':dryrun()
