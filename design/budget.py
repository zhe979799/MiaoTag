"""生成可编辑的单价、批量、续航和重量估算。运行方式见 README。"""
from pathlib import Path
import csv,json
from openpyxl import Workbook
from openpyxl.styles import Alignment,Font,PatternFill
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.page import PageMargins
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.properties import PageSetupProperties

base=Path(__file__).resolve().parent
def rows(f):
    with (base/f).open(encoding='utf-8-sig') as fh:return list(csv.reader(fh))[1:]
wb=Workbook()
wb.remove(wb.active)
wb.properties.title='喵迹 A5 · 结构、成本与电量'
wb.properties.creator='MiaoTag'
ink,teal,leaf,fog,pale='153E3A','146D61','E0F2E8','F3F7F6','EAF3FA'
money='"¥"#,##0.00;[Red]-"¥"#,##0.00'
def fill(c):return PatternFill('solid',fgColor=c)
def place(sh,r,c,v,*,color=ink,bg='FFFFFF',bold=False,sz=10,align=None,fmt=None):
    u=sh.cell(r,c,v)
    u.font=Font(name='Microsoft YaHei',size=sz,bold=bold,color=color)
    u.alignment=Alignment(horizontal=align if align else ('right' if u.data_type in ('n','f') else 'left'),vertical='center',indent=1,shrinkToFit=True)
    u.fill=fill(bg)
    if fmt:u.number_format=fmt
    return u
def band(s,r,v,section=False):
    s.merge_cells(start_row=r,start_column=1,end_row=r,end_column=s.n)
    place(s,r,1,v,bg=teal if section else fog,color='FFFFFF' if section else '456961',bold=section)
    s.row_dimensions[r].height=24
def sheet(name,title,desc,widths,vertical=False):
    s=wb.create_sheet(name)
    s.n=len(widths)
    s.sheet_view.showGridLines=False
    s.print_options.horizontalCentered=True
    vertical=vertical or name=='选型'
    s.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
    s.sheet_properties.tabColor=teal
    for i,w in enumerate(widths,1):s.column_dimensions[col(i)].width=w
    s.merge_cells(start_row=1,start_column=1,end_row=1,end_column=s.n)
    place(s,1,1,title,sz=16,bold=True,color='FFFFFF',bg=ink)
    s.row_dimensions[1].height=37
    s.freeze_panes='B5'
    s.page_setup.orientation='portrait' if vertical else 'landscape'
    s.page_setup.paperSize=s.PAPERSIZE_A4
    s.page_setup.fitToWidth=1;s.page_setup.fitToHeight=1
    s.page_margins=PageMargins(left=.27,right=.27,top=.36,bottom=.5,header=.2,footer=.2)
    s.oddFooter.left.text='MiaoTag  /  A5       试算   ·   不作报价'
    s.oddFooter.right.text='&A       &P / &N'
    band(s,2,desc)
    return s
def row(s,r,arr,heads=False,em=False,inputs=(),fmt=None,height=22):
    for c,v in enumerate(arr,1):
        edit=c in inputs
        color='FFFFFF' if heads else '245994' if edit else ink
        bg=teal if heads else pale if edit else leaf if em else ('FFFFFF' if r%2 else fog)
        place(s,r,c,v,bg=bg,color=color,bold=heads or em or edit,fmt=(fmt or {}).get(c),align='center' if heads else None)
    s.row_dimensions[r].height=height
def inputnum(s,a,b,kind='decimal',lo=0,hi=1000000):
    d=DataValidation(type=kind,operator='between',formula1=str(lo),formula2=str(hi),allow_blank=False)
    d.showErrorMessage=True;d.error='数值超出范围，请检查单位和上下限。'
    s.add_data_validation(d);d.add(a+':'+b)
def link(s,r,c,url):
    u=s.cell(r,c);u.hyperlink=url
    u.font=Font(color=teal,name='Microsoft YaHei',underline='single',size=10)
s=sheet('选型','01    喵迹   /   A5 Moon 成本与可行批量','蓝色单元格可改。单位为人民币。默认含新卡、三路天线和一套充电托。所有价格均为预算，具体费用以含税回单为准。',[18,13,12,15,15,15,15,15])
row(s,4,['计划成品台数','贴片下限','一拼台数','裸板下限','目标 ¥/台','成品加收','按批加收','变动备损'],True)
row(s,5,[120,12,6,30,150,0,0,.05],inputs=range(1,9),fmt={5:money,6:money,7:money,8:'0.0%'})
inputnum(s,'A5','D5','whole',1);inputnum(s,'E5','G5');inputnum(s,'H5','H5','decimal',0,1)
band(s,7,'整单估算    /    备料按整拼补齐。仅计划成品配电池、天线与外壳，多余 PCBA 计入成本，不抵扣残值。',True)
row(s,8,['情形','成品台数','实贴 PCBA','余裸板','整批金额','分摊 ¥/台','单台余量','整批余量'],True)
def plan(r,tag,n,extras='0',fixed='0',highlight=False):
    amount=f"=('单台'!B11*C{r}+('单台'!B21+$F$5+({extras}))*B{r})*(1+$H$5)+D{r}*'单台'!B7+'批费'!B13+$G$5+({fixed})"
    row(s,r,[tag,n,f'=ROUNDUP(MAX(B{r},$B$5)/$C$5,0)*$C$5',f'=MAX(0,ROUNDUP($D$5/$C$5,0)*$C$5-C{r})',amount,f'=E{r}/B{r}',f'=$E$5-F{r}',f'=G{r}*B{r}'],em=highlight,fmt=dict.fromkeys(range(5,9),money))
plan(9,'当前计划','=A5',highlight=True)
for i,n in enumerate([1,6,12,30,60,84,90,96,100,102,120,150,300],10):plan(i,'基准',n)
band(s,23,'同批量敏感度    /    下列各行互相独立，在当前计划上替换条件。',True)
plan(24,'自有测试卡','=A5',"-'单台'!B20")
plan(25,'X 光多一面','=A5',"'单台'!B9")
plan(26,'电池天线涨价','=A5',"'单台'!B25")
plan(27,'定制费摊销','=A5',fixed="'批费'!B19")
plan(28,'三项叠加','=A5',"'单台'!B9+'单台'!B25","'批费'!B19")
row(s,30,['电池及三天线','现值','','最高合计','','每台变动余量','','固定费余量'],True)
row(s,31,['含备损反推',"=SUM('单台'!B12:B15)",'','=B31+F31','','=G9/(1+H5)','','=H9'],em=True,fmt=dict.fromkeys([2,4,6,8],money))
band(s,33,'贴片 12 台、裸板 30 台为两个工程预设，可按回单修改。若只确认一台结构与佩戴比例，请先打印无电模型。')
band(s,34,'不含税差、随卡流量、服务器、开模、认证、整机射频调试与试错重做。异形电池、天线的起订量可能超过计划台数。')
s.conditional_formatting.add('G9:H28',CellIsRule(operator='lessThan',formula=['0'],fill=fill('F6DFD6')))
s=sheet('单台','02    单台拆分   /   板上和板外分别计量','蓝底为限价或假设。厂家的付费选项、最低采购量与阶梯价均需在正式采购前录入。',[28,15,17,66])
row(s,4,['项目','单价或小计','依据','规格与边界'],True)
data=[
('24 种用料合计',"='贴片料'!F29",'公开价快照','按 48 个贴装位，仅含实装料，模组客供'),
('阶梯价与零买差额',1.30,'预留','若录入已购单价，可清零'),
('四层裸板',2.50,'预算','31 × 26 × 0.8 mm，含工艺边摊销，沉金差价按实际替换'),
('焊点费',"='批费'!B15*'批费'!B16",'示例','按已装器件 213 个焊盘，计算口径以工厂为准'),
('X 光抽检等',3,'示例','按单面每台 3 元预留，隐藏焊点需确认范围'),
('其他板上费用',0,'预留','客供件上机、特殊工艺等加项'),
('每块贴装板小计','=SUM(B5:B10)','','按实际贴装数计'),
('高倍率电池组',22,'目标上限','215 mAh，含 PCM、10 kΩ B3950 和三根引线，须定制确认'),
('4G 天线与馈线',7,'目标上限','FT09 外形，约 36.38 × 7.95 mm，短边适配，验证整机低频段'),
('蓝牙与 Wi-Fi 天线',3,'目标上限','JT2-BT-T0 外形，约 15.9 × 7.7 mm，定制短同轴'),
('北斗与 GPS 天线',11,'目标上限','10 × 10 × 4.5 mm，有源陶瓷，含短线，需核对总高'),
('硬壳、粘接及绝缘',6,'目标上限','薄壁 PA12 两件，含绝缘、泡棉与胶。首件打印请另询价'),
('弹性软托',5,'目标上限','每台一种，10 或 12 mm'),
('充电托、弹针与线',8,'目标上限','含两针、套管和压带，不含 5 V 电源适配器'),
('手工总装及通测',6,'目标上限','含同轴焊接、刷写与装配，未含定量测试'),
('Nano SIM 卡',5,'目标上限','每台一张，套餐与实名办理另计'),
('每套附件小计','=SUM(B12:B20)','','只按成品台数计'),
('整机变动合计',"=B11+B21+'选型'!F5",'','不含备损、整拼余量及批费'),
('含备损变动合计',"=B22*(1+'选型'!H5)",'','用于整拼采购时的预算校核')]
for i,item in enumerate(data,5):
    row(s,i,item,inputs=(2,) if type(item[1]) in (int,float) else (),fmt={2:money if i!=5 else '0.0000'},em=i in (11,21,23))
row(s,25,['电池和天线涨价模拟',10,'每台增加','仅用于选型页压力情形，不计入默认值'],inputs=(2,),fmt={2:money})
for x,y in ((6,7),(9,10),(12,20),(25,25)):inputnum(s,'B'+str(x),'B'+str(y))
s=sheet('批费','03    批量摊销   /   标准型双面 SMT','参考嘉立创公布的计价示例。按面分开计料次，未套用活动或优惠券。自备料、拆单、物料最小包装及治具须在回单中确认。',[30,16,73])
row(s,4,['项目','每批 ¥','计算依据或预算假设'],True)
for i,item in enumerate([('两面工程费',300,'标准型示例每面 150 元'),('两面钢网','=SUM(B28:B29)','顶面阶梯、底面常规。请把两面回单填入下方 B28 与 B29'),('裸板起步与拼板',68,'与按块计的板价分开填写。若工厂只报每单总价，按块项可置零'),('料次费','=B17*B18','顶面 7 种、底面 21 种，同一种跨面计两次。按官方示例单价推算'),('运费',45,'估算'),('共用下载与电测治具',50,'仅含辅助件，专用治具按回单另加'),('包装等',25,'估算'),('其他固定费',0,'如有额外开支，填入此处'),('合计','=SUM(B5:B12)','按单批计算')],5):row(s,i,item,inputs=() if i in (6,8,13) else (2,),fmt={2:money},em=i==13)
row(s,14,['工厂参数','数值','适用口径'],True)
for i,t in enumerate([('实装焊盘数',213,'顶面 136、底面 77，最终以工厂计数为准'),('每点元',.01,'公开计价示例'),('料次',28,'按面数估算'),('每料次元',8,'示例，实际以库别和供料方式为准'),('非重复工程开支模拟',1200,'仅用于定制费敏感度，默认未加在基准成本中')],15):row(s,i,t,inputs=(2,))
for x,y in ((5,5),(7,7),(9,12),(15,19),(28,29)):inputnum(s,'B'+str(x),'B'+str(y))
for i,(t,url) in enumerate([('标准型计价示例','https://www.jlc.com/portal/server_guide_4018.html'),('可贴范围','https://www.jlc.com/portal/server_guide_4025.html'),('参考裸电芯','https://www.batterea.com/li-polymer-battery-pack/'),('有源天线尺寸参考','https://www.hxgnss.com/product-detail-1452.html'),('4G 外形参考','https://cn.atwe.com.cn/products_details/242.html'),('蓝牙外形参考','https://cn.atwe.com.cn/products_details/246.html')],21):
    row(s,i,[t,'','点击左边文字查阅参考资料']);link(s,i,1,url)
row(s,27,['两面开网','预算 ¥','未获工厂确认。改为其他工艺时，填写含附加费的整面价格。'],True)
row(s,28,['顶面阶梯钢网',200,'U1 对应 0.20 mm，其他位置拟用 0.12 mm。暂估含加厚工艺。'],inputs=(2,),fmt={2:money})
row(s,29,['底面普通钢网',50,'按公开示例，厚度与散热焊盘开口待核。'],inputs=(2,),fmt={2:money})
row(s,30,['钢网工艺说明','','可向工厂提供 hardware / Stencil.pdf 及 Stencil.csv。工艺说明不代表报价。'])
link(s,30,1,'https://www.jlc.com/portal/q7i48154.html')
s=sheet('贴片料','04    主板   /   24 种实装物料','D1 至 D8 沿用历史快照。Air8000A 按合宙选型表计。其余按立创商城参考起价，非指定数量成交价。',[32,39,17,10,15,15,14])
row(s,4,['位号','型号','立创编号','每台件','单价 ¥','小计 ¥','链接'],True)
for i,(ref,name,lid,n,v,total,url) in enumerate(rows('parts.csv'),5):
    row(s,i,[ref,name,lid,int(n),float(v),f'=D{i}*E{i}','查看'],inputs=(5,),fmt={5:'0.0000',6:'0.0000'},height=19)
    link(s,i,7,url)
row(s,29,['合计','','','=SUM(D5:D28)','','=SUM(F5:F28)',''],em=True,fmt={6:'0.0000'})
s.auto_filter.ref='A4:G28'
inputnum(s,'E5','E28')

s=sheet('续航','05    电量模型   /   19 种日程各运行 24 小时','时间与次数来自实际 Lua 调度模拟，电流为电池侧增量假设，蓝底可改。单次定位和发射的耗电量不可由本表保证。',[32,9,9,9,10,10,10,10,10,10,11,10,12])
row(s,4,['参数','标称 mAh','可用率','卫星 mA','副芯 mA','扫描 mA','底流 mA','发送 mA','发送秒','弱网底流','弱网发送','弱网秒','主控增量'],True)
row(s,5,['电池端增量及等效时间',215,.8,42,7,90,1.7,130,5,2.6,195,10,6],inputs=range(2,14),fmt={3:'0%'})
inputnum(s,'B5','B5','decimal',1);inputnum(s,'C5','C5','decimal',.01,1);inputnum(s,'D5','M5')
row(s,7,['日程','定位次','上传次','扫描次','卫星秒','副芯秒','扫描秒','底流 mA','发送 mA','发送秒','mAh / 日','小时','主控秒'],True)
for i,(tag,fix,up,scan,gps_s,aux_s,wifi_s,idle,amp,dur,wake,mah,h) in enumerate(rows('Day.csv'),8):
    weak='弱信号' in tag
    fields=[tag,int(fix),int(up),int(scan),float(gps_s),float(aux_s),float(wifi_s)]
    fields.extend(['=$'+c+'$5' for c in ('JKL' if weak else 'GHI')])
    row(s,i,fields+[f'=H{i}*24+($E$5*F{i}+$D$5*E{i}+C{i}*I{i}*J{i}+($F$5-$E$5)*G{i}+$M$5*M{i})/3600',f'=IFERROR($B$5*$C$5*24/K{i},0)',float(wake)],fmt={11:'0.00',12:'0.00',13:'0.00'},em=i in (12,17,21,23,25),height=21)
band(s,28,'扫描电流含副芯，扣除合计中的重叠部分。发射秒含网络附加开销的等效预算，测量后需替换。远离状态为连续全天外推。')
band(s,29,'弱信号情形延长定位和通信时间。默认不持续鸣叫、不常连蓝牙、不搭载扩展传感器。环境、遮挡、温度与电池批次会改变实际运行时间。')
band(s,30,'主控增量单位为 mA，按常规模式占时相加，任务重叠期间只计一次。电流测量方法见 validation/Bench.md。')
s=sheet('质量','06    重量拆分   /   10 mm 软托与标准电池包','PA12 与弹性托按实体体积乘假定密度。其余件可填实测重量。质量单位为克，不计整条项圈和离体充电座。',[31,17,17,17,41])
row(s,4,['零件','体积 cm³','密度 g/cm³','重量 g','依据'],True)
cfg=json.loads((base.parent/'case/fit.json').read_text())
parts=json.loads((base/'size.json').read_text())['Moon']['g_parts']
for i,(k,g) in enumerate(parts.items(),5):
    physical=k in ('上盖','底壳','10 mm 软托')
    model={'上盖':'Cap','底壳':'Shell','10 mm 软托':'Grip'}.get(k)
    vol=cfg['meshes'][model]['volume_cm3'] if physical else ''
    row(s,i,[k,vol,(1.12 if model=='Grip' else 1.01) if physical else '',f'=B{i}*C{i}' if physical else g,'CAD × 材料密度' if physical else 'Gerber 面积与层叠估算' if i<=6 else '工程预算，首件须逐项称重'],inputs=(3,) if physical else (4,),fmt={2:'0.0000',4:'0.0000'})
row(s,16,['整机合计','','','=SUM(D5:D15)','10 mm 软托'],em=True,fmt={4:'0.00'})
row(s,17,['12 mm 软托版',cfg['meshes']['Grip12']['volume_cm3'],'=C15','=D16-D15+B17*C17','只更换软托'],fmt={4:'0.00'})
row(s,18,['树脂样机', '=B13+B14',1.15,'=D16-D13-D14+B18*C18','10 mm 软托，替换硬壳密度'],inputs=(3,),fmt={4:'0.00'})
inputnum(s,'D5','D12');inputnum(s,'C13','C15');inputnum(s,'C18','C18')
band(s,20,'佩戴用的成品预算与无电实心外观样不同。若打印试装块，请按实物连同软托称重。')
s=sheet('试制','07    首批打样   /   先看整单付款','按双面标准型询价。按整拼计数，2 拼起贴，5 拼起购。试制与选型分别计算，表中为含未装余板的条件预算。',[17,10,10,11,12,12,11,14,12,16,15])
row(s,4,['成品台数','SMT 起拼','裸板起拼','板数步进','单台加项','整批加项','备用率','裸板 ¥/拼','贴片板料工','每套附件','批次费'],True)
row(s,5,[1,2,5,1,"='选型'!F5","='选型'!G5","='选型'!H5","='单台'!B7*6","='单台'!B11-'单台'!B7","='单台'!B21","='批费'!B13"],inputs=(1,2,3,4),fmt={7:'0.0%',**dict.fromkeys([5,6,8,9,10,11],money)})
inputnum(s,'A5','D5','whole',1,100000)
row(s,7,['试制思路','横 mm','纵 mm','台 / 拼','成品数','贴片拼数','实贴台','余裸板','裸板 / 台','整单金额','分摊 / 台'],True)
def trial(r,tag,x,y,k,n):
    raw=f'(ROUNDUP(MAX($C$5,F{r})/$D$5,0)*$D$5-F{r})*D{r}'
    grand=f'=(($I$5+I{r})*G{r}+($E$5+$J$5)*E{r})*(1+$G$5)+H{r}*I{r}+$K$5+$F$5'
    row(s,r,[tag,x,y,k,n,f'=MAX($B$5,ROUNDUP(E{r}/D{r},0))',f'=F{r}*D{r}','='+raw,f'=$H$5*B{r}*C{r}/(74*92*D{r})',grand,f'=J{r}/E{r}'],em=n=='=$A$5',fmt={9:money,10:money,11:money},height=20)
for i,n in enumerate(['=$A$5',2,8,12,60,120]):
    for j,(label,k,h) in enumerate([('单板加边',1,74),('两列两行',4,74),('两列三行',6,92)]):
        trial(8+i*3+j,label,74,h,k,n)
band(s,27,'如何询价    /    只提交单板资料，由板厂复核拼板工艺及实际计价。成品数 1 表示只配 1 套板外件。',True)
band(s,28,'74 × 74 单板加边须确认工厂能否按宽边开料。4 拼左右各 5、上下各 10，6 拼四边各 5。2 mm 间隙，要求铣槽分板。')
band(s,29,'裸板按面积线性折算，基准为 74 × 92 每拼 6 块。板数步进只约束裸板购买张数。板外件按采购目标计，不含起订量溢价。')
band(s,30,'如需试制费、定制小单、加急或重做，请在选型页 F5 / G5 填入额外单台和整单费用。板数、货源与可贴性均须复核。')
for i,(label,url) in enumerate([('拼版与起订','https://www.jlc.com/portal/server_guide_51477.html'),('工艺范围','https://www.jlc.com/portal/vtechnology.html')],31):
    row(s,i,[label,'','','','','','','','','','']);link(s,i,1,url)
s=sheet('追踪','08    持续远离   /   从开机积分到剩余电量用尽','按实际 Lua 调度每 10 秒积分。强信号 10 秒出首解，弱网 35 秒。每轮再采 5 秒。下表锁定测试条件，续航页的输入不改变这里。',[32,9,9,10,10,10,10,9,11,11,11,12])
row(s,4,['场景','搜星次','发射次','搜星秒','副芯秒','底流 mA','发射 mA','每次秒','总 mAh','累计秒','耗尽小时','主控秒'],True)
for i,(scene,n,t,gp,bp,base_ma,tx_ma,send_s,wake,used,sec,run_h) in enumerate(rows('Search.csv'),5):
    row(s,i,[scene,int(n),int(t),float(gp),float(bp),float(base_ma),float(tx_ma),float(send_s),f'=(F{i}*J{i}+42*D{i}+7*E{i}+6*L{i}+G{i}*H{i}*C{i})/3600',int(sec),f'=J{i}/3600',float(wake)],fmt={9:'0.00',11:'0.00',12:'0.00'},em=i in (6,8,13))
band(s,16,'使用前提    /    215 mAh × 80% = 172 mAh，常规底流 1.7 mA，弱网 2.6 mA，卫星增量 42 mA，副芯 7 mA，主控另计 6 mA。',True)
band(s,17,'围栏半径 150 m，远离阈值 500 m，样本距圆心约 600 m，全程活动。假设发射能量在启动时扣除。运行至首次累计达到可用容量。')
band(s,18,'长时追踪默认关闭。需在离开前由蓝牙开启，持续处于同一越界区、连续成功上报至少 5 次，10 分钟后等 90 秒，1 小时后等 180 秒。')
band(s,19,'更久的电量代价是更新变慢。上传失败立即取消延长。连续失败时没有接收端位置，不得把发射次数当作有效位置数。')
band(s,20,'强弱信号都是假设。实际可用电量还取决于入网、失锁、遮挡、温度、数据套餐、充电程度与低压关断。需整机实测。')
band(s,21,'脚本见 validation/test_trail.py，原始积分序列见 design/Search-minute.csv。与 24 小时日程平均法结果可能略有差异。')
# 低压端，给实测数据保留输入。2×2 等效阻抗已含名义铜与过孔，公共回流单独相加。
drop=json.loads((base/'Voltage.json').read_text())
mesh=drop['samples'][-1]
s=sheet('压降','09    电池与供电   /   低压发射的电压余量','蓝色单元格可换成实测。整包电阻含保护板、极耳、引线和焊接。模型为直流增量，无法验证启动尖峰、寄生电感或保护板误跳。',[23,16,16,16,16,16,16,16])
row(s,4,['发射前 mV','验收下限 mV','另留 mV','阶跃 A','整包 mΩ','Q1 mΩ','Q2 mΩ','近端地 mΩ'],True)
row(s,5,[3650,3300,50,2,100,45,45,mesh['gnd_near']],inputs=range(1,9),fmt={8:'0.000'})
inputnum(s,'A5','B5','decimal',1000,5000);inputnum(s,'C5','C5','decimal',0,500);inputnum(s,'D5','D5','decimal',.01,5);inputnum(s,'E5','H5','decimal',.01,999)
band(s,7,'板上供电   /   从 J1 正端到模块的两条并联路径。按仅从 7 脚或仅从 8 脚取流两种情况分别计算，采用较差值。',True)
row(s,8,['模组供电点','Z11 mΩ','Z12 mΩ','Z22 mΩ','Q1 电流 A','Q2 电流 A','全板 mΩ','板压降 mV'],True)
fmt3=dict.fromkeys(range(2,9),'0.000')
for n,key in [(9,'7'),(10,'8')]:
    z=[[u+v for u,v in zip(a,b)] for a,b in zip(mesh['bat_Z'],mesh['supply'][key]['vbat_Z'])]
    row(s,n,['U1.'+key,f'={z[0][0]:.5f}+$F$5',z[0][1],f'={z[1][1]:.5f}+$G$5',
             f'=$D$5*(D{n}-C{n})/(B{n}+D{n}-2*C{n})',f'=$D$5-E{n}',
             f'=$H$5+(B{n}*E{n}+C{n}*F{n})/$D$5',f'=G{n}*$D$5'],fmt=fmt3)
row(s,12,['允许总 mΩ','最大整包 mΩ','整包余量 mΩ','整包压降 mV','板压降 mV','脚电压 mV','高于下限 mV','扣留后 mV'],True)
row(s,13,['=(A5-B5-C5)/D5','=A13-MAX(G9:G10)','=B13-E5','=E5*D5','=MAX(H9:H10)','=A5-D13-E13','=F13-B5','=G13-C5'],em=True,fmt=dict.fromkeys(range(1,9),'0.00'))
s.conditional_formatting.add('H13',CellIsRule(operator='lessThan',formula=['0'],fill=fill('F6DFD6')))
band(s,15,'整包分解   /   电芯 65 mΩ 仅作占位。不能将目录交流内阻当作动态直流数据。实际以 P+ 和 P− 在脉冲下的测量为准。',True)
row(s,16,['名义引线截面 mm²','往返长 mm','导线 mΩ','假设裸芯 mΩ','其余可用 mΩ','目标整包 mΩ','允许整包 mΩ','电压差 mV'],True)
for i,item in enumerate(drop['sensitivity'],17):
    row(s,i,[item['wire_mm2'],drop['leads_mm'],f'={drop["rho_20C"]}*B{i}/A{i}',65,
         f'=F{i}-D{i}-C{i}','=$E$5','=$B$13',f'=(G{i}-F{i})*$D$5'],inputs=(1,2,4),em=i==18,fmt=fmt3)
inputnum(s,'A17','A20','decimal',.001,1);inputnum(s,'B17','B20');inputnum(s,'D17','D20')
band(s,22,'布线来自本包 Gerber，按 20 µm 取样、20 °C 名义铜厚计算。Z11 与 Z22 含各自的开关管，Z12 为共用路径。')
band(s,23,'双管 45 mΩ 取 −2.5 V 栅源极电压的 25 °C 参数。若用 30 与 45 分别代入，可看分流差异。必须测低温与老化工况。')
band(s,24,'验收用实测整包阶跃压降与模组脚电压。另留 50 mV 是工程目标，扣留后为负表示未达目标。启动可能早于软件保护。')
band(s,25,'数据文件为 design/Voltage.json。实测取样须核对供电能力、脉冲时长和示波器带宽。')
row(s,27,['开关管手册','并联说明','供电要求','','','','',''])
for j,url in enumerate(['https://www.diodes.com/datasheet/download/DMP2035U.pdf','https://assets.nexperia.com/documents/application-note/AN11599.pdf','https://docs.openluat.com/air8000/luatos/hardware/vbat/'],1):
    link(s,27,j,url)
s=sheet('可用电量','10    可用电量与小时数   /   提前保电的代价','按 65% 至 80% 的可用容量比较。低压门限和可用率没有固定换算关系，应以成品包在实际电流与温度下的放电曲线替换。',[38,18,18,18,18,18])
row(s,4,['日常外推 · 小时','电量 mAh / 日','65% 可用','70% 可用','75% 可用','80% 可用'],True)
row(s,5,['日常可用 mAh',"='续航'!B5",*[f'=$B$5*{v}/100' for v in (65,70,75,80)]],em=True,fmt=dict.fromkeys(range(2,7),'0.00'))
for i,r in enumerate([12,17,23,24,25],6):
    row(s,i,[wb['续航'][f'A{r}'].value,f"='续航'!K{r}",*[f'=IFERROR({k}$5*24/$B{i},0)' for k in 'CDEF']],fmt=dict.fromkeys(range(2,7),'0.00'),em=r in (17,25))
band(s,12,'连续远离   /   215 mAh 固定，来源为 Usable-search.csv。按相应电量在时间序列中取首次越线的 10 秒节点。',True)
row(s,13,['场景','可用量来源','139.75 mAh','150.50 mAh','161.25 mAh','172.00 mAh'],True)
for i,(tag,*seconds) in enumerate(rows('Usable-search.csv'),14):
    row(s,i,[tag,'10 秒积分',*[f'={v}/3600' for v in seconds]],em=i in (17,22),fmt=dict.fromkeys(range(3,7),'0.00'))
band(s,25,'日常行随续航页的电池标称容量、电流和发送秒数变化。活动按两小时估算。下半表固定场景，改上半表输入不会触发模拟。')
band(s,26,'远离时，长时追踪以减慢定位频率延长可用时间。上传连续失败不会延长定位间隔，手机接收不到新坐标。')
band(s,27,'固件低于 3.70 V 开始降频，低于 3.65 V 暂停大负载，回到 3.75 V 恢复。未把低电量降频带来的额外时间算作有效追踪。')
s=sheet('在家暂关','11    省电模式   /   在家暂关 4G 的代价','默认关闭。8 个独立 24 小时模拟，电池 215 mAh、可用 80%。模拟时长固定。蓝底可换成飞行待机底流和回网增量实测。',[31,10,10,11,9,10,9,11,11,11,11,10,11,9])
row(s,4,['工况','底流 mA','离网 mA','离网秒','回网次','回网 mA','回网秒','原始日耗','省下待机','回网电量','日耗合计','预计 h','不关网 h','发射次'],True)
for i,(name,idle,off,seconds,joins,cost,delay,raw,save,reg,net,h,ref,send) in enumerate(rows('Home.csv'),5):
    row(s,i,[name,float(idle),float(off),float(seconds),int(joins),float(cost),float(delay),float(raw),
        f'=(B{i}-C{i})*D{i}/3600',f'=E{i}*F{i}*G{i}/3600',f'=H{i}-I{i}+J{i}',f'=IFERROR(172*24/K{i},0)',float(ref),int(send)],
        inputs=(3,6),em=i in (5,7),fmt=dict.fromkeys([2,3,6,8,9,10,11,12,13],'0.00'))
inputnum(s,'C5','C12');inputnum(s,'F5','F12')
band(s,14,'仅当重入网足够快才有收益    /    不应单凭信号格数或名义电流开启。',True)
band(s,15,'原始日耗含主控的常规模式时长、定位、发送与热点扫描，尚未扣飞行待机差额，也未加重新登记电量。所有日耗单位为 mAh。')
band(s,16,'回网 mA 是每次注册相对底流的额外平均电流，回网秒是模拟延迟。日常前 22 小时静止、后 2 小时活动。无热点或信号差不会主动离网。')
band(s,17,'需先打开省电，设置围栏与家庭热点，再经蓝牙明确允许。定位已送达且深入围栏，连续两次扫描达到 −60 dBm，4G 不低于 −98 dBm。')
band(s,18,'移动立即申请恢复，最迟约 1 小时恢复。超过 20 秒才确认 4G 网卡可用或上报失败，6 小时内不再主动离网。入网过程可能推迟首条位置。')
band(s,19,'每次回网最多等到申请后 30 秒再检查一次网卡。失联期间手机读不到新位置。46 秒情形含提前重试与冷却期。发射次仅计 HTTP 提交。')
band(s,20,'测量见 validation/Bench.md。对应程序见 validation/test_home.py 和 firmware/main.lua。实际收益以同一地点、同一运营商的整日波形为准。')
wb.save(base/'Budget.xlsx')
print('PASS',len(wb.sheetnames),'sheets')

def recalc():
    """保留原版工作簿样式，只从 LibreOffice 的独立副本取回试算结果。"""
    import shutil,tempfile,subprocess,sys,re
    from zipfile import ZipFile
    from openpyxl import load_workbook
    exe=shutil.which('soffice') or '/Applications/LibreOffice.app/Contents/MacOS/soffice'
    with tempfile.TemporaryDirectory(dir=base) as td:
        tmp=Path(td)
        doc=base/'Budget.xlsx'
        for suffix,folder in (('xlsx',tmp),('pdf',base)):
            subprocess.run([exe,'-env:UserInstallation='+(tmp/'profile').as_uri(),'--headless',
                '--convert-to',suffix,'--outdir',str(folder),str(doc)],check=True,timeout=120)
        data=load_workbook(tmp/doc.name,data_only=True)
        count=0
        def patch(m):
            nonlocal count
            x=m.group()
            if not b'<f>' in x:return x
            ref=re.search(br' r="([A-Z]+[0-9]+)"',x)[1].decode()
            y=sheet[ref].value
            assert type(y) in (float,int),(sheet.title,ref,y)
            count+=1
            return re.sub(br'<v(?:\s*/>|></v>)',b'<v>'+str(y).encode()+b'</v>',x)
        with ZipFile(doc) as old,ZipFile(tmp/'cached.xlsx','w') as new:
            for e in old.infolist():
                buf=old.read(e)
                if re.fullmatch(r'xl/worksheets/sheet[0-9]+.xml',e.filename):
                    sheet=data.worksheets[int(re.search(r'([0-9]+).xml',e.filename)[1])-1]
                    buf=re.sub(br'<c [^>]*?(?:/>|>.*?</c>)',patch,buf,flags=re.S)
                new.writestr(e,buf)
        other=load_workbook(tmp/'cached.xlsx',data_only=True)
        assert count>230 and other['选型']['F9'].value==data['选型']['F9'].value,count
        (tmp/'cached.xlsx').replace(doc)
        print('PASS',count,'cached values')
import sys
if '--recalc' in sys.argv:recalc()

