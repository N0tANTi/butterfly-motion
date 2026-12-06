"""Score and geometry share a timeline in 90 BPM beats. 40 frames to a beat."""
import numpy as np
from math import sin,cos,pi,exp
from bisect import bisect_right
# Every event is a wing downstroke. Second entry is the strength.
hits=[(0,.75),(1.5,.50),(2.25,.79),(4,1),(5.5,.65),(6.25,.9),(7.5,.48),
      (8,1),(9.5,.65),(10.25,.94),(11.5,.49),(12,1),(13.5,.58),(14,.93),(14.75,.66),(15.5,.5),
      (16,1),(20,1),(21.5,.66),(22.25,.92),(23.5,.48),(24,1),(25.5,.64),(26.25,.9),
      (27.5,.5),(28,.85),(30.25,.5)]
from scipy.interpolate import CubicSpline
START,END=-8,44
LAND1,LAND2=-6.5,40
TAKEOFF=38.65
pre=[(-4,.49),(-1.75,.57)]
post=[(32,.95),(33.5,.64),(34.25,.7),(35.5,.45),(36,.95),(37.5,.64),(38.25,.82),(38.875,.73),(39.5,.45)]
allhits=pre+hits+post
cycle=[(b,0) for b in range(-32,-8,2)]+allhits+[(46,0)]
fly=CubicSpline([32,33,34,35,36,37,38,38.65,39.5,40.8,45],
 [[0,-1.37,.54],[.19,-.04,.73],[-.81,1.37,.79],[-1.23,2.56,.72],[-.67,3.49,.56],
 [.46,4.23,.64],[1.73,4.63,.63],[2.8,4.86,.82],[5.87,5.96,2.38],[12,8,5.5],[27,13,12]])
drop1=np.array([0.,-3.65,0.])
drop2=np.array([3.04,4.86,0.])
times=[k[0] for k in cycle]
def sm(a,z,t):
 x=min(1,max(0,(t-a)/(z-a)))
 return x*x*(3-2*x)
def ease(a,z,t):
 x=min(1,max(0,(t-a)/(z-a)))
 return x**3/(x**3+(1-x)**3)
def mix(a,b,k):return a*(1-k)+b*k
def trajectory(b):
 if b>=32:return fly(b)
 if b<0:
  # resting just above the surface, then lifting with the first two strokes
  return np.array([-.32+.32*sm(-2.,0.,b),-1.5+.13*sm(-4,0,b),.194+.346*sm(-5.6,-1,b)])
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
 if b<0:
  wake=sm(-5.54,-4,b)
  if b<-4:stroke=mix(1.28+.03*cos(b),.24-.42*.49,wake)
  roll*=wake
  pitch=mix(.00,pitch,wake)
  yaw=-.95+.23*sm(-3.,0.,b)
  pos[2]-=.15*sin(pi*f/duration)*(1.-wake)
 if b>=32.:
  vel=fly(b,1)
  yaw=np.arctan2(-vel[0],vel[1])
  pitch=.07+.62*np.arctan2(vel[2],np.linalg.norm(vel[:2]))
  roll=.21*cos((b-34.95)*1.24)*sm(38,37,b)+.042*sin(b*3.)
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
 if b<0:
  pull=ease(-5.56,-3.65,b)
  u=sm(-4.,0.,b)
  q=[0,0,mix(.15,-.26-.49*u,pull),mix(.34+.185*sm(-6.43,-7.88,b),.34+.52*u,pull),
     mix(.48+.27*sm(-7.,-5.55,b),3.50-.99*u,pull),.08*u,mix(43.,8.,pull)]
 elif b<4:q=macro(b)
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
 elif b<32:q=macro(b-32.)
 else:
  k=sm(32.,37.6,b)
  tail=ease(38.47,40.24,b)
  q=[0,0,mix(-.85+.98*k,.36,tail),mix(.53+.69*sin(pi*k),.39,tail),
    mix(3.08+1.39*sm(32.,35.,b)-.61*sm(35.7,38.,b),1.20+.56*sm(40.4,44.,b),tail),
    -.085*sin(pi*k),mix(7.,26.,tail)]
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
 if b<0:
  z=.54*(1.-min(1,(b+8)/1.5)**2)
  aim=drop1+np.array([0.,0.,.036+.84*z+.034*sm(-6.48,-5.93,b)])
  target=mix(aim,center+np.array([0,0,.06+.12*fold]),pull)
 elif b>=32:
  base=fly(min(38.78,b))
  base[0]=mix(base[0],.6*base[0]+.38,sm(32.,34.,b))
  base[2]=.54+.25*sm(33,35,b)-.22*sm(36,38.7,b)
  target=mix(base,drop2+np.array([0.,0.,.071]),sm(37.75,40.,b))
 normal=basis@np.array([sin(az)*cos(el),-cos(az)*cos(el),sin(el)])
 R=basis@np.array([cos(az),sin(az),0.]);U=np.cross(normal,R)
 axes=np.column_stack((R*cos(roll)+U*sin(roll),R*-sin(roll)+U*cos(roll),-normal))
 # A short push, returning gently after the impact. Continuous across each beat.
 h*=1-(.105 if b<32 else .035)*pulse*sm(0,.125,b-cycle[j][0])
 dist=max(1.64,h*2.12)
 origin=target+normal*dist
 return axes,origin,dist,dist/h,df
