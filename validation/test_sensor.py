"""DA221 配置、断线与恢复。模拟正确的 setup 数字返回值和 send 布尔结果。"""
from test_eco import boot, pair
from test_awake import rest

def test_init():
    for key,value in [('noBus',True),('badChip',True),('rejectSub',0x00),('rejectSub',0x01),
                      ('rejectSub',0x16),('rejectSub',0x21)]:
        b=boot(start=False,nap=True)
        f=b.fake
        setattr(f,key,value)
        f.advance(11000)
        state=b.unpack(f.post)
        assert state.get('sensorFault') and not state.get('a') and state['period']==120,state
        assert not f.wake and f.sensorSetup==1
        f.advance(96000)
        assert f.sensorSetup==4 and not f.fly and not f.scans and not f.io_err
        setattr(f,key,None)
        f.advance(135000)
        assert f.sensorSetup==5 and f.wake and not f.io_err
        assert f.count==2 and b.unpack(f.post).get('sensorFault')
        f.advance(26000)
        state=b.unpack(f.post)
        assert not state.get('sensorFault') and state['a']==[1000,-500,250] and state['motion'],state
    print('PASS failed I2C setup, ID, reset, ID register and interrupt writes. Backoff and recovery to active tracking.')

def test_read():
    for key,value in [('badAccel',bytes(6)),('badAccel',b'\xff'*6),('badAccel',bytes(3)),
                      ('rejectSub',0x02),('noSensor',True)]:
        b=rest()
        f=b.fake
        setattr(f,key,value)
        f.advance(14500)
        assert not f.fly and f.attachments==1 and f.count==2 and not f.io_err,key
        state=b.unpack(f.post)
        assert state.get('sensorFault') and not state.get('a') and not state['postponed'] and state['period']==120
        setattr(f,key,None)
        f.advance(23000)
        assert f.sensorSetup==2 and not f.io_err
        f.advance(111000)
        state=b.unpack(f.post)
        assert f.count==3 and state['a']==[1000,-500,250] and not state.get('sensorFault') and not state['motion']
    # 静止时即使尚未第一次扫描热点，也需及时发现静止证据丢失。
    b=boot(nap=True)
    f=b.fake
    f.advance(192000)
    f.rejectSub=0x02
    f.advance(20000)
    assert f.count==2 and b.unpack(f.post)['sensorFault'] and not f.fly and not f.scans
    print('PASS read NACK despite valid-looking buffer, short, empty, all-zero, all-high, early exit from home and fresh fix.')

def test_aux():
    b=boot(sht40=True)
    f=b.fake
    f.noExt=True
    b.lua.execute(b"""
        local send=i2c.send
        i2c.send=function(bus,...)
           if bus==1 then fake.seen=true end
           return send(bus,...)
        end
    """)
    s=pair(b)(1,b'status')
    assert not f.seen and 'env' not in s and s['a']==[1000,-500,250]
    print('PASS rejected I2C1 setup returns zero. No transactions, I2C0 still sampling.')

if __name__=='__main__':
    test_init()
    test_read()
    test_aux()
