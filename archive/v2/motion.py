"""Score and geometry share a timeline in 90 BPM beats. 40 frames to a beat."""
import numpy as np
from math import sin,cos,pi,exp
from bisect import bisect_right
# Every event is a wing downstroke. Second entry is the strength.
hits=[(0,.75),(1.5,.50),(2.25,.79),(4,1),(5.5,.65),(6.25,.9),(7.5,.48),
      (8,1),(9.5,.65),(10.25,.94),(11.5,.49),(12,1),(13.5,.58),(14,.93),(14.75,.66),(15.5,.5),
      (16,1),(20,1),(21.5,.66),(22.25,.92),(23.5,.48),(24,1),(25.5,.64),(26.25,.9),
      (27.5,.5),(28,.85),(30.25,.5)]
cycle=[(b+j,g) for j in (-32,0,32) for b,g in hits]
times=[k[0] for k in cycle]
def sm(a,z,t):
 x=min(1,max(0,(t-a)/(z-a)))
 return x*x*(3-2*x)
def ease(a,z,t):
 x=min(1,max(0,(t-a)/(z-a)))
 return x**3/(x**3+(1-x)**3)
def mix(a,b,k):return a*(1-k)+b*k
def trajectory(b):
 a=b*pi/16
 return np.array([.74*sin(2*a)+.27*sin(5*a),-1.37*cos(2*a)-.36*sin(3*a),.54+.08*sin(3*a)])
def pose(b):
 i=bisect_right(times,b)-1
 t,g=cycle[i];next_t,ng=cycle[i+1]
 f=b-t;duration=next_t-t
 # slow recovery followed by a short, fast downstroke
 up=max(.54,duration*.70) if duration>1. else duration*.63
 up=min(up,duration-.12)
 peak=(1.19 if duration>1 else 1.04)*(.74+.26*ng)
 if 16.<=b<20.:peak=.36
 stroke=mix(.24-.42*g,peak,sm(0,up,f))-sm(up,duration,f)*(peak-(.24-.42*ng))
 stroke+=.93*sm(19.,19.62,b)*sm(19.995,19.62,b)
 kick=exp(-4.7*f)*g
 pos=trajectory(b)
 pos[2]+=.15*sin(pi*f/duration)+.23*sm(17,19,b)*sm(22,20,b)-.125*sm(22,23.3,b)*sm(28,27,b)
 a=pi*b/16
 roll=.127*sin(5*a)+.052*sin(13*a)
 pitch=.10+.068*cos(6*a)-.08*stroke
 yaw=-.72*cos(3*a)+.39*sin(4*a)
 def rot(i,j,a):
  m=np.eye(3);m[i,i]=m[j,j]=cos(a);m[i,j]=-sin(a);m[j,i]=sin(a);return m
 M=rot(0,1,yaw)@rot(1,2,pitch)@rot(2,0,roll)
 return stroke,pos,M,kick,i
def pose_wings(b):
 fold,pos,M,h,i=pose(b)
 lag=pose(b-.09)[0]-fold
 return fold,lag,pos,M,h,i
def point(x,y,fold,lag):
 # approximate focus tracking, in model space
 s=1 if x>=0 else -1
 a=fold+.54*abs(x)*lag
 return np.array([x*cos(a),y,.046+abs(x)*sin(a)])
def camera(b):
 fold,lag,center,M,pulse,j=pose_wings(b)
 # x, y (focus on wing), azimuth, elevation, frame height, camera roll, defocus
 macro=lambda t: [.85+.20*sin(.7*t),.34+.23*sin(.92*t),-.77+.23*t,1.14-.11*sin(.9*t),.69+.15*sin(.68*t),.24+.096*t,62.]
 k=0.
 if b<4:q=macro(b)
 elif b<8:
  k=(b-4.)/4
  q=[0,.06,-.44+k*1.18,.63-.22*k,2.51+.30*k,.12-.26*k,6.]
 elif b<14:
  k=(b-8)/6
  q=[0,.08,1.74-2.1*k,.55+.91*sm(0,1,k),2.42+.68*sin(pi*k),-.23+.42*k,6.]
 elif b<14.75:q=[-.9,.31,2.9,.9,1.13-.25*(b-14),-.25,58.]
 elif b<15.5:q=[.57,-.53,-1.06,.65,.58+.21*(b-14.75),-.38,72.]
 elif b<16:q=[.39,.21,0.,1.25,.29+.55*sm(15.5,16,b),.39,145.]
 elif b<20:
  k=sm(16,20,b)
  q=[0,.04,.08-.77*sin(pi*k),1.27-.31*sin(pi*k),2.62+.63*k+.39*sin(pi*k),.04+.12*sin(pi*k),5.]
 elif b<28:
  k=(b-20.)/8
  q=[0,.04,.08+2.25*sm(.03,.63,k)-1.69*sm(.63,1.,k),1.27-.91*sm(.05,.57,k)+1.02*sm(.61,.87,k),3.25-.74*sm(0,.48,k)+.49*sm(.61,.84,k)+.14*sm(.86,1,k),.04-.25*sin(pi*k),5.]
 else:q=macro(b-32.)
 x,y,az,el,h,roll,df=q
 h+=.25*sm(19.,19.8,b)*sm(22.,20.4,b)
 # follow the illuminated face of the macro wing
 if abs(x)>.001:
  target=center+M@point(x,y,fold,lag)
  lens=(1 if x>0 else -1)*(.61*fold+.26*lag)
  axis=np.array([[cos(lens),0,-sin(lens)],[0,1,0],[sin(lens),0,cos(lens)]])
  basis=M@axis
 else:
  target=center+np.array([0,y,.16+.15*fold])
  basis=np.eye(3)
  if 16<=b<=20:target[2]+=.32*sin(pi*k)
  if 4<=b<14 or 20<=b<28:target[:2]-=(center[:2]-trajectory(b-.47)[:2])*.645
 normal=basis@np.array([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
 R=basis@np.array([cos(az),sin(az),0.]);U=np.cross(normal,R)
 axes=np.column_stack((R*cos(roll)+U*sin(roll),R*-sin(roll)+U*cos(roll),-normal))
 # A short push, returning gently after the impact. Continuous across each beat.
 h*=1-.105*pulse*sm(0,.125,b-cycle[j][0])
 dist=max(1.64,h*2.12)
 origin=target+normal*dist
 return axes,origin,dist,dist/h,df
