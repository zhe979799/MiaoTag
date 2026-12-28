"""重建打印件的装配姿态，核对径向突出、外包尺寸与重量预算，导出两向纸样轮廓。"""
import numpy as np, math, json,csv,io
from pathlib import Path
import shapely as sh
from shapely.geometry import Polygon,MultiPolygon,MultiLineString,LineString
D=Path(__file__).resolve().parent
R=D.parent
A=R/'case'
N=240/(2*math.pi)
cfg=json.loads((A/'fit.json').read_text())
stock={'Moon':(A,cfg['meshes'],('Shell','Cap','Grip'),cfg['axis'])}
def tri(path):
    data=np.memmap(path,dtype=np.dtype([('n','<f4',3),('p','<f4',(3,3)),('flags','<u2')]),mode='r',offset=84)
    return data['p'].astype('float64')
def model(name):
    base,desc,keys,org=stock[name]
    for k in keys:
        item=desc[k]
        xyz=tri(base/(k+'.stl'))+np.asarray(item['datum_mm'])
        if item['inverse_X']:xyz *= [1,-1,-1]
        xyz-=org
        yield k,xyz,item['volume_cm3']
def silhouette(t,axes):
    q=t[:,:,axes].round(5)
    d=q[:,1:]-q[:,:1]
    mask=d[:,0,0]*d[:,1,1]>d[:,1,0]*d[:,0,1]
    q=q[mask]
    # A partial silhouette can have the correct bounding box. Compute the union
    # of projected front faces instead, then certify coverage on all source faces.
    groups=[]
    for i in range(0,len(q),6500):
        groups.append(sh.union_all(sh.polygons(q[i:i+6500]),grid_size=.001))
    geom=sh.union_all(groups,grid_size=.001).buffer(.004).buffer(-.004).simplify(.012)
    polys=[geom] if isinstance(geom,Polygon) else [p for p in geom.geoms if p.area>.004]
    result=[np.asarray(p.exterior.coords).round(3).tolist() for p in polys]
    pts=np.concatenate(result)
    cover=sh.union_all([Polygon(path) for path in result]).buffer(.033)
    sh.prepare(cover)
    centre=q.mean(axis=1)
    assert sh.contains_xy(cover,centre[:,0],centre[:,1]).all()
    assert np.max(abs(np.min(pts,axis=0)-np.min(t[:,:,axes],axis=(0,1))))<.065
    assert np.max(abs(np.max(pts,axis=0)-np.max(t[:,:,axes],axis=(0,1))))<.065
    return result
def release():
    copper=json.loads((D/'Board-area.json').read_text())
    import sys,zipfile
    sys.path.insert(0,str(R/'hardware'))
    import cam
    with zipfile.ZipFile(cam.raw) as z:
        pth=cam.drill(z.read(cam.plated))
        unplated=cam.drill(z.read(cam.nonplated))
    area=31*26-(4-math.pi)*1.75**2-sum(math.pi*(diam/2)**2 for _,_,diam in pth+unplated)
    fr4=(.80-.035*2-.0152*2)*area*1.85/1000
    cu=((copper['GTL']+copper['GBL'])*.035+(copper['G1']+copper['G2'])*.0152+
        sum(math.pi*diam*.018*.8 for _,_,diam in pth))*8.96/1000
    result={'Mini':{},'Air':{},'Moon4':{}}
    for name,k in [('Mini','Mini'),('Air','Air'),('Moon4','Moon')]:
        result[name]=json.loads((D/'Baseline.json').read_text())[k]
    masses={'PCB 基材':fr4,'PCB 铜':cu,'模组':2.,'其余贴片与焊料':1.46,'电池含保护与三线':5.4,
        '卫星天线含馈线':2.,'4G 与 2.4 GHz 含馈线':.9,'SIM、绝缘和固定':.77}
    outline={};points=[]
    for k,t,vol in model('Moon'):
        print(k,len(t),vol,flush=True)
        masses[{'Cap':'上盖','Shell':'底壳','Grip':'10 mm 软托'}[k]]=vol*(1.12 if k=='Grip' else 1.01)
        outline[k]=[silhouette(t,[0,2]),silhouette(t,[0,1])]
        points.append(t.reshape(-1,3))
    pt=np.vstack(points)
    ext=np.ptp(pt,axis=0)
    r=np.hypot(pt[:,0],pt[:,2])
    assert abs(r.min()-N)<.022 and abs(r.max()-N-cfg['max_radial_mm'])<.02
    assert np.max(abs(ext-cfg['extents']))<.022
    trials=list(csv.DictReader((D/'Day.csv').open(encoding='utf-8-sig')))
    g=sum(masses.values())
    resin=g+(.14)*(cfg['meshes']['Cap']['volume_cm3']+cfg['meshes']['Shell']['volume_cm3'])
    result['Moon']={'g':round(g,3),'g_resin':round(resin,3),'pcb_g':round(cu+fr4,4),
        'g_parts':{k:round(v,5) for k,v in masses.items()},'size':ext.round(2).tolist(),
        'max':round(r.max()-N,3),'centre':round(pt[:,2].max()-N,3),
        'mAh':215,'hours':float(trials[4]['A5_h']),'eco':float(trials[9]['A5_h'])}
    (D/'size.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    (D/'outline.json').write_text(json.dumps(outline,separators=(',',':')))
    print('PASS CAD and STL independent check',result['Moon'])
if __name__=='__main__':release()

