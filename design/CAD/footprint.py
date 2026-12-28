from dims import *
import base64,gzip,shapely as sh
src=json.loads((A6/'model.json').read_text())
buf=gzip.decompress(base64.b64decode(src['bin']))
def mesh(name,model):
 col,n,s=src['index'][src['models'][model][name]]
 tri=np.frombuffer(buf,dtype='<i2',offset=n,count=s//2).reshape(-1,6)[:,:3].astype(float)/480.
 tri[:,2]+=45.
 return tri.reshape(-1,3,3)
def area(q):
 d=np.diff(q,axis=1)
 return np.abs(d[:,0,0]*d[:,1,1]-d[:,0,1]*d[:,1,0])
def silhouette(t,axes):
 q=t[:,:,axes]
 q=q[area(q)>1e-8]
 groups=[sh.union_all(sh.polygons(q[i:i+4000]),grid_size=.002) for i in range(0,len(q),4000)]
 geom=sh.union_all(groups,grid_size=.002).buffer(.008).buffer(-.008).simplify(.01)
 polys=[geom] if geom.geom_type=='Polygon' else [p for p in geom.geoms if p.area>.004]
 out=[np.asarray(p.exterior.coords).round(3).tolist() for p in polys]
 assert np.max(abs(np.ptp(np.concatenate(out,axis=0),axis=0)-np.ptp(t[:,:,axes],axis=(0,1))))<.045
 return out
result={}
for tag in ['MoonC','Mini','Pebble']:
 pp=result[tag]={}
 outer=[]
 for k in ['Cap','Shell','Grip','USB-C','Pack','PCB','USB-PCB','GNSS','U1','LTE','Radio24','PlugMetal','CableHead']:
  arr=mesh(k,tag)
  if k in ['Cap','Shell','Grip','USB-C']:outer.append(arr.reshape(-1,3))
  pp[k]=[silhouette(arr,[0,1]),silhouette(arr,[0,2])]
  print(tag,k,flush=True)
 coords=np.vstack(outer)
 info=json.load((A6/'validation'/(tag+'.json')).open())
 diff=np.ptp(coords,axis=0)
 assert np.all(np.abs(diff-info['worn_bbox_mm'])<.02),(tag,diff)
 radial=np.hypot(coords[:,0],coords[:,2])
 assert abs(radial.max()-info['Rtop'])<.008 and abs(radial.min()-info['strap_R'])<.01
 print(tag,diff,radial.min(),radial.max(),flush=True)
(A6/'design/Outline.json').write_text(json.dumps(result,separators=(',',':')))
