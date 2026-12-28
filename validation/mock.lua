-- 仅在桌面验证中使用。模拟调度、串口、卫星接收、I²C、GATT 和网络。
local ms,work=0,{}
fake={battery=3970,latitude=312304000,longitude=1214737000,hasfix=true,tx="",stored={},beeps=0,count=0}
local F=fake
function F.clock_ms()return ms end
F.sat_ms,F.rf_ms,F.scan_ms,F.sat_starts=0,0,0,0
F.awake_ms,F.wakes,F.sleeps,F.io_err=0,0,0,0
local function active()
    if F.power~=0 then
        F.io_err=F.io_err+1
        error("peripheral accessed in low power mode")
    end
end
F.flight_ms,F.attachments=0,0
local function tick(t)
    local delta=t-ms
    if F.fly then F.flight_ms=F.flight_ms+delta end
    if F.power==0 then F.awake_ms=F.awake_ms+delta end
    if F.gps then F.sat_ms=F.sat_ms+delta end
    if F.wifi==1 then F.rf_ms=F.rf_ms+delta end
    if F.scan_end and F.scan_end>ms then F.scan_ms=F.scan_ms+math.min(delta,F.scan_end-ms) end
    ms=t
end
local function nop()end
sys={}
function sys.taskInit(fn)
    work[#work+1]={co=coroutine.create(fn),due=ms}
end
function sys.wait(t)coroutine.yield(t)end
function sys.waitUntil(name,t)return coroutine.yield(t,name)end
function sys.publish(name)
    for _,j in ipairs(work) do
        if name==j.on then j.due,j.woke=ms,true end
    end
end
function sys.timerStart(fn,t)sys.taskInit(function()sys.wait(t)fn()end)end
function F.advance(dt)
    local stop=ms+dt
    local loops=0
    while true do
        local next
        for _,j in ipairs(work) do
            if j.due<=stop and (not next or j.due<next.due) then next=j end
        end
        if not next then break end
        loops=loops+1
        assert(loops<50000,"scheduler busy")
        tick(next.due)
        local ok,d,on=coroutine.resume(next.co,next.woke)
        assert(ok,d)
        next.due,next.on,next.woke=d and ms+d or math.huge,on,false
        assert(F.io_err==0,"attempted IO during sleep")
        if coroutine.status(next.co)=="dead" then
            for i,entry in ipairs(work) do
                if entry==next then table.remove(work,i) break end
            end
        end
    end
    tick(stop)
end
sys.run=nop
log={warn=nop}
mcu={ticks2=function(mode)
    if mode==1 then return ms//1000000,ms%1000000 end
    assert(mode==2)
    local sec=ms//1000+(F.epoch_s or 0)
    return sec//1000000,sec%1000000
end}
fskv={init=function()return true end,get=function(k)return F.stored[k]end,
    set=function(k,v)if F.noKV then return false end F.stored[k]=v return true end}
adc={CH_VBAT=100,open=active,close=active,get=function()active() return F.battery end}
pm={power=function(key,value)
    if key=="power" then
        assert(not F.gps and not F.inPost and F.wifi~=1 and not F.playing,"suspending or resetting busy IO")
        if value==0 then
            assert(F.power~=0,"redundant mode change may reboot radio")
            F.wakes=F.wakes+1
        else
            assert(value==1 and F.power==0)
            F.sleeps=F.sleeps+1
        end
    else active() end
    if key=="gps" and value then F.sat_starts=F.sat_starts+1 F.fix_start=ms end
    F[key]=value
end,WIFI="wifi",USB="usb",GPS="gps",WORK_MODE="power"}
F.strength=-48
F.scans=0
wlan={init=function()assert(F.wifi==1) return true end,scan=function()
    assert(F.wifi==1)
    F.scans=F.scans+1
    if F.throwScan then error('scan error') end
    F.scan_end=ms+(F.timeoutScan and 6000 or F.scanDelay or 500)
    if not F.timeoutScan then
        sys.timerStart(function()
            assert(F.wifi==1,'cut power during scan')
            sys.publish("WLAN_SCAN_DONE")
        end, F.scanDelay or 500)
    end
    return true
end,scanResult=function()
    return {{bssid=string.fromHex("021122334455"),rssi=F.strength},
            {bssid=string.fromHex("101122334466"),rssi=-82}}
end}
mobile={flymode=function(_,off)
    local previous=F.fly
    if F.fly and not off then
        F.attachments=F.attachments+1
        F.ipAt=ms+(F.attachDelay or 0)
        F.attachTime=ms
    end
    F.fly=off
    return previous
end,rsrp=function()if not F.fly then return F.rsrp or -82 end end}
socket={LWIP_GP=0,adapter=function(adapter)
    assert(adapter==0)
    return not F.fly and not F.offline and ms>=(F.ipAt or 0)
end}
uart={setup=function(id,rate)active() assert(id==2 and rate==115200)end,close=active}
gpio={WAKEUP2=2,setup=function(pin,cb)active() if pin==2 then F.wake=cb end end}
i2c={setup=function(bus)
    active()
    if bus==0 then
        F.sensorSetup=(F.sensorSetup or 0)+1
        if F.noBus then return 0 end
    elseif bus==1 and F.noExt then return 0 end
    return 1
end,send=function(bus,addr,value)
    active()
    if bus==0 and addr==0x27 and F.rejectSub then
        if type(value)=="table" then value=value[1] end
        if value==F.rejectSub then return false end
    end
    return true
end,recv=function(bus,addr,len)
    active()
    assert(bus==0 and addr==0x27)
    if len==1 then return string.char(F.badChip and 0xFF or 0x13) end
    if F.noSensor then return "" end
    if F.badAccel then return F.badAccel end
    return string.char(0x00,0x40,0x00,0xe0,0x00,0x10)
end}
libgnss={clear=nop,bind=nop,isFix=function()
    active()
    if F.gnssError then error("mock GNSS setup failure") end
    return F.hasfix and F.gps and ms-F.fix_start>=(F.lock_ms or 0)
end,
    getRmc=function(mode)
        assert(mode==1)
        local r={lat=F.latitude,lng=F.longitude,valid=F.gps_valid==nil or F.gps_valid,speed=2,course=90,sec=ms//1000%60}
        if F.noVelocity then r.speed=nil end
        if F.partialDate then r.year=2026 end
        return r
    end,
    getGga=function()
        return {fix_quality=F.quality or 1,satellites_tracked=F.satellites or 9,hdop=F.hdop or 1.3,altitude=10+ms/1000}
    end}
pwm={open=function(n,f,d,contin,precision)
        assert(n==1 and f==4000 and d==25 and contin==0 and precision==100)
        active() F.playing=true F.beeps=F.beeps+1 F.beepStart=ms return true
    end,
    close=function(n)active() assert(n==1 and ms-F.beepStart==160) F.playing=false F.stopped=true end}
io.readFile=function(_)if F.ca then return "-----BEGIN CERTIFICATE-----" end end
http={request=function(m,u,h,d,opts,ca)
    assert(m=="POST" and u=="https://unit.invalid/v1/latest" and opts.timeout==12000 and ca)
    active()
    F.post=d F.authorization=h.Authorization F.count=F.count+1
    return {wait=function()
        F.inPost=true
        if F.httpDelay then sys.wait(F.httpDelay) end
        F.inPost=false
        if F.throwPost then error("mock upload error") end
        return F.httpCode or 204
    end}
end}
ble={EVENT_CONN=1,EVENT_DISCONN=2,EVENT_WRITE=3,READ=1,WRITE=2,NOTIFY=4,WRITE_CMD=8}
local device
F.btInit,F.btOpen,F.btStop,F.btDrop,F.btBusy,F.btLive,F.btStarts=0,0,0,0,0,false,0
local methods={}
function methods:gatt_create(db)
    assert(self==device and not self.created)
    if F.failGatt then F.failGatt=false return false end
    self.created=true
    assert(db[1]:toHex()=="FA00" and db[2][1]:toHex()=="EA01" and db[3][1]:toHex()=="EA02")
    return true
end
function methods:adv_create(d)
    assert(d.adv_data[2][2]=="MiaoTag-A8")
    return true
end
function methods:adv_start()
    active()
    assert(self==device and not F.adv and not F.conn)
    if F.failAdv then F.failAdv=false return false end
    F.adv=true
    F.btStarts=F.btStarts+1
    return true
end
function methods:adv_stop()
    active()
    assert(self==device and not F.conn)
    F.adv=false
    return true
end
function methods:disconnect()
    active()
    assert(self==device and F.conn)
    F.btDrop=F.btDrop+1
    if not F.dropSilent then
        local callback=F.cb
        sys.timerStart(function()
            if device==self then F.conn=false end
            callback(self,ble.EVENT_DISCONN,{})
        end,F.dropLag or 50)
    end
    return true
end
function methods:write_notify(arg,data)
    assert(self==device and F.conn)
    assert(#data<=20 and arg.uuid_characteristic:toHex()=="EA01")
    F.tx=F.tx..data return true
end
bluetooth={
    init=function()
        active()
        assert(F.wifi==1)
        F.btInit=F.btInit+1
        if F.btLive then F.btBusy=F.btBusy+1 return nil end
        F.btLive=true
        return {ble=function(_,cb)
            assert(not device)
            if F.failObject then F.failObject=false return nil end
            F.cb=cb
            F.btOpen=F.btOpen+1
            device=setmetatable({},{__index=methods})
            return device
        end}
    end,
    deinit=function()
        active()
        assert(F.btLive and F.wifi==1)
        if F.failFree then F.failFree=false return false end
        F.btStop=F.btStop+1
        F.btLive,F.conn,F.adv=false,false,false
        F.oldDevice,F.oldCallback=device,F.cb
        device,F.cb=nil,nil
        return true
    end}
function F.connect()assert(F.wifi==1 and F.adv) F.adv,F.conn=false,true F.cb(device,1,{}) F.advance(10)end
function F.close()F.conn=false F.cb(device,2,{}) F.advance(10)end
function F.push(chunk)
    assert(#chunk<=20)
    F.cb(device,3,{uuid_characteristic=string.fromHex("EA02"),data=chunk})
    F.advance(chunk:find("\n") and 3300 or 5)
    local out=F.tx
    F.tx=""
    return out
end
function F.line(s)
    local out=""
    for i=1,#s,20 do out=out..F.push(s:sub(i,i+19)) end
    return out
end
function string.fromHex(s)return (s:gsub("..",function(x)return string.char(tonumber(x,16))end))end
function string:toHex()return (self:gsub(".",function(c)return ("%02X"):format(c:byte())end))end
package.preload["device"]=function()return {key=F.key,endpoint=F.endpoint,radioOff=true,usbOff=true,sht40=F.sht40}end
