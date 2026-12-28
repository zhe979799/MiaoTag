"""喵迹 A5 全弧机身。X 沿颈圈，Y 跨织带。两件平直内件各有独立基准。
所有焊盘位置来自嘉立创 EDA 的 Pads.csv，48 个贴装包络从 CPL 生成。
"""
from base import *
from math import radians,degrees,cos,sin,hypot,pi,asin
import numpy as np
# Nominal curved saddle, including room for the compliant carrier + band.
neck=240/(2*pi)
floor=neck+.66
arc=floor+1.38
R=52.68
wall=.85
LL,LR=23.65,24.08
length=LL+LR
width=33.54
L,H=length*.5,width*.5
left,right=-12.56,16.72
plane=43.36
boardT=.80
pw,ph,pt=17.80,29.14,7.72
packZ=41.58
pack_limit=8.22
bt_deg=12.80
x0=15.5
y0=13.0
origin=(0.,0.,0.)
axis=(0.,1.,0.)
def ring(r,w=80.):
    return cq.Solid.makeCylinder(r,w,V(0,-w/2,0),V(0,1,0))
def turn(s,theta):return s.rotate(origin,axis,theta)
def brd(s):
    return turn(s.translate((-x0,-y0,plane)).rotate(origin,(0,0,1),-90),left)
def rotxyz(theta,x,y,z):
    a=radians(theta)
    return np.array([x*cos(a)+z*sin(a),y,z*cos(a)-x*sin(a)])
def pcbxyz(u,v,h):
    return rotxyz(left,v-y0,x0-u,plane+h)
def packxyz(x,y,h):
    return rotxyz(right,x,y,packZ+h)
def bxyz(pos):
    u,v,z=rotxyz(-left,*pos)
    return np.array([x0-v,u+y0,z-plane])
def pack(s):
    return turn(s.translate((0,0,packZ)),right)
def att(ref,n='1'):return pads[ref,str(n)]
def contact(i):return att('J2',i)
def slot(label,dx=0):
    return brd(pin(*contact(label),1.25+dx,-8,.28))
DIM={'U1':(22.4,22.4,2.50),'J6':(10.50,12.55,1.50),'U2':(6.10,5.00,1.85),'D1':(5.3,2.85,2.15),
     'Q2':(2.70,3.10,1.25),'Q1':(2.70,3.10,1.25),'BZ1':(9.50,9.20,2.10),'LED1':(1.65,.85,.90),'C4':(1.7,.95,.90),
     'C1':(2.15,1.35,1.45),'C2':(2.15,1.35,1.45),'C3':(3.40,1.80,1.90),'C7':(3.40,1.80,1.90),
     'D2':(1.74,.91,.80),'L1':(1.14,.65,.68)}
def componentdata():
    data={}
    for row in csvdata('CPL.csv'):
        k=row['Designator']
        u,v=[float(row['Mid '+a][:-2]) for a in 'XY']
        w,h,t=DIM.get(k,(1.22,.75,.66) if k[0]=='D' else (1.12,.64,.65))
        if int(row['Rotation'])%180:w,h=h,w
        z=boardT if row['Layer']=='Top' else -t
        data[k]=[u,v,w,h,t,z]
    assert len(data)==48
    return data
def pcb_blank():
    pcb=box(0.,0.,31.,26.,0.,boardT,1.75)
    return pcb.cut(pin(12.29,11.14,.4,-.2,1.1),pin(3.99,2.14,.50,-.2,1.1)).clean()
def cellbody(t):
    cell=box(-pw/2,-ph/2,pw/2,ph/2,0,t,.65)
    return fil(cell,'%Line and (not |Z)',.48)
@lru_cache(maxsize=2)
def components():
    body={'PCB':(brd(pcb_blank()),'#155956')}
    for k,(u,v,w,h,t,z) in componentdata().items():
        cl={'U1':'#b5c2c2','J6':'#b9aa80','D1':'#383f41','BZ1':'#283337','LED1':'#e77757'}.get(k)
        s=box(u-w/2,v-h/2,u+w/2,v+h/2,z,z+t)
        body[k]=(brd(s),cl or ('#beaa83' if k.startswith('C') else '#455255'))
    for pin_no in [1,2]:
        body['Contact'+str(pin_no)]=(brd(pin(*contact(pin_no),1.10,-.032,0)),'#c18a3b')
    body['Pack']=(pack(cellbody(pt)),'#e0af54')
    body['GNSS']=(brd(box(10.5,8,20.5,18,3.45,7.95,.35)),'#e7d9ba')
    return body
def e_radius(e):return hypot(e.Center().x,e.Center().z)
# A full arc continues into two larger contact radii. Analytic offsets retain wall thickness.
ztoe=36.14
def profile(s):
    from math import sqrt,atan2
    r1,r2,r3,r4=6.6,27.5,2.31,4.75
    cen=sqrt((arc+r1)**2-(ztoe+r1)**2)
    def step(A,B,t):return np.array(A)+(np.array(B)-np.array(A))*t
    def side(sign,x):
        A=(sign*cen,ztoe+r1)
        B=(sign*cen,ztoe+r2)
        C=(sign*(x-r3),B[1]-sqrt((r2-r3)**2-(x-r3-cen)**2))
        D=(sign*(x-r4),sqrt((R-r4)**2-(x-r4)**2))
        return [(step((0,0),A,(arc+s)/(arc+r1)),A),((sign*cen,ztoe+s),B),
            (step(B,C,(r2-s)/(r2-r3)),C),((sign*(x-s),C[1]),None),
            ((sign*(x-s),D[1]),D),(step((0,0),D,(R-s)/(R-r4)),(0,0))]
    lt,rt=side(-1,LL),side(1,LR)
    path=rt+[(lt[i][0],lt[i-1][1] if i else (0,0)) for i in reversed(range(len(lt)))]
    w=cq.Workplane('XZ',origin=(0,H-s,0)).moveTo(*path[0][0])
    for i,(a,c) in enumerate(path):
        b=path[(i+1)%len(path)][0]
        if c is None:
            w=w.lineTo(*b)
        else:
            v=(np.array(a)+b)*.5-c
            m=c+v*(np.linalg.norm(np.array(a)-c)/np.linalg.norm(v))
            w=w.threePointArc(m,b)
    return w.close().extrude(width-2*s).val()
@lru_cache(maxsize=32)
def raw(s=0.,side=2.16):
    obj=profile(s)
    es=[e for e in obj.Edges() if abs(abs(e.Center().y)-H+s)<.01 and e.Length()>25]
    obj=bead(obj,es,side-s)
    assert obj.isValid() and len(obj.Solids())==1
    return obj.clean()
def skin():return raw().cut(raw(wall)).clean()
def quick():
    s=skin()
    print('V',round(s.Volume(),3),size(s),s.BoundingBox().zmin)
    a=components()
    for k in ["PCB","Pack","BZ1","D1","GNSS","J6","C1","U2","U1","Q1","Q2","C8","C3","C7"]:
        o=a[k][0]
        gap=s.distance(o)
        if gap<.6 or k in ('PCB','U1','Pack','GNSS'):
            print(k,'shell',round(gap,3),'hit',hit(s,o))
    print('pack/board',a['Pack'][0].distance(a['PCB'][0]))
    print('ports',[pcbxyz(*contact(i),0).round(2) for i in (1,2)])
    print('rf',[pcbxyz(*att(k,2),1.20).round(2) for k in ['J3','J4','J5']])
    print('cell contacts',[bxyz(packxyz(-6.5,ph/2,4)).round(2)])


def polar_slab(mid,size,r,t,lo,hi):
    angle=size/(r+.5*t)/2
    def end(a):return (65*sin(a),65*cos(a))
    sector=cq.Workplane('XZ',origin=(0,hi,0)).polyline([(0,0),end(mid-angle),end(mid+angle)]).close().extrude(hi-lo).val()
    return sector.intersect(ring(r+t)).cut(ring(r)).clean()
def paths():
    # First pair is the exposed land. Subsequent groups are Bezier control points in mm.
    return json.loads((CASE/'ports.json').read_text())
def conductor(sections,d):
    start,end=[V(*p) for p in sections[0]]
    lines=[cq.Edge.makeLine(start,end)]
    for segment in sections[1:]:
        p=[end]+[V(*xyz) for xyz in segment]
        end=p[-1]
        curve=cq.Edge.makeBezier(p)
        assert curve.tangentAt(0).dot(lines[-1].tangentAt(1))>.99999
        lines.append(curve)
    path=cq.Wire.assembleEdges(lines)
    pl=cq.Plane(origin=start,normal=lines[0].tangentAt(0))
    mesh=cq.Workplane(pl).circle(.5*d).sweep(path,isFrenet=True).val()
    assert len(mesh.Solids())==1 and mesh.isValid()
    radius=1./max(seg.curvatureAt(j/400.) for seg in lines[1:] for j in range(401))
    return mesh,dict(od_mm=d,length_mm=round(path.Length(),3),Rmin_mm=round(radius,3),
        land_mm=round(lines[0].Length(),3),from_mm=np.round(start.toTuple(),4).tolist(),
        to_mm=np.round(end.toTuple(),4).tolist())
def antennas():
    return {'LTE':(polar_slab(-.014,36.80,51.38,.32,-14.51,-6.31),'#ce8147'),
        'Radio24':(polar_slab(radians(bt_deg),8.20,51.26,.45,-2.,14.20),'#319182')}
def payload():
    parts={**components(),**antennas()}
    desc={}
    for k,P in paths().items():
        rf=k.startswith('RF')
        wire,desc[k]=conductor(P,.81 if rf else .72)
        parts[k]=(wire,'#343f44' if rf else ('#c15d49','#414349','#ebb543')[int(k[-1])-1])
    return parts,desc
def harness_check():
    parts,data=payload()
    solid=skin()
    for k in ['LTE','Radio24',*data]:
        o=parts[k][0]
        den=sorted((round(o.distance(item),4),key) for key,(item,c) in parts.items()
            if key!=k and possible(o,item))
        print(k,data.get(k,{}).get('Rmin_mm'),round(o.distance(solid),4),den[:6],flush=True)
    print('hits',interference({**parts,'body':(solid,None)},selected=set(data)|{'LTE','Radio24'}))

# Removable TPU carrier is asymmetric. A full-thickness bridge covers J2.
lugs=[(-8.88,-8.91),(8.88,-8.91),(-8.88,8.91),(7.48,8.91)]
def catch(dx,y,void=False):
    k=.12 if void else 0.
    edge=[(0,.42),(1.02+k,.42),(1.02+k,-.46+1.30*k),(1.50+k,-.68+k),
        (1.50+k,-.89),(1.10+k,-1.31-k),(0,-1.31-k)]
    post=cq.Workplane('XZ',origin=(0,y,arc)).polyline(edge).close().revolve(360,(0,0),(0,1))
    return turn(post.edges('%Circle').fillet(.092 if void else .095).val(),degrees(asin(dx/arc)))
def band(w=10):
    return ring(floor+1.29,w).cut(ring(floor+.09)).intersect(box(-26,-10,26,10,20,48)).clean()
@lru_cache(maxsize=2)
def keep(w=10):
    assert w in (10,12)
    hw=(w+.68)*.5
    a=box(-11.85,-11.57,11.85,11.57,27.,47.,2.53)
    a=a.cut(box(-5.99,-6.53,5.26,15.,25.,50.,1.86))
    bridge=box(-4.43,-13.19,5.93,-6.02,27.,47.,2.1)
    a=a.fuse(bridge).intersect(ring(arc-.08)).cut(ring(neck)).clean()
    edges=[e for e in a.Edges() if e.BoundingBox().zmax<=neck+.001
        and all(abs(hypot(p.x,p.z)-neck)<1.e-4 for p in [e.startPoint(),e.endPoint()])]
    a=bead(a,edges,.29)
    a=a.cut(box(-25,-hw,25,hw,25,45).cut(ring(floor))).clean()
    es=[e for e in a.Edges() if abs(abs(e.Center().y)-hw)<.01
        and e.geomType()=='CIRCLE' and e.Length()>4.3 and abs(e_radius(e)-floor)<.29]
    if len(es)>0:a=bead(a,es,.23)
    for x,y in lugs:a=a.cut(catch(x,y,True))
    return a.clean()
# Split at a constant radius. The two parts are bonded after electrical and RF trials.
joint=46.78
seam=.105
engraving=.118
def crown():
    a=raw().cut(raw(wall)).cut(ring(joint+seam/2)).clean()
    logos=[art.cut(ring(R-engraving)) for art in motif(R)]
    return a.cut(*logos).clean()
rests=[(.22,3.76,1.68,7.58),(.22,17.33,1.68,20.23),(29.35,11.29,30.77,14.19),
      (29.35,15.92,30.77,17.53),(19.53,21.81,21.08,23.27),(17.07,.34,19.42,1.92)]
def standoffs():
    ext=raw(.415)
    tabs=[]
    for x,y,X,Y in rests:
        obj=brd(box(x,y,X,Y,-6.,-.14,.28))
        tabs.append(obj.intersect(ext))
    # 普锣板边±0.20。U 向直壁本就离板 0.42，去掉三个侵入直壁的挡边。
    # V 负边挡块移至距板边 0.42。定位用六个胶片台与焊盘对位，不能塞紧壳体。
    tabs.append(brd(box(17.29,-.96,19.23,-.42,-6,.88,.16)).intersect(ext))
    for y in [-8.45,8.45]:
        tabs.append(pack(box(-3.88,y-2.04,3.88,y+2.04,-3.,-.37,.96)).intersect(ext))
    return [a for a in tabs if a.Volume()>.03]
def adhesives():
    thin={'GNSS_PSA':(brd(box(10.90,8.55,20.10,17.45,3.30,3.45,.51)),'#bfc9b1')}
    for k,(a,b,w,h) in enumerate(rests):
        thin['PSA'+str(k+1)]=(brd(box(a+.09,b+.09,w-.09,h-.09,-.14,0.,.26)),'#dfd4ba')
    for k,y in enumerate([-8.45,8.45]):
        thin['Foam'+str(k+1)]=(pack(box(-3.66,y-1.89,3.66,y+1.89,-.37,0,.8)),'#dfd4ba')
    return thin
@lru_cache(maxsize=1)
def cradle():
    shell=skin().intersect(ring(joint-seam/2)).clean()
    shell=shell.fuse(*(catch(*a) for a in lugs)).clean()
    shell=shell.fuse(*standoffs()).clean()
    return shell.cut(slot(1),slot(2)).clean()
def test_shell():
    full,data=payload()
    for k,item in [('Grip',keep()),('Alt',keep(12)),('Shell',cradle()),('Cap',crown())]:
        print(k,size(item),item.isValid(),len(item.Solids()),item.Volume(),flush=True)
        if k!='Alt':full[k]=(item,None)
    full.update(adhesives())
    full['Belt']=(band(),None)
    issues=interference(full,{'Grip','Belt','Cap','Shell',*adhesives()})
    print('clashes',issues,flush=True)
    if not issues:print('gap',cradle().distance(full['Pack'][0]))

def parts_for(w=10):
    p,data=payload()
    return {**p,**adhesives(),'Shell':(cradle(),'#185952'),'Cap':(crown(),'#ebe7d7'),
        'Grip':(keep(w),'#62a095'),'Belt':(band(w),'#5c938a')},data
def dump(tag,value):
    (D/tag).write_text(json.dumps(value,ensure_ascii=False,indent=2))
def seal_test(grip):
    # 48 probes at the rim plus two at the centre of the pogo apertures.
    lines=[]
    for k in [1,2]:
        x,y=contact(k)
        for t in np.arange(24)*math.pi/12:
            lines.append(brd(pin(x+1.155*cos(t),y+1.155*sin(t),.032,-8.,-.12)))
        lines.append(brd(pin(x,y,.032,-8.,-.12)))
    solid=cq.Compound.makeCompound(lines).intersect(grip)
    mm=sorted(o.Volume()/(pi*.032**2) for o in solid.Solids())
    assert len(mm)==50 and min(mm)>.51,(len(mm),min(mm))
    return round(min(mm),3)
def separation(act,keys):
    pairs=[]
    for a,b in combinations(keys,2):
        s,t=act[a][0],act[b][0]
        if componentdata()[a][-1]*componentdata()[b][-1]<0:continue
        m,n=bounds(s),bounds(t)
        if max(getattr(m,c+'min')-getattr(n,c+'max') for c in 'xyz')>.90:continue
        if max(getattr(n,c+'min')-getattr(m,c+'max') for c in 'xyz')>.90:continue
        pairs.append([round(s.distance(t),4),a,b])
    return sorted(pairs)[:10]
def release():
    data,lines=parts_for()
    assert all(p.isValid() and len(p.Solids())==1 for p,c in data.values())
    overlap=interference(data)
    assert not overlap,overlap
    print('Complete assembly OK',len(data),flush=True)
    spare={**data,'Belt':(band(12),None),'Grip':(keep(12),None)}
    alt=interference(spare,{'Grip','Belt'})
    assert not alt,alt
    tests={'Belt10':seal_test(keep()),'Belt12':seal_test(keep(12))}
    print('Keeper tests',tests,flush=True)
    seams=round(cradle().distance(data['Cap'][0]),4)
    assert seams>.09,seams
    shells=cq.Compound.makeCompound([data[k][0] for k in ['Shell','Cap']])
    # The smooth wall is sufficient for determining the minimum clearances
    # to the laminate and packages outside the bonded shelves.
    cl={}
    for k in ['PCB','U1','U2','Q1','Q2','J6','BZ1','D1','C3','C7','Pack','GNSS','LTE','Radio24',*lines]:
        cl[k]=round(shells.distance(data[k][0]),4)
        print(k,'wall',cl[k],flush=True)
    assert min(cl.values())>.095,cl
    pairs=separation(data,list(componentdata()))
    assert min(pairs)[0]>.28,pairs
    print('nearest pairs',pairs,flush=True)
    distances={}
    for a,b in [('Pack','PCB'),('Pack','GNSS'),('Pack','Radio24'),('Pack','LTE'),
                ('LTE','GNSS'),('GNSS','Radio24'),('Radio24','LTE'),('Pack','RF4'),
                ('U1','RF5'),('Lead3','Lead2'),('Lead1','Lead2'),('Lead1','Lead3'),
                ('U1','GNSS'),('LTE','PCB'),('D3','RF5'),('RF3','LTE'),('RF4','Radio24'),('RF3','U1'),('RF4','LTE')]:
        distances[a+'/'+b]=round(data[a][0].distance(data[b][0]),4)
    print('selected clearances',distances,flush=True)
    assert distances['Pack/RF4']>.46 and distances['RF4/LTE']>.31
    assert all(v['Rmin_mm']>(3.25 if k.startswith('RF') else 1.50) for k,v in lines.items())
    opening={}
    for s in (1,2):
        opening[str(s)]=dict(pcb_uv_mm=contact(s),centre_mm=pcbxyz(*contact(s),0.).round(5).tolist(),
            diameter_mm=2.50)
        assert not hit(slot(s,-.02),cradle())
    probes=dict(axis_out=rotxyz(left,0.,0.,-1.).round(6).tolist(),pads=opening)
    out={k:publish_stl(k,data[k][0],k=='Cap') for k in ['Shell','Cap','Grip']}
    out['Grip12']=publish_stl('Grip12',keep(12))
    print('export assembly',flush=True)
    export_scene('Moon',data)
    worn=cq.Compound.makeCompound([data[k][0] for k in ['Shell','Cap','Grip']])
    coords=np.array([p.toTuple() for p in worn.tessellate(.008,.077)[0]])
    maxrad=np.hypot(coords[:,0],coords[:,2]).max()-neck
    ext=np.ptp(coords,axis=0)
    assert np.max(abs(ext-[length,width,R-ztoe]))<.012,ext
    assert abs(maxrad-(R-neck))<.012,maxrad
    report={'meshes':out,'shell_area_mm2':round(raw().Area(),3),'nominal_wall_mm':wall,'logo_mm':engraving,
        'clearance_mm':cl,'selected_mm':distances,'closest_mm':pairs,'strap_cover_min_mm':tests,
        'n_solids':len(data),'clashes':overlap,'alt_clashes':alt,'seam_clearance_mm':seams,
        'axis':[0.,0.,0.],'neck':neck,'floor':arc,'R':R,'theta':[left,right],'pcb_mm':[31.,26.,boardT],
        'pack_mm':[pw,ph,pt],'packZ':packZ,'pcbZ':plane,'pack_max_mm':[pw,ph,pack_limit],'bt_deg':bt_deg,'extents':ext.round(3).tolist(),'max_radial_mm':round(maxrad,3),
        'centre_mm':round(R-neck,3),'wires':lines,'dock':probes}
    dump('fit.json',report)
    print('PASS',len(data),'bodies in Moon-fit.step',report['extents'],report['max_radial_mm'])
if __name__=='__main__':release()
