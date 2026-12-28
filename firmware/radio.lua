-- 蓝牙和 Wi-Fi 共用协处理器。仅在两个使用者都释放后才断电。
local R={}
local bleOn,scanning,powered,ready=false,false,false,false
-- WORK_MODE 1 不适合配置 GPIO 或运行 Wi-Fi。切回 0 时副芯可能重启。
-- 所有有交集的任务共享一次常规模式，最后一个释放后才让主控休眠。
local station=false
local users,awake,pending=0,false,false
function R.acquire(forRF)
    if not awake then
        pm.power(pm.WORK_MODE,0)
        awake=true
        if not forRF then pm.power(pm.WIFI,0) end
    end
    users=users+1
end
function R.release()
    assert(users>0,"unbalanced active period")
    users=users-1
    if users==0 and not pending then
        -- 同一轮采样、定位、上报常连续启动，不在其间反复重启副芯。
        pending=true
        sys.timerStart(function()
            pending=false
            if users==0 then
                pm.power(pm.WORK_MODE,1)
                awake=false
            end
        end,30)
    end
end
function R.execute(fn,...)
    R.acquire()
    local ok,v=pcall(fn,...)
    R.release()
    if ok then return v end
end
local function sync()
    local need=bleOn or scanning or station
    if need~=powered then
        if need then R.acquire(true) end
        pm.power(pm.WIFI,need and 1 or 0)
        if not need then R.release() end
        powered,ready=need,false
        if need then sys.wait(1400) ready=true end
    elseif need and not ready then
        sys.wait(1450)
    end
end
function R.ble(enabled)
    bleOn=enabled
    sync()
end
function R.available()
    return wlan and type(wlan.scan)=="function" and type(wlan.scanResult)=="function" or false
end
function R.valid(id)
    return type(id)=="string" and #id==12 and id:match("^%x+$")~=nil
        and id~="000000000000" and tonumber(id:sub(1,2),16)%2==0
end
local function read()
    sync()
    if wlan.init and wlan.init()==false then return nil end
    if wlan.scan()==false or not sys.waitUntil("WLAN_SCAN_DONE",6000) then return nil end
    local seen={}
    for _,v in ipairs(wlan.scanResult() or {}) do
        local mac=v.bssid
        if type(mac)=="string" and #mac==6 then
            local id=mac:toHex():upper()
            local rssi=tonumber(v.rssi)
            if R.valid(id) and rssi and rssi<0 and rssi>=-110 then
                seen[id]=math.max(seen[id] or -111,math.floor(rssi))
            end
        end
    end
    return seen
end
function R.scan()
    if scanning or station or not R.available() then return nil end
    scanning=true
    local ok,seen=pcall(read)
    scanning=false
    sync()
    if ok then return seen end
end
function R.canJoin()
    return R.available() and type(wlan.connect)=="function" and type(wlan.disconnect)=="function"
        and socket and socket.LWIP_STA~=nil and type(socket.adapter)=="function"
end
-- 只在上报时打开 STA。连接、请求异常与超时共用清理路径。
function R.transmit(saved,send)
    if station or scanning or not R.canJoin() then return false end
    station=true
    local ok,sent=pcall(function()
        sync()
        if wlan.init and wlan.init()==false then return false end
        if wlan.connect(saved.ssid,saved.pass,0,(string.fromHex(saved.id)))==false then return false end
        for _=1,32 do
            if socket.adapter(socket.LWIP_STA) then return send(socket.LWIP_STA) end
            sys.wait(250)
        end
        return false
    end)
    pcall(wlan.disconnect)
    station=false
    sync()
    return ok and sent==true
end
return R
