"""从两板 CAM 计算电池至 Air8000A 的 20 °C 局部直流电阻。长度 mm，阻值 mΩ。
焊盘等势圆，取近端局部回流。过孔以等势盘连接孔壁。接点、瞬态、温度和电芯内阻另计。
"""
from pathlib import Path
import io, csv, json, zipfile, math, sys
from PIL import Image
from scipy import ndimage,sparse
from scipy.sparse.linalg import spsolve
import numpy as np
import gerbonara as gb
import cairosvg
base=Path(__file__).resolve().parents[1]
S=50
rho=.01724
external=.035
internal=.0152
barrel=.018
def load(name):
    global H
    folder=base/'hardware'/name
    info=json.loads((base/'validation'/name/'CAM.json').read_text())
    W,H=info['width_mm'],info['height_mm']
    pads={p['Designator']+'.'+p['Pin']:tuple(float(p[n+' (mm)']) for n in 'XY') for p in csv.DictReader((folder/'Pads.csv').open(encoding='utf-8-sig'))}
    out={}
    with zipfile.ZipFile(folder/f'Gerber-A7-{name}-CAM.zip') as z:
        for f in (['GTL','GBL','G1'] if name=='Core' else ['GTL','GBL']):
            img=gb.GerberFile.from_string(z.read(next(n for n in z.namelist() if n.endswith('.'+f))).decode())
            v=img.to_svg(force_bounds=((0,0),(W,H)),fg='white',bg='black')
            rgba=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=str(v).encode(),output_width=round(W*S),output_height=round(H*S))))
            out[f]=np.asarray(rgba.convert('L'))>127
    return info,pads,out
def pix(x,y):return round((H-y)*S),round(x*S)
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
def solve(data,step):
    def term(n,r=.21):return (*pads[n],r)
    def hole(x,y):
        assert [x,y,.3] in info['plated_round']
        return x,y,.15
    def R(l=.80):return l*rho/(math.pi*.30*barrel)
    global H
    info,pads,ger=data['Power']; H=info['height_mm']
    bat,_=network(ger,[('GBL',(1,3,12,12.6),{'J':term('J1.1',.38),'Q1':term('Q1.2'),'Q2':term('Q2.2')})],[],step,['J','Q1','Q2'])
    out,_=network(ger,[('GBL',(0,2,10,12.6),{'P':term('J8.1',.38),'Q1':term('Q1.3'),'Q2':term('Q2.3')})],[],step,['P','Q1','Q2'])
    # 只计 GND 的局部回流。两处过孔通向电源板顶面，两个铜面在 J8.2 汇合。
    v1,v2=hole(6.26,8.43),hole(7.51,8.32)
    pground,_=network(ger,[
        ('GBL',(0,6,11,12.6),{'J':term('J1.2',.38),'R':term('J8.2',.38),'a':v1,'b':v2}),
        ('GTL',(0,6,11,12.6),{'R':term('J8.2',.38),'A':v1,'B':v2})],
        [('a','A',R()),('b','B',R())],step,['R','J'])
    info,pads,ger=data['Core'];H=info['height_mm']
    left,right=hole(1.54,12.82),hole(6.11,12.59)
    gnd,_=network(ger,[
        ('G1',(0,10,10,20),{'J':term('J7.2',.38),'A':left,'B':right}),
        ('GTL',(0,11,10,17),{'a':left,'b':right,'U':term('U1.9')})],
        [('A','a',R(.126)),('B','b',R(.126))],step,['J','U'])
    post=rho*6.40/(math.pi*.20**2)
    summary=dict(grid_um=20*step,bat_Z=clean(bat),out_Z=clean(out),power_gnd=clean(pground[0,0]),core_gnd=clean(gnd[0,0]),one_post=clean(post),supply={})
    for i in ['7','8']:
        v=hole(6.2,15.39)
        u,_=network(ger,[
            ('GBL',(0,12,11,20),{'C':term('J7.1',.38),'A':v}),
            ('GTL',(0,12,11,20),{'C':term('J7.1',.38),'a':v,'U':term('U1.'+i)})],
            [('A','a',R())],step,['C','U'])
        z=bat+out
        common=u[0,0]+pground[0,0]+gnd[0,0]+2*post
        cases=[]
        for q in [(45,45),(30,30),(45,30),(30,45),(60,60)]:
            r,share=parallel(z,q)
            total=r+common
            assert abs(share.sum()-1)<1e-8 and min(share)>.25
            assert abs(total-share@(z@share+q*share)-common)<1e-8
            cases.append(dict(q_mOhm=list(q),q_A_at_2A=clean(2*share),total_mOhm=clean(total)))
        summary['supply'][i]=dict(core_positive=clean(u[0,0]),common_mOhm=clean(common),cases=cases)
    summary['board_mOhm']=max(x['cases'][0]['total_mOhm'] for x in summary['supply'].values())
    print(step,summary['board_mOhm'],summary['supply']['8']['cases'][0],flush=True)
    return summary
def run():
    analytic()
    z={n:load(n) for n in ['Core','Power']}
    r=[solve(z,k) for k in (3,2,1)]
    cost=r[-1]['board_mOhm']
    assert max(abs(sample['board_mOhm']-cost) for sample in r)<2
    leads=sum(float(p['中心线长 mm']) for p in csv.DictReader((base/'case'/'Harness.csv').open(encoding='utf-8-sig')) if p['线束'] in ['Lead1','Lead2'])
    data=dict(rho_20C=rho,external_mm=external,internal_mm=internal,barrel_mm=barrel,post_diameter=.40,post_length=6.40,
        samples=r,leads_pair_mm=round(leads,4),pack_target_mOhm=100,
        pack_max_with_50mV_headroom=round(150-cost,4),predicted_mV=round(3650-2*(100+cost),3),
        contact_resistance_budget_mOhm=round(150-cost-100,4))
    dest=base/'design/Voltage.json'
    if '--save' in sys.argv:dest.write_text(json.dumps(data,indent=2)+'\n')
    else:assert data==json.loads(dest.read_text())
    print('PASS two boards, two copper links, 3 grid resolutions, U1.7 and U1.8, discrete network controls',data['predicted_mV'],'mV')
if __name__=='__main__':run()
