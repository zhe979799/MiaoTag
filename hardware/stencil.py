"""绘制一张供贴片厂审核的钢网说明，原始 GTP / GBP 保持 EDA 的输出。"""
from pathlib import Path
import json,csv,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'design'))
import paper as p
from paper import jade,mid,pale,ink,terra,edge,line,rect,t,mm
s=json.loads((H.parent/'validation/stencil.json').read_text())
openings=list(csv.DictReader((H/'Stencil.csv').open(encoding='utf-8-sig')))
c=p.pdf(H/'Stencil.pdf','喵迹 A5  /  Rev 5 · 双面印刷评审')
p.masthead('贴片工艺评审    /    Rev 5','先贴底面，第二面回流 Air8000A','01    /    01')
t(14,37.1,'仅供询价和工程确认。原始 GTP、GBP 只包含二维开口，未指定厚度或阶梯边界。请回传修订后的钢网图再生产。',8.9,mid)
x,y,k=14,47,3.60
L,R=s['step_x']
t(x,y-3,'顶面锡膏层     /     顶视，左下为原点',8.8,jade,'B')
rect(x,y,31*k,26*k,'#F7EDE2',1.75*k,edge,.25)
rect(x+L*k,y,(R-L)*k,26*k,'#E1F0E8',0)
for d in [L,R]:
    a=x+d*k
    line(a,y-1,a,y+26*k+1,terra,.25,True)
    t(a,y+26*k+6,'X %.2f'%d,8.4,terra,'B','c')
for item in openings:
    if item['face']=='B':continue
    u,v,w,h=(float(item[i]) for i in ('X_mm','Y_mm','W_mm','H_mm'))
    rect(x+(u-.5*w)*k,y+(26-v-.5*h)*k,k*w,k*h,jade if item['ref']=='U1' else terra,0)
t(x+15.5*k,y+26*k+6,'31.00 × 26.00',8,mid,'B','c')
for i,(title,a,b) in enumerate([
    ('中央   /   0.20 mm','U1 共 104 个开口，按模组手册选厚。','竖向阶梯沿同向拼板的列连续延伸。'),
    ('两边   /   0.12 mm 暂定','16 件小料，32 个开口。','台阶至开口最小 %.3f mm。'%s['min_step_clearance']),
    ('最近邻    /    '+s['u1_mm'][0][1],'本体距 U1 %.2f mm。'%s['u1_mm'][0][0],'两区开口互距 %.3f mm。'%s['min_paste_to_u1']),
    ('不印锡膏    /    24 位','C9–C14、J1–J5、TP1–TP13。','改装匹配件时须重新评估可焊空间。')]):
    v=51+i*24.5
    t(133,v,title,10.25,jade if i==0 else ink,'B',width=63)
    t(133,v+6.25,a,8.45,mid,width=63)
    t(133,v+11.6,b,8.45,mid,width=63)
    if i<3:line(133,v+17,196,v+17)
line(14,154,196,154)
t(14,163,'底面   /   0.12 mm 暂定',12,ink,'B')
t(196,163,'31 件    ·    77 个原始开口',8.75,jade,'B','r')
rect(14,169,53,44,pale,2)
w,h=2.35,3.25
u,v=31,173.4
rect(u,v,w*8,h*8,None,0,mid,.24)
for dx in (-.61,.61):
    for dy in (-.81,.81):
        rect(u+(w/2+dx-.48)*8,v+(h/2+dy-.66)*8,.96*8,1.32*8,jade,.15)
t(40.5,207.5,'U2 散热焊盘   /   备选分窗',8.25,mid,'B','c')
for i,msg in enumerate([
 '原图 U2.9 为 2.35 × 3.25 整窗。请核对印量、空洞和浮高。',
 '备选四窗各 0.96 × 1.32，横纵中心距 1.22 和 1.62，覆盖 %.1f%%。'%(100*s['ep4_coverage']),
 '四窗仅供工艺讨论，未写入原始 GBP。由贴片厂决定开口收缩和圆角。',
 '复查 J6、BZ1、C3、C7、D1 在第二次回流时的掉件风险与支撑。',
 'J6 弹片扫过区不加锡。焊完两面且冷却、检验后再手焊同轴和电池。']):
    t(73,174.5+8.25*i,msg,8.9,mid,width=123)
line(14,219,196,219)
t(14,228,'放行前请确认',12,ink,'B')
for i,(a,b) in enumerate([
    ('台阶','刮刀方向、过渡宽度及 %.3f mm 实际留量是否可做。若不足，请提供可评审的分次印刷或点膏方案。'%s['min_step_clearance']),
    ('转印','开口面积 ÷ 孔壁面积的最小值，U1 为 %.3f，其余为 %.3f。仅为矩形几何值，实测转印率和糊边须另查。'%(s['min_ratio_u1'],s['min_ratio_other'])),
    ('公差','名义本体按 22.4 × 22.4 核算，未扣贴装偏差。端部裸铜、探针与同轴手焊位置仍需留出返修工具空间。'),
    ('首件','确认模组受潮历史、烘烤要求、回流曲线、锡膏检测和 X 光抽检。未经确认请勿用等厚钢网直接印两面。')]):
    y=237+i*8
    t(14,y,a,8.9,jade,'B')
    t(30,y,b,8.65,mid,width=166)
link='https://docs.openluat.com/air8000/product/file/Air8000%E7%A1%AC%E4%BB%B6%E6%89%8B%E5%86%8CV1.8.pdf'
t(14,273,'依据    /    合宙 Air8000 硬件手册 V1.8 第 14–16 页',8.75,jade,'B')
c.linkURL(link,(14*mm,22*mm,108*mm,28*mm),relative=0)
t(196,273,'开口明细    /    Stencil.csv',8.75,mid,'B','r')
line(14,281,196,281)
t(14,287,'厚度分区与底面分窗为待核方案。工厂确认前请勿开网。',8.2,mid)
t(196,287,'mm    /    示意',8.3,mid,'B','r')
c.showPage()
c.save()

