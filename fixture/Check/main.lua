-- A5 工装首检，独立程序。拔出 SIM、限流供电、天线接妥后再开机。保留调试 USB。
PROJECT="MiaoTag_Check"
VERSION="005.000.004"
sys=sys or require("sys")
local fault,waiting,active=0,0,false
local function report(code,item,value)
    if code=="FAIL" then fault=fault+1 elseif code=="CHECK" then waiting=waiting+1 end
    log.info("A5CHECK",code,item,value or "-")
end
local function api()
    local missing=0
    local deps={
        pm="power", mobile="flymode rsrp", gpio="setup", adc="open get close",
        bluetooth="init deinit", wlan="scan scanResult", i2c="setup send recv",
        libgnss="clear bind isFix getRmc getGga", uart="setup close",
        crypto="trng hmac_sha256 cipher_encrypt cipher_decrypt", fskv="init get set",
        json="encode decode", mcu="ticks2", pwm="open close", http="request",
        socket="adapter", string="fromHex toHex", sys="wait waitUntil publish timerStart"
    }
    local function check(lib,member,constant)
        local obj=_G[lib]
        local x=obj and obj[member]
        if x==nil or (not constant and type(x)~="function") then
            missing=missing+1
            report("FAIL","API",lib.."."..member)
        end
    end
    for lib,members in pairs(deps) do
        for field in members:gmatch("%S+") do check(lib,field) end
    end
    for _,a in ipairs({{"adc","CH_VBAT"},{"gpio","WAKEUP2"},{"pm","WORK_MODE"},{"pm","GPS"},
        {"pm","WIFI"},{"socket","LWIP_GP"},{"ble","EVENT_CONN"},{"ble","EVENT_DISCONN"},
        {"ble","EVENT_WRITE"},{"ble","NOTIFY"},{"ble","READ"},{"ble","WRITE"},{"ble","WRITE_CMD"}}) do
        check(a[1],a[2],true)
    end
    if missing==0 then report("PASS","API") end
    return missing==0
end
local function voltage(verbose)
    local ok,mv=pcall(function()
        adc.open(adc.CH_VBAT)
        return adc.get(adc.CH_VBAT)
    end)
    pcall(adc.close,adc.CH_VBAT)
    if not ok or type(mv)~="number" or not (mv>=3750 and mv<=4200) then
        report("FAIL","VBAT_mV",type(mv)=="number" and mv or "NO_ADC")
        return false
    end
    if verbose then report("PASS","VBAT_mV",mv) end
    return true
end
local function sensor()
    gpio.setup(24,1,gpio.PULLUP)
    sys.wait(100)
    if i2c.setup(0,i2c.SLOW)~=1 then return false end
    local function cmd(d) return i2c.send(0,0x27,d,1) end
    if not cmd({0,0x24}) then return false end
    sys.wait(50)
    if not cmd(1) or i2c.recv(0,0x27,1)~=string.char(0x13) then return false end
    for _,reg in ipairs({{15,0},{16,4},{17,0}}) do
        if not cmd(reg) then return false end
    end
    sys.wait(120)
    local sum=0
    for _=1,6 do
        if not cmd(2) then return false end
        local s=i2c.recv(0,0x27,6)
        if type(s)~="string" or #s~=6 then return false end
        local sq=0
        for i=1,6,2 do
            local n=(s:byte(i+1)<<4)|(s:byte(i)>>4)
            if n>=2048 then n=n-4096 end
            sq=sq+n*n
        end
        sum=sum+math.sqrt(sq)*1000/1024
        sys.wait(50)
    end
    local mg=math.floor(sum/6+.5)
    return mg>=750 and mg<=1250,mg
end
local function bluetoothTest()
    pm.power(pm.WIFI,1)
    sys.wait(1400)
    local core
    local ok=pcall(function()
        core=assert(bluetooth.init())
        local dev=assert(core:ble(function() end))
        local function uuid(s) return (string.fromHex(s)) end
        assert(dev:gatt_create({uuid("FA00"),{uuid("EA01"),ble.NOTIFY | ble.READ},
            {uuid("EA02"),ble.WRITE | ble.WRITE_CMD}}))
        -- 只注册属性，不发广播。真正的无线链路用配套程序与手机检查。
    end)
    local released,done=false,false
    if core then
        released,done=pcall(bluetooth.deinit)
        if not released or not done then sys.wait(80) pcall(bluetooth.deinit) end
    end
    pm.power(pm.WIFI,0)
    sys.wait(900)
    return ok and released and done
end
local function gnss()
    libgnss.clear()
    uart.setup(2,115200)
    pm.power(pm.GPS,true)
    libgnss.bind(2)
    for s=1,95 do
        sys.wait(1000)
        if s%5==0 and not voltage(false) then return end
        if libgnss.isFix() then
            local r,g=libgnss.getRmc(1),libgnss.getGga(1)
            if r and r.valid==true and g and (g.fix_quality or 0)>=1 and g.fix_quality<=5
                and (g.satellites_tracked or 0)>=4 and (g.hdop or 0)>0 and g.hdop<=3 then
                report("PASS","GNSS_s",s)
                report("INFO","SAT",g.satellites_tracked)
                return
            end
        end
    end
    report("CHECK","GNSS_s","TIMEOUT")
end
local function run()
    if mobile and mobile.flymode then mobile.flymode(0,true) end
    if not api() then return end
    pm.power(pm.WORK_MODE,0)
    active=true
    pm.power(pm.WIFI,0)
    if not voltage(true) then return end
    local ok,valid,mg=pcall(sensor)
    report(ok and valid and "PASS" or "FAIL","DA221_mg",mg or "NO_DATA")
    if not ok or not valid then return end
    for n=1,2 do
        if not voltage(false) then return end
        if not bluetoothTest() then report("FAIL","BLE_CYCLE",n) return end
        report("PASS","BLE_CYCLE",n)
    end
    if not voltage(false) then return end
    gnss()
end
sys.taskInit(function()
    log.info("A5CHECK","START",VERSION)
    local ok=pcall(run)
    if active then
        if pm.GPS then pcall(pm.power,pm.GPS,false) end
        if pm.WIFI then pcall(pm.power,pm.WIFI,0) end
    end
    if active then pcall(uart.close,2) end
    if not ok then report("FAIL","RUNTIME") end
    log.info("A5CHECK","END",fault>0 and "FAIL" or waiting>0 and "CHECK" or "PASS")
end)
sys.run()
