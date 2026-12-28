"""故障场景使用与底层一致的分段秒计时和异常 GNSS 字段。"""
import os
from test_system import Board

def test_clock():
    model='A5'
    def boot():
        return Board(os.urandom(16).hex(),start=False)
    b=boot()
    f=b.fake
    f.epoch_s=999994
    f.advance(8500)
    assert f.count==1 and not f.gps,(model,'GNSS completion when counter carries',f.count,f.gps)
    assert b.unpack(f.post)['age']==0
    f.advance(200000)
    assert not f.wifi,(model,'end initial BLE')
    f.advance(710000)
    assert f.count==2 and not f.gps,(model,'new fix after carry')
    b=boot()
    f=b.fake
    f.epoch_s=1999900
    f.advance(230000)
    assert f.count==1 and not f.wifi,(model,'end initial BLE, already running')
    f.advance(713000)
    assert f.count==2 and not f.gps,(model,'restart after 900 s across carry')
    print('PASS',model or 'Air','GNSS search, BLE window and scheduled location cross million-second carry')
    b=boot()
    f=b.fake
    f.noVelocity=True
    f.partialDate=True
    f.advance(8500)
    pos=b.unpack(f.post)['p']
    assert pos['lat']==31230400 and pos['lon']==121473700
    assert not {'speed','e','n','utc'}.intersection(pos) and pos['u']==100,pos
    for k,v in [('latitude',900000001),('longitude',-1800000001),('latitude',312304.5)]:
        b=boot()
        f=b.fake
        setattr(f,k,v)
        f.advance(99000)
        assert f.count==1
        state=b.unpack(f.post)
        assert 'p' not in state and state['zone']=='lost' and state['failures']==1,state
    print('PASS',model or 'Air','partial metadata, missing ground speed, impossible or wrongly scaled GNSS position')

    for k,v in [('quality',0),('quality',6),('quality',7),('quality',8),('gps_valid',0),
                ('gps_valid',False),('satellites',3),('hdop',3.01)]:
        b=boot()
        f=b.fake
        f.advance(8500)
        saved=b.unpack(f.post)['p']
        f.latitude=315405000
        setattr(f,k,v)
        f.advance(952000)
        state=b.unpack(f.post)
        assert state['p']==saved and state['zone']=='lost' and state['age']>940,(k,v,state)
    for k in (1,2,4,5):
        b=boot()
        b.fake.quality=k
        b.fake.satellites=4
        b.fake.hdop=3.0
        b.fake.advance(8500)
        assert b.unpack(b.fake.post)['p']['lat']==31230400
    print('PASS valid satellite boundaries, rejected estimated/manual/simulated fixes retain last location and age')

if __name__=="__main__":test_clock()
