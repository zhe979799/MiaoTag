"""从正式 BOM 生成分面试制资料，保留原始坐标和料号。"""
from pathlib import Path
import csv
D=Path(__file__).resolve().parent
def read(name):
    with (D/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def write(name,data):
    out=D/'split'
    out.mkdir(exist_ok=True)
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)
def build():
    placed=read('CPL')
    parts=read('BOM')
    pads=read('Pads')
    seen=set()
    for side,qty,types,count in [('Top',17,7,136),('Bottom',31,21,77)]:
        positions=[p for p in placed if p['Layer']==side]
        names={p['Designator'] for p in positions}
        assert len(names)==len(positions)==qty and names.isdisjoint(seen)
        seen.update(names)
        selected=[]
        for row in parts:
            subset=[r for r in row['Designator'].split(',') if r in names]
            if subset:
                selected.append(dict(row,Designator=','.join(subset),Quantity=len(subset)))
        assert sum(s['Quantity'] for s in selected)==qty and len(selected)==types
        assert sum(p['Designator'] in names for p in pads)==count
        write(side+'-BOM',selected)
        write(side+'-CPL',positions)
        print(side,qty,'placed parts,',types,'types,',count,'pads')
    assert len(seen)==len(placed)==48
if __name__=='__main__':build()
