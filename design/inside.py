"""CAD-derived placement & exploded preview. Blender --background --python design/inside.py -- Inside [mesh-cache.json]."""
import sys,base64,gzip,struct,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
import bmesh
import numpy as np
cache=next((Path(a) for a in args if a.endswith('.json')),None)
if cache is None:
    data=(D/'Preview.html').read_text().split('const pack=',1)[1].split(';',1)[0]
else:data=cache.read_text()
src=json.loads(data)
buf=gzip.decompress(base64.b64decode(src['bin']))
exploded=scene=='Exploded'
objinfo=src['models']['Moon']
slate=mat('LPI',(.016,.145,.136),.44)
gold=mat('Contacts',(.87,.49,.079),.32)
foil=mat('Shield',(.62,.68,.665),.31,(15,.17,.027))
tin=mat('Solder',(.452,.488,.478),.38)
wrap=mat('Cell overwrap',(.805,.49,.12),.54,(8,.1,.016))
patch=mat('Ceramic',(.946,.831,.576),.45)
bronze=mat('Copper',(.639,.228,.052),.42)
blue=mat('BT band',(.034,.247,.352),.45)
gray=mat('Lettering',(.062,.111,.11))
for material,metallic in ((gold,.69),(tin,.8),(foil,.60),(bronze,.43)):
    material.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=metallic
palette={'PCB':slate,'U1':foil,'GNSS':patch,'J6':gold,'Pack':wrap,'GNSS_PSA':tin,'LTE':bronze,'Radio24':blue,
        'Lead1':peach,'Lead2':graphite,'Lead3':flax}
def height(k):
    if not exploded:return 0.
    if k in ('LTE','Radio24'):return 17.
    if k in ('GNSS','GNSS_PSA'):return 7.
    if k in ('Pack','Foam1','Foam2'):return 1.8
    return 0.
def load(k):
    tint,off,n=src['index'][objinfo[k]]
    arr=np.frombuffer(buf,dtype='<i2',offset=off,count=n//2).reshape(-1,6)
    vv=arr[:,:3].astype(float)/500
    vv[:,2]+=45.+height(k)
    material=palette.get(k,gold if k.startswith('Contact') else flax if k.startswith(('C','PSA','Foam')) else graphite)
    ob=make(k,vv.tolist(),np.arange(len(vv)).reshape(-1,3).tolist(),material)
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0035)
    bm.normal_update()
    for edge in bm.edges:
        if edge.is_manifold and edge.calc_face_angle(0.)>.55:edge.smooth=False
    bm.to_mesh(ob.data);bm.free()
    bevel=ob.modifiers.new('Soft reflection','BEVEL')
    bevel.angle_limit=.61;bevel.width=.09 if k in ['U1','GNSS'] else .033;bevel.segments=3
    ob.modifiers.new('Soft normals','WEIGHTED_NORMAL')
def loc(x,y,h):
    return Matrix.Rotation(math.radians(-12.56),4,'Y')@Vector([x,y,h+43.36])
def lettering(text,x,y,h,s,mat0):
    font=bpy.data.curves.new('Ink','FONT');font.body=text;font.size=s;font.align_x='CENTER';font.align_y='CENTER'
    ob=bpy.data.objects.new('Mark',font)
    bpy.context.collection.objects.link(ob);ob.data.materials.append(mat0)
    ob.rotation_euler.y=math.radians(-12.56);ob.location=loc(x,y,h);return ob
def pad(x,y,h,rx,ry,rz,material=gold):
    bpy.ops.mesh.primitive_cube_add(location=loc(x,y,h))
    ob=bpy.context.object;ob.scale=(rx/2,ry/2,rz/2);ob.rotation_euler.y=math.radians(-12.56)
    ob.data.materials.append(material)
def label():
    for p in csv.DictReader((D.parent/'hardware/Pads.csv').open(encoding='utf-8-sig')):
        if p['Layer']!='Top':continue
        x,y=float(p['Y (mm)'])-13.,15.5-float(p['X (mm)'])
        k=p['Designator']
        if k.startswith('TP'):
            bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.365,depth=.028,location=loc(x,y,.814),rotation=(0,math.radians(-12.56),0))
            bpy.context.object.data.materials.append(gold)
        elif k=='U1':
            if max(abs(x),abs(y))>10:pad(x,y,.832,.56 if abs(x)<10 else 1.05,1.05 if abs(x)<10 else .56,.064,tin)
        elif k in ('J3','J4','J5'):pad(x,y,.823,1.,.72,.046)
    # Labels and colour on the component envelopes are for identification only.
    lettering('Air8000A',-3.6,7.27,3.311,2.05,gray)
    lettering('G N S S',0,0,7.966,1.50,gray).location.z+=height('GNSS')
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.53,depth=.036,location=loc(-2.82,2.82,7.962)+Vector([0,0,height('GNSS')]),rotation=(0,math.radians(-12.56),0))
    bpy.context.object.data.materials.append(gold)
    lettering('A5   /   MOON',0,-6.88,3.311,1.02,gray)
    for t,y,s in [('215',-1.36,3.46),('m A h',-4.15,1.52),('3.7 V',-6.49,1.24)]:
        ob=lettering(t,0,0,0,s,gray)
        ob.rotation_euler.y=math.radians(16.72)
        ob.location=Matrix.Rotation(math.radians(16.72),4,'Y')@Vector([0,y,41.58+7.738])+Vector([0,0,height('Pack')])
for k in objinfo:
    if k in ['Grip','Cap','Shell','Belt']:continue
    if exploded and k.startswith(('RF','Lead')):continue
    load(k)
label()
if exploded:
    sc.render.resolution_x,sc.render.resolution_y=1296,1610
    cap,base,grip=product()
    cap.location.z=36;base.location.z=-13;grip.location.z=-25
    setup_lights((0,0,45),1.36)
    plane(-8)
    camera((-53,-189,134),(0,0,50.6),94)
else:
    product(mode='cut')
    setup_lights((0,0,43))
    plane(35.66)
    camera((13,-35,222),(0,0,45),76)
save(scene)
