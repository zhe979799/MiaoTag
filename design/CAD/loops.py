"""保持 0.93 mm 桥底厚度，对比不同孔高和穿带桥中心距，模拟静态佩戴包络。"""
import housing as h
from base import ROOT
from assembly import hit
import json, math
def study():
    a=[]
    for half,height in [(4,1.68),(4,1.58),(4,1.48),(3.4,1.58),(3,1.48),(3,1.58)]:
        h.foot=h.base-height-.93
        piece=h.bridge(h.cx+half)
        d=dict(center_span=half*2,slot_height=height,stack=round(h.top-h.foot,3))
        for size in (200,240,280):
            strap=h.belt(12,1.,.11,size)
            v=hit(piece,strap)
            d[str(size)]=dict(intersection_mm3=v,min_gap_mm=round(strap.distance(piece),4))
        print(d,flush=True)
        a.append(d)
    (ROOT/'validation/Loops.json').write_text(json.dumps(a,indent=2)+'\n')
if __name__=='__main__':study()
