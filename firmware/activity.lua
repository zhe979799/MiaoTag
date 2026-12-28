-- 仅保存在 RAM。每小时统计有效采样数、有效相邻差、显著变化数和峰值。
local M={}
local slots,last,lastTime={},nil,nil
local function slot(t)
    local h=t//3600
    local i=h%24+1
    if not slots[i] or slots[i][1]~=h then slots[i]={h,0,0,0,0,0} end
    return slots[i]
end
function M.observe(t,v)
    local r=slot(t)
    if not v then
        last=nil
        r[6]=r[6]+1
        return
    end
    r[2]=r[2]+1
    if last and t>=lastTime and t-lastTime<=35 then
        local d=0
        for i=1,3 do d=d+math.abs(v[i]-last[i]) end
        r[3]=r[3]+1
        if d>185 then r[4]=r[4]+1 end
        r[5]=math.max(r[5],d)
    end
    last,lastTime=v,t
end
function M.hours(t)
    local rows={}
    local h=t//3600
    for k=h-23,h do
        local r=slots[k%24+1]
        if r and r[1]==k then rows[#rows+1]=r end
    end
    return {v=1,zone="none",uptime=t,rows=rows}
end
-- 主动采样独立于定位和唤醒判据，不覆盖活动基线。
local function millis()
    local h,l=mcu.ticks2(1)
    return h*1000000+l
end
local start,raw
function M.capture(t,read,allowed)
    if start and t-start<30 then return {v=1,zone="none",err="cooldown"} end
    if not allowed() then return {v=1,zone="none",err="unavailable"} end
    start,raw=t,{}
    local batch=raw
    sys.taskInit(function()
        local zero=millis()
        for i=1,40 do
            if not allowed() then batch.err="unavailable" return end
            local a=read()
            if not a then batch.err="sensor" return end
            batch[i]={millis()-zero,a[1],a[2],a[3]}
            if i<40 then sys.wait(100) end
        end
    end)
    return {v=1,zone="none",id=start}
end
function M.page(f)
    if not raw or type(f)~="table" or f.id~=start or (f.page~=1 and f.page~=2) then return {v=1,zone="none",err="expired"} end
    if raw.err then return {v=1,zone="none",err=raw.err} end
    if #raw<40 then return {v=1,zone="none",err="pending"} end
    local a={}
    for i=f.page*20-19,f.page*20 do a[#a+1]=raw[i] end
    return {v=1,zone="none",id=start,rows=a}
end
return M
