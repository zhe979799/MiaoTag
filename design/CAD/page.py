from dims import *
j=json.loads((A6/'model.json').read_text())
del j['models']['Pebble']
import gzip,base64,copy
raw=gzip.decompress(base64.b64decode(j['bin']))
chunks=bytearray()
nd={}
for tag in j['models']:
 for k,i in j['models'][tag].items():
  if i in nd:continue
  color,offset,N=j['index'][i];nd[i]=[color,len(chunks),N]
  data=raw[offset:offset+N]
  if k in ('Shell','Grip','Cap','CableHead','LTE','USB-C','Pack','Radio24'):
   q=np.frombuffer(data,dtype='<i2').reshape(-1,6).copy()
   vertices=q[:,:3];normals=q[:,3:].astype(float)/16000.
   valid=np.linalg.norm(normals,axis=1)>.98
   unique,iv=np.unique(vertices,axis=0,return_inverse=True)
   iv=iv.ravel()
   avg=np.column_stack([np.bincount(iv,weights=w,minlength=len(unique)) for w in normals.T])
   avg/=np.maximum(np.linalg.norm(avg,axis=1,keepdims=True),1e-7)
   use=np.sum(avg[iv]*normals,axis=1)>.89
   normals[use]=avg[iv[use]]
   if k=='Cap':
    x,y,z=vertices.T/480.
    outer=52.68 if tag=='MoonC' else 58.46
    ink=np.abs(np.hypot(x,z+45.)-(outer-.118))<.016
    ink=ink&(normals[:,2]>.85)&(abs(x)<8.9)&(abs(y)<5.)
    shaded=np.repeat(ink.reshape(-1,3).all(axis=1),3)
    print(k,tag,'logo',int(shaded.sum()/3))
    normals[shaded]*=1.55
   q[:,3:]=np.round(normals*16000).astype('<i2')
   data=q.tobytes()
  chunks.extend(data)
j['index']=nd;j['bin']=base64.b64encode(gzip.compress(chunks,compresslevel=5)).decode()
(A6/'Start.html').write_text((D/'start.tpl').read_text().replace('MESH_DATA',json.dumps(j,separators=(',',':'))))
