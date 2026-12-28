"""由电池检具和线束表生成电池包询价图。电量、保护、重量和电流均为项目要求。"""
from pathlib import Path
import csv,json,sys
C=Path(__file__).resolve().parent
sys.path.insert(0,str(C.parent/'design'))
import paper as p
from paper import mm,rect,t,line,path,jade,edge,mid,ink,terra,cream,pale
def dim(x,y,X,Y,val,wide):
    line(x,y,X,Y,mid,.22)
    if y==Y:
        for a in (x,X):line(a,y-1.45,a,y+1.45,mid,.22)
        t((x+X)/2,y-1.35,val,8.15,mid,'B','c',wide)
    else:
        for a in (y,Y):line(x-1.45,a,x+1.45,a,mid,.22)
        t(x+2.0,(y+Y)/2+1,val,8.15,mid,'B',width=wide)
def main():
    rows=list(csv.reader((C/'Harness.csv').open(encoding='utf-8-sig')))[1:4]
    v=json.loads((C/'gauge.json').read_text())
    w,h,s=v['nominal_mm']
    H=v['limit_mm'][2]
    assert [w,h,s,H]==[17.8,29.14,7.72,8.22]
    assert [a[1] for a in rows]==['J1.1','J1.2','J1.3']
    g=json.loads((C.parent/'design/size.json').read_text())['Moon']
    mass=g['g_parts']['电池含保护与三线']
    a=p.pdf(C/'Pack.pdf','喵迹 A5   /   成品电池包与引出方向')
    p.masthead('部件询价    /    BAT1','单节软包电池与三线出线','Rev 5')
    t(14,39,'1S   /   3.7 V 标称   /   4.20 V 满充   /   215 mAh 目标   /   总质量预算 %.2f g   /   成品按最大外形验收'%mass,9.35,mid,width=182)
    t(14,51,'01    包底中心作原点，从 +Z 向下看',10.2,jade,'B')
    t(111,51,'02    从 +X 看，包底 Z = 0',10.2,jade,'B')
    x,y,k=38,62,2.8
    rect(x,y,w*k,h*k,cream,.65*k,terra,.2)
    cx,cy=x+w*k/2,y+h*k/2
    dim(x,58.8,x+w*k,58.8,'17.80',39)
    dim(x+w*k+4,y,x+w*k+4,y+h*k,'29.14',14)
    t(cx,72,'最大投影',10.55,ink,'B','c')
    t(cx,78.5,'四角  R0.65',8.7,mid,'R','c')
    line(cx-2,cy,cx+12,cy,mid,.24)
    line(cx,cy+2,cx,cy-12,mid,.24)
    path([(cx+12,cy),(cx+10.2,cy-1),(cx+10.2,cy+1)],mid,None)
    path([(cx,cy-12),(cx-1,cy-10.2),(cx+1,cy-10.2)],mid,None)
    t(cx+13,cy+1,'+X',8.6,mid)
    t(cx,cy-14,'+Y',8.6,mid,align='c')
    t(cx,cy+7,'(0, 0)',8.4,mid,align='c')
    t(cx,124,'三线向 −X 引出',9.3,jade,'B','c')
    colors=['#BB523A','#263F46','#A97410']
    for n,row in enumerate(rows):
        dx,dy,z=map(float,row[-3:])
        assert abs(dx+w/2)<.001 and z==1.05
        yy=cy-k*dy
        line(x,yy,x-12.5,yy,colors[n],float(row[5])*k)
        t(x-14,yy+1,['+','−','T'][n],8,colors[n],'B','r')
    t(14,151,'颜色只标功能，交付前逐根核对极性。',8.15,mid)
    x,y=112,83
    rect(x,y-H*k,h*k,H*k,pale,k*.48,jade,.2)
    rect(x,y-s*k,h*k,s*k,cream,k*.48,terra,.2)
    line(x-1.3,y,x+h*k+1.3,y,mid,.2)
    t(x+3.5,77.5,'7.72    交付上限',9.8,ink,'B')
    t(x+h*k-3,77.5,'+Y',8.4,mid,align='r')
    line(x+49,y-H*k,x+53,56,mid,.18)
    t(x+54,57,'8.22    极限',8.4,jade,'B')
    t(111,90,'上下周边 R0.48。阴影上沿为几何限值。',8.1,mid)
    for j,(name,txt) in enumerate([('外形计入','保护板、NTC、极耳、包膜、折边与线根。'),('高度留量','额外 0.50 须由厂家核定全寿命尺寸变化。'),('电气隔离','三线出厂前完成连接、绝缘和固定。'),('端部处理','板端直焊，不装插头，不允许散芯替代。'),('优先评审','按配套 STEP 复核圆角、线根和引出方向。')]):
        sy=101.0+9.5*j
        line(111,sy-5.85,196,sy-5.85)
        t(111,sy,name,8.65,jade,'B')
        t(130,sy,txt,8.35,ink,width=66)
    t(111,151,'超限或异常变形应停用。不得靠压紧或挤线合盖。',8.2,terra,'B',width=85)
    line(14,158,196,158)
    t(14,167,'03    线根中心与装配路径',10.4,jade,'B')
    t(196,167,'线径按 Ø0.72 建模    /    长度须签样后定',8.35,mid,'B','r')
    body=[['接口','用途','X','Y','Z','中心线长','弯曲半径','电池端']]
    for n,row in enumerate(rows):
        body.append([row[1],['BAT+','GND','NTC'][n],*['%.2f'%float(r) for r in row[-3:]],row[6],row[7],['保护正极','保护负极','10 kΩ B3950 接负端'][n]])
    for j,row in enumerate(body):
        yy=171.5+7.4*j
        rect(14,yy,182,7.41,jade if not j else pale if j%2 else '#FAFBFA',0)
        for a1,width,txt in zip([17,35,54,72,92,108,130,152],[16,18,17,19,15,21,21,42],row):
            t(a1,yy+4.95,txt,8.55,ink if j else '#FFFFFF','R' if j else 'B',width=width)
    t(14,207,'线长取自 Harness.csv，仅表征装配中心线。需按电流、温升、剥线、端接及应力释放复核线径和裁切长。',8.5,mid,width=182)
    t(14,218,'04    请随报价附带以下资料',10.4,jade,'B')
    for i,(tag,msg) in enumerate([
        ('电芯与保护','单节 4.20 V，充电能力至少 150 mA，含过充、过放、过流、短路保护及贴芯测温。提供电芯、保护和热敏精度资料。'),
        ('发射供电','持续输出能力须超过 1 A，能耐受 2 A 瞬态。请给出脉冲宽度、占空比、保护跳闸与恢复条件。整机须再做实际发射试验。'),
        ('阶跃压降','按基线约 3.65 V、增量 2 A，整包含保护板和引线至 J1 的压降目标不超过 200 mV。请说明温度、荷电状态、老化条件。'),
        ('机械签样','提供最大外形图、三线坐标、成品克重、允许固定方式和各温区寿命数据。先送绝缘等形件，勿发裸电芯或在电芯上返修。'),
        ('商务条件','请分别报样品、96 套和 120 套的含税单价、交期、最小订购量、开样费、批量测试和运输资料。任何替代先回图确认。')
    ]):
        y=227.5+i*10.4
        line(14,y-5.55,196,y-5.55)
        t(14,y,tag,9.15,jade,'B')
        t(39,y,msg,8.75,ink,width=157)
    line(14,281,196,281)
    t(14,287,'电池厂评估图    /    与 Pack-gauge.step、Harness.csv 和 Ends.pdf 同用。图纸仅供询价，未获签样。',8.1,mid)
    t(196,287,'mm    /    2.8 ×',8.3,mid,'B','r')
    a.showPage();a.save()
if __name__=='__main__':main()

