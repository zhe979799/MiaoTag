"""从实装 BOM 和焊盘回读 R 及器件型号。充电温度、电源压降为工程检查，不代替型式试验。"""
from pathlib import Path
from math import log,exp
import csv,itertools,json,sys
BASE=Path(__file__).resolve().parents[1]
def rows(file):
    merged=[]
    for b in ['Core','Power']:
        with open(BASE/'hardware'/b/file,encoding='utf-8-sig') as fp:merged.extend(csv.DictReader(fp))
    return merged
parts={ref:p for p in rows('BOM.csv') for ref in p['Designator'].split(',')}
nets={(p['Designator'],p['Pin']):p['Net'] for p in rows('Pads.csv')}
def expect(ref,*seq):
    assert tuple(nets[ref,str(i)] for i in range(1,len(seq)+1))==seq,ref
def ohms(k):
    val,unit=parts[k]['Comment'].split()
    return float(val)*{'Ω':1,'kΩ':1000,'MΩ':1e6}[unit]
def parallel(x,y):
    return 1/(1/x+1/y)
def fraction(r2,r3,r4,ntc):
    bottom=parallel(r3,r4+ntc)
    return bottom/(r2+bottom)
def r_trip(a,b,c,f):
    z=a*f/(1-f)
    return 1/(1/z-1/b)-c
def temp(a,b,c,r25,beta,f):
    r=r_trip(a,b,c,f)
    return 1/(1/298.15+log(r/r25)/beta)-273.15
def sweep(a,b,c):
    cold,hot=[],[]
    for i,j,k,m,n in itertools.product((.99,1.01),repeat=5):
        args=(a*i,b*j,c*k,10000*m,3950*n)
        cold.extend(temp(*args,f) for f in (.8,.82))
        hot.extend(temp(*args,f) for f in (.43,.45))
    def limits(seq):return [round(x,3) for x in (min(seq),max(seq))]
    return dict(cold_C=limits(cold),hot_C=limits(hot),samples=len(cold)+len(hot))
def report():
    expect('J1','BAT','GND','NTC')
    expect('J7','VBAT','GND')
    expect('J8','VBAT','GND')
    expect('D2','VBUS','GND')
    assert {n:v for (r,n),v in nets.items() if r=='J201'}==dict(A1='GND',B9='VBUS',A5='CC1',B5='CC2',B4='VBUS',A12='GND',S1='GND',S2='GND',S3='GND',S4='GND')
    assert parts['J201']['Manufacturer Part']=='MLD-TYPE-C-6P-L6.5'
    for ident in (1,2):
        n='CC'+str(ident)
        res='R20'+str(ident)
        tvs='D20'+str(ident)
        expect(res,n,'GND')
        expect(tvs,n,'GND')
        assert parts[res]['LCSC Part #']=='C25905' and parts[res]['Comment']=='5.1k 1%'
        assert {r for (r,k),v in nets.items() if v==n}=={res,tvs,'J201'}
    assert {r for (r,k),v in nets.items() if v=='VBUS'}=={'D1','D2','J201'}
    assert {r for (r,k),v in nets.items() if v=='USB_5V'}=={'TP2','U1'}
    expect('U2','TEMP','PROG','GND','VCHG','BAT','NC','CHG_N','VCHG','GND')
    expect('Q2','VCHG','BAT','VBAT')
    expect('Q1','VCHG','BAT','VBAT')
    expect('R1','PROG','GND')
    expect('R2','VCHG','TEMP')
    expect('R3','TEMP','GND')
    expect('R4','TEMP','NTC')
    expect('R5','GND','VCHG')
    expect('D1','VCHG','VBUS')
    expect('R7','PWRKEY','GND')
    expect('L1','VANT','GNSS')
    expect('C8','RF_GNSS','GNSS')
    for k in ('C3','C7'):
        expect(k,'VBAT','GND')
        assert parts[k]['Manufacturer Part']=='CL31A107MQHNNNE'
    assert parts['U2']['Manufacturer Part']=='TP4056-42-ESOP8'
    assert parts['Q2']['Manufacturer Part']==parts['Q1']['Manufacturer Part']=='DMP2035U-7'
    a,b,c=map(ohms,['R2','R3','R4'])
    assert (a,b,c)==(6800,1000000,470)
    assert ohms('R1')==10000 and ohms('R5')==10000
    limits=sweep(a,b,c)
    assert limits['cold_C'][0]>.5 and limits['hot_C'][1]<44
    assert limits['cold_C'][1]<6 and limits['hot_C'][0]>39
    # The data sheet only specifies that wiring TEMP directly to ground disables sensing.
    # These ratios do not prove that a particular chip will suspend at the simulated short.
    short=fraction(a,b,c,0)
    opened=fraction(a,b,c,float('inf'))
    assert .05<short<.43 and opened>.82
    points=[]
    for deg in [-5,0,5,10,25,35,40,45,50]:
        ntc=1e4*exp(3950*(1/(deg+273.15)-1/298.15))
        ratio=fraction(a,b,c,ntc)
        points.append(dict(temp_C=deg,ntc_ohm=round(ntc,2),v_ratio=round(ratio,5),nominal_permit=.45<ratio<.80))
    out=dict(ohms={'R2':a,'R3':b,'R4':c},samples=points,charge_current_formula_mA=1.2e6/ohms('R1'),
        nominal_C=[round(temp(a,b,c,10000,3950,f),3) for f in (.80,.45)],tolerance_1pct=limits,
        nominal_trip_ohm=[round(r_trip(a,b,c,f),2) for f in (.80,.45)],
        ratio_short=round(short,5),ratio_open=round(opened,5),retired_values_C=sweep(6340,110000,1000),
        q_pair_ideal_at_2A_25C_mV=45,total_path_limit_mOhm_at_3v65_2A=175)
    return out
if __name__=='__main__':
    d=report()
    if '--save' in sys.argv:(BASE/'design'/'Power.json').write_text(json.dumps(d,indent=2))
    else:assert d==json.loads((BASE/'design'/'Power.json').read_text())
    print('PASS power nets, charger divider',d['nominal_C'],d['tolerance_1pct'])
    print('cold/hot NTC resistance and NTC fault ratios',d['nominal_trip_ohm'],d['ratio_short'],d['ratio_open'])

