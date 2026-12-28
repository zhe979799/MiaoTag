"""按三档曲率读回打印网格和 STEP。局部对正、只平移、没有压力或动物模型。"""
from pathlib import Path
import sys,json
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'case'))
import arcstand as a
import numpy as np
def data(key):return json.loads((a.CASE/(key+'.json')).read_text())
def load(name,tag):
    stock=a.trimesh.load_mesh(a.CASE/(name+'.stl'))
    assert stock.is_volume and stock.is_watertight and len(stock.split())==1
    assert abs(stock.volume*.001/tag['volume_cm3']-1)<.001
    assert np.linalg.norm(stock.extents-tag['extents'])<.007
    pts=stock.vertices+tag['datum_mm']
    return np.asarray(pts)[:,[0,2]]
def vertices():
    objects=data('fit')['meshes']
    return {name:load(name,data('trial') if name=='Trial' else objects[name]) for name in ['Trial','Grip','Grip12']}
def inspect():
    cq=a.cq
    simple=cq.importers.importStep(str(a.CASE/'Arc-stand.step')).val()
    b=simple.BoundingBox()
    assert simple.isValid() and len(simple.Solids())==1 and abs(b.zlen-40)<.001
    mesh=a.trimesh.load_mesh(a.CASE/'Arc-stand.stl')
    assert mesh.is_volume and mesh.is_watertight and len(mesh.split())==1
    assert abs(mesh.volume/simple.Volume()-1)<.002 and np.linalg.norm(mesh.extents-[b.xlen,b.ylen,b.zlen])<.01
    mesh.apply_translation([b.xmin,b.ymin,b.zmin])
    sec=mesh.section(plane_normal=[0,0,1],plane_origin=[0,0,14.123]).discrete
    assert len(sec)==2
    edge=max(sec,key=lambda path:np.linalg.norm(np.diff(path,axis=0),axis=1).sum())
    def setup(f):
        doc=cq.Assembly.load(str(a.CASE/(f+'-fit.step')))
        return {k:v.obj for k,v in doc.objects.items() if v.obj}
    main=setup('Try')
    assert set(main)=={'Trial','Stand','Belt','Grip'}
    assert all(s.isValid() and len(s.Solids())==1 for s in main.values())
    assert abs(simple.Volume()-main['Stand'].Volume())<.001
    wide=setup('Belt12')
    v=vertices()
    res=[]
    for n in (220,240,260):
        radius=a.r(n)
        stand=a.place(simple,n)
        assert stand.isValid()
        h=np.array([a.rot(-a.arcs[n],*xy) for xy in edge[:,:2]])
        h=h[(abs(h[:,0])<26.50)&(h[:,1]>0)]
        h=h[np.argsort(h[:,0])]
        assert h[0,0]<-26 and h[-1,0]>26 and len(h)>45
        pts=np.vstack([h,(h[:-1]+h[1:])/2])
        err=abs(np.hypot(pts[:,0],pts[:,1]-a.crest(n)+radius)-radius)
        assert np.max(err)<.009,(n,np.max(err))
        if n==240:
            assert abs(stand.Center().z-main['Stand'].Center().z)<1e-5
            assert (stand.Center()-main['Stand'].Center()).Length<1e-4
            stand=main['Stand']
        for width in (10,12):
            key='Grip' if width==10 else 'Grip12'
            source=main if width==10 else wide
            items={'Trial':main['Trial'],'Grip':source['Grip'],'Belt':source['Belt']}
            def delta(points):
                return np.sqrt(radius**2-points[:,0]**2)+a.neck-radius-points[:,1]
            shift=max(0.,np.max(delta(v[key])))
            if shift<.0003:shift=0.
            bias=.002 if shift else 0.
            gaps={}
            for k,o in items.items():
                moved=o.translate((0.,0.,float(shift+bias)))
                assert not a.hit(moved,stand),(n,k)
                gap=moved.distance(stand)
                if k=='Grip':assert gap<.01,(n,gap)
                elif k=='Trial':assert gap>.50,(n,k,gap)
                else:assert gap>.05,(n,k,gap)  # 织带允许接触，现模型四周悬离，不模拟张力
                gaps[k]=round(max(0,gap-bias),3)
            x,z=v['Trial'].T
            outer=np.hypot(x,z+shift+radius-a.neck)-radius
            peak=np.max(outer)
            if n==240:assert abs(peak-14.483)<.002
            def space(x):
                return float(shift+np.sqrt(a.neck**2-x**2)-a.neck-(np.sqrt(radius**2-x**2)-radius))
            row=dict(circumference_mm=n,radius_mm=round(radius,4),width_mm=width,vertical_shift_mm=round(float(shift),3),
                  outer_radial_mm=round(float(peak),3),grip_centre_mm=round(space(0),3),grip_11mm_mm=round(space(11.),3),
                  stand_gap_mm=gaps,arc_mesh_error_mm=round(float(max(err)),5))
            print(row,flush=True)
            res.append(row)
    return {'stand_volume_cm3':round(simple.Volume()/1000,5),'stand_size_mm':mesh.extents.round(3).tolist(),
        'trial_g_at_1p01':{k:round(data('trial')['volume_cm3']*1.01+data('fit')['meshes'][k]['volume_cm3']*1.12,3)
                           for k in ('Grip','Grip12')},'placements':res}
if __name__=='__main__':
    path=root/'validation/arc.json'
    out=inspect()
    if '--save' in sys.argv:path.write_text(json.dumps(out,indent=2)+'\n')
    assert out==json.loads(path.read_text())
    print('PASS 220, 240 and 260 equivalent reference arcs, both strap widths, mesh profiles and no hard contact.')
