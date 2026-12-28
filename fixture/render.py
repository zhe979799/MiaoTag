"""通过 Blender 从导出的夹具 STEP 建一幅分解图。运行 python fixture/render.py。"""
import sys,shutil,tempfile,json,csv,subprocess
from pathlib import Path
F=Path(__file__).resolve().parent
R=F.parent
def export(target):
    import cadquery as cq
    assembly=cq.Assembly.load(str(F/'Jig-fit.step'))
    pack={}
    for name,item in assembly.objects.items():
        if item.obj:
            v,faces=item.obj.tessellate(.017,.17)
            pack[name]=[[t.toTuple() for t in v],faces]
    assert len(pack)==63
    target.write_text(json.dumps(pack))
def draw(cache):
    sys.path.insert(0,str(R/'design'))
    import studio as st
    import bpy
    st.sc.render.resolution_x,st.sc.render.resolution_y=1400,1190
    st.plane(-6.88)
    st.setup_lights((15,13,6),1.5)
    st.camera((74,-103,108),(15.55,13.0,7.12),81.7)
    gold=st.mat('Gold',(.92,.528,.161),.3)
    aluminium=st.mat('Aluminium',(.518,.562,.557),.31)
    for shader,metal in [(gold,.58),(aluminium,.68)]:
        shader.node_tree.nodes.get('Principled BSDF').inputs['Metallic'].default_value=metal
    bases={'Nest':st.teal,'Plate':st.sea,'PCB':st.ink,'U1':aluminium,'J6':aluminium}
    def offset(k):
        return 0 if k=='Nest' or k.startswith('Post') else 14.5 if k=='Plate' or k.startswith('TP') else 5.7
    for k,(vv,ff) in json.loads(cache.read_text()).items():
        material=bases.get(k,aluminium if k.startswith('Post') else gold if k.startswith('TP') else st.porcelain if k.startswith('C') else st.graphite)
        ob=st.make(k,vv,ff,material)
        for p in ob.data.polygons:p.use_smooth=False
        ob.location.z=offset(k)
        if not k.startswith('TP'):
            b=ob.modifiers.new('Edge break','BEVEL');b.width=.064 if k in bases else .021
            b.segments=3;b.angle_limit=.54
    for row in csv.DictReader(open(R/'hardware'/'Pads.csv',encoding='utf-8-sig')):
        k=row['Designator']
        if row['Layer']=='Top' and (k.startswith('TP') or k in ('J3','J4','J5')):
            radius=.41 if k in ('TP1','TP2','TP3','TP4','TP5') else .50 if k.startswith('TP') else .38
            bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=radius,depth=.033,
                location=(float(row['X (mm)']),float(row['Y (mm)']),offset('PCB')+.817))
            bpy.context.object.data.materials.append(gold)
    for txt,y,size in [('Air8000A',12.63,2.66),('MOON     /    A5',9.96,1.05)]:
        bpy.ops.object.text_add(location=(16.35,y,offset('U1')+3.31))
        t=bpy.context.object;t.data.body=txt;t.data.size=size
        t.data.align_x='CENTER'
        t.data.materials.append(st.graphite)
    st.save('Fixture')
if __name__=='__main__':
    if '--' in sys.argv:draw(Path(sys.argv[-1]))
    else:
        with tempfile.TemporaryDirectory() as d:
            cache=Path(d)/'fixture.json'
            export(cache)
            subprocess.run([shutil.which('blender') or 'blender','-b','--factory-startup','-t','3','--python-exit-code','1','-P',str(Path(__file__).resolve()),'--','Fixture',str(cache)],check=True)
