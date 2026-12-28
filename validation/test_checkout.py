"""独立首检 Lua 文件，模拟不完整底层、静置、无星、掉电与两次 BLE 初始化。"""
from pathlib import Path
from lupa import LuaRuntime
R=Path(__file__).resolve().parents[1]
check=R/'fixture/Check'
def trial(command='',status='FAIL'):
    lua=LuaRuntime(encoding=None,unpack_returned_tuples=True)
    lua.execute((R/'validation/mock.lua').read_bytes())
    lines=[]
    lua.globals().log.info=lambda *s:lines.append(' '.join(str(q,'utf8') if isinstance(q,bytes) else str(q) for q in s))
    lua.execute(b"""
        crypto={trng=function()end,hmac_sha256=function()end,cipher_encrypt=function()end,cipher_decrypt=function()end}
        json={encode=function()end,decode=function()end}
    """)
    lua.execute(command.encode())
    lua.execute((check/'main.lua').read_bytes())
    f=lua.globals().fake
    f.advance(105000)
    assert lines[-1]=='A7CHECK END '+status,lines
    assert f.fly and not f.gps and not f.wifi and f.btStarts==0 and not f.count and not f.scans and not f.beeps
    assert f.btBusy==0 and not f.io_err and not list(f.stored.keys())
    summary='\n'.join(lines)
    assert '312304' not in summary and '121473' not in summary
    return summary,f
def test():
    assert (check/'pins_Air8000.json').read_bytes()==(R/'firmware/pins_Air8000.json').read_bytes()
    out,f=trial('fake.lock_ms=80000','PASS')
    assert f.btStop==2 and f.btInit==2 and 'PASS GNSS_s 80' in out and 'PASS DA221_mg' in out
    assert 'FAIL API bluetooth.deinit' in trial('bluetooth.deinit=nil')[0]
    assert 'FAIL API crypto.cipher_encrypt' in trial('crypto.cipher_encrypt=nil')[0]
    for expr in ('fake.noBus=true','fake.badChip=true','fake.noSensor=true','fake.badAccel=string.rep(string.char(255),6)'):
        out,f=trial(expr)
        assert 'FAIL DA221_mg' in out and f.btInit==0 and f.sat_starts==0
    out,f=trial('fake.battery=3749')
    assert f.btInit==0 and f.sat_starts==0 and 'FAIL VBAT_mV' in out
    out,f=trial('fake.hasfix=false;sys.timerStart(function() fake.battery=3720 end,12000)')
    assert 0<f.sat_ms<18000 and 'FAIL VBAT_mV' in out
    assert 'FAIL BLE_CYCLE 1' in trial('fake.failAdv=true;fake.failFree=true')[0]
    assert 'FAIL BLE_CYCLE 1' in trial('fake.failGatt=true')[0]
    assert 'FAIL RUNTIME' in trial('fake.gnssError=true')[0]
    out,f=trial('fake.hdop=4','CHECK')
    assert 'GNSS_s TIMEOUT' in out and f.sat_ms==95000
    print('PASS bench script, 2 BLE cycles without advertising, voltage gates, DA221, missing APIs, GNSS quality and timeout')
if __name__=='__main__':test()
