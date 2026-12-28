"""A6 Pebble. Trade flat footprint for stack height. Keep 215 mAh cell and 31 × 26 PCB."""
from moon import *
J=17.
lid=61.68
pc=52.30
bz=41.57
by=-5.46
sz=44.54
slotz=sz+2.30
sy=J+.07
def transfer(o):return o.translate((-X,sy-F,sz-Z))
def put(s):return s.translate((-15.5,-13,pc))
def turncell(s):return s.rotate((0,0,0),(0,0,1),-90).translate((0,by,bz))
@lru_cache(maxsize=4)
def block(d=0):
 a=box(-J+d,-J+d,J-d,J-d,33.,66.,4.18-d)
 a=a.intersect(m.ring(lid-d)).cut(m.ring(m.arc+d)).clean()
 for r,f in [(lid-d,2.06-d),(m.arc+d,1.89-d)]:
  edges=[e for e in a.Edges() if abs(math.hypot(e.startPoint().x,e.startPoint().z)-r)<.001 and abs(math.hypot(e.endPoint().x,e.endPoint().z)-r)<.001]
  a=m.bead(a,edges,f)
 assert a.isValid() and len(a.Solids())==1
 return a
def walls():
 raw=block()
 roof=raw.cut(block(.85)).clean().cut(transfer(opening())).clean()
 upper=roof.intersect(box(-20,-20,20,20,slotz+.053,70)).clean()
 upper=upper.cut(*(p.cut(m.ring(lid-.118))for p in m.motif(lid))).clean()
 lower=roof.intersect(box(-20,-20,20,20,25,slotz-.053)).clean()
 lower=lower.fuse(*(m.catch(*l)for l in m.lugs))
 # Two battery rails under the pack, independent USB rails on the opposite side.
 for s in [-1,1]:
  r=turncell(box(-4.,s*8.8-2.,4.,s*8.8+2.,-6.,-.37,.85)).intersect(block(.48))
  lower=lower.fuse(r)
  rail=box(s*2.26-.69,7.36,s*2.26+.69,14.99,34.,sz-.165,.4).intersect(block(.40))
  lower=lower.fuse(rail)
 return lower.clean(),upper
def lte():
 # 36.80 mm centre trace around both rear corners. 8.2 × .32 flexible antenna blank.
 h=41.85; xc=13.03; r=2.53; line=(36.8-2*xc-math.pi*r)/2.
 rear=-15.56;yc=rear+r
 t=.16
 result=box(-xc,rear-t,xc,rear+t,h,h+8.20)
 for s in [-1,1]:
  ring=pin(s*xc,yc,r+t,h,h+8.20).cut(pin(s*xc,yc,r-t,h-1,h+9))
  g=box(xc,-17,18,yc,h-.1,h+9.) if s>0 else box(-18,-17,-xc,yc,h-.1,h+9.)
  end=box(s*(xc+r)-t,yc,s*(xc+r)+t,yc+line,h,h+8.20)
  result=result.fuse(ring.intersect(g)).fuse(end)
 return result.clean()
def build():
 shell0,top=walls()
 p={'Cap':(top,'#e4ebe6'),'Shell':(shell0,'#245d58'),'PCB':(put(m.pcb_blank()),'#155956'),'Pack':(turncell(m.cellbody(m.pt)),'#e0af54'),'Grip':(m.keep(),'#64998c'),'Belt':(m.band(),'#31796c')}
 for k,(u,v,w,h,t,z) in m.componentdata().items():
  body=put(box(u-w/2,v-h/2,u+w/2,v+h/2,z,z+t))
  p[k]=(body,m.components()[k][1])
 for i in (1,2):p['Contact'+str(i)]=(put(pin(*m.contact(i),1.10,-.032,0)),'#c18a3b')
 for k,(a,c) in port().items():p[k]=(transfer(a),c)
 p['GNSS']=(put(box(10.5,8,20.5,18,3.45,7.95,.35)),'#e7d9ba')
 p['GNSS_PSA']=(put(box(10.9,8.55,20.1,17.45,3.30,3.45,.51)),'#bfc9b1')
 p['Radio24']=(box(-8.1,15.28,8.1,15.73,50.81,59.01,.1),'#319182')
 p['LTE']=(lte(),'#ce8147')
 for i in [-1,1]:
  p['Foam'+str(i)]=(turncell(box(-3.75,i*8.8-1.87,3.75,i*8.8+1.87,-.37,0,.78)),'#dfd4ba')
  p['BondUSB'+str(i)]=(box(i*2.26-.61,7.49,i*2.26+.61,14.80,sz-.165,sz,.32),'#cadaca')
 return p
if __name__=='__main__':
 a=build()
 for k,(obj,c) in a.items():
  assert obj.isValid() and len(obj.Solids())==1,(k,len(obj.Solids()))
 print('parts',len(a),size(block()),block().BoundingBox().zmin,flush=True)
 print('overlap',interference(a),flush=True)
 for k in ['Pack','LTE','Radio24','USB-C','PCB','GNSS','USB-PCB','U2','J6','BZ1','D1']:
  print(k,[(j,round(a[k][0].distance(a[j][0]),4)) for j in ['Cap','Shell','Pack'] if k!=j],flush=True)
