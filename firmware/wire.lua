-- MT1：独立的加密、鉴别密钥。每帧使用新 IV。先验签再解密。
local W={}
local function mac(key,msg)
    return string.lower((crypto.hmac_sha256(msg,key)))
end
local function hex(bytes) return string.lower((bytes:toHex())) end
local function unhex(s) return (string.fromHex(s)) end
function W.random()
    local n=crypto.trng(16)
    assert(n and #n==16,"TRNG unavailable")
    return hex(n)
end
function W.keys(k)
    assert(type(k)=="string" and #k==32 and k:match("^%x+$"),"device.lua: 128-bit key required")
    local raw=unhex(k)
    return {enc=unhex(mac(raw,"MT1/enc"):sub(1,32)),auth=unhex(mac(raw,"MT1/mac")),
        upload=mac(raw,"MT1/upload"),read=mac(raw,"MT1/read")}
end
function W.seal(keys,dir,msg)
    local iv=W.random()
    local data=crypto.cipher_encrypt("AES-128-CBC","PKCS7",json.encode(msg),keys.enc,unhex(iv))
    local body=dir..iv..hex(data)
    return body..mac(keys.auth,body)
end
function W.open(keys,dir,line)
    if #line<129 or #line>2049 or (#line-97)%32~=0 or line:sub(1,1)~=dir or not line:sub(2):match("^[a-f0-9]+$") then return end
    local expected=mac(keys.auth,line:sub(1,-65))
    local tag=line:sub(-64)
    local diff=0
    for i=1,64 do diff=diff | (tag:byte(i) ~ expected:byte(i)) end
    if diff~=0 then return end
    local text=crypto.cipher_decrypt("AES-128-CBC","PKCS7",unhex(line:sub(34,-65)),keys.enc,unhex(line:sub(2,33)))
    if not text then return end
    local v=json.decode(text)
    if type(v)=="table" then return v end
end
return W
