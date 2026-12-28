"""两件 PA12 壳。全长穿带孔与下壳一体成形。支架和 USB-C 后挡独立于连接铜线。"""
from electronics import *
@lru_cache(maxsize=2)
def envelope(d=0.):
 a=box(L+d,F+d,R-d,B-d,base+d,top-d,rim-d)
 return corner(corner(a,'<Z',1.70-d),'>Z',2.43-d)
def mouth():
 return capsule(ux,F-2,1.05,center,9.52,3.76,1.87)
def bridge(x):
 # 穿带方向 X。贯穿净高按最窄截面。宽度方向的入口导圆。
 a=box(x-1.70,mid-8.63,x+1.70,mid+8.63,foot,base+.40,.92)
 a=corner(a,'<Z',.70)
 d=box(x-2.60,mid-strap_w/2,x+2.60,mid+strap_w/2,foot+.93,base+.12)
 d=fil(d,'|X',.51)
 a=a.cut(d).clean()
 edges=[e for e in a.Edges() if e.geomType()=='LINE' and abs(e.Center().z-(foot+.93))<1e-4 and e.Length()>7]
 return bead(a,edges,.31)
# 下壳支撑位置。安装后用绝缘胶膜固定于无贴装件区域。
lands=[(14.63,.20,24.08,1.05),(5.70,25.02,20.62,25.84),(1.89,13.79,3.37,17.26),(28.01,13.56,29.85,17.40)]
# 上下板之间的承力支架，内侧薄胶膜 0.16 mm × 2。
spacer_bottom=pcb+.16
spacer_top=power-.16
def bridge_mounts():
 # PCB 右侧为 Type-C 的主要机械承力处，靠左为辅助限位。
 return [(22.35,.44,26.29,12.25),(28.40,.44,30.47,12.25)]
def spacer():
 a,b=[box(*r,spacer_bottom,spacer_top,.47) for r in bridge_mounts()]
 tie=box(22.35,10.48,30.47,13.30,spacer_bottom,spacer_top,.47)
 stop=box(22.35,12.74,30.47,13.30,spacer_top-.41,surf+.19,.23)
 return a.fuse(b,tie,stop).cut(box(23.21,1.45,25.43,9.88,spacer_bottom-.1,spacer_top+.1,.73)).clean()
def fixture():
 d={'Frame':(spacer(),'#b3c4b2')}
 for i,(x,y,X,Y) in enumerate(bridge_mounts()):
  for j,z in enumerate([pcb,spacer_top]):
   d[f'Film{i}{j}']=(box(x+.10,y+.10,X-.10,Y-.10,z,z+.16,.30),'#cfc5a3')
 # 第二块小垫柱避开电源器件和同轴。
 q=(.41,5.98,1.78,8.34)
 d['Block']=(box(*q,spacer_bottom,spacer_top,.30),'#b3c4b2')
 for j,z in enumerate([pcb,spacer_top]):
  d[f'Film2{j}']=(box(.50,6.04,1.71,8.25,z,z+.16,.22),'#cfc5a3')
 for j,(x,y,X,Y) in enumerate(lands):
  d['RailBond'+str(j)]=(box(x+.06,y+.06,X-.06,Y-.06,-.16,0,.17),'#b9c7ae')
 return d
@lru_cache(maxsize=2)
def shells(logo=True):
 b=envelope().cut(envelope(wall)).cut(mouth()).clean()
 cap=b.intersect(opbox(joint+.055,top+1.)).clean()
 baseplate=b.intersect(opbox(foot-1,joint-.055)).clean()
 if logo:
  marks=[s.intersect(opbox(top-.12,top+.1)) for s in motif(top)]
  cap=cap.cut(*marks).clean()
 ar=[box(*r,floor-.18,-.16,.26) for r in lands]
 # 背向和左右止口，与板边留出装配间隙
 stops=[box(6.0,26.22,10.35,27.18,floor-.22,.76,.33),
  box(16.48,26.22,20.37,27.18,floor-.22,.76,.33),
  box(-1.29,18.57,-.25,22.85,floor-.20,.80,.32),
  box(31.25,22.11,32.76,24.35,floor-.19,.80,.32)]
 # 上盖定位舌，外侧与盖内壁间隙 .18，试装合格后沿接缝胶合。
 k=joint-.88
 tabs=[]
 for x,y,X,Y,side in [(5.70,F+wall+0.18,9.34,.69,0),(12.41,F+wall+.18,16.12,.69,0),
                         (L+wall+.18,19.23,-.22,23.03,1),(31.68,22.40,R-wall-.18,26.12,2)]:
  tongue=box(x,y,X,Y,k,joint+1.12,.22)
  tongue=corner(tongue,'>Z',.21)
  foot0=box(x-(.35 if side==1 else 0),y-(.35 if side==0 else 0),X+(.35 if side==2 else 0),Y,k-.02,joint-.068,.22)
  lug=tongue.fuse(foot0).clean()
  # 充电端两片随盖向下装，避免板边在下落时卡住。
  if side==0:cap=cap.fuse(lug.mirror('XY',(0,0,joint))).clean()
  else:tabs.append(lug)
 baseplate=baseplate.fuse(*ar,*stops,*tabs,bridge(cx-3.2),bridge(cx+3.2)).clean()
 return baseplate,cap
def belt(w=10.,th=1.,g=.11,inner=240.,span=46.):
 r=inner/(2*pi);o=base-g-r-th
 strip=yrod(cx,mid-w/2,mid+w/2,o,r+th).cut(yrod(cx,mid-w,mid+w,o,r))
 return strip.intersect(box(cx-span/2,0.,cx+span/2,33.,foot-14,base+.1)).clean()
def case(logo=True,band=10):
 baseplate,cap=shells(logo)
 d={'Base':(baseplate,'#514566'),'Lid':(cap,'#f1decd')}
 if band:d['Belt']=(belt(band),'#ac7452')
 return d
def stack(t=cell_nom,plug=False,logo=True,band=10):
 return case(logo,band)|fixture()|components(plug)|antenna()|battery(t)
if __name__=='__main__':
 from time import perf_counter
 t=perf_counter()
 a=stack(limit,True)
 print('size',size(a['Base'][0]),size(a['Lid'][0]), 'body',size(envelope()), 'all',top-foot, flush=True)
 print('case volume',[(k,round(a[k][0].Volume()/1000,2)) for k in ['Base','Lid','Frame','Block']],flush=True)
 report(a)
 for n in ['Belt','Plug','J201','LTE','Radio24','Pack','Guard','Post1','Post2','J6','U1','BZ1','GNSS','Frame','Block','Power','Core']:
  print(n,'base/lid',*[round(a[n][0].distance(a[k][0]),4) for k in ('Base','Lid')])
 print('time',perf_counter()-t)
