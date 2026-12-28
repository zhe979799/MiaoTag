"""独立回读整机，验证成品包高度上限，导出绝缘占位块。不允许靠挤压电池合盖。"""
from model import CASE,cq,pt,pw,ph,cellbody,pack,packZ,pack_limit,possible,hit,publish_stl,dump,json,math
def release():
    assemblies=cq.Assembly.load(str(CASE/'Moon-fit.step'))
    inserts={k:v.obj for k,v in assemblies.objects.items() if v.obj}
    assert len(inserts)==74 and set(inserts)>={'RF4','Pack','Shell','Cap','Foam1','Foam2','PCB','GNSS'}
    old=inserts.pop('Pack')
    assert abs(old.Volume()-cellbody(pt).Volume())<1e-3
    solid=cellbody(pack_limit)
    maxi=pack(solid)
    assert old.cut(maxi).Volume()<1e-5
    assert maxi.Volume()>old.Volume()
    clashes={k:v for k,o in inserts.items() if (v:=hit(o,maxi))}
    assert not clashes,clashes
    gap={}
    for k in ['Shell','Cap','RF4','PCB','Radio24','LTE','U1','Foam1','Foam2']:
        gap[k]=round(maxi.distance(inserts[k]),4)
        print(k,gap[k],flush=True)
    assert min(v for k,v in gap.items() if k[:4]!='Foam')>.235
    assert gap['Foam1']==gap['Foam2']==0.
    mesh=publish_stl('Pack-gauge',solid)
    assert all(abs(m-w)<.01 for m,w in zip(mesh['extents'],[pw,ph,pack_limit]))
    summary=dict(nominal_mm=[pw,ph,pt],limit_mm=[pw,ph,pack_limit],reserve_mm=round(pack_limit-pt,3),
        packZ=packZ,extreme_clearance_mm=gap,hits=clashes,parts=len(inserts),mesh=mesh)
    dump('gauge.json',summary)
    print('PASS maximum battery volume',summary['limit_mm'],len(inserts),'adjacent parts considered')
if __name__=='__main__':release()
