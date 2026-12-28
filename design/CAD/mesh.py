"""Read the exported hardware, compare PCB placement and write the standalone viewer meshes."""
from dims import *
import cadquery as cq,base64,gzip,hashlib,csv
allmeshes={};models={};chunks=bytearray();checks={}
def add(tag,obj):
 d=models.setdefault(tag,{})
 for name,node in obj.objects.items():
  shape=node.obj
  if shape is None:continue
  assert shape.isValid() and len(shape.Solids())==1 and shape.Volume()>0,(tag,name)
  assert name not in d
  pts,fs=shape.tessellate(.022,.185)
  pts=np.array([v.toTuple() for v in pts])
  t=pts[np.array(fs)]
  norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
  norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1.e-16)
  t-=np.array([0.,0.,45.])
  assert np.max(abs(t))*480.<32760
  rows=np.concatenate([t*480,np.repeat(norm[:,None,:],3,axis=1)*16000],axis=2)
  part=rows.round().astype('<i2').tobytes()
  colour=list(node.color.toTuple()[:3])
  key=hashlib.sha256(part+str(colour).encode()).hexdigest()[:17]
  if key not in allmeshes:
   allmeshes[key]=[colour,len(chunks),len(part)]
   chunks.extend(part)
  d[name]=key
def measure(tag,a):
 out={}
 for r in csv.DictReader(open(ROOT/'hardware/Main/CPL.csv',encoding='utf-8-sig')):
  k=r['Designator'];o=a.objects[k].obj
  if tag=='MoonC':o=o.rotate((0,0,0),(0,1,0),12.56).rotate((0,0,0),(0,0,1),90).translate((15.5,13.,-43.36))
  else:o=o.translate((15.5,11.25 if tag=='Mini' else 13.,-52.30))
  b=o.BoundingBox()
  cx=(b.xmin+b.xmax)/2;cy=(b.ymin+b.ymax)/2
  err=max(abs(cx-float(r['Mid X'][:-2])),abs(cy-float(r['Mid Y'][:-2])),abs(b.zmin-.80) if r['Layer']=='Top' else abs(b.zmax))
  assert err<.002,(tag,k,err)
  out[k]=err
 assert len(out)==48
 inf=json.loads((A6/'validation'/(tag+'.json')).read_text())
 for k in ['USB-PCB','Cap','Shell','Pack','PCB','GNSS']:
  assert abs(inf['all_mm3'][k]-a.objects[k].obj.Volume())<.06,k
 return {'main_CPL_verified':len(out),'max_center_error_mm':round(max(out.values()),8)}
for tag in ['MoonC','Pebble','Mini']:
 a=cq.Assembly.load(str(A6/'case'/(tag+'-assembly.step')))
 checks[tag]=measure(tag,a)
 add(tag,a)
 c=cq.Assembly.load(str(A6/'case'/(tag+'-cable.step')))
 add(tag,c)
 checks[tag].update(solid_count=len(models[tag]),cable_solids=4)
 print(tag,checks[tag],flush=True)
buf={'index':allmeshes,'models':models,'bin':base64.b64encode(gzip.compress(chunks,compresslevel=6)).decode()}
(A6/'model.json').write_text(json.dumps(buf,separators=(',',':')))
(A6/'validation/readback.json').write_text(json.dumps(checks,indent=2))
