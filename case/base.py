"""喵迹 A5 几何工具与装配输出。采用毫米。"""
from pathlib import Path
from functools import lru_cache
from itertools import combinations
import math, csv, sys, json
import cadquery as cq
from PIL import ImageColor
import trimesh
CASE=Path(__file__).resolve().parent
D=CASE
V=cq.Vector
cx,cy=0,0
def bead(body,edges,r):
    return cq.Workplane(obj=body).newObject(edges).fillet(r).val()
def box(x,y,X,Y,z,Z,r=0):
    a=cq.Workplane('XY',origin=((x+X)/2,(y+Y)/2,z)).box(X-x,Y-y,Z-z,centered=(True,True,False))
    return (a.edges('|Z').fillet(r) if r else a).val()
def pin(x,y,r,z,Z):
    return cq.Solid.makeCylinder(r,Z-z,V(x,y,z))
def fil(s,selector,r):
    return cq.Workplane(obj=s).edges(selector).fillet(r).val()
def csvdata(f):
    with open(CASE.parent/'hardware'/f,encoding='utf-8-sig') as h:return list(csv.DictReader(h))
pads={(p['Designator'],p['Pin']):[float(p[k]) for k in ('X (mm)','Y (mm)')] for p in csvdata('Pads.csv')}
@lru_cache(maxsize=512)
def bounds(a):return a.BoundingBox()
def size(a):
    b=bounds(a)
    return [round(getattr(b,k+'len'),3) for k in 'xyz']
def possible(a,b):
    m,n=bounds(a),bounds(b)
    return all(getattr(m,k+'max')>getattr(n,k+'min')+1e-6 and getattr(n,k+'max')>getattr(m,k+'min')+1e-6 for k in 'xyz')
def hit(a,b):
    if not possible(a,b):return 0
    v=a.intersect(b).Volume()
    return round(v,5) if v>1e-5 else 0
def interference(parts,selected=None):
    results={}
    for p,q in combinations(parts,2):
        if selected and not (p in selected or q in selected):continue
        v=hit(parts[p][0],parts[q][0])
        if v:results[p+'/'+q]=v
    return results
def tube(pts,r):
    solids=[]
    for a,b in zip(pts,pts[1:]):
        vec=V(*b)-V(*a)
        solids.append(cq.Solid.makeCylinder(r,vec.Length,V(*a),vec.normalized()))
    for p in pts[1:-1]:solids.append(cq.Solid.makeSphere(r,V(*p),angleDegrees1=-90))
    return solids[0].fuse(*solids[1:]).clean()
depth=.165
def motif(top):
    z=top-3
    def profile(start,segments):
        p=cq.Workplane('XY',origin=(cx,cy,z)).moveTo(*start)
        for s in segments:
            if len(s)==2:p=p.lineTo(*s)
            elif len(s)==4:p=p.threePointArc(s[:2],s[2:])
            else:p=p.bezier([s[:2],s[2:4],s[4:]],includeCurrent=True)
        return p.close().extrude(4.0).val()
    face=profile((-6.75,3.61),[
        (-6.79,4.19,-6.36,4.47,-5.87,4.13),(-3.69,2.64),
        (-2.66,2.79,-1.66,2.73,-.97,2.55),(.99,3.95),
        (1.54,4.31,1.98,4.08,1.98,3.54),(1.98,.8),
        (2.71,-1.98,.85,-3.14,-2.35,-3.14),
        (-5.79,-3.14,-7.23,-1.4,-6.63,1.12),(-6.75,3.61)])
    for u in (-4.26,-.44):
        eye=profile((u-.98,.11),[(u-.54,-.62,u+.64,-.60,u+.98,.11),
            (u+1.21,.58,u+.72,.85,u+.42,.54),(u+.19,.27,u-.2,.27,u-.45,.54),
            (u-.78,.89,u-1.19,.53,u-.98,.11)])
        face=face.cut(eye)
    nose=profile((-2.8,-.70),[(-2.8,-.42,-1.90,-.42,-1.90,-.70),
         (-1.90,-.87,-2.19,-1.15,-2.35,-1.15),(-2.51,-1.15,-2.8,-.87,-2.8,-.70)])
    tail=profile((2.97,2.91),[
        (3.06,3.94,3.91,4.35,4.86,3.94),
        (8.15,2.64,8.51,-3.87,2.46,-4.14),
        (.20,-4.24,-1.08,-4.13,-1.04,-3.92),
        (-1.,-3.72,3.0,-3.66,3.2,-.65),
        (3.31,.79,2.87,2.08,2.97,2.91)])
    return face.cut(nose),tail
def publish_stl(name,part,invert=False):
    assert part.isValid() and len(part.Solids())==1,name
    part.exportStep(str(D/(name+'.step')))
    a=part.rotate((0,0,0),(1,0,0),180) if invert else part
    b=a.BoundingBox()
    a=a.translate((-b.xmin,-b.ymin,-b.zmin))
    f=D/(name+'.stl')
    a.exportStl(str(f),tolerance=.004,angularTolerance=.115,relative=False,parallel=False)
    m=trimesh.load_mesh(f)
    # OCC may repeat the vertex at a tangency on the end radii. Only zero-area faces are removed.
    if not m.is_watertight:
        keep=m.nondegenerate_faces()
        assert max(m.area_faces[~keep],default=0)<1e-9
        m.update_faces(keep)
        m.export(f)
        m=trimesh.load_mesh(f)
    assert m.is_volume and m.is_watertight and len(m.split())==1
    assert abs(m.volume/a.Volume()-1)<.0015,(name,m.volume,a.Volume())
    desc=dict(volume_cm3=round(a.Volume()/1000,5),extents=m.extents.round(3).tolist(),
        closed=True,datum_mm=[round(i,4) for i in (b.xmin,b.ymin,b.zmin)],inverse_X=invert)
    print(name,desc,flush=True)
    return desc
def export_scene(tag,parts):
    scene=cq.Assembly(name='MiaoTag_A5_'+tag)
    for k,(shape,col) in parts.items():
        assert shape.isValid() and len(shape.Solids())==1,k
        scene.add(shape,name=k,color=cq.Color(*(v/255. for v in ImageColor.getrgb(col))))
    scene.export(str(D/(tag+'-fit.step')))
