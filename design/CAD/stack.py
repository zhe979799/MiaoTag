from moon import *
def main():
 doc=cq.Assembly.load(str(out/'MoonC-assembly.step'))
 source={k:o.obj for k,o in doc.objects.items() if o.obj is not None}
 assert len(source)==103
 results=[]
 d=json.loads((out/'MoonC-harness.json').read_text())
 for t,h in [(.90,.90),(.70,.90),(.70,.70),(.90,.70)]:
  a=dict(source);a['Pack']=m.pack(m.cellbody(m.pack_limit))
  dx=m.rotxyz(m.left,0.,0.,t-.80)
  top={k for k,v in m.componentdata().items() if v[-1]>0}|{'GNSS','GNSS_PSA'}
  for k in top:a[k]=a[k].translate(tuple(dx))
  a['PCB']=m.brd(m.box(-.20,-.20,31.20,26.20,0.,t,1.95))
  info={};coax={'RF3','RF4','RF5'}
  for k in sorted(coax):
   wire=json.loads(json.dumps(d[k]));wire[0]=[(np.array(u)+dx).tolist() for u in wire[0]]
   count=len(wire[1])
   for i,xyz in enumerate(wire[1]):
    f=1. if k=='RF5' else min(1.,max(0.,1.-i/(count-2)))
    wire[1][i]=(np.array(xyz)+dx*(f*f*(3.-2.*f))).tolist()
   if k=='RF5':
    for j in range(2,len(wire)):wire[j]=[(np.array(u)+dx).tolist() for u in wire[j]]
   a[k],info[k]=m.conductor(wire,.81)
  # Upper face is located by the cap. Recut the four slots to their original positions.
  z=T-h
  r=0.20
  pcb=box(X-6.50-r,B-r,X+6.50+r,P+r,z,T,.58+r)
  for i,side in enumerate([-1,1]):
   for j,travel in enumerate([2.60,6.40]):
    x=X+side*4.32;y=F-travel
    pcb=pcb.cut(box(x-.25,y-.6,x+.25,y+.6,z-.2,T+.2,.249))
    tag='Solder%d%d'%(i,j)
    s=box(x-.44,y-.72,x+.44,y+.72,z-.42,z,.4).cut(box(x-.125,y-.42,x+.125,y+.42,z-.44,z+.3,.08))
    a[tag]=mount(s)
  a['USB-PCB']=mount(pcb)
  shim=z-t-2.5
  a['Spacer']=mount(box(X-2.92,6.66,X+2.92,10.78,t+2.50,z,.55))
  changed=top|coax|{'Pack','PCB','Spacer','USB-PCB','Solder00','Solder01','Solder10','Solder11'}
  inter=interference({k:(p,None) for k,p in a.items()},selected=changed)
  print('test',t,h,inter,flush=True)
  gaps={}
  for k,f in [('GNSS','Cap'),('PCB','Shell'),('PCB','Pack'),('RF5','U1'),('RF5','USB-PCB'),('RF4','Pack'),('In5','PCB'),('InG','PCB'),('In5','Pack'),('InG','Pack'),('USB-PCB','Cap'),('USB-PCB','Shell'),('USB-PCB','GNSS'),('USB-PCB','U1'),('U1','Solder01'),('U1','Solder11'),('Pack','LTE'),('Pack','Radio24')]:
   gaps[k+'/'+f]=round(a[k].distance(a[f]),4)
  results.append(dict(main_t=t,usb_t=h,expansion_all_sides=r,pack_t=m.pack_limit,shim=round(shim,4),interference_mm3=inter,gaps_mm=gaps,coax_Rmin_mm={k:v['Rmin_mm'] for k,v in info.items()}))
  print(gaps,flush=True)
  (A6/'validation/stack.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
