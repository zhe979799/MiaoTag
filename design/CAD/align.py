"""从 STEP 重新读取供电板器件、槽脚、插座和导线位置，独立与 EDA 厂商数据核对。"""
from dims import ROOT,A6
import numpy as np
import cadquery as cq
import math,csv,json

def table(file):
    with file.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def pads(board):
    rows=table(ROOT/'hardware'/board/'Pads.csv')
    return {r['Designator']+'.'+r['Pin']:(r['Net'],np.array([float(r['X (mm)']),float(r['Y (mm)'])])) for r in rows}
main=pads('Main');usb=pads('USB')
cpl={r['Designator']:np.array([float(r[q].removesuffix('mm'))for q in ('Mid X','Mid Y')])for r in table(ROOT/'hardware/USB/CPL.csv')}
def read(tag):
    moon=tag=='MoonC'
    def plane(p):
        x,y,z=p
        if moon:
            a=math.radians(12.56)
            return np.array([math.cos(a)*x+math.sin(a)*z,y,-math.sin(a)*x+math.cos(a)*z-43.36])
        return np.array([x,y,z-52.30])
    def board(p):
        x,y,z=plane(p)
        return np.array([15.5-y,13+x]) if moon else np.array([x+15.5,y+11.25])
    def sub(p):
        x,y,z=plane(p)
        return np.array([6.5-1.79-x,15.66-y]) if moon else np.array([6.5-x,16.79-y])
    model=cq.Assembly.load(str(A6/'case'/(tag+'-assembly.step')))
    def center(k):
        shape=model.objects[k].obj
        if moon:shape=shape.rotate((0,0,0),(0,1,0),12.56)
        b=shape.BoundingBox(); x=(b.xmin+b.xmax)*.5; y=(b.ymin+b.ymax)*.5
        return np.array([6.5-1.79-x,15.66-y]) if moon else np.array([6.5-x,16.79-y])
    def match(p,q):
        err=float(np.linalg.norm(p-q))
        assert err<.006,(tag,p,q,err)
        return round(err,6)
    footprint={k:match(center(k),cpl[v]) for k,v in [('USB-C','J201'),('Rd1','R201'),('Rd0','R202'),('ESD1','D201'),('ESD0','D202'),('ESD2','D203')]}
    lands={a:match(center(a),usb[b][1]) for a,b in [('ShellLeg10','J201.S1'),('ShellLeg11','J201.S2'),('ShellLeg01','J201.S3'),('ShellLeg00','J201.S4'),('Link1','TP201.1'),('Link0','TP202.1')]}
    for j,n in enumerate(['A1','B9','A5','B5','B4','A12']):
        loc=center('Pin'+str(5-j))
        err=abs(loc-usb['J201.'+n][1])
        assert err[0]<.006 and err[1]+.25<.8
    controls=json.load((A6/'case'/(tag+'-harness.json')).open())
    lead={};target={}
    for k,pad in [('In5','J2.1'),('InG','J2.2'),('Lead1','J1.1'),('Lead2','J1.2'),('Lead3','J1.3'),('RF3','J3.2'),('RF4','J4.2'),('RF5','J5.2')]:
        points=controls[k]
        lead[k]=match(board(points[0][0]),main[pad][1])
        if k.startswith('In'):
            end={'In5':'TP201.1','InG':'TP202.1'}[k]
            assert main[pad][0]==usb[end][0]=={'In5':'DOCK5','InG':'GND'}[k]
            target[k]=match(sub(points[-1][-1]),usb[end][1])
    return dict(usb_body_CPL_error_mm=footprint,usb_slots_wire_pad_error_mm=lands,main_wire_error_mm=lead,sub_wire_error_mm=target,usb_contact_count=6)
if __name__=='__main__':
    audits={tag:read(tag)for tag in ['MoonC','Mini']}
    print(audits,flush=True)
    (A6/'validation/Alignment.json').write_text(json.dumps(audits,indent=2)+'\n')
