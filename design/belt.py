"""Arc length is calculated on the inner face, including the small local lift."""
from math import pi,hypot,cos,sin,sqrt
high=240/(2*pi)+.75
def mix(phi):
    phi=abs((phi+pi)%(2*pi)-pi)
    u=max(0.,min(1.,(phi-.483)/.365))
    return u*u*u*(10-15*u+6*u*u)
def length(low,n=6000,high=high):
    a=0.;last=high
    ds=2*pi/n
    for i in range(1,n+1):
        r=high+(low-high)*mix(ds*i)
        a+=sqrt((r-last)**2+4*last*r*sin(ds/2)**2)
        last=r
    return a
def solve(h):
    lo,hi=35.,39.
    for _ in range(28):
        x=(lo+hi)*.5
        if length(x,high=h)<240:lo=x
        else:hi=x
    return x
x=solve(high)
old_high=240/(2*pi)+.905
old=solve(old_high)
def radius_at(phi,legacy=False):
    a,b=(old,old_high) if legacy else (x,high)
    return b+(a-b)*mix(phi)
if __name__=='__main__':
    print(x,high,length(x,60000))
    assert abs(length(x,60000)-240)<.0001


