"""PC 测试。仅使用内存模拟与本地文件，网络请求由浏览器拦截。
依赖 Python 3.10+，lupa, cryptography, playwright 和本机 Chrome。
"""
from pathlib import Path
import hashlib
import hmac
import io
import json
import os
import sys
import tempfile
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from lupa.lua53 import LuaRuntime, lua_type
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "receiver"))
from receiver import create_app

def aes(typ, pad, data, key, iv, decrypt=False):
    assert typ == b"AES-128-CBC" and pad == b"PKCS7"
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv))
    pk = padding.PKCS7(128)
    if decrypt:
        a, b = cipher.decryptor(), pk.unpadder()
    else:
        a, b = pk.padder(), cipher.encryptor()
    v = a.update(data) + a.finalize()
    return b.update(v) + b.finalize()

def to_python(t):
    if lua_type(t) == "table":
        if len(t):
            return [to_python(t[i+1]) for i in range(len(t))]
        return {k.decode(): to_python(v) for k, v in t.items()}
    return t.decode() if isinstance(t, bytes) else t

class Board:
    def __init__(self, key, remote=True, ca=True, home=None, radius=150, offset=0,start=True,eco=False,sht40=False,staged=None,trail=False,nap=False,sta=False):
        self.lua = l = LuaRuntime(encoding=None, unpack_returned_tuples=True)
        g = l.globals()
        directory=staged or ROOT/"firmware"
        g.package.path = str(directory / "?.lua").encode()
        l.execute((ROOT / "validation/mock.lua").read_bytes())
        self.fake = f = g.fake
        if staged:
            l.execute(b'package.preload["device"]=nil')
            g.io.readFile=lambda _: (staged/'server_ca.crt').read_bytes() if (staged/'server_ca.crt').exists() else None
        f.sht40=sht40
        f.key, f.ca, f.endpoint = key.encode(), ca, b"https://unit.invalid/v1/latest" if remote else b""
        def decode(text):
            return l.table_from(json.loads(text, object_hook=lambda d:
                {k.encode(): v.encode() if isinstance(v, str) else v for k,v in d.items()}), recursive=True)
        self.table = lambda **kw: l.table_from({k.encode():v for k,v in kw.items()})
        g.json = self.table(encode=lambda t: json.dumps(to_python(t), separators=(",", ":")).encode(),
                         decode=decode)
        g.crypto = self.table(trng=os.urandom,
            hmac_sha256=lambda s,k: hmac.new(k, s, hashlib.sha256).hexdigest().upper().encode(),
            cipher_encrypt=aes, cipher_decrypt=lambda *x: aes(*x, decrypt=True))
        if eco:f.stored.mt_eco=1
        if trail:f.stored.mt_trail=1
        if nap:f.stored.mt_nap=1
        if home is not None:
            f.stored.mt_home=self.table(id=home,ssid=b"Guest",**{"pass":b"fixture-only"}) if sta else home
            f.stored.mt_fence=self.table(lat=31230400+round(offset/.111195),lon=121473700,r=radius,far=500)
        l.execute((directory / "main.lua").read_bytes())
        if start: f.advance(8500)
        self.wire = l.eval(b"require('wire')")
        self.policy = l.eval(b"require('policy')")
        self.keys = self.wire[b"keys"](f.key)
        self.last = b""
        if start: assert not f.gps and f.power == 0 and f.wifi == 1 and f.usb is False
    def push(self, chunk):
        b = chunk.encode()
        self.last += b
        if b.endswith(b"\n"):
            self.frame, self.last = self.last,b""
        return self.fake.push(b).decode()
    def unpack(self, frame):
        return to_python(self.wire.open(self.keys, b"R", frame))

def policy_test(b):
    p,l=b.policy,b
    fence=l.table(lat=31230400, lon=121473700, r=150, far=500)
    assert p.valid(fence)
    for bad in [l.table(lat=0, lon=0, r=49, far=100),l.table(lat=0,lon=0,r=100,far=135),
                l.table(lat=91000000,lon=0,r=50,far=1000),l.table(lat=0,lon=0,r=100,far=13000)]:
        assert not p.valid(bad)
    for metres,prev,zone in [(0,None,b"in"),(148,None,b"edge"),(153,b"in",b"in"),
          (142,b"out",b"out"),(130,b"out",b"in"),(188,None,b"out"),
          (517,None,b"far"),(490,b"far",b"far"),(480,b"far",b"out")]:
        z,d=p.zone(fence,l.table(lat=fence.lat+round(metres/.111195),lon=fence.lon),prev)
        assert z==zone and abs(d-metres)<=1
    assert p.plan(b"in",True,True,4000,0)==(600,False)
    assert p.plan(b"in",False,True,4000,0,True)==(300,True)
    for zone,sec in [(b"edge",45),(b"far",20),(b"out",45),(b"lost",90)]:
        assert p.plan(zone,False,True,4000,0,True)==(sec,True)
    assert not p.advertise(587,False,False,False,True)
    assert p.advertise(588,False,False,False,True) and not p.advertise(600,False,False,False,True)
    assert p.advertise(603,False,True,False,True)
    assert not p.advertise(287,True,False,False,True) and p.advertise(288,True,False,False,True)
    assert p.plan(b"in",False,True,3700,0)==(120,True)
    assert p.plan(b"in",False,False,3700,0)==(900,True)
    assert p.plan(b"out",True,True,3800,0)==(45,True)
    assert p.plan(b"far",True,False,3999,0)==(20,True)
    assert p.plan(b"far",False,True,3650,0)==(600,True)
    assert p.plan(b"far",False,True,3649,0)==(900,False)
    assert p.plan(b"far",False,True,3400,0)==(900,False)
    assert [p.plan(b"lost",False,True,4000,i)[0] for i in range(1,7)]==[90,180,360,720,900,900]
    assert [p.searchWindow(False,n,False,False) for n in range(9)]==[95]*4+[30,30,30,95,30]
    assert p.searchWindow(False,4,False,True)==95 and p.searchWindow(True,0,False,True)==95
    assert [p.searchWindow(True,n,True,False) for n in range(6)]==[45,95,45,45,45,95]
    assert p.velocity(2,90,5,5)==(103,103,0,100)
    assert p.velocity(2,90,5,2)[3] is None
    for move,low,seconds in [(False,False,72),(True,False,360),(False,True,90)]:
        assert sum(p.advertise(t,move,False,low) for t in range(900,2700))==seconds
    print("PASS  geofence, hysteresis, motion, velocity, retry, battery policy")

def request(app, verb, token, body=b"", url="/v1/latest", origin="", size=None):
    result=[]
    env={"REQUEST_METHOD":verb,"PATH_INFO":url,"HTTP_AUTHORIZATION":"Bearer "+token,
         "CONTENT_LENGTH":str(len(body) if size is None else size),"CONTENT_TYPE":"text/plain",
         "HTTP_ORIGIN":origin,"wsgi.input":io.BytesIO(body)}
    data=b"".join(app(env,lambda status,headers:result.extend([int(status[:3]),dict(headers)])))
    return (*result,data)

def receiver_test(b, path):
    upload,read=b.keys.upload.decode(),b.keys.read.decode()
    cfg=Path(path)/"access.json"
    cfg.write_text(json.dumps(dict(upload=upload, read=read)))
    app=create_app(cfg, "https://test.invalid")
    assert request(app,"GET",read)[0]==404
    assert request(app,"GET",upload)[0]==401
    assert request(app,"POST",read,b.fake.post)[0]==401
    assert request(app,"POST",upload,b"invalid")[0]==400
    assert request(app,"POST",upload,b.fake.post,size=4096)[0]==413
    assert request(app,"POST",upload,b.fake.post)[0]==204
    code,headers,data=request(app,"GET",read)
    assert code==200 and json.loads(data)["frame"].encode()==b.fake.post
    assert (Path(path)/"latest.json").stat().st_mode & 0o077==0
    assert "Access-Control-Allow-Origin" not in headers
    assert "Access-Control-Allow-Origin" not in request(app,"OPTIONS","",origin="https://xx.invalid")[1]
    assert request(app,"OPTIONS","",origin="https://test.invalid")[1]["Access-Control-Allow-Origin"]=="https://test.invalid"
    assert request(app,"DELETE",read)[0]==405
    assert request(app,"GET",read,url="/other")[0]==404
    print("PASS  private inbox, authentication, method, origin, frame validation")
    return app

GATT=r"""
let peer=new EventTarget(),notify=new EventTarget(),mockOn=false;
notify.startNotifications=async()=>notify;
let writer={writeValueWithResponse:async part=>{
 if(part.byteLength>20)throw Error('oversized ATT');
 const line=await mt_write(new TextDecoder().decode(part));
 const buf=new TextEncoder().encode(line);
 for(let i=0;i<buf.length;i+=17){
  notify.value=new DataView(buf.slice(i,i+17).buffer);
  notify.dispatchEvent(new Event('characteristicvaluechanged'))
 }
}};
let mockService={getCharacteristic:async id=>{
 if(id===0xea01)return notify;if(id===0xea02)return writer;
 throw Error('wrong characteristic')
}};
peer.gatt={connected:false,
 connect:async()=>{await mt_connect();peer.gatt.connected=true;return peer.gatt},
 disconnect:()=>{peer.gatt.connected=false;peer.dispatchEvent(new Event('gattserverdisconnected'))},
 getPrimaryService:async id=>{if(id===0xfa00)return mockService;throw Error('wrong service')}
};
Object.defineProperty(navigator,'bluetooth',{value:{requestDevice:async o=>{
 if(o.filters[0].namePrefix!=='MiaoTag'||o.optionalServices[0]!==0xfa00)throw Error('wrong filter');
 return peer
}}});
"""

def browser_test(b, app):
    f=b.fake
    with sync_playwright() as p:
        c=p.chromium.launch(channel="chrome",headless=True)
        page=c.new_page(viewport={"width":390,"height":844},locale="zh-CN")
        errors=[]
        page.on("pageerror",lambda e:errors.append(str(e)))
        page.expose_function("mt_connect",f.connect)
        page.expose_function("mt_write",b.push)
        page.add_init_script(GATT)
        def route(r):
            assert r.request.url=="https://unit.invalid/v1/latest"
            cred=r.request.headers.get("authorization","").removeprefix("Bearer ")
            status,_,data=request(app,r.request.method,cred,r.request.post_data_buffer or b"")
            r.fulfill(status=status,headers={"Content-Type":"application/json","Access-Control-Allow-Origin":"*"},body=data)
        page.route("https://**/*",route)
        page.goto((ROOT/"index.html").as_uri())
        page.set_default_timeout(15000)
        click=page.click
        expect=page.wait_for_function
        click('[data-tab="settings"]')
        page.fill("#key",f.key.decode())
        page.fill("#endpoint","https://unit.invalid/v1/latest")
        click("#queueFind")
        expect("!busy && document.getElementById('queued').textContent.includes('已排队')")
        code,_,reply=request(app,"POST",b.keys.upload.decode(),f.post)
        assert code==200 and b.wire.open(b.keys,b"C",json.loads(reply)["command"].encode()).op==b"find"
        print("PASS  Browser queues encrypted search via WSGI, Lua verifies and reads")
        click("#remote")
        expect("mode==='remote'&&state.p.lat===31230400")
        assert page.inner_text("#volts")=="3.97"
        assert page.evaluate("state.a")==[1000,-500,250]
        assert page.evaluate("state.p.u")==100
        print("PASS  Lua encrypted POST → receiver → browser Web Crypto, RMC + GGA + DA221")
        click("#connect")
        expect("mode==='ble'&&!busy")
        assert page.inner_text("#link")=="已连接"
        assert page.evaluate("state.hw")=="A8" and page.evaluate("state.nominal")==210
        assert not page.is_visible("#environment")
        assert page.evaluate("state.seq")==1
        assert f.line(b.frame)==b"", "replayed BLE request accepted"
        click("#research summary")
        click("#hours")
        expect("!busy && study?.[0]==='hours'")
        assert page.locator('#tracks span').count()>=1
        click("#capture")
        expect("!busy && study?.[0]==='capture'")
        lines=page.evaluate("study[1]").splitlines()
        assert lines[0]=='elapsed_ms,x_mg,y_mg,z_mg' and len(lines)==41 and lines[-1]=='3900,1000,-500,250'
        assert page.locator('#tracks span').count()==40
        with page.expect_download() as exported:
            click('#saveData')
        assert exported.value.path().read_text().splitlines()==lines
        print('PASS activity graph and BLE short capture to CSV')
        click("#research summary")
        click("#goFence");click("#useFix")
        page.fill("#radius","250");page.fill("#far","850")
        click("#apply");expect("state.f?.r===250 && !busy")
        assert page.evaluate("state.f.far")==850 and f.stored.mt_fence.r==250
        assert page.evaluate("state.zone")=="in"
        assert page.is_visible("#toggleEco") and page.inner_text("#ecoTag")=="标准"
        click("#toggleEco");expect("!busy&&state.eco===true")
        assert f.stored.mt_eco==1 and page.inner_text("#ecoTag")=="省电"
        f.noKV=True
        click("#toggleEco");expect("!busy&&state.err==='storage'&&state.eco===true")
        assert f.stored.mt_eco==1
        f.noKV=False
        click("#toggleEco");expect("!busy&&state.eco===false")
        assert f.stored.mt_eco==0
        assert page.is_visible('#trailPanel') and page.inner_text('#trailTag')=='关闭'
        click('#toggleTrail');expect('!busy&&state.trail===true')
        assert f.stored.mt_trail==1 and '起步' in page.inner_text('#farTime')
        f.noKV=True
        click('#toggleTrail');expect("!busy&&state.err==='storage'&&state.trail===true")
        f.noKV=False
        click('#toggleTrail');expect('!busy&&state.trail===false')
        assert f.stored.mt_trail==0 and page.inner_text('#farTime')=='4G · 20 秒'
        f.advance(6000)
        page.fill("#homeId","02:11:22:33:44:55")
        click("#learnHome");expect("!busy&&state.home?.id==='021122334455'")
        assert f.stored.mt_home==b"021122334455" and f.wifi==1
        assert page.inner_text("#homeTag")=="已保存"
        click("#toggleEco");expect("!busy&&state.eco===true")
        assert page.is_visible("#napChoice") and page.is_enabled("#toggleNap")
        page.once("dialog",lambda d:d.dismiss())
        click("#toggleNap")
        assert not f.stored.mt_nap
        page.once("dialog",lambda d:d.accept())
        click("#toggleNap");expect("!busy&&state.nap===true")
        assert f.stored.mt_nap==1 and page.inner_text("#napTag")=="待机"
        click("#toggleNap");expect("!busy&&state.nap===false")
        assert f.stored.mt_nap==0
        click("#toggleEco");expect("!busy&&state.eco===false")
        print("PASS  BLE opt-in at home, cancellation and disable")
        f.advance(10000)
        page.fill("#homeId","10:11:22:33:44:66")
        click("#learnHome");expect("!busy&&state.err==='weak'")
        assert f.stored.mt_home==b"021122334455" and f.scans==2
        page.once("dialog",lambda d:d.accept())
        click("#dropHome");expect("!busy&&!state.home.id")
        assert f.stored.mt_home==b""
        print("PASS  BLE-only BSSID pairing, weak signal rejection, removal")
        f.noKV=True
        page.fill("#radius","280");click("#apply")
        expect("!busy&&state.err==='storage'")
        assert f.stored.mt_fence.r==250
        f.noKV=False
        page.on("dialog",lambda d:d.accept())
        click("#clear");expect("!busy&&!state.f")
        assert not b.policy.valid(f.stored.mt_fence)
        click('[data-tab="home"]')
        assert page.is_disabled("#beep") and page.evaluate("state.bell===false")
        page.evaluate("command('beep')")
        expect("!busy&&state.err==='muted'")
        assert f.beeps==0
        b.lua.execute(b"require('device').benchBeep=true")
        click("#refresh");expect("!busy&&state.bell")
        click("#beep");expect("!busy")
        assert f.beeps==1 and f.stopped
        click("#beep");expect("!busy&&state.err==='cooldown'");assert f.beeps==1
        f.battery=3649
        click("#refresh");expect("!busy&&state.low")
        assert f.fly and page.is_disabled("#fix") and page.is_disabled("#beep")
        f.battery=3749
        click("#refresh");expect("!busy&&state.low")
        assert f.fly
        f.battery=3750
        click("#refresh");expect("!busy&&!state.low")
        assert not f.fly
        f.hdop=4
        click("#fix");expect("!busy")
        # 持续发送心跳，覆盖 95 秒手动定位窗口，保持每段短于蓝牙空闲上限。
        for _ in range(2):
            f.advance(30000)
            click("#refresh");expect("!busy&&state.busy&&state.zone!=='lost'")
        f.advance(30000)
        click("#refresh");expect("!busy&&!state.busy&&state.zone==='lost'")
        assert page.evaluate("state.p.lat===31230400 && state.failures===1")
        page.evaluate("link.device.gatt.disconnect()")
        expect("mode==='stale'");f.close()
        assert page.is_disabled("#beep")
        click("#connect");expect("mode==='ble'&&!busy")
        assert page.evaluate("state.seq===1")
        click("#connect");f.close();expect("mode==='stale'")
        print("PASS  Web Bluetooth mock ↔ actual Lua handlers, fragmentation, replay rejection, storage failure, default mute, bench beep, weak fix, low battery, reconnect")
        asyncjs="""async args=>{const k=await derive(args.key);
          try {await openFrame(k,'R',args.msg);return false} catch{return true}}"""
        old=f.post.decode()
        for key,msg in [(os.urandom(16).hex(),old),(f.key.decode(),old[:-1]+("b" if old[-1]=="a" else "a")),(f.key.decode(),"D"+old[1:])]:
            assert page.evaluate(asyncjs,dict(key=key,msg=msg))
        assert not errors,errors
        c.close()
        print("PASS  incorrect key, modified authentication tag, wrong frame direction")

def indoor_test(k):
    for motion in [False, True]:
        b=Board(k,home=b"021122334455",start=False)
        f=b.fake
        f.hasfix=False
        f.advance(1740000)
        assert f.sat_starts==5 and f.count==4 and f.scans==0 and f.gps
        if motion:
            f.wake()
            f.hasfix=True
            f.lock_ms=65000
        f.advance(28000)
        assert bool(f.gps)==motion
        if motion:
            f.advance(40000)
            assert not f.gps and f.count==5 and b.unpack(f.post)['zone']=='in'
        else:
            assert b.unpack(f.post)['zone']=='lost' and 'p' not in b.unpack(f.post)
            f.wake()
            f.advance(6000)
            assert f.gps and f.sat_starts==6
            f.advance(32000)
            assert f.gps
    print('PASS  cold indoor budget, no synthetic home fix, motion during short search and retry sleep')

def wifi_test(k):
    def sample(offset=0):
        return Board(k,home=b"021122334455",offset=offset)
    normal=sample()
    f=normal.fake
    first=f.post
    f.advance(910000)
    assert f.scans==1 and f.post==first and f.count==1 and f.wifi==0 and not f.gps
    f.advance(910000)
    assert f.scans==2 and f.count==1 and f.post==first and not f.gps
    f.advance(910000)
    assert f.scans==3 and f.count==1 and not f.gps
    f.advance(910000)
    assert f.scans==3 and f.count==2 and not f.gps
    # A weak second observation or motion immediately invalidates the deferral.
    weak=sample().fake
    weak.advance(910000)
    weak.strength=-68
    weak.advance(910000)
    assert weak.count==2 and weak.scans==2
    wake=sample().fake
    wake.advance(1820000)
    wake.wake()
    wake.advance(13000)
    assert wake.sat_starts==2 and wake.count==1 and wake.scans==2
    data=normal.unpack(f.post)
    assert 'home' not in data and '021122334455' not in str(data)
    for flag,v in [('strength',-68),('throwScan',True),('timeoutScan',True)]:
        f=sample().fake
        f[flag.encode()]=v
        f.advance(925000)
        assert f.count==2 and f.scans==1 and not f.gps and f.wifi==0,flag
        f.advance(905000)
        assert f.count==3 and f.scans==1 and not f.gps,flag
    # A missing router must not keep the radio scanning or suppress any GNSS fixes.
    b=sample()
    f=b.fake
    f.strength=-82
    f.advance(9*906000+16000)
    assert f.scans==3 and f.count==10
    f.strength=-52
    f.advance(6*906000)
    assert f.scans==4 and f.count==15
    f.advance(2*906000)
    assert f.scans==6 and f.count==15
    print('PASS  missing Wi-Fi backs off at 30/60/120 min and recovers without skipping GNSS on scan misses')
    f=sample().fake
    f.battery=3500
    f.advance(915000)
    assert f.count==1 and f.scans==0 and f.fly
    for d in [120,145,280,600]:
        f=sample(d).fake
        f.advance(915000)
        assert f.scans==0 and f.count>=2
    f=sample().fake
    f.advance(910000)
    f.wake()
    f.advance(13000)
    assert f.scans==1 and f.sat_starts==2 and f.count==1 and f.wifi==1
    f=sample().fake
    f.advance(910000)
    f.hasfix=False
    f.advance(2900000)
    assert f.scans==3 and f.count>=2
    f=sample().fake
    f.scanDelay=4000
    f.advance(900000)
    assert f.scans==1
    f.wake()
    f.advance(14000)
    assert f.wifi==1 and f.sat_starts==2 and f.count==1
    print("PASS  Normal Home Wi-Fi defers three times at most, no stale repost or BSSID leak, weak/error/timeout, voltage, motion during and after scan, edge, outside, GNSS loss")

if __name__=="__main__":
    k=os.urandom(16).hex()
    board=Board(k)
    assert board.fake.count==1
    assert board.fake.authorization==b"Bearer "+board.keys.upload
    assert board.unpack(board.fake.post)["p"]["lon"]==121473700
    policy_test(board)
    indoor_test(k)
    wifi_test(k)
    local=Board(k,False)
    assert local.fake.fly and not local.fake.post
    local.fake.advance(210000)
    assert local.fake.wifi==0
    local.fake.wake()
    local.fake.advance(4000)
    assert local.fake.wifi==1
    local.fake.advance(80000)
    assert local.fake.wifi==0
    missing=Board(k,True,False)
    assert missing.fake.fly and not missing.fake.post
    print("PASS  near-only configuration, missing CA fails closed, BLE duty cycle")
    with tempfile.TemporaryDirectory() as tmp:
        app=receiver_test(board,tmp)
        browser_test(board,app)
    print("PASS  offline test suite completed")
