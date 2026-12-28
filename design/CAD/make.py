"""在 CAD 目录执行 python make.py。读取 ../../hardware，只覆盖本版派生 CAD 和校验文件。"""
from assembly import *
import io,gzip,base64,warnings
D=ROOT/'case'
VALID=ROOT/'validation'
def emit(file,v):file.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
def table(path,rows):
 with open(path,'w',encoding='utf-8-sig',newline='')as h:csv.writer(h).writerows(rows)
def mesh(tag,assembly):
 chunks=bytearray();models={}
 for name,node in assembly.objects.items():
  shape=node.obj
  if shape is None:continue
  assert shape.isValid() and len(shape.Solids())==1 and shape.Volume()>0,name
  pts,fs=shape.tessellate(.023,.167)
  t=np.array([v.toTuple() for v in pts])[np.array(fs)]
  norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
  mask=np.linalg.norm(norm,axis=1)>1e-12
  t=t[mask];norm=norm[mask];norm/=np.linalg.norm(norm,axis=1,keepdims=True)
  assert np.max(abs(t))*480.<32760
  data=np.concatenate([t*480,np.repeat(norm[:,None,:],3,axis=1)*16000],axis=2).round().astype('<i2').tobytes()
  models[name]=[list(node.color.toTuple()[:3]),len(chunks),len(data)]
  chunks+=data
 out={'parts':models,'bin':base64.b64encode(gzip.compress(bytes(chunks),compresslevel=7,mtime=0)).decode()}
 (D/(tag+'.json')).write_text(json.dumps(out,separators=(',',':')))
 print('mesh',len(models),len(chunks)//36,'triangles',flush=True)
def new_step(tag,objs):
 path=D/(tag+'.step')
 scene=build(objs,tag)
 scene.export(str(path))
 alt=cq.Assembly.load(str(path))
 data={}
 for name,(shape,clr) in objs.items():
  s=alt.objects[name].obj
  assert s.isValid() and len(s.Solids())==1,name
  err=abs(shape.Volume()-s.Volume())
  assert err<max(.0005,shape.Volume()*.00002),(name,err)
  q=bounds(s)
  data[name]=dict(extents_mm=size(s),center_bounds_mm=[round((getattr(q,k+'min')+getattr(q,k+'max'))/2,6)for k in 'xyz'],volume_mm3=round(s.Volume(),6),readback_delta_mm3=round(err,8))
 assert len(data)==sum(node.obj!=None for node in alt.objects.values())
 print(tag,'STEP round-trip',len(data),flush=True)
 return data,alt
def generate():
 for d in [D,VALID,D/'print']:d.mkdir(exist_ok=True,parents=True)
 a=model(cell_nom,True,10)
 print('check nominal solids',flush=True)
 assert not (errors:=interference(a)),errors
 boardgroup=[C,P,'Post1','Post2','Block','Frame']+list(parts)+[k for k in a if k.startswith(('BatteryTin','CoreTin','ReturnTin','Tab','Joint','Tongue','Pin','Film'))]
 shellnames=['Base','Lid','Frame','Block']
 body={k:v for k,v in a.items() if k not in ('Cable','Strain','Plug','PlugMetal','PlugLiner','Belt')}
 data,scene=new_step('A8-assembly',body)
 electronics,_=new_step('A8-pcb-stack',{k:a[k] for k in boardgroup})
 extra,add=new_step('A8-fit-gauges',{k:a[k] for k in a if k not in body})
 for n in extra:scene.add(add.objects[n].obj,name=n,color=add.objects[n].color)
 mesh('mesh',scene)
 error={}
 for name,(b,x,y,z,w,h,t) in parts.items():
  delta=math.dist(data[name]['center_bounds_mm'],[x,y,z+t*.5])
  assert delta<.001,(name,delta)
  error[name]=round(delta,7)
 print('placement OK',len(error))
 emit(VALID/'Step.json',dict(assembly=data,pcb_stack_named_solids=len(electronics),separate=extra,cpl_delta_mm=error,count_for_collision=len(a),collisions=[]))
 pads_csv(D/'Assembly-placement.csv')
 recs={}
 for n in shellnames:
  recs[n]=publish_stl('A8-'+n,a[n][0],D/'print',n=='Lid')
 emit(VALID/'Print.json',recs)
 output=[['线束','起点','终点','外径 mm','中心线长 mm','最小弯曲半径 mm','首段长 mm','起点X','起点Y','起点Z','终点X','终点Y','终点Z']]
 sets={}
 for k,s in strands().items():
  j=k[-1]
  ref='J'+j+'.2' if k.startswith('RF') else 'J1.'+j
  end={'RF3':'LTE','RF4':'Radio24','RF5':'GNSS','Lead1':'Pack +','Lead2':'Pack −','Lead3':'Pack NTC'}[k]
  output.append([k,ref,end,*[round(n,4) for n in (2*s.r,s.length(),min(s.bends),s.edges[0].Length(),*s.start,*s.pts[-1])]])
  sets[k]=dict(start=s.start,segments=s.arc,diameter=2*s.r)
 emit(D/'Routes.json',sets)
 table(D/'Harness.csv',output)
if __name__=='__main__':generate()
