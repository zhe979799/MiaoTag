from mini import *
def main():
 tag='Mini'
 model=cq.Assembly.load(str(out/'Mini-assembly.step'))
 raw={k:o.obj for k,o in model.objects.items() if o.obj is not None}
 assert len(raw)==100
 d=json.loads((out/'Mini-harness.json').read_text())
 results=[]
 for t,h in [(.90,.90),(.70,.90),(.70,.70),(.90,.70)]:
  items=dict(raw)
  tops={k for k,v in m.componentdata().items() if v[-1]>0}
  for k in tops:items[k]=raw[k].translate((0,0,t-.80))
  for x in [-8.86,8.86]:
   items['PSARear'+('1' if x>0 else '-1')]=box(x-1.43,-10.92,x+1.43,-9.87,pc+t,pc+1.07,.20)
  items['Pack']=turncell(m.cellbody(m.pack_limit))
  items['PCB']=put(box(-.2,-.2,31.2,26.2,0,t,1.95))
  items['USB-PCB']=box(-6.7,sy-10.68-.20,6.7,sy-1.18+.20,sz,sz+h,.78)
  # Subtract the shield slots and relocate the connector and wire pads.
  for x in [-4.32,4.32]:
   for y in [sy-2.60,sy-6.4]:
    items['USB-PCB']=items['USB-PCB'].cut(box(x-.25,y-.60,x+.25,y+.60,sz-.3,sz+1.2,.249))
  raised={k for k in port() if k not in {'USB-PCB'} and not k.startswith(('Solder','Cable','Plug','USB-Lead'))}
  for k in raised:items[k]=raw[k].translate((0,0,h-.8))
  info={}
  wires={'RF3','RF4','RF5','In5','InG'}
  for k in sorted(wires):
   ps=json.loads(json.dumps(d[k]))
   rf=k.startswith('RF')
   if rf:
    for p in ps[0]:p[2]+=t-.8
    for n,p in enumerate(ps[1]):
     f=1.-n/max(1,len(ps[1])-2)
     u=min(1.,max(0.,f))
     p[2]+=(t-.80)*u*u*(3.-2.*u)
   else:
    for n,p in enumerate(ps[-1]):
     u=min(1.,n/(len(ps[-1])-2))
     p[2]+=(h-.80)*u*u*(3.-2.*u)
   items[k],info[k]=m.conductor(ps,.81 if rf else .42)
  changed=tops|wires|raised|{'Pack','PCB','PSARear1','PSARear-1','USB-PCB'}
  overlap=interference({k:(v,None) for k,v in items.items()},changed)
  print('check',t,h,'interference',overlap,flush=True)
  gaps={}
  for k,q in [('Pack','BZ1'),('Pack','D1'),('Pack','J6'),('USB-PCB','Shell'),('USB-C','Cap'),('USB-C','Shell'),('Radio24','U1'),('GNSS','PCB'),('LTE','PCB'),('RF4','Cap'),('RF4','U1'),('PCB','Shell'),('PCB','Cap'),('RF5','U1'),('In5','USB-C'),('InG','USB-C')]:
   gaps[k+'/'+q]=round(items[k].distance(items[q]),5)
  report=dict(main_t=t,usb_t=h,expansion_all_sides=.20,pack_t=m.pack_limit,psa=round(1.07-t,4),interference_mm3=overlap,gaps_mm=gaps,bend_Rmin_mm={k:v['Rmin_mm'] for k,v in info.items()})
  print(report,flush=True)
  results.append(report)
  (A6/'validation/mini-stack.json').write_text(json.dumps(results,indent=2)+'\n')
if __name__=='__main__':main()
