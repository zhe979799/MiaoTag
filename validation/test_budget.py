"""把重算后的公式逐项核回贴装清单、电量仿真和独立几何测算。"""
from pathlib import Path
from openpyxl import load_workbook
import csv, json, math
base=Path(__file__).resolve().parents[1]
d=base/'design'
def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.reader(f))[1:]
def eq(x,y,err=.0001):
    assert math.isclose(x,y,abs_tol=err),(x,y)
v=load_workbook(d/'Budget.xlsx',data_only=True)
f=load_workbook(d/'Budget.xlsx')
assert v.sheetnames==['选型','单台','批费','贴片料','续航','质量','试制','追踪','压降','可用电量','在家暂关']
count=0
for s in f:
    for r in s:
        for c in r:
            if c.data_type=='f':
                count+=1
                k=v[s.title][c.coordinate]
                assert k.value is not None and k.data_type!='e',(s.title,k)
parts=read(d/'parts.csv')
b=read(base/'hardware'/'BOM.csv')
assert len(b)==len(parts)==24
for n,(raw,part) in enumerate(zip(b,parts),5):
    name,refs,fp,lc,mpn,make,qty,desc=raw
    assert part[:4]==[refs,mpn,lc,qty]
    eq(float(part[4])*int(qty),float(part[5]))
    eq(float(part[5]),v['贴片料']['F'+str(n)].value)
total=sum(float(r[5]) for r in parts)
eq(total,v['单台']['B5'].value)
kits=read(base/'hardware'/'Accessories.csv')
assert [r[0] for r in kits]==['BAT1','ANT3','ANT4','ANT5','MECH','TPU','DOCK','LAB','SIM']
for n,r in enumerate(kits,12):eq(int(r[2])*float(r[5]),v['单台']['B'+str(n)].value)
eq(sum(int(r[2])*float(r[5]) for r in kits),v['单台']['B21'].value)
vol=sum(len(read(r)) for r in (base/'hardware'/'split').glob('*BOM*.csv'))
eq(vol,v['批费']['B17'].value)
assert [v['批费'][f'B{r}'].value for r in (28,29,6)]==[200,50,250]
fixed=300+250+68+8*vol+45+50+25
eq(v['批费']['B13'].value,fixed)
for n in range(9,23):
    r=[c.value for c in v['选型'][n]]
    qty=r[1]
    pcb=6*math.ceil(max(12,qty)/6)
    assert r[2:4]==[pcb,max(0,30-pcb)]
    charge=fixed+2.5*r[3]+1.05*((total+1.3+2.5+2.13+3)*pcb+73*qty)
    eq(r[4],charge)
    eq(r[5],charge/qty)
    eq(r[6],150-charge/qty)
    eq(r[7],150*qty-charge)
w=v['选型']
assert w['F16'].value>150>w['F17'].value
eq(w['F28'].value-w['F9'].value,13*1.05+10)
eq(w['D31'].value,(150-w['F9'].value)/1.05+43)
p=v['试制']
for row in list(p.values)[7:25]:
    name,x,y,m,n,arrays,pop,left,bare,order,piece=row
    assert arrays==max(2,math.ceil(n/m))
    assert pop==m*arrays and pop+left==m*max(5,arrays)
    eq(bare,15*x*y/(74*92*m))
    eq(order,fixed+left*bare+1.05*((total+1.3+2.13+3+bare)*pop+73*n))
    eq(piece,order/n)
for i in [10,19,22,25]:
    nr=p['E'+str(i)].value
    eq(p['J'+str(i)].value,next(row[4] for row in list(w.values)[8:22] if row[1]==nr))
assert p['J8'].value<p['J9'].value<p['J10'].value and p['K22'].value>150>p['K25'].value
days=read(d/'Day.csv')
assert len(days)==19
for n,(_, *inputs,wake,mah,h) in enumerate(days,8):
    output=v['续航'][n]
    for a,c in zip(inputs,output[1:10]):eq(float(a),c.value)
    eq(float(wake),output[12].value)
    eq(float(mah),output[10].value,.0051)
    eq(float(h),output[11].value,.0051)
search=read(d/'Search.csv')
assert len(search)==10
for n,(name,*fields) in enumerate(search,5):
    record=[c.value for c in v['追踪'][n]]
    assert name==record[0]
    for field,cell in zip(fields,record[1:8]+[record[11]]+record[8:11]):eq(float(field),cell,.0051)
    assert record[8]>=172
g=json.loads((d/'size.json').read_text())['Moon']
eq(v['质量']['D16'].value,g['g'],.0006)
eq(v['质量']['D18'].value,g['g_resin'],.0006)
drop=json.loads((d/'Voltage.json').read_text())
q=v['压降']
eq(q['F13'].value,drop['vbat_mV_at_target'],.001)
eq(q['B13'].value,drop['pack_with_50mV_reserve_mOhm'],.001)
eq(q['H13'].value,q['F13'].value-3350)
eq(q['E18'].value,drop['sensitivity'][1]['rest_of_pack_with_65mOhm_cell_to_target'],.001)
for i,k in enumerate('78',9):
    current=drop['samples'][-1]['supply'][k]['cases'][0]['q_current_at_2A']
    eq(q[f'E{i}'].value,current[0])
    eq(q[f'F{i}'].value,current[1])
c=v['可用电量']
for i,idx in enumerate([12,17,23,24,25],6):
    for j,x in enumerate((.65,.70,.75,.80),3):
        eq(c.cell(i,j).value,215*x*24/v['续航'].cell(idx,11).value)
for i,(name,*cases) in enumerate(read(d/'Usable-search.csv'),14):
    assert c[f'A{i}'].value==name
    for j,value in enumerate(cases,3):eq(c.cell(i,j).value,int(value)/3600)
    eq(c[f'F{i}'].value,v['追踪'][f'K{i-9}'].value)
home=read(d/'Home.csv')
assert len(home)==8
for i,(name,*fields) in enumerate(home,5):
    row=[x.value for x in v['在家暂关'][i]]
    assert row[0]==name and len(row)==14
    for x,y in zip(fields,row[1:]):eq(float(x),y,.0051)
assert v['在家暂关']['L5'].value>v['在家暂关']['M5'].value>v['在家暂关']['L7'].value
print(f'PASS {count} formulas cached, {len(b)} part types, {len(kits)} accessory groups, {vol} feeders, {len(days)} daily + {len(search)} search + {len(home)} opt-in cases, PA12 and resin estimates')
