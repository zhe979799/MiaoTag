"""以最终导出的装配 STEP 为输入，模拟内件连同顶盖相对落壳、顶盖相对内件下落。
只验证刚体名义位置，不代表软线回弹、插卡、点胶和操作工具间隙。
"""
import json,sys
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'case'))
from model import cq,CASE,hit
doc=cq.Assembly.load(str(CASE/'Moon-fit.step'))
payload={k:v.obj for k,v in doc.objects.items() if v.obj}
base0=payload.pop('Shell')
lid=payload.pop('Cap')
for k in ('Grip','Belt'):del payload[k]
items={**payload,'Cap':lid}
assert len(doc.toCompound().Solids())==74
checks=[]
for dz in (.025,.06,.1,.15,.22,.3,.5,.8,1.1,1.4,1.7,2.,2.5,3.,4.,5.,6.,8.,10.):
    drop=base0.translate((0.,0.,-dz))
    riser=lid.translate((0.,0.,dz))
    overlap={}
    for k,part in items.items():
        if value:=hit(part,drop):overlap[k]=value
        if k!='Cap' and (value:=hit(part,riser)):overlap['Cap vs '+k]=value
    print(dz,overlap,flush=True)
    assert not overlap,overlap
    checks.append(dz)
result=dict(offsets_mm=checks,intersections=0,parts=len(items),datum='Z',model='Moon-fit.step')
if '--save' in sys.argv:(base/'validation/insert.json').write_text(json.dumps(result,indent=2))
print('PASS insert and close',len(checks))

