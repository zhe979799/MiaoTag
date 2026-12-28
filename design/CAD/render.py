"""Blender 后台渲染。三角网格来自 STEP 回读，板面贴图来自 Gerber。"""
from pathlib import Path
import bpy,bmesh,sys,os,json,gzip,base64,numpy as np,math
from mathutils import Vector,Matrix,Euler
sys.path.insert(0,str(Path(__file__).resolve().parent))
import studio as s
from studio import mat,make,aim,camera,setup_lights,sc,peach,graphite,flax,porcelain,ink,soft,sea
src=json.loads((s.D/'mesh.json').read_text())
buf=gzip.decompress(base64.b64decode(src['bin']))
scene=s.scene
target=s.target
fast=s.fast
sc.cycles.samples=4 if fast else 17
sc.render.resolution_percentage=43 if fast else 100
slate=mat('LPI',(.016,.145,.136),.44)
pine=mat('Basin',(.019,.148,.128),.41,(9,.22,.033))
gold=mat('Contacts',(.87,.49,.079),.32)
foil=mat('Shield',(.62,.68,.665),.31,(15,.17,.027))
tin=mat('Solder',(.452,.488,.478),.38)
wrap=mat('Cell overwrap',(.805,.49,.12),.54,(8,.1,.016))
patch=mat('Ceramic',(.946,.831,.576),.45)
bronze=mat('Copper',(.639,.228,.052),.42)
blue=mat('BT band',(.034,.247,.352),.45)
gray=mat('Lettering',(.062,.111,.11))
wire=mat('TPE',(.93,.934,.884),.56,(7,.3,.03))
dark=mat('Dark in port',(.058,.066,.072),.42)
rust=mat('Brass',(.41,.083,.027),.42)
smoke=mat('Pine',(.024,.087,.084),.46,(10,.22,.03))
white=mat('Seat',(.765,.789,.765),.74,(4,.2,.058))
mist=mat('Moonlight',(.677,.80,.676),.43,(9,.15,.032))
for material,metallic in ((gold,.69),(tin,.86),(foil,.60),(bronze,.43)):
    material.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=metallic
plug={'Plug','Cable','Strain','PlugMetal','PlugLiner'}
cap=mat('Warm glaze',(.875,.78,.597),.40,(10,.27,.028))
inside=mat('Mint enamel',(.49,.685,.581),.42,(7,.23,.035))
amber=mat('Amber',(.62,.149,.05),.49)
band=mat('Soft nylon',(.37,.153,.065),.61,(9,.53,.16))
mapcols={'Core':slate,'Power':slate,'Base':pine,'Lid':cap,'PlugMetal':tin,'PlugLiner':dark,'U1':foil,'GNSS':patch,'J6':gold,'Pack':wrap,'Guard':tin,'LTE':bronze,'Radio24':blue,'Lead1':peach,'Lead2':graphite,'Lead3':flax,'J201':tin,'Tongue':dark,'Cable':wire,'Plug':wire,'Strain':white,'Belt':band,'LED1':amber,'Frame':inside,'Block':inside,'Post1':gold,'Post2':tin,'RF3':flax,'RF4':soft,'RF5':gray}
from csv import DictReader
dev={}
for tag in ['Core','Power']:
 with open(s.D.parent/'hardware'/tag/'CPL.csv',encoding='utf-8-sig') as fh:
  for row in DictReader(fh):dev[row['Designator']]=tag
def texture(ob,nm):
 # Board origin (0,0) is lower left, bottom Gerber is horizontally mirrored for inspection.
 # Both boards are turned outward, so the maps on Core have y reflected in world space.
 b=ob.data; h=26. if nm=='Core' else 12.60
 uv=b.uv_layers.new(name='CAM')
 for side in ('top','bottom'):
  coat=mat(nm+side,(.01,.1,.12),.54)
  nt=coat.node_tree
  surf=nt.nodes.get('Principled BSDF')
  pic=nt.nodes.new('ShaderNodeTexImage')
  pic.image=bpy.data.images.load(str(s.D.parent/'hardware'/nm/('PCB-'+side+'.png')))
  pic.interpolation='Linear'
  nt.links.new(pic.outputs['Color'],surf.inputs['Base Color'])
  b.materials.append(coat)
 for f in b.polygons:
  if abs(f.normal.z)<.92:continue
  a,bottom=(1,False) if ((f.normal.z>0)==(nm=='Power')) else (2,True)
  f.material_index=a;f.use_smooth=False
  for loop in f.loop_indices:
   v=b.vertices[b.loops[loop].vertex_index].co
   u=(v.x+15.745)/31.;t=(v.y+16.01)/h
   uv.data[loop].uv=(1-u if bottom else u,1-t if nm=='Core' else t)
def add(n,dz=0.,alt=False):
 c,off,m=src['parts'][n]
 a=np.frombuffer(buf,dtype='<i2',offset=off,count=m//2).reshape(-1,6)
 v=a[:,:3].astype(float)/480.-np.array([15.745,16.01,0.])
 target_material=mapcols.get(n,gold if n.startswith(('Pin','CoreTin')) else tin if n.startswith(('ReturnTin','BatteryTin','Tab','Joint')) else flax if n.startswith(('C','Film','Rail','Backing','PackBond')) else graphite)
 if alt and n=='Lid':target_material=cap
 if alt and n=='Base':target_material=pine
 ob=make(n,v.tolist(),np.arange(len(v)).reshape(-1,3).tolist(),target_material)
 bm=bmesh.new();bm.from_mesh(ob.data)
 bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0026)
 for f in bm.faces:f.smooth=True
 bm.normal_update()
 for e in bm.edges:
  if e.is_manifold and e.calc_face_angle(0.)>.6:e.smooth=False
 bm.to_mesh(ob.data);bm.free()
 if n in ('Base','Lid','Frame','Belt'):
  for p in ob.data.polygons:
   if max(abs(t) for t in p.normal)>.99999:p.use_smooth=False
 if n=='Lid':
  ob.data.materials.append(ink)
  for p in ob.data.polygons:
   if p.normal.z>.98 and all(abs(ob.data.vertices[i].co.z-12.58)<.01 for i in p.vertices):p.material_index=1
 if n in ('Core','Power'):texture(ob,n)
 if n not in ('Base','Lid','Belt','RF3','RF4','RF5','Lead1','Lead2','Lead3','Core','Power'):
  be=ob.modifiers.new('Highlights','BEVEL');be.angle_limit=.71;be.width=.058 if n in ('U1','GNSS','Plug') else .017;be.segments=2
 ob.modifiers.new('Edge normals','WEIGHTED_NORMAL');ob.location.z+=dz
 return ob
group_p={'Power','J201','Tongue'}|{r for r in dev if dev[r]=='Power'}
def group(n):
 if n in ('Lid','Belt','Base','Pack','Backing','GNSS','LTE','Radio24'):return n
 if n.startswith(('Frame','Block','Film','Post')):return 'Support'
 if n in group_p or n.startswith(('Tab','Joint','Pin','BatteryTin')):return 'Power'
 if n.startswith(('Lead','RF','Lte','PackBond','Guard','Rail')):return 'Wire'
 return 'Core'
def surface_lettering(label,x,y,z,sz,clr,under=False):
 v=bpy.data.curves.new(label,'FONT')
 v.body=label;v.align_x='CENTER';v.align_y='CENTER'
 v.size=sz;v.extrude=.002;v.resolution_u=6
 ob=bpy.data.objects.new(label,v)
 bpy.context.collection.objects.link(ob);ob.location=(x-15.745,y-16.01,z)
 ob.rotation_euler[0]=math.pi if under else 0.
 ob.data.materials.append(clr)
 return ob
def marks(objs,mode):
 # 图解标识，不仿制原厂丝印。
 if mode in ('Spread','Boards','Bench'):
  objs.append(surface_lettering('Air8000A',15.5,12.33,-2.516,2.62,gray,True))
  objs.append(surface_lettering('GNSS   /   LTE   /   BLE',15.5,14.80,-2.516,1.02,gray,True))
 if mode in ('Exploded','Open'):
  dz=14. if mode=='Exploded' else 0.
  objs.append(surface_lettering('215 mAh',15.15,23.,11.539+dz,1.68,dark))
  objs.append(surface_lettering('1S    /    NTC',15.15,21.38,11.539+dz,.76,dark))
 if mode in ('Exploded','Open','Bare'):
  dz=12.50 if mode=='Exploded' else 0.
  objs.append(surface_lettering('GNSS',8.65,6.18,10.41+dz,1.60,bronze))

def arrange(mode,pos,rx=0,rz=0,alt=False):
 objs=[]
 for n in src['parts']:
  k=group(n);z=0.
  if mode!='Charging' and n in plug:continue
  if n=='Belt' and mode not in ('Belt',):continue
  if mode in ('Whole','Belt','Charging') and n not in ('Lid','Base','Power','Tongue','J201','Belt',*plug):continue
  if mode=='Bare' and n in ('Lid','Belt','Pack','Guard','PackBond0','PackBond1'):continue
  if mode=='Open' and n=='Lid':continue
  if mode in ('Boards','Bench','Spread') and k not in ('Core','Power','Support'):continue
  if mode=='Exploded':
   if k=='Wire' or n.startswith(('CoreTin','BatteryTin','ReturnTin')):continue
   z={'Base':-11,'Core':0,'Support':4.,'Power':12.5,'Backing':12.5,'GNSS':12.5,'Pack':14.,'LTE':0.,'Radio24':0.,'Lid':30.}.get(k,0.)
  if mode=='Spread':
   if n.startswith(('CoreTin','BatteryTin','ReturnTin')):continue
   z={'Core':0.,'Support':5.4,'Power':13.4}.get(k,0.)
  objs.append(add(n,z,alt))
 marks(objs,mode)
 rot=Euler((math.radians(rx),0,math.radians(rz)),'XYZ').to_matrix().to_4x4()
 bpy.context.view_layer.update()
 s.place(objs,rot,pos)
 bpy.context.view_layer.update()
 return objs
def ground(z):
 bpy.ops.mesh.primitive_plane_add(size=1000,location=(0,0,z));bpy.context.object.data.materials.append(white)
def save():
 if fast:
  (s.D.parent/'validation').mkdir(exist_ok=True)
  sc.render.filepath=str(s.D.parent/'validation'/('tmp-'+scene+'.png'))
 else:sc.render.filepath=str(s.D.parent/'visuals'/(scene+'.png'))
 bpy.ops.render.render(write_still=True)
if scene in ['Wear','Profile']:
 import wear
 wear.on_cat(scene=='Profile',arrange)
elif scene=='Pair':
 sc.render.resolution_x,sc.render.resolution_y=1900,1100
 arrange('Whole',(-23.,5.7,6.33),rz=-20)
 arrange('Whole',(23.,-4.7,12.7),rx=180,rz=160,alt=True)
 ground(-.025);camera((0,-101,83),(0,0,8.9),111);setup_lights((0,0,10),1.4)
elif scene=='Boards':
 sc.render.resolution_x,sc.render.resolution_y=1780,1100
 arrange('Spread',(-18.8,3.,2.50),rz=-26)
 arrange('Bench',(19.5,-2.0,7.87),rx=180,rz=-17)
 ground(-.02);camera((0,-100,73),(0,0,9.7),98);setup_lights((0,0,9),1.23)
elif scene=='Exploded':
 sc.render.resolution_x,sc.render.resolution_y=1450,1660
 arrange('Exploded',(0,0,17.33),rz=-28)
 ground(-.03);camera((8,-120,61),(0,0,29.),76);setup_lights((0,0,26),1.67)
elif scene=='Inside':
 sc.render.resolution_x,sc.render.resolution_y=1750,1160
 arrange('Open',(-22.7,1.,6.33),rz=-13)
 arrange('Bare',(22.7,-1.,6.33),rz=15)
 ground(-.025);camera((0,-63,121),(0,0,9.),105);setup_lights((0,0,11),1.1)
elif scene=='Charging':
 sc.render.resolution_x,sc.render.resolution_y=1560,1000
 arrange('Charging',(0,6.,6.33),rz=-37)
 ground(-.04);camera((7,-111,58),(-1.3,0,9.),81.5);setup_lights((0,0,10),1.)
elif scene=='Hero':
 sc.render.resolution_x,sc.render.resolution_y=1660,1180
 arrange('Whole',(0,0,6.33),rz=-29)
 ground(-.024);camera((9,-103,85),(0,0,8.8),71.8);setup_lights((0,0,8),1.0)
elif scene=='Belt':
 sc.render.resolution_x,sc.render.resolution_y=1560,1050
 arrange('Belt',(0,0,12.70),rx=180,rz=153)
 ground(-.02);camera((0,-114,75),(0,0,11.),76.0);setup_lights((0,0,10),1.)
else:raise ValueError(scene)
save()
