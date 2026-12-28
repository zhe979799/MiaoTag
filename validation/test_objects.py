"""从交付的 STL、单件 STEP、整机装配与记录重新读取几何。检查可打印性基础条件，未替代工艺签样。"""
from pathlib import Path
import json,math,csv
import cadquery as cq
import numpy as np
import trimesh
D=Path(__file__).resolve().parent
R=D.parent
C=R/'case'
def read(name):return json.loads(name.read_text())
def model(path):
    obj=cq.importers.importStep(str(path)).val()
    assert obj.isValid() and len(obj.Solids())==1 and obj.Volume()>0,path
    return obj
def compare(path):
    mesh=trimesh.load_mesh(path)
    solid=model(path.with_suffix('.step'))
    bb=solid.BoundingBox()
    assert mesh.is_volume and mesh.is_watertight and mesh.is_winding_consistent and len(mesh.split())==1,path
    assert abs(mesh.volume/solid.Volume()-1)<.0015,path
    assert np.allclose(mesh.extents,[bb.xlen,bb.ylen,bb.zlen],atol=.021),(path,mesh.extents,bb.xlen,bb.ylen,bb.zlen)
    assert max(abs(mesh.bounds[0]))<.02,(path,mesh.bounds)
    return solid
def test():
    files=[p for d in (C,R/'fixture') for p in d.glob('*.stl')]
    assert len(files)==9
    solids={f.stem:compare(f) for f in files}
    print('PASS 9 closed, single-volume STL files matched corresponding STEP volumes and XYZ extents')
    from sys import path
    path.insert(0,str(C))
    import model as m
    book=read(C/'gauge.json')
    fit=read(C/'fit.json')
    obj={k:v.obj for k,v in cq.Assembly.load(str(C/'Moon-fit.step')).objects.items() if v.obj}
    g=m.pack(solids['Pack-gauge'])
    assert len(obj)==74 and abs(g.Volume()*1e-3-book['mesh']['volume_cm3'])<.00001
    assert obj['Pack'].cut(g).Volume()<1.e-5
    assert not {k for k,o in obj.items() if k!='Pack' and m.hit(o,g)}
    gaps=book['extreme_clearance_mm']
    for k,val in gaps.items():
        dist=g.distance(obj[k])
        assert abs(val-dist)<.0001 and (k.startswith('Foam') or dist>.235),(k,val,dist)
    table=C/'Harness.csv'
    with table.open(encoding='utf-8-sig') as f:rows=list(csv.reader(f))[1:]
    assert len(rows)==6
    for row in rows:
        k=row[0]
        s=fit['wires'][k]
        assert np.allclose(list(map(float,row[5:9])),[s['od_mm'],s['length_mm'],s['Rmin_mm'],s['land_mm']],atol=.0001)
        expected,v=m.conductor(m.paths()[k],s['od_mm'])
        assert v==s,k
        assert abs(expected.Volume()-obj[k].Volume())<.0003,(k,expected.Volume(),obj[k].Volume())
        assert math.dist(expected.Center().toTuple(),obj[k].Center().toTuple())<.0001,k
    with (R/'design/Feed-comparison.csv').open(encoding='utf-8-sig') as f:compare_data=[r for r in csv.reader(f) if r[0]=='采用']
    assert len(compare_data)==3
    mid=fit['selected_mm']
    critical=['RF4/LTE','RF4/Radio24','RF4/Pack','RF4/Cap']
    for f,r in zip([read(D/'stack.json')[0],None,read(D/'stack.json')[1]],compare_data):
        if f is None:
            actual=[.8,fit['wires']['RF4']['length_mm'],fit['wires']['RF4']['Rmin_mm'],mid['RF4/LTE'],mid['RF4/Radio24'],gaps['RF4'],mid['Pack/RF4'],fit['clearance_mm']['RF4']]
            assert np.allclose(list(map(float,r[1:])),actual,atol=.00012),(r,actual)
        else:
            assert abs(float(r[1])-f['PCB_mm'][-1])<.0001
            for i,key in zip([4,5,6,8],critical):
                assert abs(float(r[i])-f['gaps_mm'][key])<.00012
    print('PASS maximum pack gauge vs 73 neighbours, harness, six centre lines and three clearance cases')
if __name__=='__main__':test()

