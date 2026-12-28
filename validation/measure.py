"""复算两板质量、天线线段 L2 地投影、U1 周边净距。只读最终交付文件。"""
from pathlib import Path
import io, zipfile, json, csv, math
import numpy as np
import gerbonara as gb
from scipy import ndimage as ndi
from PIL import Image, ImageDraw
import cairosvg
D=Path(__file__).resolve().parent
s=70
def save(n,obj):
    (D/(n+'.json')).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def board(name):
    info=D/name
    base=D.parent/'hardware'/name
    cam=json.loads((info/'CAM.json').read_text())
    layer=json.loads((info/'Board.json').read_text())['fab_layers_mm']
    W,H,R=(cam[n] for n in ['width_mm','height_mm','rim_mm'])
    with zipfile.ZipFile(base/f'Gerber-A7-{name}-CAM.zip') as z:
        def ger(tag):
            return gb.GerberFile.from_string(z.read(next(k for k in z.namelist() if k.endswith('.'+tag))).decode())
        images={tag:ger(tag) for tag in (['GTL','G1','G2','GBL'] if name=='Core' else ['GTL','GBL'])}
    geom=Image.new('1',(round(W*s),round(H*s)))
    draw=ImageDraw.Draw(geom)
    def xy(x,y):return round(x*s),round((H-y)*s)
    draw.rounded_rectangle((0,0,geom.width-1,geom.height-1),round(R*s),fill=1)
    area=W*H-(4-math.pi)*R*R
    perimeter=0
    for k,h in [('plated_round',0),('unplated',0),('plated_slot',.70)]:
        for x,y,d in cam[k]:
            q=d/2
            area-=math.pi*q*q+d*h
            draw.rounded_rectangle((*xy(x-q,y+q+h/2),*xy(x+q,y-q-h/2)),round(q*s),fill=0)
            if k!='unplated':perimeter+=2*h+math.pi*d
    out={}
    mean=0
    for tag,a in images.items():
        v=a.to_svg(force_bounds=((0,0),(W,H)),fg='white',bg='black')
        rgba=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=str(v).encode(),output_width=geom.width,output_height=geom.height)))
        mask=(np.asarray(rgba.convert('L'))>127)&np.asarray(geom)
        square=float(mask.sum()/s**2)
        t=layer[dict(GTL='1',GBL='2',G1='15',G2='16')[tag]]
        mean+=t*square
        out[tag]=dict(copper_area_mm2=round(square,4),foil_mm=round(t,6))
        if tag=='G1':
            # 选取与 J7.2 相连的连续铜皮，贯穿孔中心无铜，以环形焊环取样。
            labels,count=ndi.label(mask,np.ones((3,3)))
            i,j=xy(2.58+.46,16.60)
            assert labels[j,i] and np.sum(labels==labels[j,i])>.65*mask.size
            gnd=labels==labels[j,i]
            distance=ndi.distance_transform_edt(gnd)/s
            traces=[l for l in images['GTL'].objects if type(l).__name__=='Line' and abs(l.aperture.diameter-.155)<.00002]
            assert len(traces)==33
            groups={}
            for n,l in enumerate(traces):
                # 在实际 GTL 内按线段端点分区，串联元件本体不计入长度。
                channel='GNSS' if l.x1<17 else ('LTE' if l.y1<12 else 'BLE')
                kind='branch' if n in (7,8,9,10,29,30,31,32) else 'main'
                tag=channel+'_'+kind
                row=groups.setdefault(tag,dict(segments=[],length_mm=0,min_ground_margin_mm=99))
                length=math.hypot(l.x1-l.x2,l.y1-l.y2)
                row['length_mm']+=length
                margin=min(distance[j,i] for i,j in (xy(l.x1+u*(l.x2-l.x1),l.y1+u*(l.y2-l.y1)) for u in np.linspace(0,1,1+math.ceil(length*s*2))))-.155/2
                row['min_ground_margin_mm']=min(float(margin),row['min_ground_margin_mm'])
                row['segments'].append([l.x1,l.y1,l.x2,l.y2])
            for k,q in groups.items():
                print(k,round(q['length_mm'],3),round(q['min_ground_margin_mm'],3))
                for key in ['length_mm','min_ground_margin_mm']:q[key]=round(q[key],4)
            save('RF',dict(method='GTL 0.155 mm lines projected onto J7.2 G1 ground, excluding holes. Raster, edge margin is indicative only. No field solver.',pixels_per_mm=s,copper=groups))
    t=sum(v for k,v in layer.items() if int(k)>300)
    plating=perimeter*.8*.020
    result=dict(usable_mm2=round(area,4),dielectric_mm=t,dielectric_g=round(area*t*.00185,5),copper=out,
                plated_wall_mm=.02,barrel_mm3=round(plating,5),copper_g=round((mean+plating)*.00896,5))
    print(name,round(result['dielectric_g']+result['copper_g'],4),'g')
    return result
if __name__=='__main__':
    save('Bare-boards',{n:board(n) for n in ('Core','Power')})
