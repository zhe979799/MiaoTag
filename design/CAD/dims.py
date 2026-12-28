import numpy as np,json,math,pathlib as pl
from math import radians,cos,sin
D=pl.Path(__file__).resolve().parent
import os
ROOT=D.parents[1]
A6=pl.Path(os.environ.get('MIAOTAG_BUILD',D/'build')).resolve()
plane=43.36
a=radians(-12.56)
rot=np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def local(xyz):return np.asarray(xyz)@rot-[0.,0.,plane]
def absolute(xyz):return (np.asarray(xyz)+[0.,0.,plane])@rot.T
# Housing, daughter board in the Air module's tangent plane. y+ is the plug side.
X=-1.79
F=16.84
P=F-1.18
B=P-9.50
Z=4.17
T=Z+.8
def bez(path,step=100):
 t=np.linspace(0,1,step)[:,None]; samples=[]
 for i,seg in enumerate(path):
  pts=np.array(seg if i==0 else [path[i-1][-1],*seg])
  for _ in range(len(pts)-1):
   pts=(1-t[:,None])*pts[:-1]+t[:,None]*pts[1:] if pts.ndim==2 else (1-t[:,None])*pts[:,:-1]+t[:,None]*pts[:,1:]
  samples.append(pts[:,0,:] if i==0 else pts[1:,0,:])
 return np.concatenate(samples,axis=0)
def curvature(p):
 d=np.diff(p,axis=0);l=np.linalg.norm(d,axis=1)
 return min(1e6,np.min(l[1:]*l[:-1]*np.linalg.norm(d[1:]+d[:-1],axis=1)/(2*np.linalg.norm(np.cross(d[1:],d[:-1]),axis=1)+1e-20)))
