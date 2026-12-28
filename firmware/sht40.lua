-- 可选的外部环境探头。只在已认证的近场查询时取样，默认关闭。
-- I²C1 + 0x44，与板内 DA221 分开。任一数据字校验失败都不沿用旧值。
local S={}
local cache,stamp
local function valid(hi,lo,check)
    local crc=0xff
    for _,b in ipairs({hi,lo}) do
        crc=crc ~ b
        for i=1,8 do
            crc=((crc<<1) ~ ((crc&0x80)~=0 and 0x31 or 0))&0xff
        end
    end
    return crc==check
end
function S.decode(b)
    if type(b)~="string" or #b~=6 or not valid(b:byte(1,3)) or not valid(b:byte(4,6)) then return end
    local temp=b:byte(1)*256+b:byte(2)
    local hum=b:byte(4)*256+b:byte(5)
    return {temp10=math.floor(-450+1750*temp/65535+.5),
        rh10=math.max(0,math.min(1000,math.floor(-60+1250*hum/65535+.5)))}
end
function S.read(bus,now)
    if stamp and now()-stamp<30 then
        if cache then cache.age=now()-stamp end
        return cache
    end
    stamp,cache=now(),nil
    if i2c.setup(bus,i2c.SLOW)~=1 then return end
    if not i2c.send(bus,0x44,0xfd,1) then return end
    sys.wait(12)
    cache=S.decode(i2c.recv(bus,0x44,6))
    return cache
end
return S
