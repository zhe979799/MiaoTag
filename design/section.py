"""从预览中的 STEP 三角面逐片求交。合并共端点、重建孔洞，保留 0.002 mm 网格。"""
from pathlib import Path
import json,base64,gzip
from functools import lru_cache
import numpy as np
import shapely as sh
ROOT=Path(__file__).resolve().parents[1]
@lru_cache(maxsize=1)
def scene():
    data=json.loads((ROOT/'case/Preview.html').read_text().split('const pack=',1)[1].split(';',1)[0])
    return data,gzip.decompress(base64.b64decode(data['bin']))
def tris(name,mode):
    src,buf=scene()
    tint,o,n=src['index'][src['models'][mode][name]]
    a=np.frombuffer(buf,dtype='<i2',offset=o,count=n//2).reshape(-1,6)[:,:3].astype(float)/500.
    a[:,2]+=45.
    return a.reshape(-1,3,3)
def cut(t,at):
    # 切面避开顶点，防止边界重合导致的重复线段。相邻三角面共享相同切点。
    low=t[:,:,1]<at
    some=low.any(axis=1)&~low.all(axis=1)
    if not np.any(some):return
    a=t[some]
    b=a[:,[1,2,0],:]
    mask=(a[:,:,1]<at)!=(b[:,:,1]<at)
    a,b=a[mask],b[mask]
    w=(at-a[:,1])/(b[:,1]-a[:,1])
    z=((b-a)*w[:,None]+a)[:,[0,2]].reshape(-1,2,2).round(7)
    z=z[np.any(z[:,0]!=z[:,1],axis=1)]
    line=sh.multilinestrings(z)
    assert sh.is_empty(sh.boundary(line)),('open section',sh.boundary(line))
    poly=sh.build_area(sh.node(line))
    if not poly.is_empty:return poly.simplify(.003)
def plane(at,mode='Moon'):
    assert abs(at*500-round(at*500))>.01
    shapes={}
    for k in scene()[0]['models'][mode]:
        v=cut(tris(k,mode),at)
        if v is not None:shapes[k]=v
    return shapes
def paths(shape):
    for g in sh.get_parts(shape):
        for loop in sh.get_rings(g):
            yield np.asarray(loop.coords)
if __name__=='__main__':
    for mode,at in [('Moon',.371),('Moon',-10.451),('Dock',-7.5403)]:
        group=plane(at,mode)
        print(mode,at)
        for k,g in group.items():print(k,np.round(g.bounds,3),round(g.area,3))

