"""板厚极值、外沿余量与极限电池包同时存在时，回读装配并重新拟合三根同轴。
以下不推断加工良率。底面由六个支点定位，面内保持居中，顶部随板厚变化。
使用普锣每侧外扩 0.20 mm 的保守外形。胶厚、翘曲、焊料飞边与设备偏心未计入。
"""
from pathlib import Path
import sys,json,math
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'case'))
import model as m
def reroute(key,dx):
    wire=m.paths()[key]
    # RF5 与陶瓷共移，RF3/RF4 的 FPC 端固定，首段和两端切线均保持。
    wire[0]=[(m.np.array(t)+dx).tolist() for t in wire[0]]
    count=len(wire[1])
    for i,xyz in enumerate(wire[1]):
        f=1. if key=='RF5' else min(1.,max(0.,1.-i/(count-2)))
        wire[1][i]=(m.np.array(xyz)+dx*(f*f*(3.-2.*f))).tolist()
    return m.conductor(wire,.81)
def test_slot(raw):
    # 预装卡。按 4FF 长宽和 1.50 mm 的整座高度把卡口至出板方向连成扫掠体。
    # 这里只检查与其他底面器件的冲突，卡座内部、弹片高度、卡托倒角需实物复核。
    u,v,w,h,t,z=m.componentdata()['J6']
    assert abs(u-8.15)<.001 and abs(v-6.47)<.001 and w>h
    assert m.att('J6','C1')[0]<u<m.att('J6','C5')[0]
    def search(umin,umax):
        sweep=m.brd(m.box(umin,v-4.4,umax,v+4.4,z,0.))
        return {k:round(sweep.distance(raw[k]),4) for k,com in m.componentdata().items()
             if k!='J6' and com[-1]<0}
    flow=search(-12.3,u+6.15)
    nearest=min(flow,key=flow.get)
    assert flow[nearest]>.4,flow
    opposite=search(u-6.15,31.+12.3)
    blocked=sorted(k for k,v in opposite.items() if v==0.)
    assert 'R13' in blocked
    info={'approach':'-U to +U, before wiring and installation','bounds_mm':[-12.3,v-4.4,z,u+6.15,v+4.4,0.],
          'nearest':nearest,'gap_mm':flow[nearest],'other_direction_blocked_by':blocked}
    print('4FF',info,flush=True)
    if '--save' in sys.argv:(root/'validation'/'sim.json').write_text(json.dumps(info,indent=2)+'\n')
def run():
    doc=m.cq.Assembly.load(str(m.CASE/'Moon-fit.step'))
    raw={k:v.obj for k,v in doc.objects.items() if v.obj}
    assert len(raw)==74
    test_slot(raw)
    upper={k for k,v in m.componentdata().items() if v[-1]>0}|{'GNSS','GNSS_PSA'}
    plated={s['Designator'] for s in m.csvdata('CPL.csv') if s['Layer']=='Top'}
    assert len(plated)==17 and upper==plated|{'GNSS','GNSS_PSA'}
    results=[]
    for t in [.70,.90]:
        print('testing h=',t,flush=True)
        items=dict(raw)
        items['Pack']=m.pack(m.cellbody(m.pack_limit))
        dx=m.rotxyz(m.left,0.,0.,t-.80)
        for k in upper:items[k]=items[k].translate(tuple(dx))
        items['PCB']=m.brd(m.box(-.20,-.20,31.20,26.20,0.,t,1.95))
        info={}
        coax={'RF3','RF4','RF5'}
        for k in sorted(coax):
            items[k],info[k]=reroute(k,dx)
        assert min(d['Rmin_mm'] for d in info.values())>3.15
        changed=coax|upper|{'Pack','PCB'}
        # 矩形包络替换晶体管等细节。导孔与卡座定位柱不参与装配实体干涉。
        overlap=m.interference({k:(p,None) for k,p in items.items()},changed)
        print('clashes',overlap,flush=True)
        assert not overlap,overlap
        gaps={}
        for a,b in [('GNSS','Cap'),('RF3','U1'),('RF4','LTE'),('RF4','Pack'),
                    ('RF4','Cap'),('PCB','Shell'),('PCB','Pack'),('RF5','U1'),
                    ('RF3','LTE'),('RF4','Radio24')]:
            gaps[a+'/'+b]=round(items[a].distance(items[b]),4)
            print(a,b,gaps[a+'/'+b],flush=True)
        # 单独提取侧壁，排除底面 0.14 mm 胶台。同时验证 V- 的挡块。
        edge=m.brd(m.box(-.20,-.20,31.20,26.20,.10,t,1.95))
        gaps['board_sides/Shell']=round(edge.distance(items['Shell']),4)
        assert gaps['board_sides/Shell']>=.218,gaps
        assert gaps['RF4/Pack']>.235 and gaps['RF4/Cap']>.18
        assert gaps['RF4/Radio24']>.18 and gaps['RF4/LTE']>.255
        assert gaps['RF3/LTE']>.21 and gaps['RF5/U1']>.35
        assert gaps['GNSS/Cap']>.16 and gaps['PCB/Shell']>.085
        results.append(dict(PCB_mm=[31.4,26.4,t],Pack_mm=[m.pw,m.ph,m.pack_limit],
            gaps_mm=gaps,clashes=overlap,coax=info))
    if '--save' in sys.argv:(root/'validation'/'stack.json').write_text(json.dumps(results,indent=2)+'\n')
    print('PASS concurrent PCB height and outline extremes, oversize battery envelope, coax anchor adjustment')
if __name__=='__main__':run()
