"""按 Gerber 焊盘、线束中心线与三种板厚下的包络结果绘制手焊工艺卡。"""
from pathlib import Path
import json,sys,math
CASE=Path(__file__).resolve().parent
sys.path.insert(0,str(CASE.parent/'design'))
import paper as p
from paper import rect,t,line,path,jade,edge,mid,ink,terra,cream,pale
report=json.loads((CASE.parent/'validation/joints.json').read_text())
pads=report['pads']
wire=json.loads((CASE/'ports.json').read_text())
gaps=report['near_mm']['0.8']
assert all(d==gaps for d in report['near_mm'].values())
gold='#F6DEA5'
tan='#C59948'
def curve(ctrl):
    n=len(ctrl)-1
    for i in range(241):
        a=i/240
        yield [sum(c[k]*math.comb(n,j)*(1-a)**(n-j)*a**j for j,c in enumerate(ctrl)) for k in range(3)]
def uv(point):
    x,y,z=point
    a=math.radians(12.56)
    return (15.5-y,x*math.cos(a)+z*math.sin(a)+13)
def begin(k):
    g=wire[k]
    return list(map(uv,g[0]+list(curve([g[0][-1]]+g[1]))[1:]))
def note(x,y,arr,w=71):
    for i,text in enumerate(arr):
        t(x,y+i*5.2,text,8.4,mid,width=w)
def dim(x,y,X,Y,val):
    line(x,y,X,Y,mid,.19)
    if x==X:
        for yy in [y,Y]:line(x-1,yy,x+1,yy,mid,.19)
        t(x+2,(y+Y)*.5+1,val,7.6,mid,'R')
    else:
        for xx in [x,X]:line(xx,y-1,xx,y+1,mid,.19)
        t((x+X)*.5,y-1.5,val,7.6,mid,'R','c')
def power():
    t(14,42,'01     电池包   /   J1',12,ink,'B')
    t(196,42,'从板底看，+U 向左，+V 向上     ·     单位 mm',8.6,mid,'B','r')
    s=11.
    def project(u,v):return (91-(u-3.85)*s,73-(v-23.86)*s)
    rect(14,48,101,51,pale,2)
    line(17,49.46,112,49.46,jade,.4)
    centers=[]
    for i,ref in enumerate(('3   NTC','2   GND','1   BAT +')):
        a=pads['J1.'+str(3-i)]
        X,Y=project(*a['uv'])
        centers.append(X)
        w,h=[v*s for v in a['copper']]
        rect(X-w/2,Y-h/2,w,h,gold,0,tan)
        rect(X-.6*s,Y-.2*s,1.20*s,1.5*s,'#F9F7EE',0,terra,.40)
        t(X,94.4,ref,8.6,ink,'B','c')
    for n,col in [(2,'#4A6265'),(3,'#D39E2B'),(1,'#C06143')]:
        pts=[]
        for u,v in begin('Lead'+str(n)):
            x,y=project(u,v)
            if x<17:break
            pts.append((x,y))
        path(pts,None,'#FFFFFF',4.1)
        path(pts,None,col,2.84)
    dim(centers[1],84.8,centers[2],84.8,'2.60')
    dim(104,73-1.3*s,104,73-.2*s,'1.10')
    t(121,53,'每处焊料限高 1.00',10.5,terra,'B')
    note(121,60,['金色底为 1.75 × 2.60 铜面。红框 1.20 × 1.50',
        '沿 U 居中，贴 V 较小的一边。外侧 1.10 留给过线。',
        '禁止整片堆锡。邻线经过处须有完整绝缘层。',
        '检查焊料、毛刺、剥皮长度与弯折应力。'])
    note(121,84,['灰、黄、红为三根导线的中心路径投影。',
        '下料前核对端序，不要以颜色判断极性。',
        '用断电线束和仿形块试装，严禁加热电芯。'])
    a=gaps['J1.2']['Lead1'];b=gaps['J1.3']['Lead2']
    t(14,106,f'焊接区对相邻绝缘线的最近间隙    /    J1.2 对正极线 {a:.3f}      ·      J1.3 对负极线 {b:.3f}',8.8,jade,'B')
def rf():
    t(14,122,'02     同轴   /   J3、J4、J5',12,ink,'B')
    t(196,122,'从板顶看，+U 向右，+V 向上     ·     J5 转 180°',8.6,mid,'B','r')
    for i,title in enumerate(['J3    /    LTE','J4    /    蓝牙与 Wi-Fi','J5    /    北斗与 GPS']):
        x=43+62*i
        rect(x-29,128,58,57,pale,2)
        t(x-25,134.7,title,8.8,ink,'B')
        ref='J'+str(i+3)
        u,v=pads[ref+'.2']['uv']
        s=14.
        y=172 if i<2 else 149
        for n in '132':
            q=pads[ref+'.'+n]
            U,V=q['uv']
            w,h=[a*s for a in q['copper']]
            X=x+(U-u)*s;Y=y-(V-v)*s
            rect(X-w/2,Y-h/2,w,h,gold,0,tan)
            t(X,Y+1,n,9,ink,'B','c')
        first,last=begin('RF'+str(i+3))[:2]
        X,Y=x+(last[0]-u)*s,y-(last[1]-v)*s
        line(x+(X-x)*.13,y+(Y-y)*.13,X,Y,jade,.5,True)
        line(X,Y,X+(X-x)*.53,Y+(Y-y)*.53,jade,1.)
        a,b=(29.30,5.02) if i==0 else (29.30,23.42) if i==1 else (1.90,22.27)
        assert abs(u-a)<.001 and abs(v-b)<.001
        t(x+25,134.7,f'{u:.2f} , {v:.2f}',7.7,mid,'R','r')
    t(14,192,'芯线 → 2     /     Ø0.81、50 Ω    ·    焊盘 0.82 × 0.89    ·    焊料高 ≤ 0.80。右上角数字为中心的 U、V 坐标。',8.65,mid)
    t(14,197.6,'编织屏蔽 → 1 与 3     /     各 0.74 × 1.21    ·    焊料高 ≤ 1.30。虚线为板端方向，防止剥出的丝股搭到芯线。',8.65,mid)
    t(14,203.2,'J5 的 2 脚带直流偏置。通电前核对有源天线与供电，测量口加隔直。射频区不堆胶，匹配后再定固定方式。',8.65,terra)
def ends():
    t(14,217,'03     供应商签样   /   天线端',12,ink,'B')
    t(196,217,'叠加 Joints-fit.step 与 Moon-fit.step 核对',8.6,mid,'B','r')
    for i,(name,box,ref,gap) in enumerate([
        ('天线端','端接占用上限','位置与方向','最近邻间隙'),
        ('ANT3    4G','1.90 × 1.40 × 1.15','内弧 51.38，沿圆周，−18.0°','上盖 0.450'),
        ('ANT4    2.4 G','1.90 × 1.40 × 1.05','内弧 51.26，沿 Y，+12.8°','极限电池 %.3f'%gaps['ANT4']['Pack']),
        ('ANT5    卫星','1.55 × 1.40 × 1.20','U 10.50 侧面，V 13.00，高 4.80','其余零件 ≥ 0.60')]):
        y=223+8.6*i
        rect(14,y,182,8.61,jade if not i else pale if i%2 else '#F8F9F7',0)
        for x,s,w in zip([17,51,97,162],[name,box,ref,gap],[32,44,63,32]):
            t(x,y+5.55,s,8.3,'#FFFFFF' if not i else ink,'B' if not i else 'R',width=w)
    note(14,264,['按 0.70、0.80、0.90 三档板厚和 8.22 厚电池仿形块算间隙。排除本线和其连接面，未计锡尖、挠曲、偏位或壳体收缩。',
       '2.4 GHz 同轴距天线体最小约 0.190，4G 同轴约 0.220。端接占用须含剥线、焊锡和绝缘，天线厂须确认实际出线。',
       '先做断电线束样，再做功率、接触压降、装壳射频和机械拉脱验证。焊接和绝缘由合格人员完成。'],182)
if __name__=='__main__':
    c=p.pdf(CASE/'Ends.pdf','喵迹 A5  /  手焊位置和天线接头限高')
    p.masthead('手焊与端接    /    Rev 5','电池与天线怎么出线','01    /    01')
    power();rf();ends()
    line(14,281,196,281)
    t(14,287,'按标注尺寸检查。仅作放大示意。三路射频与电池线不开钢网。',8.2,mid)
    t(196,287,'mm    /    示意',8.3,mid,'B','r')
    c.showPage();c.save()
