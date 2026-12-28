"""交错时序。模拟器对休眠 IO、任务未释放、工作期间重启副芯分别报错。"""
from test_system import Board
from test_eco import boot, pair
import os

def test_activity():
    b=boot(start=False)
    f=b.fake
    f.advance(9000)
    assert f.wakes==1 and f.sleeps==0 and f.wifi==1 and not f.gps
    f.advance(192000)
    assert f.wakes==f.sleeps and f.power==1 and f.wifi==0
    # 同时跨越正常广播结束点的长 HTTP、三轴传感器轮询与关机。
    f.httpDelay=46000
    f.lock_ms=18000
    f.throwPost=True
    f.wake()
    f.advance(29000)
    assert f.inPost and not f.gps and f.power==0 and f.wifi==0
    f.advance(46000)
    assert f.wakes==f.sleeps and f.power==1 and not f.inPost
    assert f.io_err==0
    # GNSS 异常也必须清理端口，定时器回收后可以休眠。
    b=boot(start=False)
    f=b.fake
    f.gnssError=True
    f.advance(201000)
    assert f.count and not f.gps and f.power==1 and f.io_err==0
    assert b.unpack(f.post)['zone']=='lost'
    # 扫描时进入广播窗口，扫描返回不能中断 BLE。
    b=boot(start=False)
    f=b.fake
    f.scanDelay=4600
    f.advance(909000)
    assert f.scans==1 and f.wifi==1 and f.power==0
    f.wake()
    f.advance(4400)
    assert f.wifi==1 and f.adv and f.power==0
    f.advance(30000)
    assert f.power==1 and f.wakes==f.sleeps and f.io_err==0
    print('PASS normal-mode ownership, same-tick coalescing, GNSS/HTTP errors, BLE + scan + motion overlap')

def rest(**kw):
    b=boot(nap=True,start=False,**kw)
    f=b.fake
    f.advance(940000)
    assert not f.fly and f.scans==1 and f.count==1
    f.advance(890000)
    assert f.fly and f.scans==2 and f.count==1 and f.power==1
    return b

def test_rest():
    # 条件不足时不切飞行，包括只有一次强热点、上次无回执和蜂窝信号偏弱。
    for key,val in [('strength',-61),('rsrp',-99),('httpCode',503),('offline',True)]:
        b=boot(nap=True,start=False)
        f=b.fake
        setattr(f,key,val)
        f.advance(1828000)
        assert not f.fly and not f.flight_ms and not f.attachments,key
    for kw in [dict(nap=False),dict(nap=True,eco=False),dict(nap=True,offset=76)]:
        b=Board(os.urandom(16).hex(),home=b'021122334455',start=False,**kw)
        b.fake.advance(1828000)
        assert not b.fake.flight_ms,kw
    b=boot(nap=True,start=False)
    f=b.fake
    f.strength=-64
    f.advance(915000)
    f.strength=-55
    f.advance(905000)
    assert not f.fly and f.scans==2
    f.advance(906000)
    assert f.fly and f.scans==3
    b=rest()
    f=b.fake
    f.advance(3630000)
    assert f.attachments==1 and not f.fly and f.count==2
    assert 3600000<=f.flight_ms<3613000
    # BSSID 转弱、离开、传感器故障、ADC 电压过低都应比常规等待更早取消。
    for name,value,ms in [('strength',-73,918000),('noSensor',True,18000)]:
        b=rest()
        f=b.fake
        setattr(f,name,value)
        f.advance(ms)
        assert not f.fly and f.attachments==1 and f.count==2,name
    b=rest()
    f=b.fake
    f.battery=3610
    f.advance(62000)
    assert f.fly and f.count==1
    f.battery=3800
    f.advance(73000)
    assert not f.fly and f.count==2
    # 蓝牙取回开关。已连接时取消可直接恢复，配置写失败保留原值。
    b=rest()
    f=b.fake
    f.advance(445000)
    command=pair(b)
    s=command(1,b'status')
    assert s['nap'] and s['resting'] and f.fly
    f.noKV=True
    s=command(2,b'nap',b.table(on=False))
    assert s['err']=='storage' and s['resting']
    f.noKV=False
    s=command(3,b'nap',b.table(on=False))
    assert not s['nap'] and not s['resting'] and not f.fly
    assert f.stored.mt_nap==0
    b=boot(nap=True,remote=False)
    s=pair(b)(1,b'nap',b.table(on=True))
    assert not s['nap'] and s['err']=='endpoint' and b.fake.fly
    print('PASS home rest opt-in, two AP observations, strong LTE, posted fix, eligibility, one hour ceiling and all abort paths')

def test_rejoin():
    b=rest()
    f=b.fake
    f.attachDelay=26000
    f.latitude+=54000
    t=f.clock_ms()
    f.wake()
    f.advance(100)
    assert not f.fly and f.attachTime==t
    f.advance(22000)
    assert f.sat_starts==2 and not f.gps and f.count==1 and f.power==0
    f.advance(5300)
    assert f.count==2
    v=b.unpack(f.post)
    assert v['zone']=='far' and v['age']>=14 and v['period']==20
    assert 'home' not in v and 'nap' not in v and 'resting' not in v
    # 慢速恢复即使成功也退避。在远离工况切回家庭的情况下检查不重复掉网。
    b=rest()
    f=b.fake
    f.attachDelay=28000
    f.advance(5520000)
    assert f.count==2 and f.attachments==1 and not f.fly
    # 无 IP 时不提交旧位置，重试并在 6 h 退避期内保持联网。
    b=rest()
    f=b.fake
    f.attachDelay=46000
    f.wake()
    f.advance(32000)
    assert not f.fly and f.count==1 and not f.inPost
    f.advance(70000)
    assert f.count==2 and b.unpack(f.post)['net']=='fail'
    f.advance(1930000)
    assert f.attachments==1 and not f.fly
    print('PASS motion starts cellular registration before GNSS, wait for IP, no private settings sent, recovery and six-hour cooldown')
if __name__=='__main__':
    test_activity()
    test_rest()
    test_rejoin()

