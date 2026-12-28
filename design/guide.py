"""A4 产品和装配手册。图来自本项目，截面从最终 STEP 网格计算，数据取自工作簿和验证表。"""
from pathlib import Path
from functools import lru_cache
import sys,json,csv
import openpyxl
import paper as p
from paper import t,rect,path,line,mm,ink,jade,mid,pale,soft,cream,edge,terra,HexColor
import section
D=Path(__file__).resolve().parent
R=D.parent
V=R/'visuals'
db=openpyxl.load_workbook(D/'Budget.xlsx',data_only=True)
g=json.loads((D/'size.json').read_text())['Moon']
f=json.loads((R/'case/fit.json').read_text())
mat=json.loads((R/'validation/stack.json').read_text())
W='#FFFFFF'
clay='#B35232'
sea='#356F74'
yellow='#F6CA83'
grey='#BED0D3'
dark='#213D42'
tints={'U1':grey,'GNSS':'#F5E2B7','Radio24':'#2D7CA5','LTE':'#D5723B','Pack':yellow,
       'Grip':'#84B4A2','Belt':'#CFDAD4','Cap':'#99C9B9','Shell':jade,'PCB':'#114740',
       'GNSS_PSA':'#889895','Foam1':'#D9C7B2','Foam2':'#D9C7B2','Tray':'#C1DEDB',
       'Sleeve1':'#7998AD','Pad1':'#CF732C','Spring1':'#EBA851','BZ1':'#3E555C','U2':'#3E555C'}
def csvrows(name):
    with (D/name).open(encoding='utf-8-sig',newline='') as h:return list(csv.reader(h))[1:]
def header(n,label,heading,sub):
    idx='p%d'%n
    p.c.bookmarkPage(idx)
    p.c.addOutlineEntry(heading,idx)
    p.masthead(label,heading,'%02d   /   09'%n)
    t(14,38,sub,9.45,mid,width=182)
def end(what):
    line(14,281,196,281)
    t(14,287,what,8.1,mid,width=142)
    t(196,287,'工程样机    /    未实测',8.05,mid,'B','r')
    p.c.showPage()
def fig(name,x,y,w,h,folder=V):
    p.c.drawImage(str(folder/(name+'.png')),x*mm,(297-y-h)*mm,w*mm,h*mm,preserveAspectRatio=True)
def label(x,y,a,w=182):
    t(x,y,a,11.6,jade,'B',width=w)
def txt(x,y,rows,w=182,dy=5.8,size=9.3,col=ink):
    for s in rows:
        t(x,y,s,size,col,width=w);y+=dy
def chip(x,y,n,heading,detail,w):
    t(x,y,n,8.7,mid,'B',width=w)
    t(x,y+9,heading,19,ink,'B',width=w)
    t(x,y+16,detail,8.4,mid,width=w)
def strip(x,y,w,tag,s):
    rect(x,y,w,11.3,pale,1.3)
    t(x+3,y+7.1,tag,9.2,jade,'B')
    t(x+w-3,y+7.1,s,8.8,ink,'R','r',width=w-30)
def table(x,y,widths,rows,em=(),dy=9.,size=9.25,right=()):
    for j,row in enumerate(rows):
        if j==0 or j in em or j%2==0:
            rect(x,y,sum(widths),dy,ink if j==0 else '#D9EEE6' if j in em else '#F1F6F3',0)
        off=x
        for k,val in enumerate(row):
            t(off+(widths[k]-2.55 if k in right else 2.55),y+dy*.5+1.13,str(val),size,
              W if not j else jade if j in em else ink,'B' if j in em or j==0 else 'R',
              'r' if k in right else 'l',widths[k]-5.1)
            off+=widths[k]
        y+=dy
def linktext(x,y,desc,ref,w=182):
    t(x,y,desc,8.6,jade,'B',width=w)
    p.c.linkURL(ref,(x*mm,(295-y)*mm,(x+w)*mm,(301-y)*mm),relative=0,thickness=0)
def leader(x,y,x2,y2,msg,align='l',col=ink):
    y1=y2+2.1
    path([(x,y),(x2,y1),(x2+(-6.3 if align=='r' else 6.3),y1)],outline=col,width=.21)
    rect(x-.52,y-.52,1.04,1.04,col,.51)
    t(x2,y2,msg,8.8,col,'B',align)
def sliceat(at,x,y,s,mode='Moon',omit=(),add=()):
    uv=lambda a,b:(x+s*a,y+s*(53-b))
    shapes=section.plane(at,mode)
    if add:shapes.update({k:a for k,a in section.plane(at).items() if k in add})
    for name,sh in shapes.items():
        if name in omit:continue
        d=p.c.beginPath()
        for pts in section.paths(sh):
            for j,(a,b) in enumerate(pts):
                px,py=uv(a,b)
                (d.moveTo if not j else d.lineTo)(px*mm,(297-py)*mm)
            d.close()
        p.c.setFillColor(HexColor(tints.get(name,'#B36838' if name.startswith('RF') else '#678384')))
        p.style(ink,.132)
        p.c.drawPath(d,stroke=1,fill=1,fillMode=0)
    return uv
def legend(x,y,captions):
    for k,desc,span in captions:
        rect(x,y-2.7,3.4,2.8,tints[k],.6)
        t(x+5,y,desc,8.2,ink,'R',width=span-6)
        x+=span
def cover():
    header(1,'MOON    /    AIR8000A','喵迹 Moon    全弧形猫用定位器','一块平直主板与一块平直电池分坐在两个斜面，外盖和贴颈面沿项圈弯曲。参考内周 240 mm。')
    fig('Studio',14,44,182,118.91)
    chip(14,171,'佩戴外包  /  mm','47.73 × 33.54 × 16.54','含 10 mm 软托，不含织带',78)
    chip(96,171,'最大径向突出','14.48 mm','相对参考圆，非包围盒高度',51)
    chip(151,171,'估算佩戴质量',f"{g['g']:.2f} g",'PA12 壳、215 mAh 与 SIM',45)
    line(14,194,196,194)
    fig('Profile',14,198,182,69.08)
    t(59,274,'旧款 Air     /     20.38 mm',9.1,mid,'B','c')
    t(151,274,'A5 Moon     /     14.48 mm',9.1,jade,'B','c')
    end('同一只数字猫、同一比例、同一相机角度。对比标的是最大径向突出。非实拍，未做动物试戴。')
def sectionpage():
    header(2,'几何    /    A5','外面一整段圆弧，里面两块平面','下图从装配模型沿项圈方向剖切。主板倾角 −12.56°，电池包倾角 +16.72°，两侧均保持平直。')
    label(14,49,'A     中部剖面')
    t(196,49,'Y = +0.371 mm     /     3.35 ×',8.3,mid,'B','r')
    uv=sliceat(.371,105,60,3.35)
    a,b=uv(-10.6,47.82)
    t(a,b+1.05,'北斗 / GPS',8.0,ink,'B','c')
    a,b=uv(12.9,43.35)
    t(a,b,'215 mAh',10.,dark,'B','c')
    leader(*uv(-15.55,43.02),25,59,'Air8000A')
    leader(*uv(12.08,50),171,59,'2.4 GHz',col=sea)
    leader(*uv(0,40.9),101,122,'贴颈面 R40.24',align='r')
    legend(15,145,[('Shell','底壳',22),('Cap','弧盖',22),('U1','模组',23),('PCB','四层板',27),('Pack','电池包',28),('Grip','软托',24),('Belt','参考织带',33)])
    line(14,152,196,152)
    label(14,162,'B     沿蜂窝天线剖面')
    t(196,162,'Y = −10.451 mm     /     3.35 ×',8.3,mid,'B','r')
    uv=sliceat(-10.451,105,174,3.35)
    leader(*uv(8.0,50.87),159,174,'4G 柔性天线',col=clay)
    a,b=uv(-16.75,39.2)
    t(a,b+.68,'BZ1',7.7,W,'B','c')
    leader(*uv(.02,44.42),132,233,'J2 接触充电')
    txt(14,245,[
        '上下曲面之间的局部厚度与正交外包高度不同。顶部 R52.68 减去项圈内周参考半径 38.20，得 14.48 mm。',
        '相比 A4 Air，峰值少 5.90 mm，约降低 29%。外包高度减少 2.14 mm，长度增加 1.03 mm，宽度增加 3.40 mm。',
        '10 mm 与 12 mm 两件软托二选一，必须保留项圈的安全脱开功能。先由纸样和无电模型判断是否过宽。',
        '按 100% 打印 case/Scale-100.pdf，量两条 50 mm 校准尺。三档曲率检具与无电试装见 case/Fit-card.pdf。'
    ],dy=6.7)
    end('剖面按实际 CAD 三角面求交。器件为包络，焊锡和线缆剥头未细化。放大剖面不能替代加工图。')
def airspace():
    header(3,'结构    /    射频','三副天线藏在盖内','浅色壳盖采用非导电材料。天线不穿出外壳，底部只保留两个充电孔。两片柔性天线在图中用颜色区分。')
    fig('Exploded',14,44,82,101.9)
    fig('Inside',101,44,95,62.06)
    label(101,116,'取下上盖看天线')
    txt(101,124,['橙色长片沿着边缘弧面布置，负责 4G。','蓝色短片在电池上方，负责蓝牙和 Wi-Fi。','白色陶瓷在模组上方，接收北斗与 GPS。','每条同轴都需定制短线，壳内无余量盘长线。'],w=95,dy=6.6)
    line(14,153,196,153)
    label(14,163,'馈电位置与验收包络')
    t(196,163,'形状单位 mm     /     包络含端接凸起',8.2,mid,'B','r')
    rows=[['功能','接口','留位上限','中心线长','最小弯曲半径','要求']]
    for k,a,b,c in [('3','蜂窝 LTE','36.8 × 8.2 × 0.32','短边引线'),('4','BLE 及 Wi-Fi','16.2 × 8.2 × 0.45','长边平行走线'),('5','卫星接收','10 × 10 × 4.50','3.3 V 有源偏置')]:
        d=f['wires']['RF'+k]
        rows.append([a,'J'+k,b,'%.3f'%d['length_mm'],'%.3f'%d['Rmin_mm'],c])
    table(14,169,[32,16,43,24,31,36],rows,dy=9.1,size=8.95,right=(3,4))
    txt(14,213,[
        '50 Ω、外径 0.81 mm 的同轴直焊。中心线为装配长度，裁线另加剥头和工艺余量。J3、J4、J5 的 2 脚接芯线，1 和 3 接屏蔽。',
        'J5 的偏置经 L1 提供，C8 隔直。仪器端需隔直。J4 同轴与天线在端接区最小留约 0.190 mm，必须含焊点签样。'
    ],dy=6.4)
    label(14,232,'无电干装优先')
    txt(14,240,[
        '先放 17.80 × 29.14 × 8.22 的电池检具，再试真线、真天线、胶片和闭壳。常规整包限高 7.72，额外 0.50 由电池厂确认。',
        '主板与电池分别按基准支撑，线缆不得跨在包底。两片 FPC 贴盖，对准主板与电池后整体落入底壳。短线不能任意翻盖。',
        '合壳前测匹配、基站入网、卫星首解和蓝牙距离。竖直落壳只做了几何模拟，回弹、翘曲、密封和淋雨仍需验证。'
    ],dy=6.6)
    strip(14,262,182,'用图','case / Moon-fit.step   ·   Harness.csv   ·   Patterns.pdf   ·   Ends.pdf   ·   Joints-fit.step')
    end('线长与弯曲半径以名义模型为准。核对馈点、焊接过渡及同轴最小弯曲半径，未经确认不直接下料。')
def pcbpage():
    header(4,'电路    /    Rev 5','双面四层主板','尺寸 31.00 × 26.00 × 0.80 mm，圆角 R1.75。24 种实装料，共 48 件。下方为板面焊盘和丝印，方向已按各自观察面处理。')
    label(14,49,'顶面     17 件')
    label(109,49,'底面     31 件')
    fig('PCB-top',14,55,83.7,70.2,R/'hardware')
    fig('PCB-bottom',109,55,83.7,70.2,R/'hardware')
    y=55+(26-6.47)*2.7
    line(196,y,177,y,'#FFC880',.84)
    path([(175,y),(179,y-1.9),(179,y+1.9)],'#FFC880',None)
    t(14,133,'U1 为 Air8000A。卫星、蜂窝及 2.4 GHz 各有独立焊点。',8.5,mid,width=84)
    t(109,133,'箭头为 SIM 装卡方向。先断电，接线和落壳前装卡。',8.5,mid,width=86)
    table(14,141,[37,49,96],[
        ['接口','用途','检查要点'],
        ['J1.1 / .2 / .3','BAT / GND / NTC','电池包内 10 kΩ B3950 接负端。外包含 PCM 与三根预制线'],
        ['J2.1 / .2','+5 V / GND','接触充电。入座切断主机负载，离座恢复。不可用 USB 点充电'],
        ['J6','4FF Nano SIM','从 U = 0 的 26 mm 短边向里插，中心 V = 6.47 mm。核对缺角'],
        ['TP1–TP5','USB 下载','依次为 BOOT、VBUS 检测、D+、D−、地。J1 另供电'],
        ['TP6–TP10','调试、启动与复位','依次为 VDD_EXT、DBG_TX、DBG_RX、RESET_N、PWRKEY'],
        ['TP11–TP13','I²C1 扩展','SCL、SDA、GND。预留 SHT40 驱动，外接电源与匹配上拉'],
    ],dy=9.85,size=9.05)
    label(14,221,'从 EDA 到工厂')
    txt(14,230,[
        '工程与 sch、pcb 子目录一并保留。下单资料按单板提交。双面贴装用 BOM.csv 与 CPL.csv，先在预览逐项核实极性和转角。',
        '本地 ERC、DRC、飞线均为 0。原理图和 PCB 各保留 1 条 REF_UNVERIFIABLE 信息。需按原厂封装和实物复核库引用。',
        '射频线宽 0.155 mm，目标 50 Ω。由工厂复算。U1 与 U2 检查钢网分窗和焊点。原始包中两份 PTH 文件为同一批孔，只钻一次。',
        '先底后顶。U1 局部钢网 0.20 mm，其余拟用 0.12 mm。到同面贴装本体最小 3.07 mm。阶梯区须经工厂确认。'
    ],dy=6.6)
    strip(14,262,182,'用图','hardware / Fab.pdf   ·   Stencil.pdf   ·   RF.pdf   ·   Assembly.pdf   ·   Gerber-A5-CAM.zip   ·   BOM.csv   ·   CPL.csv')
    end('底面图按翻板显示。工厂仍用顶视坐标基准，不能再镜像 CPL。卡座实际插拔仍需检验。')
def dockpage():
    header(5,'电源    /    离体充电','先摘下机身，再对准充电座','使用 4.20 V 满充的单节成品锂电池包。充电前取下织带和软托，让壳底两个孔朝向托座。干燥、有人看护的台架上操作。')
    fig('Back',14,45,91,59.45)
    label(112,52,'电池包采购要求',83)
    txt(112,61,[
        '215 mAh 为目标容量，先向厂商取得整包图。',
        '持续放电大于 1 A，按 2 A 脉冲验证。',
        '允许至少 150 mA 充电，具备短路和过流保护。',
        '三线引出，内含 10 kΩ B3950 热敏电阻。',
        '核对低温、寿命末期和发射瞬态压降。',
        '禁止弯折、挤压、刺穿或自行焊接电芯极耳。'
    ],82,6.6)
    line(14,111,196,111)
    label(14,121,'托座中心剖面    /    J2.1')
    t(196,121,'Y = −7.5403 mm     /     3.45 ×',8.3,mid,'B','r')
    uv=sliceat(-7.5403,105,103,3.45,'Dock',add=('PCB',))
    leader(*uv(.15,43.8),131,130,'正极 5 V',col=clay)
    leader(*uv(2.46,36.8),169,174,'绝缘套')
    leader(*uv(-8.35,36.45),39,176,'托盘')
    legend(18,189,[('Shell','机身底壳',40),('PCB','单板',31),('Tray','托盘',31),('Spring1','弹针',32),('Sleeve1','绝缘套',32)])
    table(14,195,[40,49,93],[
        ['参数','设定值','检查要点'],
        ['双针间距','3.2004 mm','1 正 2 负。固定后量极性，再接通稳压限流 5 V 电源'],
        ['针高','5.30 → 4.30 mm','沿主板法向倾斜 12.56°。压缩 1.00 mm，勿压到 4.00 mm 极限'],
        ['恒流目标','约 120–130 mA','R1 取 10 kΩ。实测温升、终止、再充、离座漏电和防反接'],
        ['NTC 窗口','约 3.86 至 40.84 °C','按标称阈值计算，须验证温度边界与 NTC 开路、短路反应']
    ],dy=9.15,size=8.98)
    txt(14,250,[
        '充电座使用两枚 C56650143 弹针。先用无电检具检查行程和接触面，压带压在支撑边，禁止压在电池上方。',
        '先断电再拆机。接触孔、胶缝和壳体未做防水试验。电芯异常、变形、过热、进水或跌落后不再使用。'
    ],dy=6.35)
    strip(14,264,182,'用图','case / Dock-fit.step   ·   Dock.step   ·   Insulator.step   ·   Insulator-profile.dxf')
    end('本剖面将主板叠加在托座模型上，省略上盖、器件与电池。充电时主机关机，手机无法继续连接。')
def phone():
    header(6,'程序    /    连接','手机连接与围栏设置','先在 index.html 里点“体验演示”。以下三屏均为本地演示数据，未连接真机。实机操作先退出演示。')
    for i,(name,desc) in enumerate([('home','01     查看位置'),('fence','02     家庭与省电'),('trail','03     长时追踪')]):
        x=14+62*i
        rect(x-.3,44,58.6,127.55,pale,2.,edge,.25)
        fig('Phone-'+name,x+.9,45.6,56.2,123.0)
        t(x+29,179,desc,9.65,jade,'B','c')
    line(14,185,196,185)
    for i,(head,first,second) in enumerate([
        ('烧录','电脑打开 firmware / Prepare.html，备份设备密钥。仅附近可直接下载，远程版需 HTTPS 与 CA。','解压 ZIP，将 LuaTools 文件夹内容交给 Luatools，另选原厂底层。access.json 只给接收端。'),
        ('蓝牙','用支持 Web Bluetooth 的 Android Chrome 打开 HTTPS 页面。输入同一密钥，连接 MiaoTag。','找不到设备时检查蓝牙权限与广播时间窗。iPhone Safari 通常无法直连，可用远程读取查看。'),
        ('设围栏','输入 WGS-84 圆心，可在局部坐标图微调，设安全半径与远离距离。保存后核对设备回传。','不要直接填 GCJ-02 或 BD-09。可选填家庭 2.4 GHz 接入点的 BSSID，设备只扫描，不要密码。'),
        ('查位置','蓝牙可读电压、三轴及最近位置。离开后，已配 SIM 与接收端的设备通过 4G 上传加密记录。','远程只读，先看坐标时间和失锁标记。点击高德地图才会向地图服务传送位置。北斗只负责接收。')]):
        y=194+19.4*i
        t(14,y,head,10.15,jade,'B')
        txt(37,y,[first,second],158,6.2,9.2)
    t(14,273,'固件基线     LuatOS-SoC V2058 Air8000 / 125 号联网版，待核对实物后缀与无线协处理器固件。',8.85,mid,width=182)
    end('内置 DA221 输出三轴加速度。速度向量由卫星地速、航向与高度差估算，垂直速度尤其易受误差影响。')
def life():
    header(7,'策略    /    耗电','续航取决于离家后要多快更新','以下按 215 mAh × 80% 可用电量计算。蓝牙功耗、首解时间和发射电流为工程假设。曲线由固件在模拟器内的定时记录生成。')
    dy=csvrows('Day.csv')
    sc=csvrows('Search.csv')
    nap=csvrows('Home.csv')
    label(14,49,'日常     22 小时静止，2 小时活动')
    for i,(k,name) in enumerate([(4,'标准 · 有家庭热点'),(9,'省电 · 有家庭热点'),(None,'省电 · 在家暂关 4G'),(15,'省电 · 无热点'),(16,'省电 · 弱网有热点'),(17,'省电 · 弱网无热点')]):
        h=float(dy[k][-1] if k is not None else nap[0][11]);y=54+i*7.7
        t(14,y+3.32,name,8.9,ink)
        rect(61,y,113,3.8,pale,.95)
        rect(61,y,h*113/64,3.8,jade if i in (1,2) else soft if i<4 else '#DA9268',.95)
        t(195,y+3.32,str(round(h,2))+' h',9.4,ink,'B','r')
    txt(14,103,['省电模式在围栏内距边界至少 75 m 才延长活动间隔。静止时每 15 分钟复核热点，最多推迟至 90 分钟，移动提前复查。',
                '在家暂关 4G 需另开。按待机 0.55 mA、每次回网 150 mA × 8 秒算。移动即申请恢复，慢网可能延误上报。',
                f'同样日程若每次需 28 秒入网，约 {nap[2][11]} 小时。热点不能替代定位，失联期间无法更新远程位置。'],dy=5.45,size=8.82)
    line(14,119,196,119)
    label(14,129,'持续远离     约 600 m，长时间在围栏外')
    hist=csvrows('Search-minute.csv')
    x0,y0,w,h=29,193,156,48
    for tick in range(0,101,25):
        y=y0-h*tick/100
        line(x0,y,x0+w,y,edge,.16,True)
        t(x0-3,y+1,'%d%%'%tick,8.,mid,'R','r')
    for n in range(0,19,3):
        x=x0+w*n/18
        line(x,y0,x,y0+1.4,mid,.15)
        t(x,y0+5.8,str(n)+' h',8.05,mid,'R','c')
    for i,(idx,color,title) in enumerate([(1,'#779695','省电快速'),(3,'#006954','省电长时'),(6,'#9D4630','弱网快速'),(8,'#DA8C4F','弱网长时')]):
        row=sc[idx]
        pts=[(x0,y0-h)]+[(x0+float(q[1])*w/64800,y0-float(q[-1])*h/172) for q in hist if q[0]==row[0]]
        path(pts,outline=color,width=.72)
        a,b=pts[-1]
        rect(a-.8,b-.8,1.6,1.6,color,.8)
        x=15+i*46
        line(x,137,x+4,137,color,.85)
        t(x+6.1,138,title+'  '+row[-1]+' h',8.35,ink,'B',width=38)
    txt(14,211,[
        '默认快速。越界和远离分别等 45 / 20 秒再搜星，另需定位和发射时间。长时开关必须先通过附近蓝牙开启。',
        '持续处于同一越界区且至少连续 5 次成功，满 10 分钟改等 90 秒，满 1 小时改等 180 秒。跨区或上传失败取消延长。',
        f'弱网且持续上传失败时约 {sc[9][-1]} 小时耗尽，手机也拿不到新位置。离家时可用时间还要扣除之前已经消耗的电量。'
    ],dy=6.35,size=9.08)
    table(14,233,[43,40,99],[
        ['积分条件','常规 / 弱网','模型边界'],
        ['底流与发射增量','1.7 / 2.6 mA','单次发射按额外 130 mA × 5 s 或 195 mA × 10 s'],
        ['持续远离时首解','10 / 35 秒','再采 5 秒。GNSS、副芯、主控分别另计 42、7、6 mA'],
        ['低压保护','3.70 / 3.65 V','实机会降频或暂停。模型未计算电压曲线、遮挡和老化']
    ],dy=10.25,size=9.)
    end('日常按 24 h 日程平均，连续远离按 10 秒步长积分到耗尽。详见 Day.csv、Search.csv 和 Search-minute.csv。')
def panel(x,y,a,b):
    sw,sh=74,92 if b==3 else 74
    rect(x,y,sw,sh,pale,0,jade,.23)
    ox=x+(sw-33*a+2)/2
    oy=y+(sh-28*b+2)/2
    for i in range(a):
        for j in range(b):
            u=ox+33*i;v=oy+28*j
            rect(u,v,31,26,W,1.75,jade,.25)
            t(u+15.5,v+12.2,'A5',11.5,jade,'B','c')
            t(u+15.5,v+17,'31 × 26',7.5,mid,'R','c')
            rect(u+2.8,v+2.5,1.65,1.65,clay,.82)
def pricing():
    header(8,'询价    /    含三副天线与电池','150 元以内，需要批量与配件限价','单价为条件预算。按标准双面贴片、单批固定费 962 元、变量预留 5% 测算。未含试错、开模、认证、流量、服务器和税差。')
    base=db['选型'];trial=db['试制']
    def row(ws,i,fields,kind):
        return [kind]+[('¥%.2f'%ws[k+str(i)].value if j>=2 else ws[k+str(i)].value) for j,k in enumerate(fields)]
    table(14,45,[50,23,29,41,39],[['双面加工计划','成品','实贴 PCBA','整批金额','每台分摊'],
        row(trial,8,'EGJK','单板宽边 · 须确认'),
        row(trial,18,'EGJK','四拼试制'),
        *[row(base,i,'BCEF','六拼批量') for i in (14,16,17,20)]],em=(6,),dy=8.55,right=(1,2,3,4))
    txt(14,112,[
        '120 台按每块贴片板约 60.16 元、板外件和总装 73 元计。配件含电池、天线、壳托、充电座、SIM 和总装，不含项圈。',
        '电池与天线合计目标 43 元，上限约 45.06 元。若涨价 10 元，单价约 158.34 元。若新收 1,200 元定制费，单价约 157.84 元。'
    ],dy=6.25,size=9.05)
    line(14,126,196,126)
    label(14,136,'两种拼幅参考    /    A4 纸按 100% 打印为 1 : 1')
    panel(18,154,2,2)
    panel(116,145,2,3)
    t(55,247,'四拼    74 × 74 mm',10.5,jade,'B','c')
    t(153,247,'六拼    74 × 92 mm',10.5,jade,'B','c')
    txt(14,256,[
        '2 mm 间隙，四拼上下边 10 mm，六拼四边各 5 mm。圆点表示方向。图中未画连接桥、定位孔或光点。请让板厂设计工艺边。',
        '按普锣估算。距板边最近铜约 0.31 mm，不能直接用 V 割。仅做 1 台时的单板宽边为 74 × 74 mm，先确认可制作性。'
    ],dy=6.13,size=9.0)
    linktext(14,273,'嘉立创计价示例','https://www.jlc.com/portal/server_guide_4018.html',47)
    linktext(72,273,'嘉立创拼板说明','https://www.jlc.com/portal/server_guide_51477.html',46)
    linktext(133,273,'嘉立创工艺能力','https://www.jlc.com/portal/vtechnology.html',50)
    end('固定费含顶面钢网 200 元、底面 50 元的预留。先询单板加边与四拼，样机实测后再决定批量。单价与费用可在 Budget.xlsx 中改。')
def first():
    header(9,'试制    /    记录','首件验收单','打印后每台单独填写。所有电气和机械试验先用无生命负载。完成首件验证前，不给动物佩戴，不依据软件估算批量投产。')
    for x,tag in [(14,'样机编号'),(79,'电池批次'),(144,'日期')]:
        t(x,49,tag,9.45,jade,'B');line(x+16,49.7,x+51,49.7,mid,.19)
    for i,(title,one,two) in enumerate([
        ('外观与尺寸','测量整包、陶瓷、FPC 焊点和壳体。无电试装、手摸确认无锐边。','10 或 12 mm 软托能固定，充电孔被覆盖，原安全扣能独立脱开。'),
        ('主板与贴片','按原理图逐路测无短路，复核 SIM、模组、U2、Q1/Q2、二极管极性。','限流上电，量 VDD_EXT 与关机漏电，下载 Lua 并验证上电自启。'),
        ('充电与保护','核对弹针行程和正负，确认入座断负载、离座启动，记录恒流和终止电压。','验证 NTC 开路、短路、冷热边界和整机温升。只接经批准的成品保护包。'),
        ('发射电源','整包含焊线以 2 A 阶跃跌落不超 200 mV 为目标。3.65 V 起测模组 VBAT。','低温、老化与弱网复现。未达到 3.3–4.3 V 设计窗先改供电或提高门限。'),
        ('全机射频','假颈负载下记录当地 SIM 入网、全频匹配、蓝牙作用距离与 Wi-Fi 扫描。','开阔场地记录冷启动、热启动、北斗和 GPS 卫星、蜂窝发射时失锁情况。'),
        ('应用与失效','围栏保存和重启回读，越界与回归，长时追踪开关，失锁、断网及低电量。','核对坐标时间、故障提示和接收端。鸣叫只在独立台架验证声压与温升。'),
        ('质量与续航','实测整机重量、24 小时日常、弱网持续远离、入座充电及所有状态峰值。','记录电池端电流波形与可用容量，回填预算。验证跌落、磨耗、潮湿和温度。')
    ]):
        y=57+i*28.2
        line(14,y,196,y)
        rect(14,y+5,3.4,3.4,None,.55,mid,.23)
        t(20,y+8.1,title,10.3,ink,'B')
        txt(48,y+7.8,[one,two],147,5.95,9.25)
        t(48,y+22.2,'记录',8.6,mid);line(58,y+22.6,196,y+22.6,edge,.18,True)
    strip(14,257,182,'样机结论','需修改  /  待复测  /  进入下一阶段                                      复核人                            ')
    t(14,275,'工程目录包含可编辑工程、测量条件与模拟检查。硬件安全、量产工艺、运营商及法规认证须按实际使用和销售地区完成。',8.5,mid,width=182)
    end('喵迹 A5    /    Air8000A    ·    电子 Rev 5    ·    LuatOS 005.000.004    ·    工程记录')
if __name__=='__main__':
    pages=[cover,sectionpage,airspace,pcbpage,dockpage,phone,life,pricing,first]
    assert abs(g['g']-db['质量']['D16'].value)<.001
    assert abs(db['选型']['F20'].value-147.84)<.005
    assert len(mat)==2 and all(a['gaps_mm']['board_sides/Shell']>=.215 for a in mat)
    assert len(f['wires'])==6 and len(csvrows('Day.csv'))==19
    assert len(csvrows('Search.csv'))==10 and f['n_solids']==74
    p.pdf(D/'Guide.pdf','喵迹 Moon A5   /   Air8000A 工程样机')
    for n,fn in enumerate(pages):
        print(n+1,fn.__name__,flush=True)
        fn()
    p.c.save()
    import pymupdf as fitz
    doc=fitz.open(D/'Guide.pdf')
    assert len(doc)==len(doc.get_toc())==9
    doc[1].get_pixmap(matrix=fitz.Matrix(2,2)).save(V/'Section.png')
    print('PASS 9 pages, CAD sections, checklist')
