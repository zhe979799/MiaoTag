"""夹具加工参考图。钻孔表同时列出 PCB 原点和板架原点，DXF 保留铜面基准。"""
from pathlib import Path
import json,csv,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'design'))
import paper as p
from paper import mm,line,t,path,rect,ink,mid,edge,jade,terra,pale,HexColor
from guide import table,txt,label,fig,strip,leader,end
import jig as j
proof=json.loads((D.parent/'validation/jig.json').read_text())
def main():
    p.pdf(D/'Setup.pdf','喵迹 A5   /   桌面 USB 烧录夹具')
    p.masthead('下载与复测','主板针床与接线','01   /   02')
    t(14,38,'裸板装配后、落壳前使用。电池和充电座均不装在夹具内。夹具只用于调试，J1 独立供电。',9.4,mid)
    fig('Fixture',14,44,103,87.55)
    label(124,51,'立柱限位，针尖触板',70)
    txt(124,60,[
        '下托与上针板各一件，另备两根',
        'Ø3 × 18 光轴、两套 M3 紧固件。',
        '10 个针位都在顶面，基础烧录只装',
        'TP1–TP6，余 4 针为可选调试。',
        '板底支在五处绝缘台面，背面 J1',
        '导线走开槽，三路天线向侧方接出。',
        '按板上铜面校准，再垫片固定。',
        '不要直接把切边当作精密定位面。',
        '示意已拉开。压合时只用直线行程。'
    ],w=72,dy=7.35)
    table(14,139,[29,46,107],[
        ['针号','网络','用途'],
        ['TP1','BOOT','经常开触点短接本机 TP6，按原厂时序进入下载后释放'],
        ['TP2','USB_5V','USB 的 VBUS 检测，不能用于供电或充电'],
        ['TP3 / 4','USB_DP / DM','D+ 与 D− 线对，走短线、保持成对，不要交叉或留支线'],
        ['TP5','GND','设备、USB 及外部电源共地'],
        ['TP6','VDD_EXT','本机输出，供 BOOT 跳接参考。禁止外部供电或直接接 5 V'],
        ['TP7 / 8','DBG_TX / RX','3.3 V 逻辑。TX 接接收端，RX 接发送端，无需外接 VCC'],
        ['TP9 / 10','RESET_N / PWRKEY','开漏控制，不使用时高阻。板上 PWRKEY 默认有电阻下拉'],
    ],dy=9.35,size=9.16)
    label(14,225,'首件顺序')
    txt(14,233,[
        '1.  关闭所有电源，接齐测试天线或合适负载。J5 带有源天线偏置，测试仪表必须采取隔直措施。接 J1 的正负极，J2 留空。',
        '2.  空夹具测无相邻短路、方向正确。放无电板，确认导向和针尖位置。均匀落下上针板，验证每个针脚导通后才允许上电。',
        '3.  J1 使用符合整机要求的稳压限流源。按合宙下载说明烧录后断电，释放 BOOT，正常上电，检查 BLE、SIM 及三轴读数。',
        '4.  先断开 USB 和外部供电，确认无回灌再抬板。J1、J3、J4、J5 的手焊或接线由夹具外完成。严禁用信号探针传输发射峰值电流。'
    ],dy=6.65)
    strip(14,263,182,'整套','Jig-fit.step   ·   Wired-fit.step   ·   Plate.step   ·   Plate.dxf   ·   Nest.step   ·   Nest.stl   ·   Pins.csv')
    end('分解图省略尾线、外部紧固件和垫片。探针为校验包络，需供应商确定针套配合、弹力和额定工作行程。')
    p.masthead('下载与复测','上针板孔位    /    顶面观察','02   /   02')
    t(14,38,'毫米，放大 2.60 倍。下表同时列出以主板和上针板左下角为原点的坐标，X 向右、Y 向上。',9.4,mid)
    s=2.60
    def pt(x,y):return (105+(x-15.5)*s,101-(y-13.)*s)
    def frame(x,y,X,Y,r,bg,border=ink):
        rect(*pt(x,Y),(X-x)*s,(Y-y)*s,bg,r*s,border,.26)
    frame(j.U,j.V,31-j.U,26-j.V,3.,pale,jade)
    frame(0,0,31,26,1.75,None,edge)
    frame(*j.window,1.5,'#FFFFFF',edge)
    for name,r,pts in [('导柱',1.53,j.guides),('螺栓',1.65,j.screws),('针',.3,j.labels().values())]:
        for uv in pts:
            x,y=pt(*uv)
            color=terra if name=='针' else jade if name=='导柱' else ink
            p.style(color,.18);p.c.setFillColor(HexColor(color if name=='针' else '#FFFFFF'))
            p.c.circle(x*mm,(297-y)*mm,r*s,fill=1,stroke=1)
            if name=='针':continue
            t(x,y+1.,name,6.36,color,'B','c')
    t(107,99,'观察窗',10.95,jade,'B','c')
    t(107,106,'18.30 × 17.60',8.3,mid,'B','c')
    t(105,146,'48 × 42 × 4.50    /    导柱孔 Ø3.06    /    紧固孔 Ø3.30',8.5,mid,'B','c')
    for i,u,v in [(1,37,64),(2,37,70.5),(3,37,77),(4,37,83.5),(5,37,90),(10,37,118),(9,37,124.6),(6,173,108),(7,173,96),(8,173,84)]:
        pos=pt(*j.labels()['TP'+str(i)])
        path([pos,((pos[0]+u)/2,v-1.1),(u,v-1.1)],outline=terra,width=.185)
        t(u+(1.3 if u>100 else -1.3),v,'TP'+str(i),8.6,terra,'B','l' if u>100 else 'r')
    source=list(csv.reader((D/'Pins.csv').open(encoding='utf-8-sig')))[1:]
    table(14,163,[26,36,30,30,30,30],[['针号','网络','主板 u','主板 v','上针板 X','上针板 Y']]+[a[:6] for a in source],dy=7.35,size=8.7,right=(2,3,4,5))
    txt(14,252,[
        '橙色为探针孔。预设 Ø0.60，孔距最小 %.3f，孔间壁 %.3f。使用绝缘板精钻，按签样针套修正孔径，不按打印成孔交付。'%(proof['min_pitch_mm'],proof['web_mm']),
        '针板底面至针尖自由距离 4.30，主板厚 0.70 至 0.90，设计压缩 0.80 至 1.00。针尖外径上限 0.38，总径向偏心控制在 0.14 内。',
        'Jig-fit.step 与 Plate.dxf 以主板左下角为 (0,0)。上针板左下角为 (−8.50, −8.00)。需要核对刚度、弹力、偏摆和接触阻抗。'
    ],dy=6.98)
    end('孔位从 hardware/Pads.csv 读取，禁止镜像。橙色针孔以 Plate.dxf 圆心为准。上针板和下托需在同一套基准中后加工。')
    p.c.save()
if __name__=='__main__':main()
