"""A6 Mini. Trade flat footprint for stack height. Keep 215 mAh cell and 31 × 26 PCB."""
from moon import *
J=17.90
Y0=1.75
xc=17.28
lid=58.46
pc=52.30
bz=41.54
by=-2.60
sz=44.54
slotz=sz+2.30
sy=J+.07
def transfer(o):return o.translate((-X,sy-F,sz-Z))
def put(s):return s.translate((-15.5,Y0-13,pc))
def turncell(s):return s.rotate((0,0,0),(0,0,1),-90).translate((0,by,bz))
@lru_cache(maxsize=4)
def block(d=0):
 a=box(-xc+d,-J+d,xc-d,J-d,33.,66.,4.03-d)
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
 lower=lower.cut(box(-7.05,16.20,7.05,17.18,sz-.30,sz+1.,.27))
 # Two battery rails under the pack, independent USB rails on the opposite side.
 for s in [-1,1]:
  r=turncell(box(-4.,s*8.8-2.,4.,s*8.8+2.,-6.,-.37,.85)).intersect(block(.48))
  lower=lower.fuse(r)
  rail=box(s*2.26-.69,7.36,s*2.26+.69,14.99,34.,sz-.165,.4).intersect(block(.40))
  lower=lower.fuse(rail)
 # Main is located at its underside in the front; the back two pads sit under cap bosses.
 for x in [-8.86,8.86]:
  st=box(x-.94,13.46,x+.94,14.50,33.,pc-.14,.24).intersect(block(.48))
  lower=lower.fuse(st)
  st=box(x-1.5,-10.99,x+1.5,-9.80,pc+1.07,66.,.26).intersect(block(.49))
  upper=upper.fuse(st)
 # Shallow stop behind the USB-C PCB and bond rails. Independent of the soft pouch.
 for x in [-2.26,2.26]:
  foot=box(x-.69,6.66,x+.69,6.944,34.,sz+.65,.099).intersect(block(.48))
  lower=lower.fuse(foot)
 return lower.clean(),upper.clean()
def lte():
 # 36.80 by 8.2 mm adhesive FPC along the right wall; feed taken from upper edge.
 h=41.94; yc=13.37; r=2.53; tail=(36.8-2*yc-math.pi*r)/2.
 track=16.02;cx=track-r;t=.16
 result=box(track-t,-yc,track+t,yc,h,h+8.2)
 for s in [-1,1]:
  ring=pin(cx,s*yc,r+t,h,h+8.2).cut(pin(cx,s*yc,r-t,h-1,h+9))
  g=box(cx,yc,18,18,h-.1,h+9) if s>0 else box(cx,-18,18,-yc,h-.1,h+9)
  end=box(cx-tail,s*(yc+r)-t,cx,s*(yc+r)+t,h,h+8.2)
  result=result.fuse(ring.intersect(g)).fuse(end)
 return result.clean()
wires={}
def build():
 shell0,top=walls()
 p={'Cap':(top,'#e4ebe6'),'Shell':(shell0,'#245d58'),'PCB':(put(m.pcb_blank()),'#155956'),'Pack':(turncell(m.cellbody(m.pt)),'#e0af54'),'Grip':(m.keep(),'#64998c'),'Belt':(m.band(),'#31796c')}
 colors=m.components()
 for k,(u,v,w,h,t,z) in m.componentdata().items():
  body=put(box(u-w/2,v-h/2,u+w/2,v+h/2,z,z+t))
  p[k]=(body,colors[k][1])
 for i in (1,2):p['Contact'+str(i)]=(put(pin(*m.contact(i),1.10,-.032,0)),'#c18a3b')
 for k,(a,c) in port().items():p[k]=(transfer(a),c)
 p['GNSS']=(box(-5.,-16.84,5.,-12.34,45.07,55.07,.24),'#e7d9ba')
 p['GNSS_PSA']=(box(-4.55,-17.05,4.55,-16.84,47.35,54.18,.084),'#bfc9b1')
 p['Radio24']=(m.polar_slab(-.037,16.2,56.88,.45,5.95,14.15),'#319182')
 p['LTE']=(lte(),'#ce8147')
 for i in [-1,1]:
  x=i*8.86
  p['PSARear'+str(i)]=(box(x-1.43,-10.92,x+1.43,-9.87,pc+.80,pc+1.07,.20),'#ecdcc1')
  p['PSAFront'+str(i)]=(box(x-.86,13.53,x+.86,14.43,pc-.14,pc,.20),'#ecdcc1')
  p['Foam'+str(i)]=(turncell(box(-3.75,i*8.8-1.87,3.75,i*8.8+1.87,-.37,0,.78)),'#dfd4ba')
  p['BondUSB'+str(i)]=(box(i*2.26-.61,7.67,i*2.26+.61,14.80,sz-.165,sz,.32),'#cadaca')
 if (D/'mini.json').exists():
  for k,v in json.loads((D/'mini.json').read_text()).items():
   body,meta=m.conductor(v,.81 if k.startswith('RF') else .42 if k.startswith('In') else .72)
   wires[k]=meta
   p[k]=(body,{'Lead1':'#bc5b53','Lead2':'#394043','Lead3':'#e5b74d','In5':'#c45047','InG':'#2b3739'}.get(k,'#343f44'))
 return p
if __name__=='__main__':
 a=build()
 for k,(obj,c) in a.items():
  assert obj.isValid() and len(obj.Solids())==1,(k,len(obj.Solids()))
 print('parts',len(a),size(block()),block().BoundingBox().zmin,flush=True)
 print('overlap',interference(a),flush=True)
 for k in ['Pack','LTE','Radio24','USB-C','PCB','GNSS','USB-PCB','U2','J6','BZ1','D1',*[e for e in a if e.startswith(('Lead','In','RF'))]]:
  print(k,[(j,round(a[k][0].distance(a[j][0]),4)) for j in ['Cap','Shell','Pack'] if k!=j],flush=True)
