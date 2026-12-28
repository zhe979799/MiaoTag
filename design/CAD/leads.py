"""线束采用相切圆弧扫实体，折弯半径按中心线。引线和馈点是选型接口限界，待样件校正。"""
from housing import *
YX=np.array([0.,1.,0.]);XZ=np.array([1.,0.,0.]);ZX=np.array([0.,0.,1.])
def unit(v):return v/np.linalg.norm(v)
class Strand:
 def __init__(self,name,start,col,r=.405):
  self.name=name;self.color=col;self.r=r
  self.pts=[np.array(start)];self.bends=[];self.vec=YX
  self.edges=[];self.arc=[];self.start=[float(x) for x in start]
 def line(self,d):
  o=self.pts[-1];p=o+self.vec*d
  self.edges.append(cq.Edge.makeLine(V(*o),V(*p)))
  self.pts.append(p);self.arc.append(['line',p.tolist()]);return self
 def turn(self,normal,rad,angle):
  o=self.pts[-1];a=self.vec;b=unit(normal)
  assert abs(a@b)<1e-6
  pts=[o+rad*(sin(t)*a+(1-cos(t))*b) for t in np.linspace(0.,angle,33)[1:]]
  self.pts+=pts
  self.edges.append(cq.Edge.makeThreePointArc(V(*o),V(*pts[15]),V(*pts[-1])))
  self.arc.append(['arc',rad,pts[15].tolist(),pts[-1].tolist()])
  self.vec=cos(angle)*a+sin(angle)*b
  self.bends.append(rad);return self
 def shift(self,end):
  # Symmetric S between parallel tangents
  o=self.pts[-1];diff=np.array(end)-o;a=self.vec
  dy=diff@a;trans=diff-dy*a;L=np.linalg.norm(trans)
  rad=(L*L+dy*dy)/(4*L)
  angle=2*math.atan2(L,dy);b=unit(trans)
  self.turn(b,rad,angle)
  self.turn(sin(angle)*a-cos(angle)*b,rad,angle)
  assert np.linalg.norm(self.pts[-1]-end)<1e-5 and np.linalg.norm(self.vec-a)<1e-5
  return self
 def geom(self):
  path=cq.Wire.assembleEdges(self.edges)
  profile=cq.Wire.makeCircle(self.r,V(*self.start),self.edges[0].tangentAt(0.))
  body=cq.Solid.sweep(profile,[],path,makeSolid=True,isFrenet=False,transitionMode='transformed')
  assert body.isValid() and len(body.Solids())==1 and abs(body.Volume()/(pi*self.r**2*path.Length())-1)<.0001
  return body
 def length(self):return sum(e.Length() for e in self.edges)
def strands():
 d={}
 for i in (3,4,5):
  ref=f'J{i}';x,y=pinpos(C,ref,2)
  s=Strand(f'RF{i}',[x,y,-.46 if i==5 else -.51],{3:'#e5ab67',4:'#308d8b',5:'#879ea5'}[i])
  if i==3:
   s.line(26.24-y).shift([28.51,31.870,1.475])
  if i==4:
   s.line(1.62).shift([31.58,13.44,-1.36]).shift([31.765,20.22,2.15])
  if i==5:
   theta=math.atan(.191)
   s.vec=cos(theta)*YX-sin(theta)*ZX
   s.line(1.69).shift([-.565,11.68,-.46-.191*(11.68-y)])
   s.turn(cos(theta)*ZX+sin(theta)*YX,4.79,pi+theta)
   s.turn(XZ,4.215,pi/2)
  d[s.name]=s
 for i in (1,2,3):
  x,y=pinpos(P,'J1',i)
  s=Strand(f'Lead{i}',[x,y,power-.39],['#d76247','#222d36','#e8c45c'][i-1],.36)
  s.vec=-YX
  s.line(1.02)
  dx,dz=(1.14,3.21) if i==3 else (2.84,1.92) if i==1 else (2.68,2.06)
  s.turn(np.array([dx,0,-dz]),hypot(dx,dz)/2,pi)
  s.shift([x+(2.08 if i==3 else dx),fy,4.52])
  d[s.name]=s
 return d
def make_leads():
 return {k:(s.geom(),s.color) for k,s in strands().items()}
def check_leads(a,d,verbose=True):
 gaps={}
 for n,s in strands().items():
  b=d[n][0];bb=bounds(b)
  cand=[]
  for k,(obj,_) in {**a,**d}.items():
   if k==n:continue
   box1=bounds(obj)
   if any(getattr(box1,v+'min')>getattr(bb,v+'max')+1.1 or getattr(box1,v+'max')<getattr(bb,v+'min')-1.1 for v in 'xyz'):continue
   dist=b.distance(obj)
   if dist<1.1:
    ov=hit(b,obj) if dist<.00001 else 0
    cand.append((round(dist,6),k,ov))
  gaps[n]=sorted(cand)
  if verbose:print(n,round(s.length(),3),round(min(s.bends),3),np.round(s.pts[-1],4),gaps[n][:10],flush=True)
 return gaps
if __name__=='__main__':
 a=stack(limit,True,False)
 d=make_leads()
 p=check_leads(a,d)
 print('hits',[(k,j,i) for k,v in p.items() for _,j,i in v if i>0],flush=True)
