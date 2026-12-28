"""用 A7 设计实体复算碰撞、线束、插入轨迹、佩戴限界与板间投影。"""
from make import *
from math import atan2
import warnings
def check_sweeps(m):
 sample={}
 cables={'Plug','PlugLiner','PlugMetal','Cable','Strain'}
 fixed={'Base','Lid','Belt'}
 inside=m.keys()-fixed-cables
 def sweep(name,obj,against,points,axis):
  checks=[]
  for val in points:
   tr=tuple(v*val for v in axis)
   pairs={}
   for x in obj:
    s=m[x][0].translate(tr)
    for y in against:
     v=hit(s,m[y][0])
     if v:pairs[x+'/'+y]=v
   if pairs:print(name,val,pairs,flush=True)
   checks.append(dict(offset_mm=val,conflicts_mm3=pairs))
  sample[name]=checks
  print('motion',name,len(points),flush=True)
 sweep('USB',cables,{'J201','Tongue','Base','Lid','Power'},[round(i*.25,2) for i in range(26,-1,-1)],(0,-1,0))
 sweep('Insert',inside,['Base'],[13.,10.4,8.,7.1,6.3,5.4,4.5,3.8,3.,2.4,1.8,1.2,.75,.4,.2,.08,0.],(0,0,1))
 sweep('Close',['Lid'],inside|{'Base'},[9.,6.,4.,2.5,1.5,1.,.7,.40,.22,.10,.05,0.],(0,0,1))
 assert not any(t['conflicts_mm3'] for seq in sample.values() for t in seq)
 return sample
def curve_check(a):
 baseplate=a['Base'][0];lid=a['Lid'][0]
 fit={}
 for inner in [200,220,240,260,280]:
  k=[]
  for w,t in [(10.,1.),(12.,1.),(12.,1.1),(12.,1.2),(12.,1.35)]:
   band=belt(w,t,.11,inner)
   k.append([w,t,round(hit(band,baseplate),5),round(baseplate.distance(band),5)])
  r=inner/(2*pi);zc=base-.11-r-1.
  assert all(v[2]==0 for v in k[:2])
  rays=[]
  for h in [baseplate,lid]:
   verts=np.asarray([v.toTuple() for v in h.tessellate(.003,.055)[0]])
   rays.append(float(np.max(np.hypot(verts[:,0]-cx,verts[:,2]-zc))-r))
  fit[inner]=dict(arc_sample_mm=k,protrusion_over_inner_radius_for_1mm_tape=round(max(rays),3))
  print('band',inner,k[:3],fit[inner]['protrusion_over_inner_radius_for_1mm_tape'],flush=True)
 return fit
def clearances(a):
 def gap(k,n):return round(a[k][0].distance(a[n][0]),5)
 pairs=[('J201','Lid'),('J201','Base'),('J201','Plug'),('Plug','Base'),('Plug','Lid'),('PlugMetal','J201'),('PlugLiner','Tongue'),('U1','Base'),('Power','Base'),('Power','Frame'),('Power','Core'),('GNSS','Lid'),('GNSS','J201'),('LTE','Pack'),('Radio24','Pack'),('LTE','Radio24'),('Guard','BZ1'),('Guard','J6'),('Pack','Frame'),('Pack','Lid'),('Pack','Power'),('Base','Lid'),('Post1','U1'),('Post1','J6'),('C3','Q2'),('C7','C2'),('C4','U2'),('C4','C2')]
 return {k+'-'+n:gap(k,n) for k,n in pairs}
def minimum(a):
 results={}
 for b in (C,P):
  for lr in ('Top','Bottom'):
   group=[r['Designator']for r in csvdata(b,'CPL.csv') if r['Layer']==lr]
   idx=[(round(a[i][0].distance(a[j][0]),4),i,j) for i,j in combinations(group,2)]
   results[b+'_'+lr]=sorted(idx)[:6]
   if 'U1' in group:results['U1_SMT']=sorted(i for i in idx if 'U1' in i)[:6]
  if b==C:assert results['U1_SMT'][0][0]>=3.0,results
 return results
def run():
 a=model(limit,True,12)
 assert all(s.isValid() and len(s.Solids())==1 for s,_ in a.values())
 hits=interference(a)
 print('expanded',len(a),hits,flush=True)
 assert not hits
 g=clearances(a)
 gg=check_leads(a,{k:a[k] for k in strands()},False)
 print('gaps',g,flush=True)
 shape=dict(outer_shell_mm=size(envelope()),with_bridges_mm=[round(R-L,4),round(B-F,4),round(top-foot,4)],plug_overhang=round(F-face,4),nominal_pouch_mm=[cell_x,cell_y,cell_nom],expanded_mm=limit,pcb_mm=pcb,board_gap_mm=power-pcb,expanded_solids=len(a),nominal_solids=len(a),collisions=hits,assembly_clearances_at_limit=g,wire_gaps_mm=gg)
 emit(VALID/'Envelope.json',shape)
 shape['band_fit']=curve_check(a)
 shape['same_side_gap_mm']=minimum(a)
 emit(VALID/'Envelope.json',shape)
 motions=check_sweeps(a)
 emit(VALID/'Motion.json',motions)
if __name__=='__main__':run()
