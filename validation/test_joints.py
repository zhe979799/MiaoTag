"""回读铜箔与阻焊，核查三组射频和电池线焊接区的局部可用空间。
这是工艺验收包络，不是焊锡形状，不增补或编辑生产铜皮。
"""
from pathlib import Path
import sys,json,math,zipfile
import gerbonara
from test_stack import m,root,reroute
objects=['J1','J3','J4','J5']

def pads():
    result={}
    z=zipfile.ZipFile(root/'hardware/Gerber-A5.zip')
    for side,labels in [('T',objects[1:]),('B',objects[:1])]:
        for part in ('L','S','P'):
            suffix='.G'+side+part
            data=z.read(next(n for n in z.namelist() if n.endswith(suffix))).decode()
            flashes=gerbonara.GerberFile.from_string(data).objects
            for label in labels:
                for k in '123':
                    key=label+'.'+k
                    u,v=m.att(label,k)
                    nearby=[f for f in flashes if hasattr(f,'x') and math.dist((u,v),(f.x,f.y))<.015]
                    if part=='P':
                        assert not nearby
                        continue
                    assert len(nearby)==1
                    current=nearby[0]
                    (x,y),(X,Y)=current.bounding_box()
                    mm=tuple(round(d,6) for d in (X-x,Y-y))
                    if part=='L':
                        assert mm==((1.75,2.6) if side=='B' else (.82,.89) if k=='2' else (.74,1.21)),(key,mm)
                        result[key]=dict(uv=(current.x,current.y),copper=mm,
                          side=side,height=1.0 if side=='B' else (.80 if k=='2' else 1.30))
                    else:
                        result[key]['mask']=mm
                        assert all(.079<a-b<.083 for a,b in zip(mm,result[key]['copper']))
    return result

def jig(footprints,t):
    frames={}
    for key,p in footprints.items():
        ref,n=key.split('.')
        bottom=ref=='J1'
        cable='Lead'+n if bottom else 'RF'+ref[1]
        u,v=p['uv'];w,h=p['copper'];z=p['height']
        if bottom:
            # V 方向外侧 1.10 mm 让出给已包覆绝缘层的邻线。实装需避免焊料向外爬高。
            part=m.brd(m.box(u-.60,v-h/2,u+.60,v+.20,-z,0.))
        else:
            part=m.brd(m.box(u-w/2,v-h/2,u+w/2,v+h/2,t,t+z))
        frames[key]=(cable,'PCB',part)
    for i in (3,4,5):
        cable='RF'+str(i)
        end=m.paths()[cable][-1][-1]
        if i==5:
            # 通向陶瓷侧面。U=10.50 与 GNSS 边齐。
            u,v,z=m.bxyz(end)
            assert abs(u-10.5)<.002
            z+=t-.8
            solid=m.brd(m.box(u-1.55,v-.70,u,v+.70,z-.60,z+.60))
        else:
            x,y,z=end
            rad=51.38 if i==3 else 51.26
            L=1.9 if i==3 else 1.4
            Y=(y-.70,y+.70) if i==3 else (y-1.2,y+.7)
            height=1.15 if i==3 else 1.05
            angle=math.atan2(x,z)+(.25/(rad-height/2) if i==3 else 0)
            solid=m.polar_slab(angle,L,rad-height,height,*Y)
        frames['ANT'+str(i)]=(cable,['LTE','Radio24','GNSS'][i-3],solid)
    return frames

def inspect(items,frames):
    bounds={name:m.bounds(obj) for name,obj in items.items()}
    checks={}
    for key,(cable,host,part) in frames.items():
        near={}
        a=m.bounds(part)
        assert abs(part.distance(items[host]))<.002,(key,host,part.distance(items[host]))
        for name,item in items.items():
            if name in (host,cable):continue
            b=bounds[name]
            if any(getattr(a,k+'min')>getattr(b,k+'max')+.6 or getattr(b,k+'min')>getattr(a,k+'max')+.6 for k in 'xyz'):continue
            d=part.distance(item)
            if d<.6:near[name]=round(d,4)
        checks[key]=near
    return checks

def check():
    footprints=pads()
    doc=m.cq.Assembly.load(str(m.CASE/'Moon-fit.step'))
    stock={k:v.obj for k,v in doc.objects.items() if v.obj}
    upper={k for k,v in m.componentdata().items() if v[-1]>0}|{'GNSS','GNSS_PSA'}
    records={}
    for t in (.7,.8,.9):
        raw=dict(stock)
        raw['Pack']=m.pack(m.cellbody(m.pack_limit))
        delta=m.rotxyz(m.left,0.,0.,t-.8)
        for key in upper:raw[key]=raw[key].translate(tuple(delta))
        raw['PCB']=m.brd(m.box(-.20,-.20,31.20,26.20,0.,t,1.95))
        for key in ['RF3','RF4','RF5']:raw[key],_=reroute(key,delta)
        frames=jig(footprints,t)
        if t==.8:
            # 旧方式若把整块 J1 都作为 1 mm 高可自由堆锡区，会影响相邻引线。
            bad=[]
            for n in (1,2,3):
                u,v=footprints['J1.'+str(n)]['uv']
                obj=m.brd(m.box(u-.875,v-1.3,u+.875,v+1.3,-1.,0.))
                for j in (1,2,3):
                    if j!=n and m.hit(obj,raw['Lead'+str(j)]):bad.append((n,j))
            print('Full-pad 1mm keep-out conflicts',bad,flush=True)
            assert bad==[(2,1),(3,2)]
            name='Joints'
            if '--save' in sys.argv:
                m.export_scene(name,{k.replace('.','_'):(g,'#B05434' if k.startswith('J1') else '#14675C' if '.' in k else '#C18A3B') for k,(_,_,g) in frames.items()})
            gauges=m.cq.Assembly.load(str(m.CASE/(name+'-fit.step')))
            loaded={k.replace('_','.'):v.obj for k,v in gauges.objects.items() if v.obj}
            assert len(loaded)==len(frames)==15
            for label,(wire,term,part) in frames.items():
                g=loaded[label]
                assert g.isValid() and len(g.Solids())==1 and abs(g.Volume()-part.Volume())<1.e-6
                assert (g.Center()-part.Center()).Length<1.e-5
                frames[label]=(wire,term,g)
        checks=inspect(raw,frames)
        assert len(checks)==15 and min(v for gap in checks.values() for v in gap.values())>=.22,checks
        assert not m.interference({n:(g,None) for n,(_,_,g) in frames.items()})
        for n,(wire,host,g) in frames.items():
            if n.startswith('ANT') or n.startswith('J1') or n.endswith('.2'):
                assert g.distance(raw[wire])<1e-5,n
        # 两个屏蔽焊盘需要编织层左右展开。不把电缆外被当焊料，也不推断其电气接通。
        print(t,checks,flush=True)
        records[str(t)]=checks
    return dict(pads=footprints,near_mm=records,cutoff_mm=.6)

if __name__=='__main__':
    report=check()
    dest=root/'validation'/'joints.json'
    if '--save' in sys.argv:
        dest.write_text(json.dumps(report,indent=2)+'\n')
    assert json.loads(dest.read_text())==json.loads(json.dumps(report))
