"""在 Lua 模拟器中运行真实的定时策略。计时可回归，电流和容量仍是假设。
python -B validation/test_energy.py --save    写出设计用的 24 小时任务表
"""
from test_system import Board, ROOT
import csv,os,sys
capacity=210*.8
base,ble,gps,lte,send,scan,cpu=1.7,7,42,130,5,90,6
def run(name,behaviour,eco=False,offset=None,poor=False,nap=False,join_s=8):
    idle,amp,duration=(2.6,195.,10.) if poor else (base,lte,send)
    home=b"" if behaviour in ('off','away') else b"021122334455"
    b=Board(os.urandom(16).hex(),home=home,offset=offset if offset is not None else 600 if behaviour=='far' else 0,start=False,eco=eco,nap=nap)
    f=b.fake
    f.strength=-82 if behaviour=='missing' else -51
    f.scanDelay=2600
    f.attachDelay=round(join_s*1000)
    f.rsrp=-108 if poor else -82
    f.timeoutScan=behaviour=='timeout'
    f.hasfix=behaviour!='indoor'
    for hour in range(24):
        if hour==1 and behaviour=='lost': f.hasfix=False
        moving=(behaviour in ('mixed','away') and hour>=22) or behaviour in ('active','far')
        f.lock_ms=(35000 if moving else 25000) if poor else (15000 if moving and behaviour!='far' else 10000)
        if moving:
            for j in range(60):
                if hour or j: f.wake()
                f.advance(60000)
        else: f.advance(3600000)
    assert f.battery==3970 and (nap or not f.fly)
    # Model a 4 s scan (1.4 s initialisation + 2.6 s scan) or a 6 s timeout.
    # The 7 mA coprocessor allowance is already counted for time powered.
    scan_s=f.scan_ms/1000 + 1.4*f.scans
    assert f.io_err==0 and max(f.rf_ms,f.sat_ms)<=f.awake_ms<=86400000
    assert f.wakes-f.sleeps==int(f.power==0)
    charge=idle*24+(cpu*f.awake_ms/1000+ble*f.rf_ms/1000+gps*f.sat_ms/1000+amp*duration*f.count+
                    (scan-ble)*scan_s)/3600
    if nap:
        # 记录截止时仍处于蜂窝暂关的周期也预留下一次入网费用。
        return charge,f.flight_ms/1000,f.attachments+int(f.fly),f.count
    return dict(scene=name,gnss=f.sat_starts,uploads=f.count,scans=f.scans,
                sat_sec=round(f.sat_ms/1000,2),radio_sec=round(f.rf_ms/1000,2),
                scan_eq_sec=round(scan_s,2),idle_mA=idle,tx_mA=amp,tx_s=duration,
                awake_s=round(f.awake_ms/1000,3),mAh=round(charge,2),
                A8_h=round(capacity*24/charge,2))
if __name__=='__main__':
    results=[run(name,key) for name,key in [
        ('静止 · 不用 Wi-Fi','off'),('静止 · 命中路由器','seen'),
        ('静止 · 路由器不在','missing'),('静止 · 扫描超时','timeout'),
        ('日常 · 静止 22 h + 活动 2 h','mixed'),('围栏内持续活动','active'),
        ('首小时有解随后失锁','lost'),('全程室内无卫星解','indoor'),
        ('持续远离 · 快速寻找','far')]]
    off,hit,missing,timeout,mix,active,lost,indoor,far=results
    results.extend([run('省电 · 日常','mixed',True),run('省电 · 围栏内持续活动','active',True),
        run('省电 · 略低于 75 米余量','active',True,offset=76),
        run('省电 · 达到 75 米余量','active',True,offset=75),run('省电 · 持续远离','far',True)])
    eco,inner,near,deep,ecoFar=results[9:]
    assert abs(near["gnss"]-active["gnss"])<6 and near["uploads"]>600 and active["uploads"]==24 and deep['gnss']==inner['gnss']<near['gnss']
    assert ecoFar['gnss']==far['gnss'] and ecoFar['uploads']==far['uploads']
    assert eco['A8_h']>mix['A8_h'] and eco['radio_sec']<mix['radio_sec']
    results.extend([run('省电 · 家中静止','seen',True),
        run('省电 · 日常无热点','away',True),
        run('省电 · 日常弱信号','mixed',True,poor=True),
        run('省电 · 日常无热点及弱信号','away',True,poor=True),
        run('省电 · 远离且弱信号','far',True,poor=True)])
    still,unpaired,poor,noap,badfar=results[-5:]
    assert still['uploads']==24 and still['gnss']==24 and still['scans']==72
    assert noap['A8_h']<poor['A8_h']<eco['A8_h']<still['A8_h']
    assert badfar['A8_h']<ecoFar['A8_h'] and unpaired['scans']==0
    for r in results:
        print(r['scene'],r['gnss'],r['uploads'],r['scans'],r['mAh'],r['A8_h'])
    assert hit['uploads']==hit['gnss'] and hit['gnss']==24 and hit['scans']==72
    assert 93<=off['gnss']<=96 and off['scans']==0 and hit['mAh']<off['mAh']
    for r in [missing,timeout]:
        assert 11<=r['scans']<=15 and abs(r['gnss']-off['gnss'])<=1
    assert hit['mAh']<mix['mAh']<active['mAh']<far['mAh']
    assert indoor['scans']==0 and lost['scans']<5 and far['scans']==0
    assert 4300<indoor['sat_sec']<5300 and lost['sat_sec']>off['sat_sec']
    assert far['gnss']>2350 and far['uploads']>=far['gnss']-1
    path=ROOT/'design'/'Day.csv'
    if '--save' in sys.argv:
        with path.open('w',encoding='utf-8-sig',newline='') as fout:
            w=csv.DictWriter(fout,fieldnames=results[0]);w.writeheader();w.writerows(results)
    else:
        assert list(csv.DictReader(path.open(encoding='utf-8-sig')))==[
            {k:str(v) for k,v in row.items()} for row in results]
    print('PASS 19 × 24 h single-module schedules, nominal constant voltage, assumed currents')
