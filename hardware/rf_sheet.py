"""用几何校验文件、Gerber 渲染图和焊盘表复建 RF 核对图。"""
import sys, json, csv
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'design'))
import paper as p
from paper import jade,mid,ink,edge,pale,terra,t,line,path,rect,mm
rf=json.loads((H/'RF.json').read_text())
pins={d['Designator']+'.'+d['Pin']:(float(d['X (mm)']),float(d['Y (mm)'])) for d in
      csv.DictReader((H/'Pads.csv').open(encoding='utf-8-sig'))}
c=p.pdf(H/'RF.pdf','喵迹 A5    /    主板三路射频核对')
p.masthead('交厂核对   /   Rev 5','射频布线和阻抗核对','01    /    01')
t(14,38,'顶层 GTL 至 G1    /    单端 50 Ω    /    工程线宽 0.155 mm    /    参考层距离 0.0994 mm    /    询价阶段',9.55,mid,width=182)
line(14,43,196,43)
x,y,z=14,51,3.38
c.drawImage(str(H/'PCB-top.png'),x*mm,(297-y-z*26)*mm,z*31*mm,z*26*mm,mask='auto')
uv=lambda a,b:(x+a*z,y+(26-b)*z)
routes=[('GNSS','J5','62','C8','北斗 / GPS','C13、C14   ·   L1 送偏置','#84F2A6'),
        ('BLE','J4','51','R9','蓝牙 / Wi-Fi','C11、C12   ·   2.4 GHz','#88D9FF'),
        ('LTE','J3','33','R8','Cat.1','C9、C10   ·   4G 主天线','#FF9558')]
c.setLineCap(1)
for j,(key,jack,pin,series,lab,extra,color) in enumerate(routes):
    subset=[s for s in rf['sections'] if s['net'] in (key,'RF_'+key)]
    gy=y+j*31
    for w,hue in ((1.41,'#0D2F31'),(.79,color)):
        for s in subset:line(*uv(*s['start']),*uv(*s['end']),hue,w)
    for ref in ('U1.'+pin,jack+'.2',series+'.1',series+'.2'):
        a,b=uv(*pins[ref])
        rect(a-.92,b-.92,1.84,1.84,color,.92,ink,.23)
    a,b=uv(*pins[jack+'.2'])
    dx=7.6 if j==0 else -8.9
    dy=6.7 if j!=2 else -6.8
    line(a,b,a+dx,b+dy,color,.29)
    rect(a+dx-4.4,b+dy-2.65,8.8,5.3,color,.95)
    t(a+dx,b+dy+.93,jack,8.8,ink,'B','c')
    rect(126,gy+.3,4.2,3.6,color,.9,mid,.17)
    t(133,gy+3.45,jack+'    '+lab,10.3,ink,'B')
    t(126,gy+10,'U1.'+pin+'    /    '+series+'    /    '+jack+'.2',8.85,jade,'B')
    t(126,gy+15.85,extra,8.6,mid)
    t(126,gy+21.6,'G1 最小边距约 %.2f    ·    %d 段'%(min(a['min_g1_center_mm'] for a in subset),len(subset)),8.4,mid)
    if j<2:line(126,gy+27,196,gy+27)
t(14,147.1,'顶面看，左下为原点。高亮线条已加粗。距离从走线中心线量起，按 0.02 mm 栅格估计，仅复核参考面连续性。',8.6,mid,width=182)
line(14,153,196,153)
t(14,163,'蚀刻后均匀截面估算',12.5,jade,'B')
t(196,163,'单位 Ω     /     浅色为目标 ±10% 范围',8.55,mid,'R','r')
u=lambda ohm:78.2+(ohm-40)*5.87
rect(u(45),172,u(55)-u(45),45,pale,0)
for v in [40,45,50,55,60]:
    line(u(v),172,u(v),217,jade if v==50 else edge,.24,v!=50)
    t(u(v),170,str(v),8.15,jade if v==50 else mid,'B','c')
data=rf['scenarios']
for i,(key,lab) in enumerate([('w170','改版前    /    0.170'),('default','当前    /    0.155'),
                              ('close','当前    /    每侧距地 0.24'),('h85','当前    /    介质厚 0.085'),
                              ('h115','当前    /    介质厚 0.115')]):
    gy=176.6+9*i
    v=data['fab_'+key]['ohm']
    hue=terra if not i else jade if i==1 else mid
    t(14,gy+1.05,lab,8.65,hue,'B' if i==1 else 'R')
    line(u(40),gy,u(v),gy,hue,.49)
    rect(u(v)-1.05,gy-1.05,2.1,2.1,hue,1.04)
    rect(u(v)+2.,gy-1.75,9.5,3.6,pale if u(55)-u(v)>11 else '#FFFFFF',.1)
    t(u(v)+2.6,gy+1.,'%.2f'%v,8.45,hue,'B')
t(14,224.2,'假设 1 oz 成品铜 0.04064，梯形铜的上底较下底窄 0.0254，基材和铜面阻焊分别按 0.0254、0.01524。',8.5,mid,width=182)
t(14,230,'树脂介质 Dk 取 4.4，阻焊取 3.8。板厂须用压合后的实际参数复算。线宽线距公差与实测阻抗公差分开报价。',8.5,mid,width=182)
line(14,236,196,236)
t(14,246,'首板确认',11.7,jade,'B')
for i,s in enumerate([
    'R8、R9 先用 0 Ω，C8 保持隔直，C9 至 C14 暂不装。三副 50 Ω 同轴都用 1、3 接屏蔽，2 接芯线。',
    'J5 是有源天线，核实 3.3 V 和供电电流。仪表隔直并保护输入。装上电池、外壳和假颈后重新匹配。',
    '比较开盖、合盖和近体时的 LTE 发射、蓝牙丢包、Wi-Fi 扫描、卫星冷启动和载噪比。同步捕获电源跌落。',
    '当前数字仅为叠层敏感度分析。弯折、焊盘、偏置、馈线、装配误差和实际驻波都需要另外验证。']):
    t(14,253.7+6.25*i,s,8.8,ink if i<3 else terra,width=182)
line(14,281,196,281)
t(14,287,'与 Fab.pdf、Gerber-A5-CAM.zip 和 Assembly.pdf 配套。详细假设与计算见 RF.md。',8.25,mid,width=151)
t(196,287,'mm   /   EVT',8.25,mid,'B','r')
c.save()
