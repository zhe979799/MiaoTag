"""用分段贝塞尔控制点凸包和点到 CAD 实体的距离给线径扫掠体算保守间隙。
控制点随主板厚度线性变化。对每个区间取两端板厚控制点的并集，曲线中点到壳体
最短距离减去包住这组控制点的半径，再减导线半径。几何公差和实物误差另计。
"""
from pathlib import Path
import json,os
import numpy as np
import cadquery as cq
from math import inf
from heapq import heappush,heappop
from itertools import count
from dims import A6
def controls(t):
    d=json.loads((A6/'case/Mini-harness.json').read_text())['RF4']
    for p in d[0]:p[2]+=t-.8
    for n,p in enumerate(d[1]):
        f=max(0.,1.-n/max(1,len(d[1])-2))
        p[2]+=(t-.80)*f*f*(3.-2.*f)
    assert len(d)==2
    return [np.array(d[0]),np.array(d[0][-1:]+d[1])]
def split(c):
    left=[];right=[]
    while len(c)>1:
        left.append(c[0]);right.append(c[-1]);c=.5*(c[:-1]+c[1:])
    return np.array(left+[c[0]]),np.array([c[0]]+right[::-1])
def bound(solid,lo,hi,d=.81,tol=.004):
    q=[];serial=count()
    upper=inf;at=None;hits=0
    def estimate(a,b):
        nonlocal upper,at,hits
        # A midpoint sample is an upper bound only for distance of the ideal swept balls.
        p=split((a+b)/2)[0][-1]
        pt=cq.Vertex.makeVertex(*p)
        if solid.isInside(cq.Vector(*p),1.e-5):raise ValueError('centerline inside')
        estimate=pt.distance(solid)-d/2;hits+=1
        if estimate<upper:upper=estimate;at=p.tolist()
        err=np.linalg.norm(np.vstack([a,b])-p,axis=1).max()
        heappush(q,(float(estimate-err),next(serial),a,b))
    for a,b in zip(controls(lo),controls(hi)):estimate(a,b)
    while q[0][0]<upper-tol:
        lb,_,a,b=heappop(q)
        lateral=max(np.linalg.norm(np.diff(t,axis=0),axis=1).sum()for t in [a,b])
        spread=np.linalg.norm(a-b,axis=1).max()
        if spread>lateral*.20:
            estimate(a,(a+b)/2);estimate((a+b)/2,b)
        else:
            for x,y in zip(split(a),split(b)):estimate(x,y)
        assert hits<100000
    result={'main_mm':[lo,hi],'od_mm':d,'lower_bound_mm':round(q[0][0]-1e-6,6),'closest_sample_mm':round(upper,6),'center_mm':np.round(at,6).tolist(),'point_solid_queries':hits}
    assert result['lower_bound_mm']>.16
    print('Mini RF4',result,flush=True)
    return result
if __name__=='__main__':
    cap=cq.importers.importStep(str(A6/'case/Mini-Cap.step')).val()
    assert cap.isValid() and len(cap.Solids())==1
    out=[bound(cap,.90,.90),bound(cap,.7,.9,tol=.009)]
    (A6/'validation/RF4-bound.json').write_text(json.dumps(out,indent=2)+'\n')
