"""Blender 4.5 in background. Use the actual A7 meshes. No animal fit is implied."""
import bpy, math, sys, json, random, os
from mathutils import Matrix
from pathlib import Path
from mathutils import Vector, Euler
from math import cos,sin,pi
D=Path(__file__).resolve().parents[2]/'case'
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
sc.render.threads_mode='FIXED';sc.render.threads=2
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
