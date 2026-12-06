"""Synthesis for a 32-beat loop. There is no recorded or sampled audio."""
from motion import hits,cycle,times
from bisect import bisect_left
import numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000
Q=32000
N=32*Q
tau=2*np.pi
sin=np.sin;exp=np.exp
def tm(d):return np.arange(int(SR*d))/SR
def sat(x):return np.clip(x,0,1)
def hz(k):return 440*2**((k-69)/12)
def compose(path):
 rng=np.random.default_rng(2765)
 dry=np.zeros((2,N));room=dry.copy();taps=dry.copy()
 def filt(x,lo,hi):return sosfilt(butter(2,[lo,hi],fs=SR,btype='bandpass',output='sos'),x)
 def noise(t,lo,hi):return filt(rng.standard_normal(len(t)),lo,hi)
 def put(b,s,level,pan=.5,space=.34,delay=0):
  i=round(b*Q)%N
  y=np.stack([s*np.cos(pan*np.pi*.5),s*sin(pan*np.pi*.5)])*level
  y[:,-192:]*=np.linspace(1.,0.,192)
  for m,v in [(i,y[:,:N-i]),(0,y[:,N-i:])]:
   a=slice(m,m+v.shape[1])
   dry[:,a]+=v;room[:,a]+=space*v;taps[:,a]+=delay*v
 def piano(b,n,g,pan,d=1.4):
  # paired strings with inharmonic overtones and a quiet felt hammer
  t=tm(d+.54)
  ph=t*tau*hz(n)
  y=np.zeros_like(t)
  for i,level in enumerate([1,.51,.37,.11,.13,.065,.012,.04,.021,.007,.013],1):
   phase=ph*i*(1+.000037*i*i)+.075*exp(-t*68)
   y+=level*(sin(phase)+.52*sin(phase*1.00173+.11*i))*exp(-t*(.43+.39*i))*((1 if i<3 else .84)+.62*exp(-t*21))
  y+=noise(t,540,2600)*exp(-t*115)*.68
  y*=sat(t/.006)*exp(-np.maximum(0,t-d)*7)
  put(b,y,g,pan,.81,.25)
 def bell(b,n,g,p=.5):
  t=tm(1.7);x=t*tau*hz(n)
  y=sin(x+.24*sin(4.87*x)*exp(-t*17))+.12*sin(x*3.994)*exp(-t*4)
  put(b,y*exp(-t*3.37)*sat(t/.003),g,p,.92,.25)
 def string(b,n,g,d,p,attack=.25):
  t=tm(d+.82)
  x=t*tau*hz(n)
  vib=.36*sin(t*tau*4.13+1.2)*sat(t-.2)
  y=np.zeros_like(t)
  for u in (-1,0,1):
   z=x*(1+.0035*u)+vib+u*.28*sin(t*27+u)+rng.random()*tau
   y+=(sin(z)+.35*sin(2*z)+.18*sin(3*z)+.12*sin(4*z)+.072*sin(5*z)+.035*sin(6*z))/2.
  y*=sat(t/attack)**1.3*exp(-np.maximum(0,t-d)*4.7)
  put(b,y,g,p,.59,.04)
 def low(b,n,g,d):
  t=tm(d+.24)
  p=tau*hz(n)*t
  y=sin(p)+.31*sin(p*2)+.143*sin(p*3)+.035*sin(p*4)
  y=np.tanh(y*1.36)*exp(-t*.79)*sat(t/.07)*exp(-np.maximum(0,t-d)*22)
  put(b,y,g,.5,.09)
 def thud(b,g):
  t=tm(.67)
  p=tau*(47*t+1.46*(1-exp(-t*62))+.48*(1-exp(-t*121)))
  y=np.tanh(1.27*sin(p)+.27*noise(t,500,2950)*exp(-t*122))
  put(b,y*sat(t/.0025)*exp(-t*6.7),g,.5,.05)
 def drop(b,g,n,p):
  t=tm(.47);f=tau*hz(n)
  phase=f*(t+.029*(exp(-t*23)-1))
  y=(sin(phase)+.31*sin(phase*1.99)*exp(-t*52))
  put(b,y*exp(-t*19.)*sat(t/.003),g,p,.86,.43)
 def air(b,d,g,p,up=False):
  t=tm(d);v=t/d
  curve=sin(np.pi*v**(2.77 if up else .53))**2
  sweep=(v if up else 1-v)
  y=(noise(t,155,1350)*2.4+noise(t,1800,7100)*sweep**3)*curve
  put(b,y,g,(p*.5+.25)+(v-.5)*(.48 if p>.5 else -.48),.57)
 def clap(b,g):
  t=tm(.47)
  y=noise(t,1100,6600)*(.79+.6*sin(520*t)*exp(-t*34))*exp(-t*12)
  y+=sin(tau*178*t+2.2*(1-exp(-t*58)))*exp(-t*21)*.62
  put(b,y*sat(t/.001),g,.54,.53)
 # Bb minor, Gb, Db and Ab, with ninths and suspended upper voices.
 form=[(34,[49,53,56,60]),(30,[49,53,58,63]),(37,[53,56,60,63]),(32,[51,56,58,60]),
       (34,[49,53,56,60]),(30,[49,53,58,63]),(37,[53,56,60,63]),(32,[51,56,58,60])]
 for j,(root,ch) in enumerate(form):
  b=4*j
  for i,n in enumerate(ch):
   if j!=4:piano(b+.03*i,n,.022 if j%4 else .015,.24+.17*i,1.9)
   string(b-.11,n,.018 if j in (0,3,4,7) else .031,2.21,.92-.29*i,.68)
  if j in (1,2,5,6):
   for u in [1,3]:clap(b+u+.01,.27 if j>2 else .22)
   for i in range(14):
    if i in [3,4,7,9,12]:continue
    t=tm(.31)
    hat=noise(t,5620,12700)
    put(b+.25*i+.018*(i%2),hat*sat(t/.004)*exp(-t*(15 if i==6 else 28)),[.047,.029,.073,.039][i%4],.36+.28*(i%2),.21)
  if j==3:clap(13,.21)
 # A single note at each downstroke, repeated a register higher after the break.
 melody=[77,75,72,73,77,68,70,75,77,72,73,70,68,77,75,72,70,73,77,80,82,87,85,80,77,75,72]
 assert len(hits)==len(melody)
 for ix,((b,g),n) in enumerate(zip(hits,melody)):
  gap=times[bisect_left(times,b)+1]-b
  pan=.5+.18*sin(b*.88)
  root=form[int(b/4)][0]
  macro=b<4 or b>=28
  bass=root+(12 if g<.69 else 0)
  if b!=16:
   piano(b,n,g*.073,pan,min(1.38,.71*gap))
   if b>=20 and b<28:piano(b+.015,n-12,.047*g,.85-pan*.6,.85)
  if b<14 or b>=20:
   low(b,bass,(.13 if macro else .22)*g,min(1.0,.52*gap))
  if not macro:
   thud(b,(.5 if b!=16 else .61)*g)
  else:thud(b,.19*g)
  # silk swipe anticipates the hit, water droplets follow the wingbeat.
  d=min(.35,(b-times[bisect_left(times,b)-1])*.23)
  air(b-d*1.47,d,.086*g,pan,True)
  if macro or 14<=b<16:bell(b,n+12,.061*g,1-pan)
  if not macro and b!=16:
   drop(b+.032,.092*g,n+5,1.-pan)
   drop(b+.135,.032*g,n+12,pan)
 for start in (4,8,12,20,24,28):
  air(start-1.02,.69,.097,.72 if start%8 else .28,True)
  air(start,.67,.053,.4)
 for b in (20,24):
  string(b,77 if b==20 else 80,.029,2.12,.29,.5)
  string(b+.12,68,.025,1.84,.69,.66)
 # Release into a cloud of short stereo grains. No regular drums until reassembly.
 air(16,1.47,.19,.27);low(16,34,.15,.38)
 for i in range(125):
  b=16.11+2.82*rng.uniform(0,1)**1.63
  t=tm(.23)
  freq=hz(rng.choice([70,72,77,80,84,87,89,92,94,101]))*rng.uniform(.994,1.003)
  y=sin(freq*tau*t+.55*exp(-t*44))*sat(t/.006)*exp(-t*rng.uniform(17,67))
  put(b,y,.045*rng.uniform(.34,1.05)*exp(-.73*(b-16)),rng.random(),1.14,.37)
 for b,n,p in [(16.1,82,.3),(16.55,89,.79),(17.6,84,.18),(18.44,80,.7)]:bell(b,n,.046,p)
 air(18.81,.77,.18,.68,True)
 t=tm(.88)
 put(18.54,sin(hz(73)*tau*t)*(t/t[-1])**2,.092,.45,.61)
 # stereo room impulse responses; tails wrap into the first bar
 for ch in (0,1):
  t=tm(2.48)
  rir=noise(t,170,7600)*exp(-t*2.48)*sat((t-.022)/.046)
  rir*=.51/np.linalg.norm(rir)
  response=fftconvolve(room[ch]*.74+room[1-ch]*.26,rir)
  dry[ch]+=response[:N];dry[ch,:len(response)-N]+=response[N:]
  for j in range(1,5):
   dry[ch]+=np.roll(taps[(ch+j)%2],int(.5*SR*j))*.63**j
 # breath before the daylight reveal
 b=np.arange(N)/Q
 mask=1.-.94*sat((b-19.72)/.13)*sat((20.-b)/.012)
 dry*=mask
 y=np.tanh(dry*2.13)
 y*=.85/np.max(abs(y))
 write(path,SR,(y.T*32767).astype('int16'))
if __name__=='__main__':compose('music.wav')
