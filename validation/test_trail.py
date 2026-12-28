"""真实主循环在远离围栏条件下的离散积分。仅在 --save 时更新三张数据表。"""
import csv,os,sys
from test_system import Board, ROOT
from test_eco import pair
from test_energy import capacity,base,ble,gps,lte,send,cpu

def tracker(distance=600,**kw):
    return Board(os.urandom(16).hex(),home=b"",offset=distance,**kw)
def step(b,seconds):
    b.fake.advance(1000*seconds)
    return b.unpack(b.fake.post)
def nextpost(b,limit=230):
    n=b.fake.count
    for t in range(1,limit+1):
        b.fake.advance(1000)
        if b.fake.count!=n:return t,b.unpack(b.fake.post)
    raise AssertionError('missing report')
def regression():
    b=tracker(trail=True)
    q=b.policy
    run=b.table(zone=b"far",count=4,first=20)
    assert q.trailDelay(run,b"far",8000) is None
    run.count=5
    assert q.trailDelay(run,b"out",8000) is None
    for sec,result in [(599,None),(600,90),(3599,90),(3600,180)]:
        assert q.trailDelay(run,b"far",20+sec)==result
    first=step(b,0)
    assert first['trail'] and first['period']==20 and first['zone']=='far'
    assert step(b,585)['period']==20
    assert step(b,80)['pace']==90
    assert step(b,3170)['pace']==180
    b.fake.httpCode=503
    t,v=nextpost(b)
    assert v['period']==180
    t,v=nextpost(b)
    assert t<=27 and v['net']=='fail' and v.get('pace') is None and v['period']==20
    b.fake.httpCode=204
    assert step(b,730)['period']==90
    b.fake.hasfix=False
    _,v=nextpost(b)
    assert v['zone']=='lost' and not v.get('pace')
    b.fake.hasfix=True
    _,v=nextpost(b)
    assert v['period']==20
    b=tracker(distance=320,trail=True)
    assert step(b,0)['period']==45
    assert step(b,730)['pace']==90
    b.fake.latitude-=40000
    _,v=nextpost(b)
    assert v['zone']=='far' and v['period']==20
    b.fake.latitude=round(b.fake.stored.mt_fence.lat*10)
    _,v=nextpost(b)
    assert v['zone']=='in' and v.get('pace') is None
    b=tracker(trail=True)
    assert step(b,730)['pace']==90
    b.fake.battery=3650
    _,v=nextpost(b)
    assert v['period']==600 and v.get('pace') is None
    for op in (b'trail',b'fix'):
        b=tracker(trail=True)
        assert step(b,3800)['pace']==180
        for _ in range(320):
            if b.fake.adv and b.fake.wifi==1 and not b.fake.gps:break
            b.fake.advance(1000)
        command=pair(b)
        status=command(1,op,b.table(on=False) if op==b'trail' else None)
        assert not status.get('pace') and not status.get('err')
        if op==b'trail':assert not status['trail'] and b.fake.stored.mt_trail==0
        ts,v=nextpost(b,40)
        assert v['period']==20 and not v.get('pace') and ts<=30
    b=tracker(remote=False,trail=True)
    sendcmd=pair(b)
    prev=sendcmd(1,b'status')
    assert not prev['trailReady'] and not prev['trail']
    v=sendcmd(2,b'trail',b.table(on=True))
    assert v['err']=='endpoint' and not v['trailReady'] and not v['trail']
    b=tracker()
    sendcmd=pair(b)
    v=sendcmd(1,b'trail',b.table(on=5))
    assert v['err']=='range' and not v['trail']
    v=sendcmd(2,b'trail',b.table(on=True))
    assert 'err' not in v and v['trail'] and b.fake.stored.mt_trail==1
    print('PASS trail: initial cadence, five successes, 10/60 min, outage, zone change, re-entry, GNSS loss, low battery, BLE-only, saved state')

def run(title,eco,trail,poor,loss=False):
    idle,amp,duration=(2.6,195.,10.) if poor else (base,lte,send)
    b=tracker(start=False,eco=eco,trail=trail)
    f=b.fake
    f.lock_ms=35000 if poor else 10000
    if loss:f.httpCode=503
    history=[]
    limits=[.65,.70,.75,.80]
    ticks=[]
    phases=set()
    # Spend LTE energy at launch. RTC, satellite and BLE use integrated on time.
    # Record the first 10-second step crossing 172 mAh. No steady-state extrapolation.
    for elapsed in range(10,86401,10):
        if elapsed>10 and elapsed%60==10:f.wake()
        f.advance(10000)
        used=(idle*elapsed+cpu*f.awake_ms/1000+gps*f.sat_ms/1000+ble*f.rf_ms/1000+amp*duration*f.count)/3600
        while len(ticks)<len(limits) and used>=215*limits[len(ticks)]:
            ticks.append(elapsed)
        if f.post:
            v=b.unpack(f.post)
            assert v['zone']=='far' and v['trail']==trail
            phases.add(v['period'])
        if elapsed%60==0 or used>=capacity:
            history.append([title,elapsed,f.count,f.sat_ms/1000,f.rf_ms/1000,f.awake_ms/1000,round(used,4),round(max(0.,capacity-used),4)])
        if used>=capacity:break
    assert phases==({20,90,180} if trail and not loss else {20})
    assert not f.scans and used>=capacity and f.io_err==0 and f.awake_ms>=max(f.sat_ms,f.rf_ms)
    assert len(ticks)==4 and ticks[-1]==elapsed and ticks==sorted(set(ticks))
    return [title,f.sat_starts,f.count,f.sat_ms/1000,f.rf_ms/1000,idle,amp,duration,f.awake_ms/1000,round(used,3),elapsed,round(elapsed/3600,2)],history,[title,*ticks]

def calculate():
    batch,track,thresholds=[],[],[]
    for poor in (False,True):
        for name,eco,trail,loss in [('标准快速',False,False,False),('省电快速',True,False,False),('标准长时',False,True,False),('省电长时',True,True,False),('省电长时 · 上传均失败',True,True,True)]:
            code,hist,ticks=run(('弱网 · ' if poor else '常规 · ')+name,eco,trail,poor,loss)
            batch.append(code)
            track.extend(hist)
            thresholds.append(ticks)
            print(*code,flush=True)
    for n in (0,5):
        v=batch[n:n+5]
        assert v[3][-1]>v[2][-1]>v[1][-1]>v[0][-1]
        assert v[4][-1]==v[1][-1] and v[3][2]<v[1][2]
    assert batch[8][-1]<batch[3][-1]
    result={'Search.csv':[['条件','GNSS次数','4G尝试','搜星秒','副芯秒','底流mA','发射增量mA','每次秒','常规模式秒','耗电mAh','总秒','预计小时'],*batch],
            'Usable-search.csv':[['条件','65%累计秒','70%累计秒','75%累计秒','80%累计秒'],*thresholds],
            'Search-minute.csv':[['条件','累计秒','4G尝试','搜星秒','副芯秒','常规模式秒','累计mAh','剩余mAh'],*track]}
    for name,rows in result.items():
        file=ROOT/'design'/name
        if '--save' in sys.argv:
            with file.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
        with file.open(encoding='utf-8-sig',newline='') as f:assert list(csv.reader(f))==[[str(col) for col in row] for row in rows]
    print('PASS continuous power integration, 10 scenarios to 172 mAh, at 10 second intervals')
if __name__=='__main__':
    regression()
    calculate()
