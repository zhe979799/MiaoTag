"""让真实调度经历先有解，再遮挡和长时间重捕。验证失锁退避、移动、低压与一次授权指令。"""
from test_system import Board
from test_eco import pair
import os
def board():
    b=Board(os.urandom(16).hex(),home=b"",offset=715,trail=True)
    assert b.unpack(b.fake.post)['zone']=='far'
    return b
def next_report(b,motion=False):
    f=b.fake
    n=f.count
    start=f.sat_ms
    for i in range(1060):
        if motion and i%40==0:f.wake()
        f.advance(1000)
        if f.count!=n:
            report=b.unpack(f.post)
            return (f.sat_ms-start)/1000,report
    raise AssertionError('missing radio update')
def recovery():
    b=board()
    f=b.fake
    initial=b.unpack(f.post)
    f.lock_ms=65000
    f.latitude+=800
    t,first=next_report(b)
    assert t==45 and first['zone']=='lost' and first['failures']==1 and first['period']==90
    assert first['p']==initial['p'] and first['age']>=65
    t,second=next_report(b)
    assert t==70 and second['failures']==0 and second['zone']=='far',(t,second['zone'])
    assert second['age']==0 and second['p']['lat']==initial['p']['lat']+80
    assert second['period']==20 and 'pace' not in second
    print('PASS 65 s lock after prior fix, old coordinates marked lost until fresh satellite report')
def long_loss():
    b=board()
    f=b.fake
    f.hasfix=False
    elapsed,ages,delays=[],[],[]
    for i in range(7):
        t,r=next_report(b)
        assert r['zone']=='lost' and r['failures']==i+1 and 'pace' not in r
        elapsed.append(t)
        ages.append(r['age'])
        delays.append(r['period'])
    assert elapsed==[45,95,25,25,25,95,25],elapsed
    assert delays==[90,180,360,720,900,900,900] and len(set(ages))==7
    assert f.scans==0 and not f.fly
    f.wake()
    f.advance(6200)
    assert f.gps
    f.hasfix,f.lock_ms=True,39000
    f.advance(45500)
    assert not f.gps and b.unpack(f.post)['zone']=='far'
    print('PASS repeated static loss search budget, no substitute Wi-Fi location, motion interrupts retry wait')
def activity():
    b=board()
    f=b.fake
    f.hasfix=False
    waits=[]
    for _ in range(5):
        _,r=next_report(b,True)
        assert r['zone']=='lost' and r['motion']
        waits.append(r['period'])
    assert waits==[90,180,300,300,300],waits
    f.battery=3680
    _,r=next_report(b,True)
    assert r['period']>=600
    print('PASS continued movement caps repeated loss waits at 300 s, low voltage takes precedence')
def late():
    for request in ('motion','fix','late'):
        b=board()
        f=b.fake
        f.hasfix=False
        if request=='fix':
            f.advance(32000)
            ask=pair(b)
            state=ask(1,b'fix')
            assert state['busy'] and 'err' not in state
            f.hasfix,f.lock_ms=True,70000
            _,result=next_report(b)
            assert not f.gps and f.sat_starts==2 and result['zone']=='far' and not result['failures']
            continue
        for _ in range(2):next_report(b)
        f.advance(190000)
        assert f.gps
        if request=='motion':f.wake()
        f.hasfix=True
        f.lock_ms=65000 if request=='motion' else 25000
        _,p=next_report(b)
        assert not f.gps and f.sat_starts==4 and p['zone']=='far' and p['p']['u']==100,(request,p)
    print('PASS 25 s short search extends for motion and last-tick fix, manual fix extends an active search')
if __name__=='__main__':
    recovery();long_loss();activity();late()
