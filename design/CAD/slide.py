from moon import *
def perform(tag):
 doc=cq.Assembly.load(str(out/(tag+'-assembly.step')))
 raw={k:o.obj for k,o in doc.objects.items() if o.obj is not None}
 plug=cq.Assembly.load(str(out/(tag+'-cable.step')))
 block={k:o.obj for k,o in plug.objects.items() if o.obj is not None}
 removable={'Grip','Belt'}
 fixed={k:v for k,v in raw.items() if k not in removable}
 upper={'Cap'}|({'Radio24','LTE'} if tag=='MoonC' else set())
 lower={'Shell'}
 core=set(fixed)-upper-lower
 results={}
 for dist in [0.08,.18,.28,.42,.62,.91,1.29,1.80,2.35,3.,4.,5.,6.,8.,10.,13.]:
  clashes={}
  def check(group,others,vec):
   for key in group:
    mover=fixed[key].translate(vec)
    for k in others:
     overlap=hit(mover,fixed[k])
     if overlap:clashes[key+'/'+k]=overlap
  check(upper,lower|core,(0,0,dist))
  check(lower,core,(0,0,-dist))
  for key,k0 in block.items():
   mover=k0.translate((0,dist,0))
   for k,part in fixed.items():
    overlap=hit(mover,part)
    if overlap:clashes[key+'/'+k]=overlap
  print(tag,dist,clashes,flush=True)
  results[dist]=clashes
  (A6/'validation'/('motion-'+tag+'.json')).write_text(json.dumps(dict(upper=sorted(upper),lower=sorted(lower),core=sorted(core),cable=sorted(block),offset_intersection_mm3=results),indent=2)+'\n')
if __name__=='__main__':perform(sys.argv[1])
