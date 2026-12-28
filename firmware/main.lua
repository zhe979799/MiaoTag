PROJECT="MiaoTag"
VERSION="008.000.000"
sys=sys or require("sys")
local activity=require("activity")
local policy=require("policy")
local wire=require("wire")
local board=require("board")
local wifi=require("radio")
local conf=require("device") -- 在手机页面的设备设置中生成，每台一份
local keys=wire.keys(conf.key)
local function now()
    -- ticks2(2) 把秒数拆成百万秒与余秒，两段都要保留。
    local high,low=mcu.ticks2(2)
    return high*1000000+low
end
local function call(fn,...)
    local ok,v=pcall(fn,...)
    if ok then return v end
end
local function round(n) return math.floor(n+0.5) end
local function voltage()
    adc.open(adc.CH_VBAT)
    local mv=adc.get(adc.CH_VBAT)
    adc.close(adc.CH_VBAT)
    if mv and mv>2400 and mv<4800 then return round(mv) end
end
local extension=conf.sht40==true and require("sht40")
local kv=fskv and call(fskv.init)
local fence=kv and call(fskv.get,"mt_fence")
local home=kv and call(fskv.get,"mt_home")
local function credentials(v)
    return type(v)=="table" and wifi.valid(v.id) and type(v.ssid)=="string" and #v.ssid>0
        and #v.ssid<=32 and not v.ssid:find("%z") and type(v.pass)=="string"
        and #v.pass>=8 and #v.pass<=63 and not v.pass:find("%z")
end
local sta=credentials(home) and home or nil
if sta then home=sta.id end
local stationBusy,hold,netRetry,netState=false,false,0,nil
local eco=kv and call(fskv.get,"mt_eco")==1 or false
if not wifi.valid(home) then home=nil end
local sequence
local findUntil,ack,lastHome=0,kv and call(fskv.get,"mt_cmd8") or nil,nil
local function seeking() return now()<findUntil end
local deferred,force,scanAt,skips=false,false,-100,0
local lastRSSI,lastScan
local noAP,retryAt=0,0
if not policy.valid(fence) then fence=nil end
local url=conf.endpoint or ""
local ca,configErr
if url~="" then
    ca=call(io.readFile,"/luadb/server_ca.crt")
    if not url:match("^https://") or not ca or not ca:find("BEGIN CERTIFICATE") then
        configErr,url="config",""
        log.warn("MiaoTag","HTTPS endpoint and server_ca.crt required")
    end
end
-- 重刷本地版本后不要显示先前远传版本的长时开关。
local trail=url~="" and kv and call(fskv.get,"mt_trail")==1 or false
local pos,accel,fixAt,lastZone,measuring,sensorFault
local mv,cloud=nil,configErr or (url=="" and "off" or "ready")
local low,flight,wakeUntil=false,nil,0
-- 用户单独允许后，仅在强家庭热点复核且最近的定位已送达时暂离蜂窝。
local nap=url~="" and kv and call(fskv.get,"mt_nap")==1 or false
local resting,reported,priorStrong=false,false,false
local backAt,blockRestUntil=nil,0
local function setRadio()
    local off=low or resting or stationBusy or hold or (url=="" and (configErr~=nil or conf.radioOff==true))
    if off~=flight then
        mobile.flymode(0,off)
        flight=off
    end
end
local function resumeCell()
    if not resting and not hold then return end
    resting,hold=false,false
    if not low then backAt=now() end
    setRadio()
end
local nextPower=0
local movingUntil,nearUntil,due,miss,beepAt,forceAt=0,0,0,0,-30,-30
local function powerCheck()
    local prior=low
    local reading=wifi.execute(voltage)
    nextPower=now()+60
    if reading then
        mv=reading
        if mv<policy.stop then low=true elseif mv>=policy.recover then low=false end
    else
        -- 无可靠电压时关闭定位、蜂窝和鸣叫。等待读数恢复到回充阈值。
        low,mv=true,nil
    end
    if low then
        deferred,skips,backAt=false,0,nil
    elseif prior then
        -- 低压恢复可能由蓝牙任务先观察到，不能用先前的家庭热点继续推迟。
        deferred,skips,force,due=false,0,true,now()
        sys.publish("MT_WAKE")
    end
    if low or mv<policy.save then
        sequence,reported,priorStrong=nil,false,false
        resumeCell()
    end
    setRadio()
end
local function moving() return not accel or now()<movingUntil end
local function near() return now()<nearUntil end
local function plan()
    local zone,d=policy.zone(fence,miss==0 and pos or nil,lastZone)
    if miss>0 then zone="lost" end
    local deep=eco and d and d<=fence.r-75 and accel~=nil
    local sec,cell=policy.plan(zone,near(),moving(),low and 0 or mv,miss,deep,accel~=nil and moving())
    if seeking() and not low and mv and mv>=policy.save then return zone,d,20,true end
    if deferred and not low then sec=(skips+1)*900 end
    local pace=policy.trailDelay(sequence,zone,now())
    return zone,d,pace and math.max(sec,pace) or sec,cell,pace
end
-- 每 15 分钟复核，标准深处最多推迟三轮。Wi-Fi 只延时，不更新坐标或时间。
local function limit()
    local n=policy.deferLimit(fence,pos,eco)
    if n==5 or (n==2 and fence.r-policy.distance(fence,pos)>=75) then return 3 end
    return n
end
local function canDefer()
    if lastHome and now()-lastHome>=3595 then return false end
    if seeking() or not home or force or moving() or low or not mv or mv<policy.save then return false end
    if cloud=="fail" then return false end -- 不能拿重新出现的家庭热点延后失败后的第一次上报
    if not pos or not fixAt or miss>0 or not fence or lastZone~="in" then return false end
    -- 活动后的 120/300 秒复核和故障恢复不可被临时出现的热点代替。
    local age=now()-fixAt
    if age<(skips+1)*900 or age>960+skips*900 then return false end
    return skips<limit()
end
local function skipAtHome()
    if not canDefer() or now()<retryAt or now()-scanAt<10 or not wifi.available() then return false end
    local id=home
    scanAt=now()
    local seen=wifi.scan(id)
    powerCheck()
    if home~=id then return false end
    lastRSSI,lastScan=seen and seen[id],now()
    if not policy.strongEnough(lastRSSI,skips) then
        resumeCell()
        -- 扫描未命中只退避 Wi-Fi。卫星定位和越界上报保持原计划。
        if not policy.strongEnough(lastRSSI,0) then
            noAP=math.min(noAP+1,3)
            retryAt=now()+900*2^noAP
        end
        return false
    end
    noAP,retryAt=0,0
    if not canDefer() then return false end
    -- 同一家庭热点至少连续两轮达到 −60 dBm。每 15 分钟复核，不因休眠续期位置。
    local strong=lastRSSI>=-60
    if not sta and nap and not resting and eco and skips>=1 and strong and priorStrong and reported and
        policy.deferLimit(fence,pos,eco)==5 and now()>=blockRestUntil then
        local level=call(mobile.rsrp)
        if level and level>=-98 and level<=-20 and socket and socket.adapter
            and socket.LWIP_GP and call(socket.adapter,socket.LWIP_GP) then
            resting=true
            setRadio()
        end
    end
    priorStrong=strong
    return true
end
local function snapshot()
    local zone,d,sec,_,pace=plan()
    local radio=call(mobile.rsrp)
    return {v=1,board=board.id,hw=board.hw,ack=ack,finding=seeking() or nil,eco=eco,trail=trail,trailReady=url~="",pace=pace,p=pos, age=fixAt and math.max(0,now()-fixAt), zone=zone,d=d,
        mv=mv, a=accel, sensorFault=sensorFault, motion=accel and moving() or false, f=fence, period=sec,
        rsrp=radio and radio>=-150 and radio<=-20 and radio or nil, net=cloud,
        postponed=deferred, busy=measuring or false, failures=miss, low=low, bell=conf.benchBeep==true}
end
local function measure(forced)
    libgnss.clear()
    uart.setup(2,115200)
    pm.power(pm.GPS,true)
    libgnss.bind(2)
    local start,prev,firstH,firstT=now()
    local timeout=policy.searchWindow(pos~=nil,miss,moving(),forced)
    local best
    local settled=eco and not forced and miss==0 and policy.deferLimit(fence,pos,eco)==5
    while now()-start<timeout do
        sys.wait(1000)
        if now()>=nextPower then powerCheck() end
        if low then return end
        if force or (timeout<45 and moving()) then timeout=95 end
        if libgnss.isFix() then
            local r,g=libgnss.getRmc(1),libgnss.getGga(1)
            if policy.fixValid(r,g) and r.sec~=prev then
                prev=r.sec
                local t=now()
                local p={lat=(r.lat+5)//10,lon=(r.lng+5)//10,sat=g.satellites_tracked,hdop10=round(g.hdop*10)}
                p.utc=policy.utc(r)
                local h=type(g.altitude)=="number" and g.altitude>=-12000 and g.altitude<=100000 and g.altitude or nil
                if not firstT then
                    firstH,firstT=h,t
                    -- 短窗口最后一秒才出首帧也保留取样时间，整体不超过 95 秒。
                    timeout=math.min(95,math.max(timeout,t-start+5))
                end
                p.alt=h and round(h*10)
                p.speed,p.e,p.n,p.u=policy.velocity(r.speed,r.course,firstH and h and h-firstH,t-firstT)
                best={p=p,t=t}
                -- 仅在两次坐标都深入围栏且静止时缩短跟踪，不为短采样生成垂直速度。
                if t-firstT>=5 or (t-firstT>=2 and settled and not force and not moving()
                    and policy.deferLimit(fence,p,eco)==5) then break end
            end
        end
    end
    if best and now()-best.t<=3 then return best end
end
-- 仅接受两种有时间界限的控制，不执行任意载荷。无可信时钟时保持本地策略。
local function downlink(body)
    if not kv or type(body)~="string" or #body>2400 then return end
    local msg=call(json.decode,body)
    if type(msg)~="table" or type(msg.command)~="string" then return end
    local c=call(wire.open,keys,"C",msg.command)
    if type(c)~="table" or c.v~=1 or (c.op~="find" and c.op~="auto") then return end
    local at=c.at
    local utc=os.time()
    if type(at)~="number" or not math.tointeger(at) or at<1700000000 or at>utc+60
        or utc-at>=7200 or (ack and at<=ack) then return end
    if not call(fskv.set,"mt_cmd8",at) or call(fskv.get,"mt_cmd8")~=at then return end
    ack=at
    findUntil=c.op=="find" and now()+900 or 0
    sequence,lastHome=nil,nil
    due=math.min(due,now()+2)
end
local function deliver(adapter)
    local data=wire.seal(keys,"R",snapshot())
    local code,_,body=http.request("POST",url,{["Content-Type"]="text/plain",Authorization="Bearer "..keys.upload},
        data,{timeout=12000,adapter=adapter},ca).wait()
    if type(code)~="number" or code<200 or code>=300 then return false end
    if code==200 then downlink(body) end
    return true
end
local function post()
    local profile=sta
    local z=plan()
    if profile and now()>=netRetry and not low and mv>=policy.save and z~="out" and z~="far" and z~="edge" then
        local seen=wifi.scan()
        if profile==sta and seen and policy.strongEnough(seen[profile.id],0) then
            local sent=wifi.transmit(profile,function(adapter)
                if low or profile~=sta then return false end
                stationBusy=true
                setRadio()
                return deliver(adapter)
            end)
            local switched=stationBusy
            stationBusy=false
            if sent then
                hold=profile==sta and not low and not moving() and lastZone=="in" and miss==0
                netState,netRetry="wifi",0
                if not hold and not low then backAt=now() end
                setRadio()
                return "ok"
            end
            if switched and not low then backAt=now() end
            if sta==profile then netRetry,netState=now()+1800,"fallback" end
        elseif profile==sta then
            netRetry,netState=now()+300,"absent"
        end
    end
    resumeCell()
    setRadio()
    if backAt then
        -- 登网与搜星并行。只对本轮暂离恢复等待，不阻塞定位任务以外的协程。
        local startBack=backAt
        local deadline=startBack+30
        backAt=nil
        while now()<deadline and not low and not call(socket.adapter,socket.LWIP_GP) do
            sys.waitUntil("IP_READY",1000)
        end
        if now()-startBack>20 then
            -- 确认网络就绪慢时，重复离网可能比保持联网更费电。
            blockRestUntil=now()+21600
        end
        if low or not call(socket.adapter,socket.LWIP_GP) then return "fail" end
    end
    if low or flight then return "fail" end
    return deliver(socket.LWIP_GP) and "ok" or "fail"
end
local function locate()
    while true do
        if now()>=nextPower and now()<due then
            powerCheck()
        end
        if now()>=due then
            powerCheck()
            deferred=skipAtHome()
            skips=deferred and skips+1 or 0
            if not deferred then
                if not hold or moving() or force or now()<netRetry then resumeCell() end
                reported,priorStrong=false,false
            end
            if low then
                deferred,skips=false,0
                due=math.min(now()+900,lastHome and lastHome+3600 or math.huge)
            elseif deferred then
                due=math.min(now()+900,lastHome and lastHome+3600 or math.huge)
            else
                local manual=force
                force=false
                measuring=true
                wifi.acquire()
                local best=call(measure,manual)
                force=false
                pm.power(pm.GPS,false)
                uart.close(2)
                wifi.release()
                measuring=false
                if best then
                    pos,fixAt,miss=best.p,best.t,0
                    lastZone=policy.zone(fence,pos,lastZone)
                else
                    miss=miss+1
                end
                powerCheck()
                local zone,_,sec,send=plan()
                if zone~="in" or moving() then resumeCell() end
                local extended=trail and send and url~="" and not low and mv>=policy.save
                    and best and (zone=="out" or zone=="far")
                if not extended or manual or (sequence and sequence.zone~=zone) then sequence=nil end
                local readyAt=now()
                due=readyAt+sec
                -- 实际定位继续进行。围栏深处活动不需要每次都发，首次离开、边缘和失锁立即报告。
                local inside=best and zone=="in" and fence and fence.r-policy.distance(fence,pos)>=75 and accel
                if not inside then lastHome=nil end
                if inside and (moving() or not home) and not manual and not seeking() and lastHome and now()-lastHome<3595 then
                    due=math.min(due,lastHome+3600)
                    send=false
                end
                if send and not low and url~="" then
                    local postedFence=fence
                    local rejoining=backAt~=nil
                    local old=ack
                    cloud=wifi.execute(post) or "fail"
                    if cloud=="ok" and inside and not seeking() and old==ack then lastHome=now() else lastHome=nil end
                    reported=best~=nil and cloud=="ok" and not low and not force and postedFence==fence
                    if rejoining and cloud~="ok" and not low then
                        -- 在家登记失败也要提前重试。六小时内不再主动离网。
                        blockRestUntil=now()+21600
                        due=math.min(due,now()+60)
                    end
                    if extended and not seeking() and cloud=="ok" and trail and not force and postedFence==fence
                        and not low and mv and mv>=policy.save then
                        sequence=sequence or {zone=zone,first=now(),count=0}
                        sequence.count=sequence.count+1
                    else
                        -- 失锁、上传失败或更新配置时取消长间隔。原有低压保护不变。
                        sequence=nil
                        local _,_,retry=plan()
                        due=math.min(due,readyAt+retry)
                    end
                end
            end
        end
        sys.waitUntil("MT_WAKE",math.max(1000,math.min(60000,(due-now())*1000)))
    end
end
-- 模组内置 DA221，I²C 总线由 board.lua 指定，±2 g，使用 WAKEUP2 触发。采样仍会定期复查。
local function moved()
    local was=moving()
    movingUntil=now()+90
    -- 在 5 秒的定位准备窗口以前启动重入网。
    resumeCell()
    if not was and not low then
        wakeUntil=now()+25
        sys.publish("MT_IO")
    end
    if not was and not measuring and not low and (not mv or mv>=policy.save) then
        due=math.min(due,now()+(near() and not deferred and pos and miss==0 and 600 or 5))
        deferred,skips=false,0
        sys.publish("MT_WAKE")
    end
end
local function readxyz()
    if not i2c.send(board.bus,0x27,0x02,1) then return end
    local raw=i2c.recv(board.bus,0x27,6)
    -- 断线可能整帧为 0 或 FF。即使恰逢近失重，也不能用这帧证明静止。
    if type(raw)~="string" or #raw~=6 or raw==string.rep("\0",6) or raw==string.rep("\255",6) then return end
    local a={}
    for i=1,6,2 do
        local x=(raw:byte(i+1)<<4) | (raw:byte(i)>>4)
        if x>=2048 then x=x-4096 end
        a[#a+1]=round(x*1000/1024)
    end
    return a
end
local function setupSensor()
    if board.sensorPower then gpio.setup(board.sensorPower,1,gpio.PULLUP) end
    sys.wait(100)
    if i2c.setup(board.bus,i2c.SLOW)~=1 then return end
    if not i2c.send(board.bus,0x27,{0x00,0x24},1) then return end
    sys.wait(50)
    if not i2c.send(board.bus,0x27,0x01,1) then return end
    local id=i2c.recv(board.bus,0x27,1)
    if not id or id:byte(1)~=0x13 then log.warn("DA221","unavailable") return end
    for _,pair in ipairs({{15,0},{16,4},{17,0},{0x16,0x87},{0x19,4},{0x27,1},{0x28,0x33},{0x20,0},{0x21,2}}) do
        if not i2c.send(board.bus,0x27,pair,1) then return end
    end
    gpio.setup(gpio.WAKEUP2,function() sys.publish("MT_MOVE") end)
    return true
end
local function sensor()
    local ready,retry=false,15
    while true do
        if not ready then ready=wifi.execute(setupSensor) end
        local v=ready and wifi.execute(readxyz)
        activity.observe(now(),v)
        if not v then
            local stationary=not moving()
            local pending=deferred or resting
            accel,sensorFault,ready=nil,true,false
            reported,priorStrong=false,false
            deferred,skips=false,0
            resumeCell()
            if (pending or stationary) and not low and mv and mv>=policy.save and not measuring then
                -- 原本可能要等 15 分钟。失去静止证据时先按运动状态复核。
                due=math.min(due,now()+(pending and 0 or 5))
                sys.publish("MT_WAKE")
            end
            sys.wait(retry*1000)
            retry=math.min(120,retry*2)
        else
            if sensorFault then
                -- 恢复后短时保守跟踪，避免故障期间漏掉运动。
                movingUntil=now()+90
            elseif accel and math.abs(v[1]-accel[1])+math.abs(v[2]-accel[2])+math.abs(v[3]-accel[3])>185 then
                moved()
            end
            accel,sensorFault,retry=v,nil,15
            -- 只在家庭热点已确认、围栏深处且省电静止时放宽轮询。中断优先。
            local quiet=eco and deferred and not moving() and not low and not near()
                and policy.deferLimit(fence,pos,eco)==5
            if sys.waitUntil("MT_MOVE",near() and 1200 or (quiet and 30000 or 7000)) then moved() sys.wait(350) end
        end
    end
end
local function perform(req)
    if req.op=="nap" then
        if type(req.f)~="table" or type(req.f.on)~="boolean" then return "range" end
        if req.f.on then
            if url=="" then return "endpoint" end
            if not eco or not home or not fence or fence.r<75 then return "homeSetup" end
        end
        if nap==req.f.on then return end
        local val=req.f.on and 1 or 0
        if not kv or not call(fskv.set,"mt_nap",val) or call(fskv.get,"mt_nap")~=val then return "storage" end
        nap=req.f.on
        if not nap then resumeCell() end
        return
    end
    if req.op=="trail" then
        if type(req.f)~="table" or type(req.f.on)~="boolean" then return "range" end
        if req.f.on and url=="" then return "endpoint" end
        if trail==req.f.on then return end
        local val=req.f.on and 1 or 0
        if not kv or not call(fskv.set,"mt_trail",val) or call(fskv.get,"mt_trail")~=val then return "storage" end
        trail,sequence=req.f.on,nil
        if not trail and not measuring then
            local _,_,retry=plan()
            due=math.min(due,now()+retry)
            sys.publish("MT_WAKE")
        end
        return
    end
    if req.op=="eco" then
        if type(req.f)~="table" or type(req.f.on)~="boolean" then return "range" end
        if eco==req.f.on then return end
        local val=req.f.on and 1 or 0
        if not kv or not call(fskv.set,"mt_eco",val) or call(fskv.get,"mt_eco")~=val then return "storage" end
        eco=req.f.on
        if not eco then resumeCell() end
        if not eco and deferred and not measuring and not low then
            deferred,skips,force,due=false,0,true,now()
            sys.publish("MT_WAKE")
        elseif not eco and not measuring and not low and moving() then
            due=math.min(due,now()+120)
            sys.publish("MT_WAKE")
        end
        return
    end
    if req.op=="home" or req.op=="forgetHome" then
        local id,profile
        if req.op=="home" then
            if low then return "battery" end
            if not wifi.available() then return "unsupported" end
            id=type(req.f)=="table" and req.f.id
            if not wifi.valid(id) then return "address" end
            id=id:upper()
            if req.f.ssid~=nil or req.f.pass~=nil then
                if not credentials(req.f) then return "credentials" end
                if not wifi.canJoin() then return "unsupported" end
                if url=="" then return "endpoint" end
                profile={id=id,ssid=req.f.ssid,pass=req.f.pass}
            end
            if now()-scanAt<10 then return "cooldown" end
            scanAt=now()
            local seen=wifi.scan(id)
            if not seen then return "scan" end
            if not seen[id] or seen[id]<-67 then return "weak" end
            lastRSSI,lastScan=seen[id],now()
        end
        local stored=kv and call(fskv.set,"mt_home",profile or id or "") and call(fskv.get,"mt_home")
        if (profile and (not credentials(stored) or stored.id~=id or stored.ssid~=profile.ssid or stored.pass~=profile.pass))
            or (not profile and stored~=(id or "")) then
            lastRSSI,lastScan=nil,nil
            return "storage"
        end
        home,sta,netState,netRetry=id,profile,nil,0
        priorStrong=false
        resumeCell()
        noAP,retryAt=0,0
        if not home then lastRSSI,lastScan=nil,nil end
        lastHome=nil
        if deferred and not measuring then
            deferred,force,due=false,true,now()
            sys.publish("MT_WAKE")
        end
        return
    end
    if req.op=="set" or req.op=="clear" then
        local f
        if req.op=="set" then
            if not policy.valid(req.f) then return "range" end
            f={lat=req.f.lat,lon=req.f.lon,r=req.f.r,far=req.f.far}
        end
        if not kv or not call(fskv.set,"mt_fence",f or {}) then return "storage" end
        local saved=call(fskv.get,"mt_fence")
        if type(saved)~="table" then return "storage" end
        if f then
            for k,v in pairs(f) do if saved[k]~=v then return "storage" end end
        elseif policy.valid(saved) then return "storage" end
        fence,lastZone,deferred,force,sequence=f,nil,false,true,nil
        lastHome=nil
        reported,priorStrong=false,false
        resumeCell()
        if not measuring then due=now() sys.publish("MT_WAKE") end
    elseif req.op=="beep" then
        if conf.benchBeep~=true then return "muted" end
        if now()-beepAt<12 then return "cooldown" end
        if low then return "battery" end
        beepAt=now()
        if not pwm.open(1,4000,25,0,100) then return "pwm" end
        wifi.acquire()
        sys.timerStart(function()
            call(pwm.close,1)
            wifi.release()
        end,160)
    elseif req.op=="fix" then
        if low then return "battery" end
        if measuring then
            sequence=nil
            force=true
        else
            if now()-forceAt<25 then return "cooldown" end
            forceAt,due,force,deferred,sequence=now(),now(),true,false,nil
            resumeCell()
            sys.publish("MT_WAKE")
        end
    elseif req.op~="status" then return "unknown" end
end
local blePort=require("peripheral")
sys.taskInit(function()
    wifi.acquire(true) -- 开机广播与传感器配置共用第一个常规窗口
    if conf.usbOff then pm.power(pm.USB,false) end
    powerCheck()
    -- 台架 USB 调试版保留常规模式，供电测量前要恢复 usbOff=true。
    if conf.usbOff then wifi.release() end
    sys.taskInit(sensor)
    sys.taskInit(locate)
    blePort.run(keys,now,function(req)
        nearUntil=now()+50
        powerCheck()
        if req.op=="hours" then return activity.hours(now()) end
        if req.op=="capture" then
            return activity.capture(now(),function() return wifi.execute(readxyz) end,
                function() return accel~=nil and not low and mv and mv>=policy.save end)
        end
        if req.op=="samples" then return activity.page(req.f) end
        local err=perform(req)
        local s=snapshot()
        -- 家庭路由标识只发给已认证的 BLE 会话，不放入 4G 上报。
        s.home={available=wifi.available(),id=home,rssi=lastRSSI,retry=math.max(0,retryAt-now()),
            age=lastScan and math.max(0,now()-lastScan),deferred=deferred,skips=skips}
        if extension and not low then s.env=wifi.execute(extension.read,board.expansionBus,now) end
        if sta then s.home.sta=netState or "saved";s.home.off=flight end
        s.home.limit=limit()
        s.nap,s.resting,s.napBlocked=nap,resting,now()<blockRestUntil
        s.nominal=board.nominal_mAh
        s.nextCheck=math.max(0,due-now())
        s.err=err
        return s
    end,function()
        nearUntil=0
        -- 已认证的手机掉线后留一个短回连窗口，不必等下一个周期。
        if not low then wakeUntil=math.max(wakeUntil,now()+20) end
        if not measuring and (not mv or mv>=policy.save) and moving() then
            due=math.min(due,now()+30)
            sys.publish("MT_WAKE")
        end
    end,function(elapsed)
        if deferred and not moving() and not low and now()>=wakeUntil and elapsed>=180 then
            local period=resting and 900 or (eco and 600 or 420)
            return (elapsed-180)%period>=period-12
        end
        return policy.advertise(elapsed,moving(),now()<wakeUntil,low,eco)
    end)
end)
sys.run()
