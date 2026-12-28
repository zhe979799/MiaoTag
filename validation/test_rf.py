"""估计 RF 走线下方的连续回流面。名义线宽用于均匀截面计算，不能替代厂方叠层与实测。"""
from test_board import layer,pix,pads,S,pth,npth,root,names,ndimage,np
from pathlib import Path
import json,math,sys
from scipy import sparse
from scipy.sparse.linalg import spsolve
P=Path(__file__).resolve().parents[1]
rf={'RF_GNSS','GNSS','RF_BLE','BLE','RF_LTE','LTE'}
def geometry():
    tracks=[]
    for l in (P/'EDA/MiaoTag-A5/pcb/MiaoTag_A5.epcb2').read_text().splitlines():
        if not l.startswith('{"type":"LINE"'):continue
        b=json.loads(l.split('||')[1][:-1])
        if b.get('netName') not in rf:continue
        assert b['layerId']==1 and abs(b['width']*.0254-.155)<.0001,b
        a=np.array([b[k] for k in ('startX','startY','endX','endY')])*.0254
        tracks.append((b['netName'],a[:2],a[2:]))
    assert set(x[0] for x in tracks)==rf
    def ground(side):
        lab,n=ndimage.label(layer(side),structure=np.ones((3,3)))
        ids=[i for i in range(1,n+1) if names.get(root((side,i)))=='GND']
        planes=np.isin(lab,ids)
        for x,y,d in pth+npth:
            i,j=pix(x,y)
            r=round(d*S/2)+2
            u,v=np.ogrid[-r:r+1,-r:r+1]
            planes[i-r:i+r+1,j-r:j+r+1]&=np.hypot(u,v)>d*S/2+.5
        return planes,lab
    gnd,inner=ground('G1')
    top,outer=ground('GTL')
    margin=ndimage.distance_transform_edt(np.pad(gnd,1))[1:-1,1:-1]/S
    near=ndimage.distance_transform_edt(~top)/S
    details=[]
    for net,start,end in tracks:
        length=np.linalg.norm(end-start)
        loc=np.linspace(start,end,int(np.ceil(length/.01))+1)
        i,j=np.array([pix(x,y) for x,y in loc]).T
        labels=set(names.get(root(('GTL',s))) for s in np.unique(outer[i,j]))
        assert labels=={net},(net,labels)
        k=margin[i,j].argmin()
        info=dict(net=net,start=start.round(4).tolist(),end=end.round(4).tolist(),length_mm=round(float(length),4),
                  min_g1_center_mm=round(float(margin[i[k],j[k]]),4),at=loc[k].round(4).tolist(),
                  top_gnd_centre_mm=[round(float(v),4) for v in [near[i,j].min(),near[i,j].max()]])
        details.append(info)
    for r in sorted(rf):
        chosen=[s for s in details if s['net']==r]
        print(r,len(chosen),min(chosen,key=lambda a:a['min_g1_center_mm']),flush=True)
    return details

# 均匀截面模型。长度按 h 归一，边界远处绝缘，地面和对称的顶层地均为零电位。
def axis(cuts,step):
    out=[cuts[0]]
    for a,b in zip(cuts,cuts[1:]):
        if b<=a:continue
        # 双侧逐渐加密。薄阻焊、上下表面与同层地均在网格线上。
        n=max(2,math.ceil(math.log1p(.115*(b-a)/step)/math.log(1.115)))
        t=np.geomspace(1,1.115**n,n+1)-1
        t=t*(b-a)/t[-1]/2
        out.extend(a+t[1:]);out.extend((b-t[::-1])[1:])
    return np.array(out)
def micro(w=.155,t=.035,h=.0994,er=4.4,mask=.010,gap=None,step=.018,far=24.,em=3.5,coat=None,etch=0):
    a=w/h/2
    b=t/h
    d=mask/h
    e=d if coat is None else coat/h
    g=far+1 if gap is None else a+gap/h
    assert g>a+2*d
    x=axis(sorted(set([0,a,a+e]+([g-e,g] if gap is not None else [])+[far])),step)
    y=axis(sorted(set([-1,0,d,b,b+e,far])),step)
    dx,dy=np.diff(x)[None,:],np.diff(y)[:,None]
    u=(x[1:]+x[:-1])[None,:]/2
    v=(y[1:]+y[:-1])[:,None]/2
    cover=(v<d)|((v<b+e)&((u<a+e)|(u>g-e)))
    eps=np.where(v<0,er,np.where(cover,em,1))
    X,Y=np.meshgrid(x,y)
    metal=(Y>=-1e-10)&(Y<=b+1e-10)
    one=metal&(X<=a+1e-10)
    zero=(Y==-1)|(metal&(X>=g-1e-10))
    unk=~(one|zero)
    ids=np.arange(X.size).reshape(X.shape)
    # 每个矩形剖分成两个直角三角形的能量之和，界面两侧的切向导纳相加。
    # 在介质上方将网格线贴合梯形铜面。蚀刻后的顶宽按底宽减 etch 算。
    if etch:
        assert 0<etch<w and t>0
        delta=etch/h/2
        lifts=[0,-delta,-delta] if e else [0,-delta]
        knots=[0,a,a+e] if e else [0,a]
        if gap is not None:
            knots.extend([g-e,g] if e else [g])
            lifts.extend([delta,delta] if e else [delta])
        knots.append(far)
        lifts.append(0)
        X=X+np.interp(X,knots,lifts)*np.clip(Y/b,0,1)
    # 线性三角元的棱边权重为对角余切的一半，两侧材料分别计入。
    corners=[ids[:-1,:-1],ids[:-1,1:],ids[1:,1:],ids[1:,:-1]]
    triangles=np.array([[corners[i] for i in tri] for tri in ((0,1,2),(0,2,3))])
    ii,jj,kk=[np.roll(triangles,-s,axis=1) for s in range(3)]
    xg,yg=X.ravel(),Y.ravel()
    ux,uy=xg[ii]-xg[kk],yg[ii]-yg[kk]
    vx,vy=xg[jj]-xg[kk],yg[jj]-yg[kk]
    area=ux*vy-uy*vx
    assert area.min()>0
    weights=(ux*vx+uy*vy)/area/2.
    i,j=ii.ravel(),jj.ravel()
    def C(e):
        k=(e*weights).ravel()
        K=sparse.coo_matrix((k,(i,j)),shape=(X.size,X.size)).tocsr()
        K=K+K.T
        K=sparse.diags(np.asarray(K.sum(axis=1)).ravel())-K
        phi=one.ravel().astype(float)
        inner=unk.ravel()
        phi[inner]=spsolve(K[inner,:][:,inner],-(K@phi)[inner])
        assert phi.min()>-1e-8 and phi.max()<1+1e-8
        joule=float(k@((phi[i]-phi[j])**2))
        q=K@phi
        assert abs(joule-q[one.ravel()].sum())<1e-8 and abs(joule+q[zero.ravel()].sum())<1e-8
        return 2*8.8541878128e-12*joule
    c0,c=C(1),C(eps)
    return 1/(299792458*math.sqrt(c0*c)),c/c0
def analyze():
    sections=geometry()
    assert len(sections)==28
    assert min(s['min_g1_center_mm'] for s in sections)>.275
    # 与公开的独立截面算例对照，再将网格加密、远边界退远复算。
    ref=micro(w=3,t=0,h=1.6,mask=0,far=64,step=.008)
    print('thin reference',ref,flush=True)
    assert abs(ref[0]-50.604)<.32 and abs(ref[1]-3.32548)<.015
    scenarios={'nominal':{},'refine':dict(step=.009,far=48),'ground_0.24':dict(gap=.24),
        'ground_0.45':dict(gap=.45),'without_mask':dict(mask=0),'width170':dict(w=.170)}
    fab=dict(t=.04064,mask=.0254,coat=.01524,em=3.8,etch=.0254)
    scenarios.update({f'fab_{key}':dict(fab,**v) for key,v in {
        'default':{},'close':dict(gap=.24),'refine':dict(step=.009,far=48),
        'dk42':dict(er=4.2),'dk41':dict(er=4.1),'h85':dict(h=.085),'h115':dict(h=.115),
        'w140':dict(w=.14),'w160':dict(w=.160),'w170':dict(w=.170),'w170close':dict(w=.170,gap=.24),
        'combo_low':dict(h=.085,er=4.7,w=.170,gap=.24),'combo_high':dict(h=.115,er=4.1,w=.14)
    }.items()})
    runs={}
    for key,kw in scenarios.items():
        z,eff=micro(**kw)
        runs[key]=dict(variation=kw,ohm=round(z,3),eff=round(eff,4))
        print(key,runs[key],flush=True)
    assert abs(runs['nominal']['ohm']-runs['refine']['ohm'])<.2
    assert abs(runs['fab_default']['ohm']-runs['fab_refine']['ohm'])<.2
    assert 45<runs['nominal']['ohm']<55
    assert abs(runs['fab_default']['ohm']-50)<abs(runs['fab_w170']['ohm']-50)
    return {'defaults':dict(t=.035,w=.155,h=.0994,er=4.4,mask=.010,em=3.5),'reference_ohm':round(ref[0],3),'scenarios':runs,'sections':sections}
if __name__=='__main__':
    result=analyze()
    outfile=P/'hardware/RF.json'
    if '--save' in sys.argv:outfile.write_text(json.dumps(result,indent=2)+'\n')
    else:assert result==json.loads(outfile.read_text())
    print('PASS 28 RF segments, G1 return under centre lines, quasi-static cross sections and reference')
