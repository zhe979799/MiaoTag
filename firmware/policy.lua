-- 坐标为 WGS-84 整数微度，速度为 cm/s，全部距离为米。
local M={stop=3650,save=3700,recover=3750}
local function integer(n,lo,hi)
    return type(n)=="number" and n==math.floor(n) and n>=lo and n<=hi
end
function M.fixValid(r,g)
    -- getRmc(1) 为十进制度乘 10^7。拒绝损坏的帧，不能覆盖上一条有效记录。
    return type(r)=="table" and r.valid==true and integer(r.sec,0,60)
        and integer(r.lat,-900000000,900000000) and integer(r.lng,-1800000000,1800000000)
        and type(g)=="table" and integer(g.fix_quality,1,5) -- 排除推算、手工和模拟解
        and integer(g.satellites_tracked,4,255)
        and type(g.hdop)=="number" and g.hdop>0 and g.hdop<=3
end
function M.utc(r)
    if not (integer(r.year,2024,9999) and integer(r.month,1,12) and integer(r.day,1,31)
            and integer(r.hour,0,23) and integer(r.min,0,59) and integer(r.sec,0,59)) then return nil end
    local leap=r.year%4==0 and (r.year%100~=0 or r.year%400==0)
    local monthDays={31,leap and 29 or 28,31,30,31,30,31,31,30,31,30,31}
    if r.day>monthDays[r.month] then return nil end
    return string.format("%04d-%02d-%02dT%02d:%02d:%02dZ",r.year,r.month,r.day,r.hour,r.min,r.sec)
end
function M.valid(f)
    return type(f)=="table" and integer(f.lat,-90000000,90000000)
        and integer(f.lon,-180000000,180000000) and integer(f.r,50,2000)
        and integer(f.far,f.r+50,10000)
end
function M.distance(a,b)
    local rad=math.pi/180000000
    local x=(a.lon-b.lon)*rad*math.cos((a.lat+b.lat)*rad/2)
    local y=(a.lat-b.lat)*rad
    return math.floor(6371000*math.sqrt(x*x+y*y)+0.5)
end
function M.zone(f,p,prior)
    if not M.valid(f) then return "none" end
    if not p then return "lost" end
    local d=M.distance(f,p)
    local h=math.max(15,math.min(35,math.ceil((p.hdop10 or 10)*0.8)))
    if prior=="far" and d>=f.far-h or d>f.far+h then return "far",d end
    if (prior=="out" or prior=="far") and d>=f.r-h or d>f.r+h then return "out",d end
    if d<=f.r-h or prior=="in" then return "in",d end
    return "edge",d
end
function M.plan(z,near,moving,mv,failures,deepEco,confirmedMotion)
    -- 先检查电压，再决定定位窗口和是否使用 SIM。接近边界时复测。
    if mv and mv<M.stop then return 900,false end
    local s,cell=120,not near
    if z=="far" then s,cell=20,true
    elseif z=="out" then s,cell=45,true
    elseif z=="edge" then s=45
    elseif z=="lost" then
        -- 确认仍在走动时缩短退避。传感器离线不能充当持续运动证据。
        s=math.min(confirmedMotion and 300 or 900,90*2^math.min(4,math.max(0,(failures or 1)-1)))
    elseif not moving then s=900
    elseif near then s=600
    elseif z=="in" and deepEco then s=300 end
    if mv and mv<M.save then s=math.max(600,s) end
    return s,cell
end
-- 同一区域至少有五次 HTTP 成功回执才考虑延长。冷启动与首次越界保持快速。
function M.trailDelay(run,zone,at)
    if not run or run.zone~=zone or run.count<5 then return end
    local elapsed=at-run.first
    if elapsed>=3600 then return 180 end
    if elapsed>=600 then return 90 end
end
-- 仅对深处且有最近卫星记录的静止设备开放延长上限。每个窗口都要重扫热点。
function M.deferLimit(f,p,eco)
    if not f or not p then return 0 end
    local margin=f.r-M.distance(f,p)
    if margin<35 then return 0 end
    return (eco and margin>=75) and 5 or 2
end
function M.strongEnough(dbm,skips)
    return type(dbm)=="number" and dbm<0 and dbm>=(skips>=2 and -60 or -67)
end
-- 连续四次冷启动无解且静止，三个短窗口后仍保留一个完整窗口。
function M.searchWindow(hasPosition,misses,moving,forced)
    if hasPosition then
        -- 只用暖启动时长无法重捕需要更久的信号。首次失锁和此后每四轮给一次完整机会。
        if forced or misses%4==1 then return 95 end
        if misses==0 or moving then return 45 end
        return 25
    end
    if moving or forced or misses<4 or misses%4==3 then return 95 end
    return 30
end
function M.advertise(elapsed,moving,woken,low,eco)
    -- 返回协处理器供电窗口，蓝牙栈初始化占用约 1.4 秒。
    if low then return elapsed%300<15 end
    if elapsed<180 or woken then return true end
    if eco then
        if moving then return (elapsed-180)%120>=108 end
        return (elapsed-180)%420>=408
    end
    if moving then return (elapsed-180)%90>=72 end
    return (elapsed-180)%300>=288
end
function M.velocity(knots,course,dz,dt)
    local function round(x) return math.floor(x+0.5) end
    local up
    if dz and dt and dt>=5 and dt<=15 then up=round(100*dz/dt) end
    if type(knots)~="number" or not (knots>=0 and knots<math.huge) then return nil,nil,nil,up end
    local v=knots*51.444444
    if type(course)~="number" or not (course>=0 and course<=360) then return round(v),nil,nil,up end
    local a=math.rad(course)
    return round(v),round(v*math.sin(a)),round(v*math.cos(a)),up
end
return M
