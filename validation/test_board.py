"""只读核查最终导出。依赖 gerbonara、cairosvg、Pillow、numpy、scipy。
不修改 EDA 工程。20 µm 栅格检查用于捕获明显制造数据错误，不代替矢量 DFM、阻抗与电气验证。
"""
from pathlib import Path
import csv
import io
import json
import math
import re
import zipfile
import gerbonara
import cairosvg
import numpy as np
from scipy import ndimage
from PIL import Image

D = Path(__file__).resolve().parent
H = D.parent / "hardware"
W, L, S = 31, 26, 50

def read(name):
    return json.loads((D / (name+".json")).read_text(encoding="utf-8"))

def rows(name):
    with (H / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

sch, pcb = (read(x)["components"] for x in ("sch","pcb"))
assert len(sch) == len(pcb) == 72
assert read("drc") == read("erc") == [] and read("rat") == {"items":[],"hasMore":False,"total":0}
refs = {}
for ident, part in sch.items():
    other = pcb[ident]
    r = part["props"]["Designator"]
    assert r not in refs and ident == "mt" + r
    refs[r] = part["props"]
    for field in ("Designator","Device","Unique ID","Footprint","Manufacturer Part","LCSC Reference","Add into BOM","Value"):
        assert part["props"].get(field) == other["props"].get(field), (r,field)
    assert set(part["pinInfoMap"]) == set(other["pinInfoMap"])
    for num,v in part["pinInfoMap"].items():
        assert other["pinInfoMap"][num]["net"] == v["net"]

bom = rows("BOM.csv")
fitted = {r for r,x in refs.items() if x["Add into BOM"]=="yes"}
picked = {row["Designator"]:row for row in rows("CPL.csv")}
assert fitted == set(picked) and len(fitted)==48
assert {r for x in rows("Do-not-place.csv") for r in x["Designator"].split(",")} == set(refs)-fitted
assert {r for x in bom for r in x["Designator"].split(",")} == fitted
assert sum(int(x["Quantity"]) for x in bom) == 48
for x in bom:
    assert int(x["Quantity"]) == len(x["Designator"].split(","))
    for r in x["Designator"].split(","):
        assert x["Manufacturer Part"] == refs[r]["Manufacturer Part"]
        assert x["LCSC Part #"] == refs[r].get("LCSC Reference","")
with (H/"PickPlace-raw.tsv").open(encoding="utf-16") as f:
    original = {x["Designator"]:x for x in csv.DictReader(f,delimiter="\t")}
assert set(original)==set(refs)
for r,x in picked.items():
    a=original[r]
    assert x["Layer"]=={"T":"Top","B":"Bottom"}[a["Layer"]]
    assert x["Rotation"]==a["Rotation"]
    for axis in "XY":
        ref=("Ref " if r in {"J3","J4","J5"} else "Mid ")+axis
        assert x["Mid "+axis]==a[ref],(r,axis,ref)
pads={}
for r, data in read("pins"):
    for num,net,x,y in data:
        assert (r,num) not in pads
        assert sch["mt"+r]["pinInfoMap"][num]["net"] == net
        pads[r,num]=(net or "NC",x*.0254,y*.0254,original[r]["Layer"])
assert len(pads)==sum(len(c["pinInfoMap"]) for c in sch.values())==252
for r in ("J3","J4","J5"):
    a,b,c=(np.array(pads[r,i][1:3]) for i in "123")
    assert r not in fitted
    assert pads[r,"1"][0]==pads[r,"3"][0]=='GND'
    assert pads[r,"2"][0]=={"J3":"LTE","J4":"BLE","J5":"GNSS"}[r]
    assert abs(np.linalg.norm(a-c)-1.10)<.005
    assert np.linalg.norm((a+c)*.5-b-np.array([0,(-1 if r=='J5' else 1)*1.25]))<.005
for pin,tp in [(66,11),(67,12)]:
    assert pads['U1',str(pin)][0]==pads['TP'+str(tp),'1'][0]==('I2C1_SCL' if pin==66 else 'I2C1_SDA')
assert pads['TP13','1'][0]=='GND'
assert refs['C3']['LCSC Reference']==refs['C7']['LCSC Reference']=='C15008'
for r in ("D3","D4","D5","D6","D7","D8"):
    assert abs(math.dist(pads[r,"1"][1:3],pads[r,"2"][1:3])-.70)<.003
    assert refs[r]["LCSC Reference"]=="C172424"
assert refs['BZ1']['LCSC Reference']=='C49246958'
assert abs(math.dist(pads['BZ1','1'][1:3],pads['BZ1','2'][1:3])-8)<.003
assert {r for row in rows('BOM.csv') for r in row['Designator'].split(',')}==set(picked)
assert len({n for n,x,y,l in pads.values()}-{"NC"})==38
assert sum(n=="NC" for n,x,y,l in pads.values())==67
for p in rows("Pads.csv"):
    n,x,y,l=pads[p["Designator"],p["Pin"]]
    assert n==p["Net"] and l==p["Layer"][0]
    assert math.dist((x,y),(float(p["X (mm)"]),float(p["Y (mm)"])))<.001
ipc=set()
for line in (H/"IPC-D-356A.dat").read_text().splitlines():
    if not line.startswith("327"): continue
    m=re.match(r"327(\S+)\s+(\S+)\s+-(\S+)\s+PA(\d+)X\s*(\d+)Y\s*(\d+)",line)
    assert m,line
    n,r,k,a,u,v=m.groups()
    net,x,y,l=pads[r,k]
    assert (n if n!="N/C" else "NC")==net and {"01":"T","04":"B"}[a]==l,(r,k,n,net)
    assert math.dist((x,y),(int(u)*.00254,int(v)*.00254))<.005
    ipc.add((r,k))
assert ipc==set(pads)
print("PASS  72 references, 252 pads, 38 named nets, 67 NC, IPC-D-356A, 48 placement entries")
z=zipfile.ZipFile(H/"Gerber-A5.zip")
assert z.testzip() is None
def get(suffix):
    return z.read(next(n for n in z.namelist() if n.endswith(suffix))).decode()

def pix(x,y):
    return round(S*(L-y)),round(S*x)

def layer(name):
    layer = gerbonara.GerberFile.from_string(get("."+name))
    svg = layer.to_svg(force_bounds=((0,0),(W,L)),fg="white",bg="black")
    data = cairosvg.svg2png(bytestring=str(svg).encode(),output_width=W*S,output_height=L*S)
    return np.asarray(Image.open(io.BytesIO(data)).convert("L"))>128

def drill(name):
    src=get(name)
    diam={k:float(v) for k,v in re.findall(r"T(\d+)C([\d.]+)",src)}
    points=[]
    for line in src.splitlines():
        if line.startswith("T"): d=diam[line[1:3]]
        if line.startswith("X"): points.append((*map(float,line[1:].split("Y")),d))
    return points
pth=drill("Drill_PTH_Through.DRL")
npth=drill("Drill_NPTH_Through.DRL")
assert len(pth)==81 and all(abs(d-.3)<.001 for x,y,d in pth)
assert npth==[(12.29,11.14,.8),(3.99,2.14,1.0)]
assert pth==drill("Drill_PTH_Through_Via.DRL")
assert get(".GKO").count("G02")==4
parent={}
def root(a):
    parent.setdefault(a,a)
    while a!=parent[a]:
        parent[a]=parent[parent[a]]
        a=parent[a]
    return a
def join(a,b):
    parent[root(a)]=root(b)
area={}
for label in ("GTL","G1","G2","GBL"):
    copper=layer(label)
    area[label]=round(float(np.count_nonzero(copper))/S**2,3)
    ids,n=ndimage.label(copper,structure=np.ones((3,3)))
    for i,(x,y,d) in enumerate(pth):
        region=ids[pix(x,y)]
        if region: join((label,region),("via",i))
    if label in ("G1","G2"): continue
    side=label[1]
    mask,paste,silk=[layer("G"+side+k) for k in "SPO"]
    assert not (mask&silk).any()
    for (r,k),(net,x,y,l) in pads.items():
        if l!=side: continue
        p=pix(x,y)
        assert ids[p] and mask[p] and bool(paste[p])==(r in fitted),(r,k)
        join((label,ids[p]),("pad",r,k))
    if side=="B":
        for x in (3.95,12.35):
            for y in (3.93,6.47,9.005):
                a,b=pix(x-1.03,y+.505)
                c,d=pix(x+1.03,y-.505)
                assert not (copper|mask|paste)[a:c,b:d].any()
print("PASS  two masks, two stencils, silk, 6 SIM keepouts, 81 plated vias, 2 mechanical holes, RF origins & ESD pitch")
islands,names={},{}
for (r,k),(n,x,y,l) in pads.items():
    ident=root(("pad",r,k))
    if n=="NC": n=f"NC:{r}:{k}"
    assert islands.setdefault(n,ident)==ident,("OPEN",n)
    assert names.setdefault(ident,n)==n,("SHORT",n,names[ident])
assert len(islands)==len(names)==105
assert all(root(("via",i)) in names for i in range(len(pth)))
print("PASS  4 copper images, 20 um sampling, 105 separate groups, no open or short detected")
if __name__=='__main__':
    import sys
    path=D.parent/'design'/'Board-area.json'
    if '--measure' in sys.argv:
        path.write_text(json.dumps(area,indent=2)+'\n')
    else:
        ref=json.loads(path.read_text())
        assert all(abs(ref[k]-v)<1 for k,v in area.items()),area
    print('Copper image areas (mm²)',area)
