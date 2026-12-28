"""用 Blender 在 240 mm 参考弧面上展示 Trial 和 10 mm 软托。"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
def render():
    sc.render.resolution_x,sc.render.resolution_y=1500,1260
    a=import_body(D/'Arc-stand.stl',porcelain,(-35.0609,-34.7023,0.))
    a.data.materials.append(ink)
    for p in a.data.polygons:
        if p.normal.z<-.999 and abs(p.center.z-.58)<.016:p.material_index=1
    a.rotation_euler.x=math.pi/2
    a.location=(0.,20.,240/(2*pi)-33.3914)
    import_body(D/'Trial.stl',sea,json.loads((D/'trial.json').read_text())['datum_mm'],False,52.562,True)
    import_body(D/'Grip.stl',teal,info['meshes']['Grip']['datum_mm'])
    # 局部短带仅用于表示装配方向，截短到刚好比机身宽。
    ang=math.asin(26./(240/(2*pi)+.75+.6))
    slices=140
    def xyz(i,y,r):return (r*sin(i),y,r*cos(i))
    rr=240/(2*pi)+.75
    vv=[xyz(-ang+(2*ang*i/slices),y,rr+u) for i in range(slices+1)
        for y,u in [(5,0),(-5,0),(-5,1.2),(5,1.2)]]
    ff=[(4*i+k,4*(i+1)+k,4*(i+1)+(k+1)%4,4*i+(k+1)%4) for i in range(slices) for k in range(4)]
    ff.extend([(0,1,2,3),tuple(range(slices*4+3,slices*4-1,-1))])
    ribbon=make('Short strap',vv,ff,fabric)
    for p in ribbon.data.polygons:p.use_smooth=False
    for e in [-5.,5.]:
        draw([[xyz(ang*(i/150-1),e,rr+.6) for i in range(301)]],.112,yarn,1)
    plane(-34.7023+240/(2*pi)-33.3914)
    setup_lights((0,0,10),1.72)
    camera((-77.,141.,96.),(0.,0.,10.),126.)
    save('Stand')
if __name__=='__main__':render()
