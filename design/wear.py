"""Sitting adult cat sizing model. All dimensions and transforms are in mm."""
import sys, random, math, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
import numpy as np
from math import sqrt,exp,radians
from mathutils import noise
random.seed(147)
rng=np.random.default_rng(551)
def material(name,c,r=.66,b=(2,.21,.16)):
    return mat(name,c,r,b)
fur=material('Cinnamon',(.56,.245,.090))
furlight=material('Ginger',(.695,.353,.154))
pale=material('Butter',(.847,.580,.317))
milkwhite=material('Warm white',(.892,.823,.691))
white=material('Milk',(.93,.904,.838))
stripe=material('Tabby',(.305,.112,.034))
choc=material('Mouth',(.112,.048,.032))
rim=material('Umber',(.067,.031,.017))
inner=material('Shell pink',(.695,.300,.196),.56)
pink=material('Sandalwood',(.63,.167,.133),.60,(4.,.27,.085))
pupil=mat('Obsidian',(.0023,.004,.0042),.173)
iris=mat('Honey green',(.227,.293,.093),.29,(3.,.14,.036))
edge=mat('Olive',(.169,.167,.058),.34)
thread=mat('Whiskers',(.94,.862,.714),.48)
catchlight=mat('Window',(.98,.990,.98),.22)
catchlight.node_tree.nodes.get('Principled BSDF').inputs['Emission Color'].default_value=(.9,.94,1.,1.)
catchlight.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=1.32
plaster=mat('Cream cyclorama',(.692,.675,.597),.97)
hair_sources=[]
def ball(name,pt,rad,m,rot=(0,0,0),sub=2,coat=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=56,ring_count=32,location=pt)
    ob=bpy.context.object
    ob.name=name
    ob.data.transform(Matrix.Diagonal((*rad,1)))
    ob.rotation_euler=rot
    ob.data.materials.append(m)
    for p in ob.data.polygons:p.use_smooth=True
    if coat:hair_sources.append((ob,coat))
    return ob
def loft(name,rows,m=fur,hair=0,fn=None,n=184,slices=9):
    # Catmull–Rom splines across anatomical sections, each defined by centre and half widths.
    rows=np.array(rows)
    vertices=[];faces=[]
    for i in range(len(rows)-1):
        a,b,c,d=[rows[max(0,min(len(rows)-1,k))] for k in (i-1,i,i+1,i+2)]
        for j in range(slices+(1 if i==len(rows)-2 else 0)):
            u=j/slices
            z,x,y,w,h=.5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u**2+(-a+3*b-3*c+d)*u**3)
            for ix in range(n):
                t=ix*2*pi/n
                X=x+w*sin(t);Y=y-h*cos(t)
                vertices.append(fn(X,Y,z,t) if fn else (X,Y,z))
                count=len(vertices)-1
                if count>=n:
                    q=count+1 if ix<n-1 else count-n+1
                    faces.append((count-n,q-n,q,count))
    faces.append(tuple(reversed(range(n))))
    faces.append(tuple(range(len(vertices)-n,len(vertices))))
    ob=make(name,vertices,faces,m)
    if hair:hair_sources.append((ob,hair))
    return ob
def stroke(name,points,width,m,radii=None):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D'
    data.bevel_depth=width;data.bevel_resolution=3;data.resolution_u=9
    spline=data.splines.new('BEZIER');spline.bezier_points.add(len(points)-1)
    for i,p in enumerate(points):
        v=spline.bezier_points[i];v.co=p
        v.handle_left_type='AUTO';v.handle_right_type='AUTO'
        if radii:v.radius=radii[i]
    ob=bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(ob);ob.data.materials.append(m)
    return ob
def cat_body():
    torso=loft('Chest',[(-248,0,44,42,45),(-233,0,44,74,75),(-178,0,43,84,87),
        (-112,0,23,76,76),(-77,0,14,65,65),(-47,0,8,56,55),(-27,0,2,47,46),
        (-16,0,0,39,39),(-10,0,0,37.45,37.45),(-5,0,0,37,37),(3,0,0,37,37),
        (11,0,0,37.65,37.65),(16,0,0,38.7,38.7),(24,0,-1.1,40.5,41.5),
        (37,0,-1.0,43,43),(51,0,0,37,39)],furlight,2.42)
    torso.data.materials.append(white)
    torso.data.materials.append(pale)
    torso.data.materials.append(fur)
    for f in torso.data.polygons:
        x,y,z=f.center; mid=abs(x+3.*math.sin(z*.058))
        if y<-12 and mid < 15.5+.19*max(-128.,min(128.,-z))+7.0*math.exp(-((z+60)/32)**2):
            f.material_index=1
        elif y>2:f.material_index=3
        elif y<-14 and mid<25.-.12*z:f.material_index=2
    for sg in (-1,1):
        limb=loft('Foreleg',[(-257,sg*30,-32,17,22),(-247,sg*30,-31,19.5,24),
            (-216,sg*31,-24,16,20),(-168,sg*34,-16,21,23),(-114,sg*43,-7,26,35),
            (-82,sg*43,-3,19,29),(-55,sg*35,-1,10,20)],fur,2.1)
        ball('Front paw',(sg*28,-45,-250),(20,27,14),white,coat=1.9)
        ball('Thigh',(sg*56,62,-192),(47,65,73),fur,coat=2.6)
def head_func(x,y,z,t):
    if cos(t)>0:
        # Concave orbital rims and the arch of the muzzle.
        y+=4.9*exp(-((abs(x)-20.85)/11.95)**2-((z-62)/10.0)**2)
        y-=4.1*exp(-(x/7.5)**2-((z-58)/16)**2)
    return (x,y,z)
def head():
    h=loft('Forehead and cheeks',[(20.,0,-15,12,14),(23.5,0,-12,24.1,24.75),
        (31,0,-7,38.6,35.75),(42,0,-2.7,49.25,42.68),(53,0,-1.,53.9,45.55),
        (64,0,0,53.9,46.5),(74,0,1.,52.,46.5),(86,0,2.,48.9,44.0),
        (95.,0,3.8,42.35,39.5),(102.,0,5.5,34.0,32.75),
        (108,0,6.3,19,21),(109.8,0,6.1,4,4)],furlight,2.2,head_func,272,11)
    for m in [fur,pale,milkwhite,stripe,white]:h.data.materials.append(m)
    for f in h.data.polygons:
        x,y,z=f.center;d=abs(x)
        if z<31 and y<-10:f.material_index=5
        elif y<0 and z<53.0-.0057*(d-14)**2:f.material_index=2
        if y>0 and z>66:f.material_index=1
        if y<-24 and z<88 and d<max(0,9.-.31*(z-53)+1.6*math.sin(z*.14)):
            f.material_index=3
        if y<-16 and z>76 and z<105 and d>1:
            u=(z-76)
            for k,g in [(5.+.18*u,75.),(13.5+.29*u,81.),(24+.34*u,87.)]:
                if abs(d-k)<.8+max(0,z-g)*.074 and z>g+1.6*math.sin(x*.44):
                    f.material_index=4 if z<93 else 1
        if d>32 and z<74 and y<15:
            for k in (0,1):
                if abs(z-(48+11*k+.29*(y+30)))<1.5+.043*(d-32) and d>34+3*k:
                    f.material_index=1 if d<39 else 4
    for sg in (-1,1):
        # A softly rounded tapered pinna with a recessed, warmer front.
        def earface(x,y,z,t):
            if cos(t)>0:
                v=(z-73)/68
                y+=6.45*max(0,cos(t))**1.85*math.sin(v*pi)
            y+=sg*(x-38*sg)*.30
            return (x,y,z)
        e=loft('Ear',[(72,sg*32,3,20,9),(83,sg*33.5,1.7,22.4,11.6),
                  (94,sg*36.2,3.8,20.75,11.44),(107,sg*41.25,6.0,15.9,9.85),
                  (121,sg*47,8.7,10.4,6.45),(133,sg*51.1,10.5,5.32,3.72),
                  (138.4,sg*52.89,11.8,2.64,2.08),(139.8,sg*53.14,11.96,.66,.63)],fur,1.85,earface,144,8)
        e.data.materials.append(pale);e.data.materials.append(inner)
        for p in e.data.polygons:
            x,y,z=p.center
            if z<90:continue
            mid=35.+(z-92)*.406
            aw=(135-z)*.365
            if p.normal.y<-.16 and abs(abs(x)-mid)<aw+1.45:
                p.material_index=1 if abs(abs(x)-mid)>aw-2.2 or z<96 else 2
        eyes(sg)
    ball('Chin',(0,-40,27.7),(16.7,14.3,7.84),milkwhite,coat=1.25)
    for sg in (-1,1):
        ball('Whisker pad',(sg*11.48,-43.16,39.12),(15.88,14.18,11.37),white,(.1,sg*.085,sg*.21),coat=.82)
        stroke('Mouth',[(0,-56.3,39.7),(sg*1.87,-55.93,35.28),(sg*7.2,-54.32,32.65),(sg*14.7,-49,32.9)],.51,choc,[.74,1.0,.89,.18])
        for row in range(3):
            for col in range(4):
                x=10.45+col*3.47+row*1.25
                z=43.1-row*3.87+.155*col
                y=-43.36-14.06*sqrt(max(0.,1.-((x-11.48)/15.88)**2-((z-39.12)/11.37)**2))
                ball('Follicle',(sg*x,y,z),(.49,.48,.5),pale)
    loft('Rose nose',[(41.4,0,-57.,.66,1.4),(43.3,0,-57,3.43,2.45),
        (47.23,0,-56.26,8.22,3.45),(49.43,0,-55.43,7.34,2.18),
        (50.0,0,-54.7,4.7,1.32)],pink,0.,n=68)
    for sg in [-1,1]:
        ball('Nostril',(sg*5.18,-58.4,46.4),(1.58,1.12,.67),choc,(0.,sg*.3,0.))
        for i in range(12):
            x=13.6+i%3*3.0
            z=36.6+(i%5)*1.5
            y=-54.86+random.uniform(-1.5,.65)
            drop=-14+i*2.58
            endx=sg*random.uniform(64.,103.)
            stroke('Whisker',[(sg*x,y,z),(sg*(x+14),y-7.,z+drop*.31+2.8),
                (endx*.63,y-7.2+random.uniform(-6,6),z+drop*.73+4.73),
                (endx,y+random.uniform(-17,13),z+drop)],.158,thread,[1,.88,.55,.08])
        for i in range(4):
            stroke('Brow',[(sg*(20+i*2),-38.,77+i*.6),(sg*(25+i*3.5),-39.6,88.+i*2.5),
                (sg*(36+i*5.8),-37+i,94.+i*3.5)],.12,thread,[.96,.69,.08])
def eyes(sg):
    pre=set(sc.objects)
    # Eye centres separated by 42 mm. Shaft points toward the camera on the near eye.
    ball('Eye rim',(0,.75,0),(11.72,6.03,9.44),rim,(0,-sg*.142,0))
    ball('Iris',(0,-.03,0),(10.70,5.86,8.66),iris,(0,-sg*.135,0))
    ball('Gaze',(1.3,-4.12,-.28),(4.67,2.47,7.51),pupil,(0,-sg*.05,.081))
    ball('Glint',(-1.97,-6.31,3.78),(1.24,.57,1.17),catchlight)
    ball('Glint',(3.98,-6.15,1.69),(.5,.32,.51),catchlight)
    stroke('Upper lid',[(sg*-10.81,-1.14,-1.4),(sg*-6.8,-2.62,5.58),(sg*.45,-2.73,8.03),
        (sg*6.53,-2.31,7.68),(sg*12.01,-.94,3.0)],.957,rim,[.38,.75,1.0,.9,.3])
    stroke('Lower lid',[(sg*-10.31,-.83,-1.55),(sg*-6.63,-2.57,-6.56),
        (sg*.5,-2.5,-8.45),(sg*6.86,-1.94,-6.31),(sg*11.9,-1.02,2.78)],.759,choc,[.48,.91,.89,.71,.11])
    place(set(sc.objects)-pre,Matrix.Rotation(sg*.278,4,'Z'),(sg*21.0,-39.32,62.7))

def coats():
    # Geometry strands are distributed in proportion to face area, then tapered
    # along a low-speed groom. This does not change the measured mould or webbing.
    for ob,d in hair_sources:
        m=ob.data;m.calc_loop_triangles()
        co=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get("co",co)
        ns=np.empty_like(co);m.vertices.foreach_get("normal",ns)
        tri=np.empty(len(m.loop_triangles)*3,np.int32)
        m.loop_triangles.foreach_get("vertices",tri)
        tri=tri.reshape(-1,3)
        co=co.reshape(-1,3);ns=ns.reshape(-1,3)
        idx=np.empty(len(tri),np.int32);m.loop_triangles.foreach_get("material_index",idx)
        pts=co[tri];a=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)*.5
        if ob.name=='Chest':a[pts[:,0,2]<-137]=0
        if ob.name.startswith('Foreleg'):a[pts[:,0,2]<-135]=0
        if sum(a)<=1:continue
        size=int(np.sum(a)*(1.14 if fast else 2.65))
        choice=rng.choice(len(a),size,p=a/np.sum(a))
        pick=tri[choice]
        matpick=idx[choice]
        uv=rng.random((size,2))
        uv[(uv[:,0]+uv[:,1])>1]=1.-uv[(uv[:,0]+uv[:,1])>1]
        weights=np.concatenate([uv,1-np.sum(uv,axis=1).reshape(size,1)],axis=1)
        root=(co[pick]*weights[:,:,None]).sum(axis=1)
        normal=(ns[pick]*weights[:,:,None]).sum(axis=1)
        def norm(q):return q/np.maximum(1e-6,np.linalg.norm(q,axis=1)[:,None])
        normal=norm(normal)
        direction=np.tile([0.,0.,-1.],(size,1))
        length=d*rng.uniform(.65,1.68,(size,1))
        if ob.name.startswith('Ear'):
            direction[:,2]=1.;length[matpick==2]*=.33
        elif ob.name.startswith('Forehead'):
            direction[:,0]=root[:,0]/42
            direction[:,1]=.67
            direction[:,2]=np.tanh((root[:,2]-64)*.32)+.038
            length[(abs(root[:,0])<36)&(root[:,1]<-25)&(abs(root[:,2]-62)<14)]*=.31
            length[(root[:,2]>35)&(root[:,2]<61)&(abs(root[:,0])>36)]*=1.64
        elif ob.name.startswith('Chest'):
            length[(abs(root[:,2])<6)]*=.20
            length[(abs(root[:,2])<22)&(abs(root[:,2])>=6)]*=.63
            length[(abs(root[:,2])>=22)]*=1.42
        direction=norm(direction-normal*(direction*normal).sum(axis=1)[:,None])
        direction=norm(direction+rng.normal(0,.207,(size,3)))
        perp=norm(np.cross(direction+rng.normal(0,.26,(size,3)),normal))
        wide=(.245 if fast else .124)*rng.uniform(.57,1.36,(size,1))
        root-=normal*.072
        mid=root+(.45*normal+.34*direction)*length
        tip=root+(.51*normal+.84*direction+rng.normal(0,.07,(size,3)))*length
        m=bpy.data.meshes.new("Short coat");v=np.stack([root-perp*wide,root+perp*wide,mid+perp*wide*.57,mid-perp*wide*.57,tip],axis=1).reshape(-1,3)
        m.vertices.add(len(v));m.vertices.foreach_set("co",v.astype(np.float32).ravel())
        corners=np.tile([0,1,2,3,3,2,4],(size,1))+np.arange(size)[:,None]*5
        m.loops.add(size*7);m.loops.foreach_set("vertex_index",corners.astype(np.int32).ravel())
        m.polygons.add(size*2)
        m.polygons.foreach_set("loop_start",(np.arange(size)[:,None]*7+np.array([0,4])).astype(np.int32).ravel())
        for material in ob.data.materials:m.materials.append(material)
        m.materials.append(furlight)
        for j in range(len(m.materials)-1):
            if m.materials[j] in (stripe,fur,pale):matpick[(matpick==j)&(rng.random(size)<.115)]=len(m.materials)-1
        m.polygons.foreach_set("material_index",np.repeat(matpick,2).astype(np.int32))
        m.update()
        hair=bpy.data.objects.new('Fine coat',m)
        bpy.context.collection.objects.link(hair)
        hair.matrix_world=ob.matrix_world
        hair.visible_shadow=False
        hair.visible_diffuse=False
        hair.visible_glossy=False

def assembly():
    cat_body()
    bpy.context.view_layer.update()
    oldset=set(sc.objects)
    head()
    bpy.context.view_layer.update()
    place(set(sc.objects)-oldset,Matrix.Rotation(-.686,4,'Z')@Matrix.Rotation(.006,4,'X'),(-2.8,-3.2,.2))
    place(oldset,Matrix.Rotation(-.39,4,'Z'))
    bpy.context.view_layer.update()
    if 'bare' not in args:coats()
def add_device(legacy=False,theta=.52):
    oldset=set(sc.objects)
    product(legacy)
    textile(legacy=legacy)
    bpy.context.view_layer.update()
    place(set(sc.objects)-oldset,Matrix.Rotation(theta,4,'Z') @ Matrix.Rotation(pi/2,4,'X'))
def draw_cat():
    assembly()
    camera_pos=(14,-656,82)
    if scene in ('Compare','Profile'):
        before=list(sc.objects)
        tip=1.405 if scene=='Profile' else .50
        add_device(legacy=True,theta=tip)
        bpy.context.view_layer.update()
        place(list(sc.objects),Matrix.Identity(4),(-108,0.,0.))
        for ob in before:
            dup=ob.copy()
            sc.collection.objects.link(dup)
            dup.location.x+=216.
        before=set(sc.objects)
        add_device(theta=tip)
        place(set(sc.objects)-before,Matrix.Identity(4),(108.,0.,0.))
        sc.render.resolution_x,sc.render.resolution_y=1760,1100 if scene=='Compare' else 668
        targetpt=(0,0,23) if scene=='Compare' else (0,0,4.55)
        cam=camera_pos
        scale=456.
    else:
        add_device(theta=.47 if scene=='Wear' else 1.35)
        sc.render.resolution_x,sc.render.resolution_y=1320,1440
        targetpt=(-4.6,0,26.5)
        cam=camera_pos
        scale=274.
    bpy.ops.mesh.primitive_plane_add(size=4000,location=(0,192.,0),rotation=(pi/2,0,0))
    bpy.context.object.data.materials.append(plaster)
    setup_lights((0,-28,48),4.65 if scene in ("Compare","Profile") else 3.55)
    camera(cam,targetpt,scale)
    sc.cycles.samples=4 if fast else 12
    sc.render.resolution_percentage=41 if fast else 100
    save(scene)
if __name__=='__main__':draw_cat()

