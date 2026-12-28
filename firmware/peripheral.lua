local P={}
local radio=require("radio")
local wire=require("wire")
local function uuid(x) return (string.fromHex(x)) end
local service,rx,tx=uuid("FA00"),uuid("EA02"),uuid("EA01")
local db={service,{tx,ble.NOTIFY | ble.READ},{rx,ble.WRITE | ble.WRITE_CMD}}
local arg={uuid_service=service,uuid_characteristic=tx}
function P.run(keys,now,handle,left,discoverable)
    local core,dev,connected,session,last,seq,queue,buffer,epoch,initialized
    local function reset()
        queue,buffer,session,seq={},"",nil,0
        epoch=(epoch or 0)+1
    end
    reset()
    local closing=false
    local function event(d,e,p)
        if dev~=d then return end
        if closing then
            if e==ble.EVENT_DISCONN then connected=false sys.publish("MT_GONE") end
            return
        end
        if e==ble.EVENT_CONN then
            reset()
            connected,last=true,now()
        elseif e==ble.EVENT_DISCONN then
            local wasPaired=seq>0
            reset()
            connected,initialized=false,false
            if wasPaired then left() end
        elseif e==ble.EVENT_WRITE and connected and p.uuid_characteristic==rx and p.data then
            buffer=buffer..p.data
            while true do
                local ix=buffer:find("\n",1,true)
                if not ix then break end
                if ix<=2050 and #queue<3 then queue[#queue+1]=buffer:sub(1,ix-1) end
                buffer=buffer:sub(ix+1)
            end
            if #buffer>2049 then buffer="" end
        else return end
        sys.publish("MT_IO")
    end
    -- 关掉协处理器并不会自动注销 Lua 里的单例。释放失败时保留句柄以便下次先清理。
    local function free()
        if not core then return true end
        local ok,done=pcall(bluetooth.deinit)
        if not ok or not done then return false end
        core=nil
        return true
    end
    local function stop()
        closing=true
        if seq>0 then left() end
        reset()
        if dev and connected then
            local ok,sent=pcall(function() return dev:disconnect() end)
            if ok and sent and connected then sys.waitUntil("MT_GONE",600) end
        elseif dev and initialized then
            pcall(function() dev:adv_stop() end)
        end
        connected,dev,initialized=false,nil,false
        if not free() then
            sys.wait(80)
            if not free() then log.warn("BLE","bluetooth.deinit required") end
        end
        closing=false
        radio.ble(false)
    end
    local function advertise()
        if not dev then
            assert(free())
            core=assert(bluetooth.init())
            dev=assert(core:ble(event))
            assert(dev:gatt_create(db))
            assert(dev:adv_create({addr_mode=ble.PUBLIC,channel_map=ble.CHNLS_ALL,
                intv_min=560,intv_max=640,adv_data={{ble.FLAGS,string.char(6)},{ble.COMPLETE_LOCAL_NAME,"MiaoTag-A5"}}}))
        end
        assert(dev:adv_start())
        initialized=true
    end
    local function respond(line)
        if line=="?" then
            if seq>0 then left() end
            session=wire.random()
            seq=0
            return "!"..session
        end
        if not session then return end
        local req=wire.open(keys,"B",line)
        if not req or req.v~=1 or req.nonce~=session or req.seq~=seq+1 then return end
        last,seq=now(),req.seq
        local state=handle(req)
        state.seq,state.nonce=seq,session
        return wire.seal(keys,"D",state)
    end
    local function send(data,token)
        data=data.."\n"
        for i=1,#data,20 do
            if not connected or token~=epoch then return end
            if not dev:write_notify(arg,data:sub(i,i+19)) then return end
            sys.wait(38)
        end
    end
    local start=now()
    while true do
        local elapsed=now()-start
        local window=discoverable(elapsed)
        if connected and now()-last>(seq>0 and 65 or 20) then
            stop()
            sys.wait(1200)
        elseif not connected and not window and dev then
            stop()
        elseif not connected and window and not initialized then
            if not dev then radio.ble(true) end
            if not pcall(advertise) then
                stop()
                sys.wait(2500)
            end
        elseif connected then
            initialized=false
            if #queue>0 then
                local token=epoch
                local ok,data=pcall(respond,table.remove(queue,1))
                if ok and data then pcall(send,data,token) end
            end
        end
        if #queue==0 then sys.waitUntil("MT_IO",connected and 500 or 1800) end
    end
end
return P
