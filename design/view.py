"""STEP 二次回读，核对装配后生成本地 WebGL 预览，单位 mm。"""
from pathlib import Path
import base64,gzip,json,csv,hashlib,sys
import numpy as np
D=Path(__file__).resolve().parents[1]
C=D/'case'
cfg=json.loads((C/'fit.json').read_text())

parts=list(csv.DictReader(open(D/'hardware/CPL.csv',encoding='utf-8-sig')))
directory=D/'design'
def rebuild():
    import cadquery as cq
    allmeshes={};version={};buf=bytearray();checks={}
    for tag in ['Moon','Belt12','Dock']:
        origin=np.array([0.,0.,45.])
        scene=cq.Assembly.load(str(C/(tag+'-fit.step')))
        n=0
        if tag=='Moon':
            a=-cfg['theta'][0]
            for p in parts:
                body=scene.objects[p['Designator']].obj
                ref=body.rotate((0.,0.,0.),(0.,1.,0.),a).rotate((0.,0.,0.),(0.,0.,1.),90).translate((15.5,13.,-43.36))
                v=ref.BoundingBox()
                assert abs((v.xmin+v.xmax)/2-float(p['Mid X'][:-2]))<.001
                assert abs((v.ymin+v.ymax)/2-float(p['Mid Y'][:-2]))<.001
                assert abs(v.zmin-.80)<1e-4 if p['Layer']=='Top' else abs(v.zmax)<1e-4
                n+=1
        objects=version[tag]={}
        for k,obj in scene.objects.items():
            m=obj.obj
            if not m:continue
            assert m.isValid() and m.Volume()>0 and len(m.Solids())==1,(tag,k)
            actual='Grip12' if k=='Grip' and tag=='Belt12' else k
            if actual in cfg['meshes']:
                assert abs(m.Volume()/1000-cfg['meshes'][actual]['volume_cm3'])<.0001
            if actual=='Tray':
                assert abs(m.Volume()/1000-json.loads((C/'dock.json').read_text())['mesh']['volume_cm3'])<.0001
            vv,ff=m.tessellate(.022,.20)
            t=(np.asarray([v.toTuple() for v in vv])-origin)[np.asarray(ff)]
            assert np.max(abs(t))*500<32760
            norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
            norm/=np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-10)
            data=np.concatenate([t*500,np.repeat(norm[:,None,:],3,axis=1)*16000],axis=2).round().astype('<i2').tobytes()
            tint=obj.color.toTuple()[:3]
            key=hashlib.sha256(data+bytes([int(255*q) for q in tint])).hexdigest()[:16]
            if key not in allmeshes:
                allmeshes[key]=[tint,len(buf),len(data)]
                buf.extend(data)
            objects[k]=key
        checks[tag]=dict(valid_solids=len(objects),CPL_centres=n)
        print(tag,len(objects),'solids',n,'placements',flush=True)
        assert len(objects)=={'Moon':74,'Belt12':2,'Dock':8}[tag]
        del scene
    (D/'validation'/'step.json').write_text(json.dumps(checks,indent=2))
    return {'index':allmeshes,'models':version,'bin':base64.b64encode(gzip.compress(buf,compresslevel=5,mtime=0)).decode()}
def publish(data):
    sizes=json.loads((directory/'size.json').read_text())
    side=json.loads((directory/'outline.json').read_text())
    page=(directory/'view.tpl').read_text().replace('MESH_DATA',json.dumps(data,separators=(',',':'))).replace('SIZE_DATA',json.dumps(sizes,ensure_ascii=False)).replace('CURVE_DATA',json.dumps({n:rows[0] for n,rows in side.items()},separators=(',',':')))
    (C/'Preview.html').write_text(page)
    print('PASS viewer',len(page))
if __name__=='__main__':
    if '--cache' in sys.argv:
        temp=Path(sys.argv[sys.argv.index('--cache')+1])
        if not temp.exists():temp.write_text(json.dumps(rebuild()))
        data=json.loads(temp.read_text())
    else:data=rebuild()
    if '--prepare' not in sys.argv:publish(data)


