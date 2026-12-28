"""测量 2 款试形块各自与 3 档弧度、2 款软托的名义接触。无压缩、无拉力。"""
from dims import A6
import arcstand as a
import numpy as np,json,trimesh
from pathlib import Path
case=A6/'case'
def restore(name):
    model=a.cq.importers.importStep(str(case/(name+'.step'))).val()
    mesh=trimesh.load_mesh(case/(name+'.stl'))
    assert model.isValid() and mesh.is_volume and len(mesh.split())==1 and mesh.is_watertight
    b=model.BoundingBox()
    assert abs(mesh.volume/model.Volume()-1)<.012 and max(abs(mesh.extents-[b.xlen,b.ylen,b.zlen]))<.03
    mesh.apply_translation([b.xmin,b.ymin,b.zmin])
    return model,mesh
if __name__=='__main__':
    simple,mesh=restore('Arc-stand')
    sec=mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,14.123]).discrete
    assert len(sec)==2
    edge=max(sec,key=lambda path:np.linalg.norm(np.diff(path,axis=0),axis=1).sum())
    from model import cellbody,pack_limit,keep
    maxpack,_=restore('Pack-gauge')
    assert abs(cellbody(pack_limit).intersect(maxpack).Volume()-maxpack.Volume())<.0001
    results=[]
    for tag in ['MoonC','Mini']:
        trial,skin=restore(tag+'-Trial')
        for w in (10,12):
            grip,clamp=restore('Grip-'+str(w))
            band=a.band(w)
            assert abs(grip.Volume()-keep(w).Volume())<.001 and a.size(grip)==a.size(keep(w))
            assert not a.interference({k:(part,None) for k,part in [('Trial',trial),('Grip',grip),('Belt',band)]})
            for n in (220,240,260):
                radius=a.r(n)
                stand=a.place(simple,n)
                h=np.array([a.rot(-a.arcs[n],*xy) for xy in edge[:,:2]])
                h=h[(abs(h[:,0])<26.50)&(h[:,1]>0)]
                h=h[np.argsort(h[:,0])]
                assert h[0,0]<-26 and h[-1,0]>26 and len(h)>45
                pts=np.vstack([h,(h[:-1]+h[1:])/2])
                err=abs(np.hypot(pts[:,0],pts[:,1]-a.crest(n)+radius)-radius)
                assert np.max(err)<.009
                x,_,z=np.asarray(clamp.vertices).T
                shift=max(0.,float(np.max(np.sqrt(radius**2-x*x)+a.neck-radius-z)))
                if shift<.0003:shift=0.
                bias=.002 if shift else 0.
                gaps={}
                for k,obj in [('Trial',trial),('Grip',grip),('Belt',band)]:
                    moved=obj.translate((0.,0.,shift+bias))
                    assert not a.hit(moved,stand),(tag,w,n,k)
                    gaps[k]=round(max(0.,moved.distance(stand)-bias),4)
                x,_,z=np.asarray(skin.vertices).T
                peak=float(np.max(np.hypot(x,z+shift+radius-a.neck)-radius))
                if n==240:assert abs(peak-({'MoonC':14.483,'Mini':20.263}[tag]))<.003
                report=dict(name=tag,band_mm=w,inner_mm=n,reference_R_mm=round(radius,5),shift_mm=round(shift,4),radial_mm=round(peak,4),stand_gap_mm=gaps,stand_section_error_mm=round(float(max(err)),5),solid_mass_g_estimated=round((trial.Volume()*1.01+grip.Volume()*1.12)/1000,3))
                print(report,flush=True);results.append(report)
    (A6/'validation/Stand.json').write_text(json.dumps(results,indent=2)+'\n')
