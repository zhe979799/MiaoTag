"""从单板 Gerber 做局部直流电阻近似。单位 mΩ 与 mm，输入输出端取焊盘中心等势圆。
只取近端的一部分地铜作回路。假设孔壁等势环、平面无温差，无键合和焊点电阻。
"""
from test_board import layer,pix,pads,S,pth,root,names,ndimage,np
from pathlib import Path
from scipy import sparse
from scipy.sparse.linalg import spsolve
import sys,csv,math,json
base=Path(__file__).resolve().parents[1]
rho=.01724
external=.035
internal=.0152
barrel=.018
def nodes(net):
    return {i:v for i,v in enumerate(pth) if names[root(('via',i))]==net}
def pos(tag):
    k,i=tag.split('.')
    n,x,y,side=pads[k,i]
    return (x,y)
def sheet(img,box,contacts,step):
    # 先按平均占铜率降采样，再取四向邻接。圆端点处保留真实网名。
    x0,y0,x1,y1=box
    rx,cx=pix(x0,y1)
    ry,cy=pix(x1,y0)
    area=img[rx:ry,cx:cy]
    h,w=area.shape
    h-=h%step
    w-=w%step
    if step>1:area=area[:h,:w].reshape(h//step,step,w//step,step).mean(axis=(1,3))>.50
    region,n=ndimage.label(area)
    iu=np.zeros_like(area)
    keys={}
    for k,(x,y,r) in contacts.items():
        x,y=((x-x0)*S/step-.5,(y1-y)*S/step-.5)
        node=region[round(y),round(x)]
        assert node,(k,box,step)
        iu|=region==node
        rr,cc=np.ogrid[:region.shape[0],:region.shape[1]]
        disk=(rr-y)**2+(cc-x)**2<=(r*S/step)**2
        assert np.all(area[disk]) and disk.any(),(k,r,step)
        keys[k]=disk
    return iu,keys
def grid(active,elect,idx,n,thick):
    g=np.full(active.shape,-1,dtype=np.int32)
    for key,region in elect.items():
        assert np.all(g[region]<0)
        g[region]=idx[key]
    vacant=active&(g==-1)
    count=np.count_nonzero(vacant)
    g[vacant]=np.arange(n,n+count)
    group=[]
    for left,right in [(g[1:],g[:-1]),(g[:,1:],g[:,:-1])]:
        used=(left>=0)&(right>=0)&(left!=right)
        group.append((left[used],right[used],np.full(np.count_nonzero(used),thick/rho)))
    return group,n+count
def reduce(edges,n,nt):
    """0 号作公共端，其余端逐个注入 1 A，返回端口阻抗矩阵和各节点响应。"""
    l,r,conduct=[np.concatenate(col) for col in zip(*edges)]
    A=sparse.coo_matrix((conduct,(l,r)),(n,n)).tocsr()
    A=A+A.T
    A=sparse.diags(np.asarray(A.sum(axis=1)).ravel())-A
    assert sparse.csgraph.connected_components(A,return_labels=False)==1
    b=np.zeros((n,nt))
    b[0]=-1
    b[1:nt+1]=np.eye(nt)
    e=np.zeros_like(b)
    e[1:]=spsolve(A.tocsr()[1:,1:],b[1:],permc_spec='MMD_AT_PLUS_A').reshape(n-1,nt)
    assert np.max(abs(A@e-b))<1e-8
    z=e[1:nt+1]
    assert np.allclose(z,z.T,atol=1e-9) and np.min(np.linalg.eigvalsh(z))>0
    losses=np.sum((e[r]-e[l])**2*conduct[:,None],axis=0)
    assert np.allclose(losses,z.diagonal(),atol=1e-7)
    return z,e
def network(all_layers,regions,vias,step,ports):
    idx={name:i for i,name in enumerate(ports)}
    for a,b,r in vias:
        idx.setdefault(a,len(idx));idx.setdefault(b,len(idx))
    n=len(idx)
    edges=[]
    for which,box,contacts in regions:
        active,elect=sheet(all_layers[which],box,contacts,step)
        a,n=grid(active,elect,idx,n,internal if which=='G1' else external)
        edges+=a
    for a,b,r in vias:edges.append(([idx[a]],[idx[b]],[1/r]))
    z,e=reduce(edges,n,len(ports)-1)
    return z,np.array([(e[idx[a]]-e[idx[b]])/r for a,b,r in vias])
def parallel(z,q):
    i=np.linalg.solve(z+np.diag(q),np.ones(len(q)))
    rt=1/sum(i)
    return rt,i*rt
def analytic():
    # 端条间距 82 格、宽 23 格的整片铜。再算共用 2 mΩ 段与两条并联支路。
    rect=np.ones((23,83),bool)
    left=np.zeros_like(rect); left[:,0]=True
    edges,n=grid(rect,{'a':left,'b':left[:,::-1]},{'a':0,'b':1},2,external)
    actual=reduce(edges,n,1)[0][0,0]
    assert abs(actual-rho/external*82/23)<1e-9
    z=reduce([([0,3,3],[3,1,2],[1/2,1/3,1/4])],4,2)[0]
    r,i=parallel(z,(7,16))
    assert abs(r-(2+20/3))<1.e-10 and np.allclose(i,[2/3,1/3])
def clean(x):
    return np.array(x).round(5).tolist()
def port(net,x,y):
    ids=[i for i,(u,v,d) in nodes(net).items() if math.hypot(x-u,y-v)<.005]
    assert len(ids)==1,(net,x,y,ids)
    return ids[0]
def calc(ger,step):
    # 从真实钻孔定位端口。EDA 重新编号不影响对应关系。
    source=port('GND',5.20,23.28)
    left=port('GND',1.54,12.82)
    right=port('GND',6.11,12.59)
    v1=port('VBAT',3.30,15.46)
    v2=port('VBAT',6.20,15.39)
    def term(tag,r=.21):return (*pos(tag),r)
    def via(i):return (*pth[i][:2],.15)
    def R(l=.80):return l*rho/(math.pi*.30*barrel)
    ports=['J','Q1','Q2']
    bat,_=network(ger,[('GBL',(1,14,12,26),{'J':term('J1.1',.38),
        'Q1':term('Q1.2'),'Q2':term('Q2.2')})],[],step,ports)
    # 地回路取 J1.2 → 近端过孔 → L2 → 两孔 → U1.9。各端的过孔位置先核对网名。
    gnd,rat=network(ger,[
        ('GBL',(3,20,10,26),{'J':term('J1.2',.38),'B':via(source)}),
        ('G1',(0,10,11,26),{'A':via(source),'P':via(right),'Q':via(left)}),
        ('GTL',(0,11,10,17),{'T1':via(right),'T2':via(left),'U':term('U1.9')})],
        [('B','A',R(.674)),('P','T1',R(.126)),('Q','T2',R(.126))],step,['J','U'])
    rat=abs(rat[:,0])
    assert abs(rat[0]-1)<1.e-6 and abs(sum(rat[1:])-1.)<1.e-6
    results={}
    out=dict(resolution_um=1000/S*step,bat_Z=clean(bat),gnd_near=clean(gnd[0,0]),
        ground_ratio=clean(rat),supply=results)
    for pin in ['7','8']:
        vbat,div=network(ger,[
            ('GBL',(1,12,11,19),{'Q1':term('Q1.3'),'Q2':term('Q2.3'),'B1':via(v1),'B2':via(v2)}),
            ('GTL',(1,11,9,19),{'U':term('U1.'+pin),'T1':via(v1),'T2':via(v2)})],
            [('B1','T1',R()),('B2','T2',R())],step,['U','Q1','Q2'])
        net=bat+vbat
        cases=[]
        for q in [(45,45),(30,30),(30,45),(45,30),(60,60)]:
            r,i=parallel(net,q)
            ratio=abs(div@i)
            total=r+gnd[0,0]
            copper=total-i@(i*q)
            assert abs(sum(ratio)-1)<1.e-5
            assert np.min(i)>.32 and np.max(i)<.68
            assert abs(copper-(i@net@i+gnd[0,0]))<1.e-7
            cases.append(dict(q_mOhm=list(q),q_current_at_2A=clean(2*i),vbat_via_ratio=clean(ratio),
                copper_mOhm=clean(copper),total_mOhm=clean(total)))
        results[pin]=dict(vbat_Z=clean(vbat),cases=cases)
    out['board_mOhm']=max(r['cases'][0]['total_mOhm'] for r in results.values())
    print(out['resolution_um'],'µm',out['board_mOhm'],'mΩ',results['8']['cases'][0],flush=True)
    return out
if __name__=='__main__':
    analytic()
    assert len(nodes('VBAT'))==2 and len(nodes('GND'))==59
    ger={k:layer(k) for k in ['GBL','GTL','G1']}
    report=[calc(ger,i) for i in [3,2,1]]
    assert abs(report[2]['board_mOhm']/report[1]['board_mOhm']-1)<.03
    wire=list(csv.DictReader((base/'case'/'Harness.csv').open(encoding='utf-8-sig')))
    total=sum(float(row['中心线 mm 非裁切长']) for row in wire if row['导线'] in ('Lead1','Lead2'))
    assert abs(total-50.95)<.002
    board=report[-1]['board_mOhm']
    assert 28<board<34
    data=dict(rho_20C=rho,external_mm=external,internal_mm=internal,barrel_mm=barrel,samples=report,
        leads_mm=round(total,4),limit_2A_mOhm_3v65=175,pack_max_mOhm=round(175-board,3),
        pack_with_50mV_reserve_mOhm=round(150-board,3),pack_target_mOhm=100,
        vbat_mV_at_target=round(3650-2*(100+board),3),sensitivity=[])
    for mm2 in [.05,.08,.10,.13]:
        resistance=rho*total/mm2
        data['sensitivity'].append({'wire_mm2':mm2,'wire_pair_mOhm':round(resistance,3),
            'rest_of_pack_with_65mOhm_cell_to_target':round(100-resistance-65,3)})
    print('2 A 3.65 V pack <= 100 mOhm, est. VBAT',data['vbat_mV_at_target'],'mV')
    path=base/'design'/'Voltage.json'
    if '--save' in sys.argv:path.write_text(json.dumps(data,indent=2)+'\n')
    else:assert data==json.loads(path.read_text())
    print('PASS sheet and parallel analytic controls, 3 grid resolutions and 2 ports from actual Gerbers')

