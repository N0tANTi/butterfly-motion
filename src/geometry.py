"""All geometry is generated here. Wing coordinates u and v run along and across veins."""
import numpy as np
from scipy.interpolate import PchipInterpolator
PI=np.pi
def wing(u,v,hind,s):
 if hind:
  edge=[(1.00,.16),(1.085,-.035),(1.04,-.26),(.931,-.53),(.774,-.731),(.58,-.824),(.39,-.844),(.211,-.78),(.142,-.686)]
 else:
  edge=[(1.25,1.043),(1.448,1.013),(1.423,.87),(1.29,.563),(1.215,.324),(1.168,.095),(1.129,-.08),(1.048,-.17),(.895,-.202)]
 x,y=PchipInterpolator(np.linspace(0,1,len(edge)),np.array(edge))(v).T
 a=v*(8 if hind else 9)
 cut=1-u**3*(.013 if not hind else .037)*np.sin(PI*a)**2
 x=.022+x*u*cut
 y=y*u*cut+np.sin(PI*u)*((.22*(1-v)**2+.009*v) if not hind else (-.08*v))
 return np.stack([x*s,y,u,v,np.zeros_like(u)+hind],axis=1)
def panels():
 nx,ny=104,241
 u,v=(p.ravel() for p in np.meshgrid(np.linspace(0,1,nx),np.linspace(0,1,ny)))
 ij=np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()[:,None]+[0,1,nx,1,nx+1,nx]
 return np.concatenate([wing(u,v,h,s) for h in (1,0) for s in (-1,1)]),np.concatenate([ij+nx*ny*i for i in range(4)])
def particles():
 r=np.random.default_rng(147)
 fans=[]
 for h in (0,1):
  for s in (-1,1):
   n=76000 if not h else 46000
   u,v=np.sqrt(r.random(n)),r.random(n)
   fans.append(np.column_stack((wing(u,v,h,s),r.normal(size=(n,3)),r.random(n))))
 return np.concatenate(fans)
def body():
 # position, normal, material (fur, cuticle, eyes, brass), occlusion
 mesh=[]
 rng=np.random.default_rng(91)
 def normalize(a):
  return a/np.maximum(1e-7,np.linalg.norm(a,axis=-1,keepdims=True))
 def grid(a):
  for sl in [(slice(None,-1),slice(None,-1)),(slice(None,-1),slice(1,None)),(slice(1,None),slice(None,-1)),(slice(None,-1),slice(1,None)),(slice(1,None),slice(1,None)),(slice(1,None),slice(None,-1))]:yield a[sl]
 def finish(x,n,m):
  a=np.concatenate([x,n,np.broadcast_to(np.array(m),x.shape[:-1])[...,None]],axis=-1)
  mesh.append(np.stack(tuple(grid(a)),axis=-2).reshape(-1,7))
 def ell(c,s,m,fur=0):
  u,v=np.meshgrid(np.linspace(0,2*PI,41),np.linspace(-PI/2,PI/2,25))
  n=np.stack([np.cos(u)*np.cos(v),np.sin(u)*np.cos(v),np.sin(v)],axis=2)
  finish(c+n*s,normalize(n/s),m)
  if fur:
   T=normalize(rng.normal(size=(fur,3)))
   start=c+s*T
   normal=normalize(T/s)
   wind=normalize(.28*rng.normal(size=(fur,3))+normal+[0,-.84,.23])
   end=start+wind*(.007+.023*rng.random((fur,1))**2)
   delta=.00061*normalize(np.cross(wind,rng.normal(size=(fur,3))))
   data=np.column_stack((normalize(normal+rng.normal(size=(fur,3))*.18),rng.choice([0.,1.,3.],fur,p=[.85,.105,.045])))
   mesh.append(np.stack([np.hstack([z,data]) for z in [start+delta,start-delta,end]],axis=1).reshape(-1,7))
 def tube(points,width,m):
  c=np.array(points)
  a=np.linspace(0,2*PI,10)
  tangent=normalize(np.gradient(c,axis=0))
  r=normalize(np.cross(tangent,[1.,0.,0.]));u=np.cross(r,tangent)
  n=r[:,None]*np.sin(a)[None,:,None]+u[:,None]*np.cos(a)[None,:,None]
  finish(c[:,None,:]+n*np.array(width)[:,None,None],n,m)
 ell([0,0,0],[.073,.143,.068],0,9000)
 ell([0,.16,.013],[.055,.056,.047],0,1700)
 for i in range(10):
  r=.043*(1-(i/13.)**1.8)
  ell([0,-.13-.041*i,-.009-i*.0035],[r,.048,r],1,195)
 for s in (-1,1):
  ell([s*.041,.168,.023],[.026,.035,.032],2)
  t=np.linspace(0,1,41)
  coords=np.column_stack([s*(.023+.25*t**1.55),.19+.43*t,.044+.138*t-.1*t*t])
  tube(coords,.003+.008*np.exp(-((t-.945)/.044)**2),1)
  ell(coords[-1],[.004,.005,.004],3)
  for j in (-1,0,1):
   tube([(s*.027,j*.042,-.03),(s*.086,.042+j*.109,-.086),
    (s*.108,-.025+j*.094,-.146),(s*.093,-.09+j*.132,-.19),
    (s*.079,-.16+j*.18,-.176)],[.009,.006,.004,.002,.00035],1)
 return np.concatenate(mesh)
