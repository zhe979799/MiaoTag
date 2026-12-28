"""A5 离体充电夹具。剖切基准沿 PCB 法向，支撑面沿壳内弧。单位为毫米。"""
from model import *
# The PCB rear faces outward. Contact is made at the outer surface of its ENIG pad.
plate_z=32.56
pad_z=-.032
# 首韩 PG1.5x6.0mm-3.8-CJ 的高度基准在针管台阶的尾侧，尾柱 0.70 不计入。
free_height,working_height,limit_height=5.30,4.30,4.00
travel=round(free_height-working_height,3)
abut=pad_z-working_height
def die(u,v,r,h,H):return brd(pin(u,v,r,h,H))
def sleeve(p):
    x,y=p
    base=pin(x,y,.933,-9.55,-.90).fuse(pin(x,y,1.19,-9.84,-9.55),
        cq.Solid.makeCone(.933,.79,.62,V(x,y,-.90)))
    return brd(base.cut(pin(x,y,.653,-10.35,.40),pin(x,y,.786,-10.35,abut+.50)).clean())
def probe(p,release=0.):
    u,v=p
    assert 0.<=release<=travel
    centre=pad_z+release-.40
    s=pin(u,v,.30,abut-.70,abut).fuse(pin(u,v,.75,abut,abut+.50),
        pin(u,v,.60,abut+.50,abut+3.80),pin(u,v,.40,abut+3.80,centre),
        cq.Solid.makeSphere(.4,V(u,v,centre),angleDegrees1=-90))
    return brd(s.clean())
def seat():
    a=box(-13.00,-14.0,13.00,14.0,plate_z,42.8,3.25).intersect(ring(arc-.030)).clean()
    a=fil(a,'<Z',.73)
    # Counterbored *along the board axis*, even though the stand sits flat.
    for i in [1,2]:
        u,v=contact(i)
        a=a.cut(die(u,v,.995,-15.,-.12),die(u,v,1.275,-15.,-9.55))
    # Four sockets in the same orientation as the hard case posts.
    for x,y in lugs:
        a=a.cut(pin(x*.979,y,1.963,36.55,44.59))
    # Central inspection hole. The actual LED requires a transmitting grade of material.
    a=a.cut(box(-4.37,-3.28,5.20,5.77,31.50,43.,1.50))
    cut=box(-.54,-14.40,5.91,-5.54,32.01,33.79,.71)
    a=a.cut(cut)
    for sign in (-1.,1.):
        a=a.cut(box(sign*8.97-1.75,-15.,sign*8.97+1.75,15.,32.12,33.21,.33))
    # Identify the positive barrel by an engraved cross, negative by one stroke.
    for i in [1,2]:
        _,y,_=pcbxyz(*contact(i),0.)
        a=a.cut(box(-3.65,y-.19,-1.36,y+.19,plate_z-.12,plate_z+.33,.18))
        if i==1:a=a.cut(box(-2.70,y-1.16,-2.31,y+1.16,plate_z-.12,plate_z+.33,.18))
    return a.clean()
def tray_test():
    s=seat()
    assert len(s.Solids())==1 and s.isValid()
    shell=cq.importers.importStep(str(D/'Shell.step')).val()
    cap=cq.importers.importStep(str(D/'Cap.step')).val()
    parts={'Shell':(shell,'#195954'),'Tray':(s,'#c6b797')}
    for i in [1,2]:
        p=contact(i)
        parts['Sleeve'+str(i)]=(sleeve(p),'#e6e5ca')
        parts['Spring'+str(i)]=(probe(p),'#d49d32')
        parts['Pad'+str(i)]=(components()['Contact'+str(i)][0],'#b28448')
    clashes=interference(parts)
    print('nominal',clashes,flush=True)
    assert not clashes
    assert not hit(cap,s)
    guides=[parts['Sleeve'+str(i)][0] for i in [1,2]]
    off=shell.rotate(origin,(0.,0.,1.),180.)
    keys=[hit(off,p) for p in [s,*guides]]
    print('reversed',keys,flush=True)
    assert all(q>.048 for q in keys)
    gaps=[]
    for x in [-.10,0,.10]:
        for y in [-.10,0,.10]:
            a=shell.translate((x,y,.08))
            assert not hit(a,s),(x,y)
            for sl in guides:
                assert not hit(a,sl)
                gaps.append(a.distance(sl))
    for a in [-.26,.26]:
        r=shell.rotate(origin,(0.,0.,1.),a).translate((0.,0.,.08))
        assert not hit(r,s)
        for sl in guides:assert not hit(r,sl)
    # Sleeve and spring travel start on the normal to the board, not the desk.
    gaps_axis=[0.,.02,.10,.20,.40,.60,.85,.98,1.,1.02,1.20,1.37,1.86,2.63,3.52,4.12,4.96,5.45]
    for delta in gaps_axis:
        a=shell.translate(tuple(rotxyz(left,0.,0.,delta)))
        assert not hit(a,s),('insert',delta,hit(a,s))
        for i,sl in enumerate(guides,1):
            assert not hit(a,sl)
            spring=probe(contact(i),min(delta,travel))
            assert not hit(spring,a) and not hit(spring,sl)
            electrode=parts['Pad'+str(i)][0].translate(tuple(rotxyz(left,0,0,delta)))
            assert not hit(spring,electrode)
            assert abs(spring.distance(electrode)-max(0.,delta-travel))<1e-4
        print('axis',delta,'OK',flush=True)
    mesh=publish_stl('Dock',s)
    export_scene('Dock',parts)
    guides[0].exportStep(str(D/'Insulator.step'))
    # Lathe profile in the axial/radial plane. Nominal, no tool compensation.
    import ezdxf
    from ezdxf import units
    lathe=ezdxf.new("R2010",units=units.MM)
    half=[(.786,-9.84),(1.19,-9.84),(1.19,-9.55),(.933,-9.55),(.933,-.90),(.79,-.28),(.653,-.28),(.653,abut+.50),(.786,abut+.50)]
    lathe.modelspace().add_lwpolyline([(h+9.84,r) for r,h in half],close=True)
    lathe.set_modelspace_vport(height=7,center=(4.78,.80))
    lathe.saveas(D/'Insulator-profile.dxf')
    swept=cq.Workplane('XZ').polyline(half).close().revolve(360,(0.,0.),(0.,1.)).val()
    assert abs(swept.Volume()-guides[0].Volume())<1e-6
    desc=dict(reference='C56650143',free_height_mm=free_height,working_height_mm=working_height,
        limit_height_mm=limit_height,axial_path_mm=gaps_axis,shoulder_depth_mm=round(abut+.50+9.84,3),
        pitch_mm=round(abs(contact(1)[0]-contact(2)[0]),5),compression_mm=travel,
        guide_od_mm=1.866,guide_hole_mm=1.99,case_diameter_mm=2.50,seat_offset_mm=.03,
        slide_mm=.10,yaw_deg=.26,slide_clearance_min_mm=round(min(gaps),4),
        reverse_block_mm3=keys,nominal_hits=clashes,probe_angle=left,mesh=mesh)
    dump('dock.json',desc)
    print('PASS',desc)
if __name__=='__main__':tray_test()
