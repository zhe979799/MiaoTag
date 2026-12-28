"""Print and engineering guides. Shapes come from exported meshes in millimetres."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from math import sqrt,sin,cos,pi
import os,json,csv
D=Path(__file__).resolve().parent
Root=D.parent
for n,wt in [('B','Medium'),('R','Light')]:
    fp=os.getenv('MIAO_FONT_'+n,'/System/Library/Fonts/STHeiti '+wt+'.ttc')
    pdfmetrics.registerFont(TTFont(n,fp,subfontIndex=1 if 'STHeiti' in fp else 0))
ink='#163E3A'
mid='#506F68'
jade='#14675C'
soft='#89B9AC'
cream='#F3EADC'
pale='#EFF5F0'
edge='#BED1CA'
terra='#B05434'
def pdf(file,title,w=210,h=297):
    global c,H,W
    H,W=h,w
    c=Canvas(str(file),pagesize=(mm*w,mm*h),pageCompression=1)
    c.setTitle(title)
    c.setAuthor('喵迹 / MiaoTag  ·  A5')
    return c
def t(x,y,text,size=9,ink=ink,font='R',align='l',width=None):
    if width is not None:
        need=pdfmetrics.stringWidth(str(text),font,size)/mm
        if need>width:size*=width/need
    c.setFillColor(HexColor(ink));c.setFont(font,size)
    {'l':c.drawString,'r':c.drawRightString,'c':c.drawCentredString}[align](x*mm,(H-y)*mm,str(text))
def style(color,width):
    c.setStrokeColor(HexColor(color));c.setLineWidth(width*mm)
def line(x,y,X,Y,col=edge,width=.2,dotted=False):
    style(col,width)
    if dotted:c.setDash([1.15*mm,1.25*mm])
    c.line(x*mm,(H-y)*mm,X*mm,(H-Y)*mm)
    c.setDash()
def rect(x,y,w,h,col=pale,r=1.,stroke=None,width=.20):
    if col:c.setFillColor(HexColor(col))
    if stroke:style(stroke,width)
    c.roundRect(x*mm,(H-y-h)*mm,w*mm,h*mm,r*mm,fill=int(bool(col)),stroke=int(bool(stroke)))
def path(pts,col=None,outline=ink,width=.14,dashed=False):
    if outline:style(outline,width)
    if col:c.setFillColor(HexColor(col))
    p=c.beginPath();p.moveTo(pts[0][0]*mm,(H-pts[0][1])*mm)
    for x,y in pts[1:]:p.lineTo(x*mm,(H-y)*mm)
    if col:p.close()
    if dashed:c.setDash([1*mm,1.2*mm])
    c.drawPath(p,fill=int(bool(col)),stroke=int(bool(outline)));c.setDash()
def tick(x,y,L,vert=False):
    for i in range(0,L+1):
        l=2.8 if i%10==0 else 1.9 if i%5==0 else 1.05
        if not vert:line(x+i,y,x+i,y-l,mid,.18)
        else:line(x,y+i,x+l,y+i,mid,.18)
    line(x,y,x if vert else x+L,y+L if vert else y,mid,.16)
def masthead(label,text,page):
    t(14,14,'喵迹     /     MiaoTag A5',10,jade,'B')
    t(W-14,14,label+'      '+page,8.4,mid,'B','r')
    line(14,18,W-14,18)
    t(14,29.8,text,21,ink,'B')
def foot(label):
    line(14,H-16,W-14,H-16)
    t(14,H-10,label,8.2,mid,width=W-55)
    t(W-14,H-10,'mm   /   1 : 1',8.3,mid,'B','r')
G=json.loads((D/'outline.json').read_text())
sizes=json.loads((D/'size.json').read_text())
N=240/(2*pi)
def chart(tag,x,y,side=False,scale=1):
    # X is tangent, Z points out, Y runs across the collar.
    for j in ([0,2,1] if side else [2,0,1]):
        for pl in G[['Shell','Cap','Grip'][j]][0 if side else 1]:
            path([(x+u*scale,y-v*scale) for u,v in pl],
                [jade,soft if tag=='Moon' else cream,'#90B5A0'][j],ink,.16)
def arc(x,y,r,a=.78,b=None,col=mid):
    b=a if b==None else b
    path([(x+r*sin(-a+(a+b)*i/200),y-r*cos(-a+(a+b)*i/200)) for i in range(201)],outline=col,width=.16,dashed=True)
def circles(cx,cy):
    style(edge,.18)
    c.setDash([1.1*mm,1.35*mm])
    c.circle(cx*mm,(H-cy)*mm,N*mm)
    c.setDash()
    line(cx-2,cy,cx+2,cy);line(cx,cy-2,cx,cy+2)
def make_scale():
    pdf(Root/'case'/'Scale-100.pdf','喵迹 A5  /  Moon 实物大小纸样')
    masthead('A5    /    MOON','全弧机身实物纸样','01 / 01')
    t(14,38,'请用 A4 纸按 100% 打印，关闭适应页面。先量页面下方的横尺与右侧的纵尺，两者都应为 50 mm。',9.1,mid)
    line(14,44,196,44)
    t(14,54,'01     正面尺寸',11,jade,'B')
    chart('Moon',51.4,82)
    for u in [51.4-23.65,51.4+24.08]:line(u,61,u,103,edge,.13,True)
    line(51.4-23.65,103,51.4+24.08,103,ink)
    t(51.4,109,'47.73 mm',8.9,ink,'B','c')
    line(80,82-16.77,80,82+16.77,ink)
    for y in [82-16.77,82+16.77]:line(79,y,81,y,ink)
    t(84,83,'33.54',8.2,ink,'B')
    t(111,54,'02     沿织带的侧面',11,jade,'B')
    chart('Moon',149,129,True)
    arc(149,129,N,.80)
    line(176.2,129-52.68,176.2,129-36.14,ink)
    for y in [129-52.68,129-36.14]:line(175.2,y,177.2,y,ink)
    t(179,86,'16.54',8.2,ink,'B')
    t(149,109,'含内弧落差与 10 mm 软托',8.2,mid,'R','c')
    t(14,123,'03     贴合曲率',11,jade,'B')
    x,y=57.,187.
    circles(x,y)
    chart('Moon',x,y,True)
    line(x,y-N,x,y-52.68,terra,.38)
    for k in (N,52.68):
        c.setFillColor(HexColor(terra));c.circle(x*mm,(H-y+k)*mm,.52*mm,fill=1,stroke=0)
    t(x+3,144,'14.48',8.6,terra,'B')
    t(x,y-15,'等效半径 38.20 mm',9.5,jade,'B','c')
    t(x,y-9,'参考内周 240 mm',8.4,mid,'R','c')
    t(x,y+14,'橘色线是径向突出量',8.4,mid,'R','c')
    t(111,123,'04     两种软托任选其一',11,jade,'B')
    for n,xx in [(10,111),(12,152)]:
        rect(xx,136,32,n,pale,0,mid)
        t(xx+16,136+n/2+1.1,'%d mm'%n,8.6,ink,'B','c')
    for j,txt in enumerate(['用织带直接比对色块宽度。', '槽高约 1.38 mm，织带按厚 1.20 mm 设计。','请先在短织带上检查扣柱与脱开动作。']):
        t(111,158+j*6.2,txt,8.4,mid)
    t(111,186,'05     无电试装',11,jade,'B')
    for j,txt in enumerate(['试装件选 Trial.stl 和一件 Grip 软托。','样件与整机同形，内部没有电气空间。','实物请称重，含软托参考目标为 18.8 g。','试装先用圆柱，确认边缘、卡扣和压力。','不要把纸环套在猫颈部。']):
        t(111,196+j*6.2,txt,8.4,mid if j<4 else terra,'R' if j<4 else 'B')
    line(14,231,186,231)
    tick(14,249,50)
    t(14,241,'横向校准    50 mm',8.8,jade,'B')
    tick(193,220,50,True)
    t(191,271,'纵向校准    50 mm',8.6,mid,'B','r')
    t(14,259,'墨绿为硬底壳，浅绿为上盖，灰绿为软托。轮廓按 STL 的毫米投影绘制。',8.5,mid)
    t(14,266,'颈部参考圆不包含活动余量、毛发或软组织受压。',8.5,mid)
    foot('喵迹   /   结构验证用。未确认实际佩戴舒适性，未完成安全认证。')
    c.showPage();c.save()
if __name__=='__main__':make_scale()

