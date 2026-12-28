"""按位号逐个配对钢网开口和实装焊盘。在同一个板坐标系核对顶面本体、台阶及印刷空间。"""
from pathlib import Path
from itertools import combinations
import csv, sys, zipfile, math, json, io
import gerbonara as gn
from shapely.geometry import box
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'case'))
import model
H=root/'hardware'
L,R=2.50,28.50

def measure():
    # STEP 所用的保守器件包络。验证两面有效的相邻间距，未贴和手焊位置不按机贴器件统计。
    fitted=model.componentdata()
    envelopes={}
    for r,(x,y,w,h,t,z) in fitted.items():
        envelopes[r]=(box(x-w/2,y-h/2,x+w/2,y+h/2),'T' if z>0 else 'B')
    body=box(4.30,1.80,26.70,24.20)
    assert body.symmetric_difference(envelopes['U1'][0]).area<.001
    gaps=sorted((round(body.distance(g),4),k) for k,(g,l) in envelopes.items() if l=='T' and k!='U1')
    assert len(gaps)==16 and gaps[0][0]>=3.,gaps
    closest=min((round(g.distance(h),4),a,b) for ((a,(g,l)),(b,(h,k))) in combinations(envelopes.items(),2) if k==l)
    assert closest[0]>.28,closest
    openings=[]
    result={'u1_mm':gaps,'body_pair':closest,'step_x':[L,R]}
    pads={ (p['Designator'],p['Pin']):p for p in model.csvdata('Pads.csv') }
    raw=zipfile.ZipFile(H/'Gerber-A5.zip')
    fields=['face','ref','pin','X_mm','Y_mm','W_mm','H_mm','foil_mm','area_ratio','step_gap_mm']
    out=io.StringIO(newline='')
    wr=csv.DictWriter(out,fieldnames=fields)
    wr.writeheader()
    for layer,count in [('T',136),('B',77)]:
        unassigned={k for k,p in pads.items() if p['Layer'][0]==layer and k[0] in fitted}
        rows=[]
        path=next(k for k in raw.namelist() if k.endswith('.G'+layer+'P'))
        for obj in gn.GerberFile.from_string(raw.read(path).decode()).objects:
            assert type(obj).__name__=='Flash' and type(obj.aperture).__name__=='RectangleAperture'
            assert obj.polarity_dark and str(obj.unit).lower() in ('mm','millimeter')
            x,y,w,h=[round(v,5) for v in (obj.x,obj.y,obj.aperture.w,obj.aperture.h)]
            key=min(unassigned,key=lambda k:math.dist((x,y),model.att(*k)))
            assert math.dist((x,y),model.att(*key))<.004,(key,x,y)
            unassigned.remove(key)
            r,i=key
            assert layer==envelopes[r][1]
            a,b=x-w/2,x+w/2
            land=box(a,y-h/2,b,y+h/2)
            if layer=='T':
                gap=min(a-L,R-b) if r=='U1' else max(L-b,a-R)
                assert gap>1.25,(key,gap)
            else:
                gap=None
            foil=.20 if r=='U1' else .12
            ratio=w*h/(2*(w+h)*foil)
            assert ratio>.90,(key,ratio)
            row=dict(zip(fields,[layer,r,i,x,y,w,h,foil,round(ratio,4),round(gap,4) if gap is not None else '']))
            wr.writerow(row)
            openings.append(row)
            rows.append((r,i,land))
        assert len(rows)==count and not unassigned
        space=min((round(a.distance(b),4),i+'.'+str(j),u+'.'+str(v)) for (i,j,a),(u,v,b) in combinations(rows,2))
        assert space[0]>=.16,space
        result[layer]={'count':count,'paste_mm2':round(sum(g.area for r,i,g in rows),4),'closest':space}
        if layer=='T':
            u1=[a for r,i,a in rows if r=='U1']
            other=[a for r,i,a in rows if r!='U1']
            assert len(u1)==104 and len(other)==32
            result['min_paste_to_u1']=round(min(a.distance(b) for a in u1 for b in other),4)
            result['min_step_clearance']=min(o['step_gap_mm'] for o in openings if o['face']=='T')
            result['min_ratio_u1']=min(o['area_ratio'] for o in openings if o['ref']=='U1')
        else:
            ep=next(g for r,i,g in rows if r=='U2' and i=='9')
            assert abs(ep.area-2.35*3.25)<1.e-6
            result['ep4_coverage']=round(4*.96*1.32/ep.area,5)
    result['min_ratio_other']=min(o['area_ratio'] for o in openings if o['ref']!='U1')
    return out.getvalue().encode('utf-8-sig'),(json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode()

if __name__=='__main__':
    b,j=measure()
    for dst,data in [(H/'Stencil.csv',b),(root/'validation/stencil.json',j)]:
        if '--save' in sys.argv:dst.write_bytes(data)
        else:assert dst.read_bytes()==data,dst.name
    rec=json.loads(j)
    print('U1',rec['u1_mm'][0],'bodies, paste',rec['min_paste_to_u1'],'step clearance',rec['min_step_clearance'],'mm')
    print('PASS 104 module + 32 top + 77 bottom apertures, 16 top neighbours and 48 envelopes')
