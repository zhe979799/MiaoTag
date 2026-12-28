"""Run the A8 script under the mock scheduler. Include an authenticated optional I2C1 read."""
from test_system import Board, to_python
import os,json
def boot(**kw):
    return Board(os.urandom(16).hex(),home=b"021122334455",eco=True,**kw)
def pair(b):
    f=b.fake
    f.connect()
    token=f.line(b"?\n").strip()
    assert token[:1]==b"!"
    def command(seq,op,params=None):
        payload=b.table(v=1,seq=seq,nonce=token[1:],op=op,f=params)
        line=b.wire.seal(b.keys,b"B",payload)
        ack=f.line(line+b'\n').strip()
        return to_python(b.wire.open(b.keys,b"D",ack))
    return command
def test_hold():
    b=boot()
    f=b.fake
    first=f.post
    for n in range(3):
        f.advance(906000)
        assert f.scans==n+1 and f.post==first and f.count==1 and not f.gps
    f.advance(906000)
    assert f.post!=first and f.scans==3 and f.count==2 and not f.gps
    assert 'u' not in b.unpack(f.post)['p']
    f=boot().fake
    f.advance(1815000)
    f.strength=-61
    f.advance(915000)
    assert f.scans==3 and f.count==2
    f=boot(offset=76).fake
    f.advance(2730000)
    assert f.scans==2 and f.count==2
    f=boot().fake
    f.advance(3100000)
    assert f.scans==3 and f.count==1
    f.wake()
    f.advance(13000)
    assert f.sat_starts==2 and f.count==1 and not f.gps
    b=boot()
    f=b.fake
    f.advance(2730000)
    f.noSensor=True
    f.advance(17000)
    assert f.count==2 and not f.gps
    assert 'a' not in b.unpack(f.post)
    print('PASS three deferrals require deep margin, verified Wi-Fi and DA221. Motion or absent evidence triggers GNSS')
def test_ceiling():
    b=boot()
    f=b.fake
    f.advance(3000000)
    # Next discovery window. The last motionless position must retain its original age.
    f.advance(164000)
    assert f.wifi==1
    command=pair(b)
    st=command(1,b'status')
    assert st['age']>=3000 and st['postponed'] and st['home']['skips']==st['home']['limit']==3
    assert st['period']==3600 and st['nextCheck']<900 and st['hw']=='A8'
    st=command(2,b'eco',b.table(on=False))
    assert st['eco'] is False and not st['postponed']
    f.advance(12000)
    assert f.sat_starts==2
    print('PASS deferred foreground timestamp and immediate resume after normal mode is restored')
def test_adc():
    b=boot(start=False)
    f=b.fake
    f.battery=None
    f.advance(73000)
    assert not f.gps and f.fly and f.count==0
    f.battery=3749
    f.advance(65000)
    assert f.fly and f.count==0
    f.battery=3750
    f.advance(65000)
    assert not f.fly and f.count==1
    f.battery=None
    f.advance(123000)
    assert f.fly
    print('PASS ADC loss on start or after operation, 3.75 V recovery hysteresis')
def test_ext():
    b=boot(sht40=True)
    f=b.fake
    b.lua.execute(b"""
      local raw=i2c.recv
      i2c.recv=function(bus,addr,len)
        if bus==0 then return raw(bus,addr,len) end
        assert(bus==1 and addr==0x44 and len==6)
        fake.n=(fake.n or 0)+1
        return string.fromHex(fake.bad and "beef93000081" or "beef92000081")
      end
      i2c.send=function(bus,addr,c)
        if bus~=0 then assert(bus==1 and addr==0x44 and c==0xfd) end
        return true
      end
    """)
    command=pair(b)
    s=command(1,b'status')
    assert s['env']=={'temp10':855,'rh10':0},s.get('env')
    f.bad=True
    st=command(2,b'status')
    assert st['env']['age']>=3 and f.n==1
    # 远时、长序号、负坐标、三轴与可选扩展共存，校验模拟串口帧和网页上限。
    st.update(err='unsupported',age=32345678,failures=353649,pace=180,seq=2147483647,
              a=[-2000,-2000,-2000],d=13531986,rsrp=-145,zone='lost',nextCheck=900)
    st['home'].update(rssi=-104,retry=7200,age=9999999,limit=5,skips=5)
    st['p'].update(utc='2026-12-27T18:52:54Z',lon=-179654321,lat=-89432101,alt=99999,
                   sat=33,hdop10=30,speed=2300,n=-1632,e=-2321,u=-3545)
    size=len(json.dumps(st,separators=(',',':')).encode())
    framelen=97+(size//16+1)*32
    assert framelen<=2049 and (framelen+19)//20*38<5000
    print('PASS packed optional status',size,'bytes, frame',framelen,'of 2049 bytes')
    f.advance(31000)
    assert 'env' not in command(3,b'status') and f.n==2
    assert 'env' not in b.unpack(f.post)
    print('PASS optional SHT40 read, cache, CRC rejection, local-only reporting')
if __name__=='__main__':
    test_hold()
    test_ceiling()
    test_adc()
    test_ext()
