"""逐孔核对烧录针板、实际阻焊/铜层、焊盘和两端压缩；排除未建模的板底焊锡高度。"""
from pathlib import Path
import sys,json,math,csv
import numpy as np
from scipy import ndimage
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'fixture'))
import jig as j
from test_board import layer,pads,S,pix
from itertools import combinations
base=j.D
def drill():
    doc=j.ezdxf.readfile(base/'Plate.dxf')
    assert doc.units==j.ezdxf.units.MM
    radii={}
    for ent in doc.modelspace():
        if ent.dxftype()=='LWPOLYLINE':
            assert ent.closed
            continue
        assert ent.dxftype()=='CIRCLE'
        radii[tuple(ent.dxf.center)[:2]]=ent.dxf.radius
    assert len(radii)==14
    for pt in j.guides:assert radii[pt]==1.53
    for pt in j.screws:assert radii[pt]==1.65
    data=list(csv.reader((base/'Pins.csv').open(encoding='utf-8-sig')))[1:]
    mask=layer('GTS') & layer('GTL') & ~layer('GTP')
    clear=ndimage.distance_transform_edt(mask)/S
    info={}
    holes={}
    for name,net,u,v,x,y,bore,_ in data:
        xx,yy=float(u),float(v)
        assert abs(float(x)+j.U-xx)<.00001 and abs(float(y)+j.V-yy)<.00001
        assert abs(radii[xx,yy]*2-float(bore))<1e-6
        n,a,b,side=pads[name,'1']
        assert net==n and side=='T' and math.dist([xx,yy],[a,b])<.002
        r=round(float(clear[pix(xx,yy)]),4)
        # 20 微米栅格留 35 微米取整余量，直径不超过 0.38，径向误差预算 0.14。
        assert r>.035+.19+.14,(name,r)
        info[name]=dict(uv_mm=[xx,yy],radius_mm=r)
        holes[name]=[xx,yy]
    pitch=min(math.dist(holes[a],holes[b]) for a,b in combinations(holes,2))
    assert len(info)==10 and pitch>1.02
    gaps=[]
    bottom=ndimage.distance_transform_edt(~(layer('GBS')|layer('GBP')))/S
    for x,y,X,Y in j.supports:
        row,col=pix(x,Y)
        last,end=pix(X,y)
        possible=round(float(np.min(bottom[row:last+1,col:end+1])),3)
        gaps.append(possible)
    print('support gaps to mask/paste',gaps,flush=True)
    assert min(gaps)>.185,gaps
    return dict(needle=info,min_pitch_mm=round(pitch,5),web_mm=round(pitch-j.dia,5),bottom_mask_gap_mm=gaps)
def solids(report):
    doc=j.cq.Assembly.load(str(base/'Jig-fit.step'))
    bodies={k:v.obj for k,v in doc.objects.items() if v.obj}
    assert len(bodies)==63 and all(q.isValid() and q.Volume()>0 for q in bodies.values())
    for tag,pt in j.labels().items():
        sh=bodies[tag]
        assert math.dist(sh.Center().toTuple()[:2],pt)<.001
        assert abs(sh.BoundingBox().zmin-.80)<.0002
        assert abs(sh.distance(bodies['PCB']))<.0002
        assert sh.distance(bodies['Plate'])>.003
    assert not j.m.interference({k:(a,None) for k,a in bodies.items()})
    routed=j.cq.Assembly.load(str(base/'Wired-fit.step'))
    harness={k:v.obj for k,v in routed.objects.items() if v.obj}
    extra={'Coax3','Coax4','Coax5','Lead1','Lead2','Lead3'}
    assert set(harness)==set(bodies)|extra
    assert not j.m.interference({k:(a,None) for k,a in harness.items()})
    for name in extra:
        lead=harness[name]
        assert lead.isValid()
        bb=lead.BoundingBox()
        # The three coax ends clear the full fixture footprint, the three leads leave below it.
        if name=='Coax3':assert bb.xmax>31-j.U+.5
        if name=='Coax4':assert bb.ymax>26-j.V+.5
        if name=='Coax5':assert bb.xmin<j.U-.5
        if name.startswith('Lead'):assert bb.zmin<j.base_z-1.
    report['wired_solids']=len(harness)
    report['heights']=[]
    for z in (.70,.80,.90):
        shapes=j.parts(z)
        # J1 的三线垂直向下穿槽。各临时同轴沿屏蔽一侧出线，曲率半径需满足样线要求。
        for k in ('1','2','3'):
            x,y=j.m.att('J1',k)
            shapes['Lead'+k]=(j.pin(x,y,.39,-10.,0.),None)
        for i in (3,4,5):
            lead,info=j.temporary(i,z)
            print('RF',i,info['Rmin_mm'])
            assert info['Rmin_mm']>3.25
            shapes['Coax'+str(i)]=(lead,None)
            if z==.8:report.setdefault('test_leads',{})['J'+str(i)]=info
        conflicts=j.m.interference(shapes)
        print('PCB thickness',z,conflicts,flush=True)
        assert not conflicts,conflicts
        if z==.8:
            for k in bodies:assert abs(shapes[k][0].Volume()-bodies[k].Volume())<.0005
            for k in harness:
                source=shapes[k][0]
                assert abs(source.Volume()-harness[k].Volume())<.0008
                assert math.dist(source.Center().toTuple(),harness[k].Center().toTuple())<.0005
        free={k:round(min(shapes[k][0].distance(shapes[n][0]) for n in ['Nest','Plate','Post1','Post2',*j.labels()]),4) for k in sorted(extra)}
        assert min(free.values())>.04,free
        travel=round(z+j.reach-j.seat,3)
        scale=round(shapes['Plate'][0].distance(shapes['U1'][0]),3)
        assert .8<=travel<=1 and scale>=.79
        report['heights'].append(dict(t=z,stroke_mm=travel,top_gap_mm=scale,lead_to_jig_mm=free))
    # 最坏外形，板按焊盘定位。如果针尖偏离铜心超过 0.14，重新校准，不能靠外框贴死定位。
    pcb=j.box(-.20,-.20,31.2,26.2,0,.90,1.95)
    assert not j.m.hit(pcb,bodies['Nest'])
    assert j.box(-.20,-.20,31.2,26.2,.205,.90,1.95).distance(bodies['Nest'])>.199
    report['solids']=len(bodies)
    return report
if __name__=='__main__':
    out=solids(drill())
    if '--save' in sys.argv:(root/'validation'/'jig.json').write_text(json.dumps(out,indent=2)+'\n')
    print('PASS 10 guide holes, actual Gerber lands, 5 underside supports, 63 bare fixture assembly solids, 69 wired, 3 board thicknesses')
