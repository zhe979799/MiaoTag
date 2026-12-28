"""无电实心试装体块，保留真实接触面与扣柱。不留孔和内部电池空间。"""
from model import *
def release():
    logo=[art.cut(ring(R-engraving)) for art in motif(R)]
    dummy=raw().fuse(*(catch(*p) for p in lugs)).cut(*logo).clean()
    for n in [10,12]:
        assert not interference({'Trial':(dummy,None),'Grip':(keep(n),None),'Belt':(band(n),None)})
    output=publish_stl('Trial',dummy)
    export_scene('Belt12',{'Grip':(keep(12),'#62a095'),'Belt':(band(12),'#5c938a')})
    dump('trial.json',output)
if __name__=='__main__':release()
