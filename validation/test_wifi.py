"""Exercise real LuatOS tasks and WSGI round trip with simulated STA/HTTP."""
import os,json,tempfile,time
from pathlib import Path
from test_system import Board,request,create_app

def boot(offset=0):
    b=Board(os.urandom(16).hex(),home=b'021122334455',eco=True,start=False,sta=True,offset=offset)
    b.lua.execute(b"""
    local f=fake
    local adapter=socket.adapter
    socket.LWIP_STA=1
    socket.adapter=function(a)
        if a==1 then return f.joined and not f.timeout and f.clock_ms()>=f.upAt end
        return adapter(a)
    end
    wlan.connect=function(s,p,a,id)
        assert(f.wifi==1 and s=="Guest" and p=="fixture-only" and id==string.fromHex("021122334455"))
        f.joined=true f.upAt=f.clock_ms()+(f.joinMs or 750) f.attempts=(f.attempts or 0)+1
        return true
    end
    wlan.disconnect=function() f.joined=false end
    local orig=http.request
    f.staPosts=0 f.ltePosts=0
    http.request=function(m,u,h,d,opt,ca)
        if opt.adapter==1 then
            assert(f.fly and f.joined)
            f.staPosts=f.staPosts+1
            if f.broken then return {wait=function()return 503 end} end
        else
            assert(opt.adapter==0 and not f.fly)
            f.ltePosts=f.ltePosts+1
        end
        if f.response then
            f.message=d
            return {wait=function()return 200,{},f.response end}
        end
        return orig(m,u,h,d,opt,ca)
    end
    """)
    return b

def run():
    b=boot()
    f=b.fake
    f.advance(20000)
    assert f.fly and not f.joined and f.staPosts==1 and not f.ltePosts,(f.fly,f.attempts,f.staPosts,f.ltePosts)
    assert 'Guest' not in str(b.unpack(f.post)) and 'fixture-only' not in str(b.unpack(f.post))
    f.advance(3600000)
    assert f.staPosts==2 and f.fly and f.ltePosts==0
    f.wake()
    f.advance(1000)
    assert not f.fly
    for why in ('timeout','broken','weak','outside'):
        f=boot(600 if why=='outside' else 0).fake
        f.timeout=why=='timeout'
        f.broken=why=='broken'
        if why=='weak': f.strength=-85
        f.advance(60000)
        assert not f.fly and not f.joined and f.ltePosts>=1,why
        assert f.staPosts==int(why=='broken') and bool(f.attempts)==(why in ('timeout','broken'))
    print("PASS STA pins BSSID, modem off at upload and rest, wake, timeout, HTTP fallback, weak signal and escape")
    b=boot()
    b.fake.advance(20000)
    with tempfile.TemporaryDirectory() as tmp:
        cfg=Path(tmp)/'access.json'
        up,read=b.keys.upload.decode(),b.keys.read.decode()
        cfg.write_text(json.dumps(dict(upload=up,read=read)))
        app=create_app(cfg)
        t=int(time.time())-5
        def enqueue(at,op):
            frame=b.wire.seal(b.keys,b'C',b.table(v=1,at=at,op=op))
            assert request(app,'PUT',read,frame)[0]==401
            assert request(app,'PUT',up,frame)[0]==202
            code,_,body=request(app,'POST',up,f.post)
            assert code==200
            return body
        f=b.fake
        f.response=enqueue(t,b'find')
        f.advance(3700000)
        assert f.stored.mt_cmd8==t and b.unpack(f.message)['finding']
        assert b.unpack(f.message)['ack']==t
        before=f.staPosts
        f.advance(900000)
        n=f.staPosts
        f.advance(120000)
        assert n>before+10 and n==f.staPosts
        f.response=enqueue(t-7201,b'find')
        f.advance(3700000)
        assert f.stored.mt_cmd8==t and not b.unpack(f.message).get('finding')
        f.response=enqueue(t+1,b'auto')
        f.advance(3750000)
        assert f.stored.mt_cmd8==t+1 and b.unpack(f.message)['ack']==t+1
    print("PASS queued command, authenticated receipt, repeated delivery does not extend 15 min, expiry and auto")
if __name__=='__main__':run()

def energy(join,post):
    b=boot()
    f=b.fake
    f.joinMs=join*1000
    f.httpDelay=post*1000
    f.scanDelay=2600
    f.attachDelay=8000
    for h in range(24):
        f.lock_ms=10000 if h<22 else 15000
        if h<22:
            f.advance(3600000)
        else:
            for _ in range(60):
                f.wake()
                f.advance(60000)
    assert f.ltePosts==0 and 23<=f.staPosts<=25
    # 按电池侧增量计。实际运行时长含唤醒，扫描和入网占用替换同段 BLE 预算。
    sta=f.staPosts*(join+post)
    cost=1.7*24-(1.7-.55)*f.flight_ms/3600000
    cost+=(6*f.awake_ms+42*f.sat_ms+7*f.rf_ms)/3600000
    cost+=((90-7)*4*f.scans+(100-7)*sta+150*8*f.attachments)/3600
    print('Wi-Fi join + TLS',join+post,'s, scans',f.scans,'posts',f.staPosts,'LTE attaches',f.attachments,
          'off hours',round(f.flight_ms/3600000,2),'mAh/day',round(cost,2),'runtime h',round(168*24/cost,2))

if __name__=='__main__':
    energy(1,2)
    energy(6,6)
