"""复核 EDA 导出的钻孔、开窗和板边像素距离。阈值仅用于本版回归，不是板厂工艺能力或保证值。"""
from test_board import layer,ndimage,np,W,L,S,pix,pth,npth,D,json
import sys
out={}
for k in ['GTS','GBS','GTP','GBP','GTL','G1','G2','GBL']:
    val=layer(k)
    dist=ndimage.distance_transform_edt(~val)/S
    data=out[k]={}
    if k[-1] in 'SP':
        gaps=sorted((round(float(dist[pix(x,y)]-d/2),3),x,y) for x,y,d in pth)
        data['via_mm']=gaps[0][0]
    data['NPTH_mm']=round(min(float(dist[pix(x,y)]-d/2) for x,y,d in npth),3)
    r,c=np.nonzero(val)
    x=np.minimum((c+.5)/S,W-(c+.5)/S)
    y=np.minimum((r+.5)/S,L-(r+.5)/S)
    m=1.75-np.hypot(np.minimum(0,x-1.75),np.minimum(0,y-1.75))
    data['edge_mm']=round(float(np.min(m)),4)
    print(k,data)
for k,v in out.items():
    if k[-1] in 'SP':
        assert v['via_mm']>(.12 if k[-1]=='S' else .17),k
    else:
        assert v['NPTH_mm']>.17 and v['edge_mm']>.25,k
if '--save' in sys.argv:(D/'margins.json').write_text(json.dumps(out,indent=2))
print('PASS image distances at 20 µm sampling')

