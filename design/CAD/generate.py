from moon import *
import pebble as sq,trimesh,shutil,hashlib,csv,itertools
val=A6/'validation'
def record(file,info):
 file.write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n')
def single(tag,name,obj):
 z=(name=='Cap')
 assert obj.isValid() and len(obj.Solids())==1,(tag,name)
 path=out/(tag+'-'+name)
 obj.exportStep(str(path.with_suffix('.step')))
 b=obj.rotate((0,0,0),(1,0,0),180) if z else obj
 t=b.BoundingBox()
 datum=np.array([t.xmin,t.ymin,t.zmin])
 file=path.with_suffix('.stl')
 mesh=b.translate(tuple(-datum))
 mesh.exportStl(str(file),tolerance=.009,angularTolerance=.125,relative=False,parallel=False)
 m0=trimesh.load_mesh(file,process=True)
 if not m0.is_volume:
  print('mesh issue',name,len(m0.faces),m0.is_watertight,m0.is_winding_consistent,m0.volume,flush=True)
 assert m0.is_volume and len(m0.split(only_watertight=False))==1 and np.max(abs(m0.extents-np.array(size(obj))))<.036
 assert abs(m0.volume/obj.Volume()-1)<.012
 return {'datum_mm':np.round(datum,5).tolist(),'upright':not z,'bbox_mm':size(obj),'volume_mm3':round(obj.Volume(),4),'watertight':True}
def group(tag,a):
 scene=cq.Assembly(name=tag)
 for k,(shape,col) in a.items():
  assert shape.isValid() and len(shape.Solids())==1,k
  scene.add(shape,name=k,color=cq.Color(*(v/255. for v in ImageColor.getrgb(col))))
 scene.export(str(out/(tag+'.step')))
def export(tag):
 assert tag in ('MoonC','Mini','Pebble')
 for directory in (out,val,A6/'design'):directory.mkdir(parents=True,exist_ok=True)
 use=tag=='MoonC'
 if use:arr,paths=shapes()
 elif tag=='Mini':
  import mini as sq
  arr=sq.build()
  shutil.copyfile(D/'mini.json',out/'Mini-harness.json')
  record(val/'Mini-routes.json',sq.wires)
 else:
  import pebble as sq
  arr=sq.build()
 print(tag,'start',len(arr),flush=True)
 plugset={'CableHead','CableNeck','USB-Lead','PlugMetal'}
 full={k:v for k,v in arr.items() if k not in plugset}
 product={k:v for k,v in full.items() if k not in ('Belt',)}
 if use:
  record(out/'MoonC-harness.json',cable_data('r7.json'))
  record(val/'routes.json',paths)
  group('USB-C-only',{k:v for k,v in port(False).items()})
  import arcstand
  m.publish_stl('Arc-stand',arcstand.build(),out)
  m.publish_stl('Pack-gauge',m.cellbody(m.pack_limit),out)
  for w in [10,12]:m.publish_stl('Grip-'+str(w),m.keep(w),out)
 group(tag+'-assembly',full)
 group(tag+'-cable',{k:arr[k] for k in sorted(plugset)})
 items={}
 for k in ['Cap','Shell']:
  items[k]=single(tag,k,full[k][0])
  print('export',k,items[k],flush=True)
 blank=m.raw() if use else sq.block()
 icons=[s.cut(m.ring((m.R if use else sq.lid)-.118))for s in m.motif(m.R if use else sq.lid)]
 trial=blank.fuse(*(m.catch(*u)for u in m.lugs)).cut(*icons)
 # Blind recess on the trial body. Keeps real cables out.
 tool=mount(opening()) if use else sq.transfer(opening())
 trial=trial.cut(tool.intersect(box(-30,16.22 if use else sq.J-.55,30,22,30,70))).clean()
 items['Trial']=single(tag,'Trial',trial)
 p=cq.Compound.makeCompound([s for s,c in product.values()])
 print(tag,'device',size(p),flush=True)
 report={'name':tag,'models':len(arr),'parts':len(full),'worn_bbox_mm':size(p),
 'housing_only_mm':size(blank),'Rtop':m.R if use else sq.lid,'strap_R':m.neck,
 'radial_mm':round((m.R if use else sq.lid)-m.neck,4),'meshes':items,
 'all_mm3':{k:round(o.Volume(),6) for k,(o,c) in product.items()}}
 record(val/(tag+'.json'),report)
 print('checking',flush=True)
 overlap=interference(arr)
 assert not overlap,overlap
 assert not interference({**full,'Grip':(m.keep(12),None),'Belt':(m.band(12),None)},selected={'Grip','Belt'})
 assert not interference({'Trial':(trial,None),'Grip':full['Grip'],'Belt':full['Belt']})
 env={}
 for a,b in [('Shell','Cap'),('CableHead','Shell'),('CableHead','Cap'),('USB-C','Shell'),('USB-C','Cap'),('GNSS','Cap'),('USB-PCB','PCB'),('Pack','PCB'),('USB-C','U1'),('U1','Solder01'),('U1','Solder11'),('PlugMetal','USB-C'),('USB-PCB','GNSS'),('GNSS','USB-C'),('LTE','USB-C'),('Radio24','USB-C')]:
  env[a+' / '+b]=round(arr[a][0].distance(arr[b][0]),5)
 if use:
  for a,b in [('RF5','U1'),('RF5','USB-PCB'),('In5','PCB'),('InG','PCB'),('In5','Pack'),('InG','Pack'),('In5','InG'),('In5','RF5'),('InG','RF5'),('InG','Cap')]:
   env[a+' / '+b]=round(arr[a][0].distance(arr[b][0]),5)
  assert abs(paths['In5']['from_mm'][1]+7.5403)<1e-4
 if tag=='Mini':
  for a,b in [('RF3','Cap'),('RF4','Cap'),('RF5','Cap'),('RF4','U1'),('RF5','U1'),('Radio24','U1'),('LTE','PCB'),('GNSS','PCB'),('In5','USB-C'),('InG','USB-C'),('InG','U1'),('Pack','BZ1')]:
   env[a+' / '+b]=round(arr[a][0].distance(arr[b][0]),5)
 report['nominal']={'collisions':overlap,'test_grip12':True,'shell_clearances_mm':env}
 record(val/(tag+'.json'),report)
 print(tag,'done',env,flush=True)
if __name__=='__main__':export(sys.argv[1])
