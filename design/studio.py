"""Blender 4.5 in background. Use the actual A5 meshes. No animal fit is implied."""
import bpy, math, sys, json, random, os
from mathutils import Matrix
from pathlib import Path
from mathutils import Vector, Euler
from math import cos,sin,pi
D=Path(__file__).resolve().parents[1]/'case'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
fast='test' in args
scene=args[0] if len(args) else 'Studio'
target=D.parent/'visuals'
target.mkdir(exist_ok=True)
info=json.loads((D/'fit.json').read_text()) if (D/'fit.json').exists() else None
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.samples=4 if fast else 15
sc.cycles.use_denoising=True
sc.render.threads_mode='FIXED';sc.render.threads=3
sc.render.resolution_x,sc.render.resolution_y=(1500,980)
sc.render.resolution_percentage=42 if fast else 100
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Workshop')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.45
def mat(name,c,rough=.48,bump=None):
    a=bpy.data.materials.new(name)
    a.use_nodes=True
    shader=a.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value=(*c,1)
    shader.inputs['Roughness'].default_value=rough
    if bump:
        n=a.node_tree.nodes
        coords=n.new('ShaderNodeTexCoord')
        noise=n.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=bump[0]
        noise.inputs['Detail'].default_value=2.2
        normal=n.new('ShaderNodeBump')
        normal.inputs['Strength'].default_value=bump[1];normal.inputs['Distance'].default_value=bump[2]
        a.node_tree.links.new(coords.outputs['Object'],noise.inputs['Vector'])
        a.node_tree.links.new(noise.outputs['Fac'],normal.inputs['Height'])
        a.node_tree.links.new(normal.outputs['Normal'],shader.inputs['Normal'])
    return a
teal=mat('Juniper',(.015,.114,.118),.39,(9,.22,.044))
porcelain=mat('Porcelain',(.857,.784,.642),.38,(8,.26,.021))
peach=mat('Persimmon',(.808,.267,.114),.38,(8,.26,.021))
graphite=mat('Graphite',(.036,.046,.047),.54,(10,.25,.041))
sea=mat('Sea glass',(.296,.590,.47),.54,(11,.33,.02))
soft=mat('Mist',(.09,.276,.245),.55,(11,.2,.04))
fabric=mat('Woven',(.119,.296,.282),.67,(10,.7,.16))
silk=mat('Warp',(.259,.45,.348),.76,(14,.6,.12))
yarn=mat('Edge',(.196,.413,.345),.64,(8,.7,.13))
flax=mat('Thread',(.779,.704,.502),.73,(11,.65,.084))
milk=mat('Plaster',(.64,.615,.538),.89,(1.8,.7,.087))
sage=mat('Counter',(.56,.646,.607),.86,(3.3,.45,.11))
ink=mat('Intaglio',(.037,.173,.158),.50)
def plane(z):
    bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,z))
    bpy.context.object.data.materials.append(sage)

def import_body(file,m,offset,flip=False,inkdepth=None,radial=False):
    bpy.ops.wm.stl_import(filepath=str(file))
    ob=bpy.context.object
    verts=ob.data.vertices
    q=Matrix.Diagonal((1,-1,-1,1)) if flip else Matrix.Identity(4)
    ob.data.transform(Matrix.Translation(offset)@q)
    ob.data.update()
    ob.data.materials.append(m)
    if inkdepth is not None:
        ob.data.materials.append(ink)
        for p in ob.data.polygons:
            z=math.hypot(p.center.x,p.center.z) if radial else p.center.z
            if radial:
                if p.normal.z>.88 and all(abs(math.hypot(verts[j].co.x,verts[j].co.z)-inkdepth)<.02 for j in p.vertices):p.material_index=1
            elif p.normal.z>.994 and abs(z-inkdepth)<.009:p.material_index=1
    beve=ob.modifiers.new('Soft moulding highlights','BEVEL')
    beve.width=.040;beve.segments=3;beve.angle_limit=.73
    ob.modifiers.new('Soft normals','WEIGHTED_NORMAL')
    return ob
def product(old=False,mode='all',split=0.,color=None):
    path=D if not old else D.parent.parent/'MiaoTag-A4'/'case'
    data=json.loads((path/'fit.json').read_text())['meshes'] if old else info['meshes']
    cap,base,clip=('Cap-Air','Shell','Grip-10') if old else ('Cap','Shell','Grip')
    org=(21.5,12.90,-(240/(2*pi)+2.28+2.83)) if old else (0,0,0)
    color=color or (porcelain if old else sea)
    top,depth=(11.385,.165) if old else (info['R'],info['logo_mm'])
    objs=[]
    for k,material in [(cap,color),(base,teal),(clip,soft)]:
        if mode=='cut' and k==cap or mode=='nobelt' and k==clip:continue
        datum=data[k]['datum_mm']
        sign=-1 if k==cap else 1
        vec=Vector([datum[0],datum[1]*sign,datum[2]*sign])-Vector(org)
        obj=import_body(path/(k+'.stl'),material,vec,k==cap,top-depth-org[2] if k==cap else None,not old)
        obj.location.z+=split*(1 if k==cap else -1 if k==clip else 0)
        objs.append(obj)
    return objs
def make(name,v,f,m):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(v,[],f);mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(m)
    for p in ob.data.polygons:p.use_smooth=True
    return ob
def draw(path,width,shade,slices=2):
    data=bpy.data.curves.new('Fibre','CURVE');data.dimensions='3D'
    data.bevel_depth=width;data.bevel_resolution=slices
    for pts in path:
        spline=data.splines.new('POLY');spline.points.add(len(pts)-1)
        spline.points.foreach_set('co',[x for p in pts for x in (*p,1.)])
    ob=bpy.data.objects.new('Fibre',data)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(shade)

def place(group,rot,p=(0,0,0)):
    M=Matrix.Translation(Vector(p)) @ rot
    for o in group:o.matrix_world=M @ o.matrix_world
def band_radius(angle,legacy):
    # C2-continuous lift over the tracker seat. Bisection in belt.py sets the inner circumference to 240 mm.
    return radius_at(angle,legacy)
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from belt import radius_at
def textile(w=10,span=pi,dz=0,legacy=False):
    # Webbing uses millimetre coordinates along the arc and across its width.
    def xyz(s,y,h=0):
        angle=s/39.78;r=band_radius(angle,legacy)+.6+h
        return (r*sin(angle),y,dz+r*cos(angle))
    lo,hi=-w/2,w/2
    outline=[]
    for y,z,a in [(hi-.38,.22,0),(lo+.38,.22,pi/2),(lo+.38,-.22,pi),(hi-.38,-.22,pi*1.5)]:
        for k in range(6):outline.append((y+.38*cos(a+k*pi/10),z+.38*sin(a+k*pi/10)))
    nv=len(outline);ns=512
    v=[xyz(span*(2*i/ns-1)*39.78,y,z) for i in range(ns+1) for y,z in outline]
    f=[(i*nv+j,(i+1)*nv+j,(i+1)*nv+(j+1)%nv,i*nv+(j+1)%nv) for i in range(ns) for j in range(nv)]
    mesh=make('10 mm reference',v,f,fabric)
    if fast or scene=='Wear' or scene=='Compare':return
    yarns=[];ribs=[];stitch=[]
    for sgn in (-1,1):
        for j in range(-12,13):
            line=[xyz(i*.10,j*.316+.03*sin(i*.8),sgn*(.59+.057*sin(i*.83+j*pi))) for i in range(-int(397*min(1.47,span)),int(397*min(1.47,span))+1)]
            yarns.append(line)
        for j in range(-int(105*min(1.48,span)),int(105*min(1.48,span))+1):
            ribs.append([xyz(j*.378+.07*sin(k*.6),k*.083,sgn*(.603+.066*cos(k*.825+j*pi))) for k in range(-51,52)])
        for j in range(4):
            yarns.append([xyz(i*.1,sgn*(4.04+j*.168),.577-j*.033+.016*sin(i*1.4)) for i in range(-int(394*span),int(394*span)+1)])
        for j in range(-int(17*span),int(17*span)):
            stitch.append([xyz(j*2.24+.175*k,sgn*4.08,.6+.116*sin(pi*k/9)) for k in range(10)])
    draw(yarns,.090,yarn,1);draw(ribs,.079,silk,1);draw(stitch,.091,flax,2)
def aim(o,t):
    o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(p,v,s,ton=(1,1,1)):
    bpy.ops.object.light_add(type='AREA',location=p)
    l=bpy.context.object
    l.data.shape='DISK';l.data.size=s;l.data.energy=v
    l.data.color=ton
    aim(l,point)
def camera(where,t,scale):
    bpy.ops.object.camera_add(location=where)
    c=sc.camera=bpy.context.object
    aim(c,t)
    c.data.clip_end=6000;c.data.type='ORTHO';c.data.ortho_scale=scale

def setup_lights(point0,scale=1.):
    global point
    point=point0
    for p,w,r,c in [((-47,-63,88),107000,58,(1.,.94,.84)),((72,32,76),92000,49,(1.,1.,1.)),
        ((39,-52,5),19500,58,(.87,.95,1.)),((-64,22,15),34500,40,(.92,.98,.94))]:
        light(Vector(point)+Vector(p)*scale,w*scale**2,r*scale,c)
def save(name):
    sc.render.filepath=str(target/(name+('-quick' if fast else '')+'.png'))
    bpy.ops.render.render(write_still=True)
def studio():
    setup_lights((0,0,44))
    plane(-45)
    if scene in ['Studio','Side','Peel','Flat']:
        product(split=9.0 if scene=='Peel' else 0.)
        textile(dz=-11 if scene=='Peel' else 0)
        if scene=='Studio':camera((57,-155,171),(0,0,41.2),91)
        elif scene=='Side':
            bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,38,0),rotation=(pi/2,0,0))
            bpy.context.object.data.materials.append(sage)
            bpy.ops.mesh.primitive_cylinder_add(vertices=384,radius=37.77,depth=34,location=(0,0,0),rotation=(pi/2,0,0))
            g=bpy.context.object;g.data.materials.append(milk)
            m=g.modifiers.new('Round','BEVEL');m.width=2.2;m.segments=8
            g.modifiers.new('Soft normals','WEIGHTED_NORMAL')
            camera((3,-146,57),(0,0,38.47),89)
        elif scene=='Peel':camera((45,-102,76),(0,0,43.0),106)
        else:camera((0,-.1,220),(0,0,45),88)
    elif scene=='Pair':
        for i,old in enumerate([True,False]):
            before=set(sc.objects)
            product(old)
            textile(legacy=old)
            place(set(sc.objects)-before,Matrix.Rotation(0.,4,'Z'),(0,19.4-i*39,0))
        camera((27,-133,173),(0,0,44),115)
    elif scene=='Back':
        plane(0)
        obj=product()
        place(obj[:2],Matrix.Rotation(pi,4,'X'),(0,14.8,52.69))
        place(obj[2:],Matrix.Rotation(pi,4,'X'),(-2,-17.5,40.19))
        camera((14,-69,153),(0,0,8),102)
    save(scene)
if __name__=='__main__':studio()

