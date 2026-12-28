from dims import *
import trimesh
from scipy.spatial import cKDTree
import cadquery as cq
def approx(tag,key,solid,samples,od,height):
  d=trimesh.load(A6/'case'/(tag+'-'+solid+'.stl'),process=False)
  params=json.loads((A6/'validation'/(tag+'.json')).read_text())['meshes'][solid]
  d.apply_translation(params['datum_mm'])
  if solid=='Cap':d.apply_transform(np.diag([1,-1,-1,1]))
  # Midpoint and endpoint sampling of every path segment. Find candidates by bounding sphere per triangle.
  pp=bez(samples,200)
  tri=d.triangles; o=tri.mean(axis=1)
  tree=cKDTree(pp)
  rad=np.max(np.linalg.norm(tri-o[:,None,:],axis=2),axis=1)
  cut=tree.query(o)[0]<rad+2.0
  tri=tri[cut];o=o[cut];rad=rad[cut]
  conservative=0.;answer=100.
  for i,q in enumerate(pp):
    use=tri[np.linalg.norm(o-q,axis=1)<rad+min(2.,answer+.02)]
    if len(use):
     near=trimesh.triangles.closest_point(use,np.broadcast_to(q,(len(use),3)))
     value=min(np.linalg.norm(q-near,axis=1))
     if answer>value:answer=value;position=pp[i].round(4).tolist()
  for i,segment in enumerate(samples):
   a=np.array(segment if not i else [samples[i-1][-1]]+segment)
   conservative=max(conservative,np.linalg.norm(np.diff(a,axis=0),axis=1).max()*(len(a)-1)/(2.*199.))
  print(tag,key,height,round(answer-od/2,4),round(conservative,4),position,flush=True)
  return dict(tag=tag,wire=key,surface=solid,main_mm=height,mesh_gap_mm=round(answer-od/2,5),sampling_limit_mm=round(conservative,5),centre_mm=position)
if __name__=='__main__':
 results=[]
 for t in [.70,.80,.90]:
  pts=json.load((D/'mini.json').open())['RF4']
  for b in pts[0]:b[2]+=t-.8
  for n,p in enumerate(pts[1]):
   h=max(0.,1.-n/max(1,len(pts[1])-2));p[2]+=(t-.80)*h*h*(3.-2.*h)
  results.append(approx('Mini','RF4','Cap',pts,.81,t))
 for k in ['In5','InG']:
  results.append(approx('MoonC',k,'Shell',json.loads((A6/'case/MoonC-harness.json').read_text())[k],.42,.8))
 (A6/'validation/wire-gap.json').write_text(json.dumps(results,indent=2)+'\n')
