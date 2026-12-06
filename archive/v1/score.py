"""Ten bars in a circle. Synthesis, percussion and stereo returns, all periodic."""
from scipy.signal import butter,sosfilt
from scipy.io.wavfile import write
import numpy as np
sr=48000
beat=.60
N=int(sr*24)
pi=np.pi
tau=2*pi
sin=np.sin
exp=np.exp
def freq(n):return 440*2**((n-69)/12)
def tm(d):return np.arange(int(sr*d))/sr
def decay(t,a,d):return np.minimum(1,t/a)*exp(-t/d)*np.minimum(1,(t[-1]-t)/.04)
def compose(dest):
 rng=np.random.default_rng(926)
 a=np.zeros((N,2));room=a.copy();echo=a.copy()
 def play(b,y,g=.1,p=.5,r=.18,e=.0):
  idx=round(b*sr*beat)%N
  m=y[:,None]*g*np.sqrt([1-p,p])
  for i,d in ((idx,m[:N-idx]),(0,m[N-idx:])):
   sl=slice(i,i+len(d));a[sl]+=d;room[sl]+=d*r;echo[sl]+=d*e
 def air(t,l,h):
  return sosfilt(butter(2,[l,h],fs=sr,btype='bandpass',output='sos'),rng.standard_normal(t.size))
 def note(b,n,g,p=.5,kind='wood',hold=.45,bend=0):
  t=tm(hold+.34)
  x=tau*freq(n)*(t+.043*bend*(1-exp(-t/.043)))
  if kind=='wood':
   y=sin(x+2.4*exp(-t*35)*sin(3*x))+.34*sin(1.995*x)*exp(-t*12)
   env=decay(t,.003,.14+hold*.07)
  if kind=='bell':
   y=sin(x)+.46*sin(3.98*x)*exp(-t*7)+.215*sin(6.24*x)*exp(-t*3)
   env=decay(t,.001,.35+hold*.08)
  if kind=='keys':
   y=sin(x+1.18*sin(x*2.01)*exp(-t*4.))+.2*sin(x*1.003+.47)
   env=decay(t,.009,1.05)*exp(-np.maximum(0,t-hold)*11)
  if kind=='bass':
   y=np.tanh(1.3*sin(x+.21*sin(2.*x)*exp(-t*8)))+.19*sin(2*x)
   env=decay(t,.012,.92)*exp(-np.maximum(0,t-hold)*29)
  if kind=='lead':
   x+=.53*sin(5.7*tau*t)*np.minimum(1.,t*3)
   y=sin(x)+.23*sin(2.005*x+.34)+.11*sin(3*x)+air(t,1450,3150)*.13
   env=decay(t,.058,1.)*exp(-np.maximum(0,t-hold)*12)
  play(b,y*env,g,p,0 if kind=='bass' else .26,.32 if kind in ('lead','bell','wood') else .02)
 def kick(b,g):
  t=tm(.45);y=sin(tau*(53*t+3.0*(1-exp(-t*58))))
  play(b,(y+.28*air(t,1200,3700)*exp(-t*165))*decay(t,.002,.131),g,.5,.024)
 def snare(b,g):
  t=tm(.38)
  env=decay(t,.0015,.078)*(.93-.86*exp(-15*t)*np.cos(t*465))
  play(b,air(t,1090,8650)*env+sin(192*tau*t+.72*sin(413*tau*t))*decay(t,.002,.044)*.4,g,.52,.34)
 def snap(b,p,g=.24):
  t=tm(.12);y=.8*air(t,3000,8900)+.67*sin(1100*tau*t-9.*exp(-t*130))
  play(b,y*decay(t,.001,.013),g,p,.33,.12)
 def swoop(end,d,g,p):
  t=tm(d);v=t/d
  y=sin(pi*v**1.8)**2*(air(t,850,5800)*v+air(t,310,1750)*2.8*(1.-v))
  play(end-d/beat,y*(1.-v),g,1-p,.29)
  play(end-d/beat,y*v,g,p,.34)
 # Harmony turns back to Eb at the seam
 Eb=(39,[55,58,62,65]);Cm=(36,[51,55,58,62]);Ab=(32,[55,58,60,63])
 Fm=(41,[56,60,63,67]);Bb=(34,[53,58,60,62])
 form=[Eb,Cm,Ab,Bb,Eb,Cm,Ab,Fm,Eb,Bb]
 for j,(root,keys) in enumerate(form):
  b=j*4
  for i,n in enumerate(keys):
   note(b+.047*i,n,.061,.2+i*.19,'keys',1.28 if j in (1,4,5) else 2.0)
   if j in (1,4,5,7,8):note(b+2.53-i*.018,n,.045,.74-i*.16,'keys',.41)
  if j in [0,2,9]:
   note(b,root,.141,.5,'bass',1.1)
   if j:kick(b,.35)
  else:
   for at,n,h,g in [(0,root,.52,.22),(1.53,root+12,.19,.15),(2.25,root,.43,.215),(3.29,root+7,.16,.14),(3.74,root+12,.115,.118)]:
    if j==8 and at>2.3:continue
    note(b+at,n,g,.5,'bass',h,.07)
   for v,g in [(0,.46),(1.55,.32),(2.25,.405)]:kick(b+v,g)
   for k in [1.012,3.012]:snare(b+k,.295)
   for i in range(16):
    if i%4==1 and j%2==0:continue
    t=tm(.31);g=[.054,.022,.082,.031][i%4]
    play(b+i*.25+.033*(i%2),air(t,6010,14700)*decay(t,.002,.087 if i==10 else .028),g,.66-.25*(i%2),.075)
   for at,n in [(0.53,keys[2]),(1.77,keys[1]),(2.51,keys[3]),(3.51,keys[0])]:
    note(b+at,n+12,.065,.32 if at<2. else .75)
 # Small descending turn, repeated with the motion of the wings
 for b,n,p,h in [(0,79,.5,.34),(.94,77,.3,.24),(1.84,74,.7,.3),(3,70,.5,.28),
  (4,79,.44,.38),(5.51,77,.45,.23),(6,74,.6,.43),(7,70,.55,.3),
  (8,75,.35,.85),(9.75,79,.53,1.04),(12.54,77,.6,.29),(13,82,.55,.61),
  (14.25,77,.54,.32),(15.28,74,.47,.21),(16,79,.55,.42),(17,77,.65,.34),(17.75,74,.37,.54),
  (19,70,.54,.31),(20,72,.4,.57),(21.5,74,.62,.22),(22.5,75,.5,.53),
  (24.45,79,.53,.72),(26,75,.7,.35),(26.78,72,.59,.54),(28,68,.48,.72),
  (29.25,70,.44,.28),(30.03,72,.31,.35),(30.75,75,.44,.54),
  (32,79,.51,.32),(32.75,77,.5,.28),(33.54,74,.51,.31),(34.25,70,.55,.95),(36.1,77,.48,.68),(38.55,74,.42,.46)]:
  k='lead' if 8<=b<15.8 or 24<=b<37.5 else 'wood'
  note(b,n,.122 if k=='wood' else .082,p,k,h,-.16 if k=='lead' else .02)
 for b in [.44,2.74,38.94]:snap(b,.5)
 for j,n in enumerate([60,62,63,67,70,75,77,82]):
  note(4.17+j*.086,n,.075,.5+.36*sin(j*pi/4),'wood',.29,.17)
 for t,n,p in [(6.33,86,.3),(7,91,.62),(9.77,91,.55),(13.,89,.7),(17.75,86,.35),(20,84,.59),(21.5,86,.3),(22.5,87,.73),(25.55,87,.67),(26.75,91,.74),(28.1,84,.64),(29.7,80,.32),(30.85,84,.22),(32.2,86,.28),(34.55,89,.44),(36.74,86,.7)]:
  note(t,n,.054,p,'bell',1.2)
 for t,d,g,p in [(4.24,.53,.11,.7),(6.6,.35,.11,.34),(9.83,.85,.14,.56),(12.56,.86,.195,.38),(16,.38,.12,.71),(20,.52,.18,.69),(21.48,.29,.115,.4),(23.95,.61,.17,.63),(24.61,.37,.13,.75),(28.95,.56,.135,.12),(34.74,.61,.11,.59),(36.72,.72,.127,.75),(38.6,.5,.108,.4)]:
  swoop(t,d,g,p)
 # wing beats from the same oscillators as the shader
 for lo,hi in [(12.7,19.45),(24.48,34.2)]:
  t=tm((hi-lo)*beat);b=lo+t/beat
  f=(b-13)*1.23+.14*sin(b*4.2) if lo<20 else b*2.14+.13*sin(b*6.)
  stroke=(.5-.5*np.cos(tau*f+.77))**8
  env=np.minimum(t*7,1)*np.minimum((t[-1]-t)*7,1)
  for lr in [0,1]:
   y=air(t,480,2760)+.3*air(t,5100,10100)
   play(lo,y*stroke*env,.062,lr,.12)
 for i in range(1,5):a+=np.roll(echo[:,::1 if i%2==0 else -1],int(.45*i*sr),axis=0)*.58**i
 for i in range(50):
  dt=int(sr*(.037+.028*i+.019*rng.random()))
  a+=np.roll(room[:,::1 if i%2 else -1],dt,axis=0)*rng.choice([-.3,.3])*exp(-i*.075)
 y=np.tanh(a*1.98);y*=.862/np.abs(y).max()
 write(dest,sr,np.asarray(y*32767,np.int16))
if __name__=='__main__':compose('music.wav')
