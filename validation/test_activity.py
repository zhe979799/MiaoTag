from test_eco import boot,pair
b=boot()
f=b.fake
cmd=pair(b)
r=cmd(1,b'hours')
assert r['rows'][0][1]>0
first=cmd(2,b'capture')
f.advance(4500)
a=[]
for i in (1,2):
    a.extend(cmd(i+2,b'samples',b.table(id=first['id'],page=i))['rows'])
assert a==[[100*i,1000,-500,250] for i in range(40)]
assert cmd(5,b'capture')['err']=='cooldown'
assert cmd(6,b'samples',b.table(id=-1,page=1))['err']=='expired'
b.lua.execute(b"""
local m=require('activity')
for h=1,25 do
    m.observe(h*3600,{1,2,3})
    m.observe(h*3600+7,{1,2,303})
    m.observe(h*3600+8,nil)
end
local a=m.hours(90008).rows
assert(#a==24 and a[1][1]==2 and a[24][4]==1 and a[24][5]==300 and a[24][6]==1)
""")
print('PASS RAM rollover, sample timing, mg scale, authenticated BLE pages, cooldown and stale ID')
