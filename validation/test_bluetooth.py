"""与真实时间线共享的 BLE 单实例、断连、清理和重新注册测试。"""
from test_eco import pair, boot

def windows():
    b=boot()
    f=b.fake
    assert f.btInit==f.btOpen==1 and f.adv
    f.advance(192000)
    assert not f.btLive and f.btStop==1 and f.wifi==0
    f.advance(394000)
    assert f.adv and f.btOpen==2 and not f.btBusy
    # 排队的旧事件不得清空新连接。
    cmd=pair(b)
    f.oldCallback(f.oldDevice,2,b.table())
    assert cmd(1,b"status")['seq']==1
    f.advance(34000)
    f.close()
    f.advance(500)
    assert f.adv and f.btInit==2
    cmd=pair(b)
    assert cmd(1,b"status")['seq']==1
    f.close()
    f.advance(28000)
    assert not f.btLive and f.btStop==2 and not f.btBusy
    f.advance(840000)
    # 热点首次复核后转为 600 s 周期，额外一轮在 1380 s 结束。
    assert f.btOpen==3 and f.btStop==3 and f.wifi==0,(f.btOpen,f.btStop,f.wifi)
    print("PASS duty windows, stale callback, authenticated reconnect and clean close")
def timeouts():
    for delay in (None,50,3100):
        b=boot()
        f=b.fake
        f.dropSilent=delay is None
        f.dropLag=delay
        f.connect()
        f.advance(27000)
        assert f.btStop==1 and f.btDrop==1 and f.adv and f.btInit==2
        command=pair(b)
        assert command(1,b"status")['seq']==1
        f.advance(70000)
        assert not f.conn and f.btDrop==2 and f.btStop==2 and f.btBusy==0
    print("PASS no handshake, idle session, late and missing disconnect events")
def failures():
    for field in ('failObject','failGatt','failAdv','failFree'):
        b=boot(start=False)
        f=b.fake
        setattr(f,field,True)
        f.advance(595000)
        assert f.adv and f.btBusy==0 and f.btInit==f.btStop+1,(field,f.btBusy,f.btInit)
        command=pair(b)
        assert command(1,b"status")['seq']==1
    print("PASS BLE allocation, GATT, advertising and deinit failures recover without duplicate init")
if __name__=='__main__':
    windows();timeouts();failures()
