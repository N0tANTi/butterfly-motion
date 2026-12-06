from pathlib import Path
from math import pi,sin,cos
import argparse,subprocess as sp,tempfile
import numpy as np
from PIL import Image
import moderngl as gl
import geometry as mesh
def motes():
 from motion import allhits
 rng=np.random.default_rng(165)
 rest=[]
 for t,g in allhits:
  if t==16:continue
  f,l,c,m,_,_=pose_wings(t)
  for s in (-1,1):
   for h in (0,1):
    n=171
    X,Y=mesh.wing(rng.uniform(.88,1.,n),rng.random(n),h,s)[:,:2].T
    A=f+.56*abs(X)*l+.032*Y
    pos=np.stack([X*np.cos(A),Y,abs(X)*np.sin(A)],axis=1)@m.T+c
    vel=(rng.normal(size=(n,3))*[.45,.33,.37]+[s*.43,-.13,.26])@m.T
    rest.append(np.column_stack([pos,vel,np.full(n,t),np.full(n,g),rng.random(n)]))
 return np.concatenate(rest)

from motion import pose_wings,camera,trajectory,cycle,sm,ease,START,END,LAND1,LAND2,drop1,drop2,TAKEOFF
ROOT=Path(__file__).resolve().parent
screen='''#version 330
void main(){gl_Position=vec4(-1+4*(gl_VertexID&1),-1+2*(gl_VertexID&2),0,1);}'''
class Film:
 def __init__(self,h):
  g=self.g=gl.create_standalone_context()
  self.size=size=h*16//9,h
  def target(div,depth=False,fp=True):
   dim=tuple(i//div for i in size)
   tex=g.texture(dim,4,dtype='f2' if fp else 'f1')
   tex.repeat_x=tex.repeat_y=False
   return g.framebuffer([tex],g.depth_renderbuffer(dim) if depth else None)
  self.reflect=target(2,True)
  self.scene=target(1,True)
  self.sum=target(1)
  self.blur=target(2)
  self.target=target(1,False,False)
  self.stage={}
  code=(ROOT/'stage.glsl').read_text()
  def build(k,fmt=None,vertices=None,indices=None,fragment=None):
   pg=g.program(vertex_shader=code+(ROOT/(k+'.vert')).read_text() if fmt else screen,
                fragment_shader=code+(fragment if fragment else (ROOT/(k+'.frag')).read_text()))
   v=[] if not fmt else [(g.buffer(vertices.astype('f4').tobytes()),fmt[0],*fmt[1:])]
   idx=None if indices is None else g.buffer(indices.astype('i4').tobytes())
   self.stage[k]=pg,g.vertex_array(pg,v,idx)
  build('wings',('2f 2f f','xy','uv','hind'),*mesh.panels())
  build('body',('3f 3f f','xyz','norm','mat'),mesh.body())
  build('dust',('2f 2f f 3f f','xy','uv','hind','rnd','seed'),mesh.particles())
  build('motes',('3f 3f 2f f','xyz','velocity','event','seed'),motes(),fragment=(ROOT/'dust.frag').read_text())
  build('water',fragment=(ROOT/'splash.glsl').read_text()+(ROOT/'water.frag').read_text());build('focus');build('tone')
  build('sum',fragment='uniform float weight;uniform sampler2D rgb;out vec4 frag;void main(){frag=weight*texelFetch(rgb,ivec2(gl_FragCoord.xy),0);}')
  self.stage['tone'][0]['soft']=1
  g.blend_func=gl.ONE,gl.ONE
 def params(self,b,jit):
  fold,lag,ctr,M,h,i=pose_wings(b)
  axes,origin,d,z,df=camera(b)
  drops=[(*trajectory(t)[:2],b-t,s*sm(39.22,38.35,t)) for t,s in cycle[i-7:i+1]]
  intro=b<0
  anchor=drop1 if intro else drop2
  age=b-(LAND1 if intro else LAND2)
  fall=(b-(START if intro else TAKEOFF))/(1.5 if intro else LAND2-TAKEOFF)
  height=(.54 if intro else .82)*(1.-fall*fall)
  day=float(20<=b<28)
  cloud=sm(16.,16.86,b)*(1.-ease(19.,20.18,b))
  mat=lambda a:np.ascontiguousarray(a,dtype='f4').tobytes()
  self.uni={'size':self.size,'beat':b,'model':mat(M.T),'view':mat(axes),'center':tuple(ctr),'camera':tuple(origin),
            'splash':(*anchor[:2],age,height),'focus':d,'lens':z,'defocus':df,'fold':fold,'lag':lag,'hit':h,'day':day,'cloud':cloud,'drops':mat(drops),'jitter':jit}
 def draw(self,k):
  pg,va=self.stage[k]
  for key in pg:
   if key in self.uni:
    v=self.uni[key]
    if isinstance(v,bytes):pg[key].write(v)
    else:pg[key].value=v
  if k in ('dust','motes'):va.render(mode=gl.POINTS)
  elif k in ('body','wings'):va.render()
  else:va.render(vertices=3)
 def insect(self,m):
  self.uni['mirror']=m
  g=self.g
  g.enable_only(gl.DEPTH_TEST)
  if self.uni['cloud']<.999:
   self.draw('body');self.draw('wings')
  if m==0:
   g.enable(gl.BLEND|gl.PROGRAM_POINT_SIZE)
   self.scene.depth_mask=False
   self.draw('motes')
   if self.uni['cloud']>.02:self.draw('dust')
   self.scene.depth_mask=True
  g.enable_only(0)
 @staticmethod
 def bind(fbo,loc=0,mip=False):
  tx=fbo.color_attachments[0]
  if mip:tx.build_mipmaps()
  tx.use(loc)
 def frame(self,b,n=1):
  self.sum.clear()
  for i in range(n):
   jit=(0,0) if n==1 else tuple((((i+.5)*np.array([.75487766,.56984029]))%1-.5)*2/self.size)
   self.params(b+.40*i/n/40,jit)
   if i==0 or (n>4 and i==n//2):
    self.reflect.use();self.reflect.clear()
    self.insect(1)
    self.bind(self.reflect,mip=True)
   self.scene.use();self.scene.clear();self.bind(self.reflect);self.draw('water');self.insect(0)
   self.sum.use();self.bind(self.scene)
   self.uni['weight']=1/n
   self.g.enable(gl.BLEND);self.draw('sum');self.g.disable(gl.BLEND)
  self.blur.use();self.bind(self.sum,mip=True);self.draw('focus')
  self.target.use();self.bind(self.blur,1);self.draw('tone')
  return self.target.read(components=3)
 def image(self,b,n=2):
  return Image.frombytes('RGB',self.size,self.frame(b,n)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
 def grid(self,beats,cols=4):
  h=234;w=416
  img=Image.new('RGB',(cols*w,h*((len(beats)+cols-1)//cols)))
  for i,b in enumerate(beats):img.paste(self.image(b).resize((w,h),Image.Resampling.LANCZOS),(w*(i%cols),h*(i//cols)))
  img.save(ROOT/'test.jpg',quality=95)
def main():
 ar=argparse.ArgumentParser();ar.add_argument('--height',type=int,default=1080,choices=[540,720,1080,1440,2160])
 ar.add_argument('--samples',type=int,default=6)
 ar.add_argument('--silent',action='store_true');ar.add_argument('--cpu',action='store_true')
 ar.add_argument('--test',action='store_true')
 a=ar.parse_args()
 if a.test:
  Film(720).grid([-8,-6.7,-6.25,-4.,-2.8,-.9,0,.85,2.25,3.4,4.,5.1,6.25,7.5,8,9.5,11.25,12,14,14.75,15.5,16,16.65,17.5,18.8,19.65,20,21,22.25,24,25,26.25,28,30.6,32,33.45,34.65,36.2,37.5,38.7,39.8,40.26,41.3,43.1])
  return
 f=Film(a.height)
 with tempfile.TemporaryDirectory() as folder:
  audio=[]
  if not a.silent:
   from score import compose
   wav=Path(folder)/'music.wav';compose(wav)
   audio=['-i',str(wav),'-c:a','aac','-b:a','320k']
  codec=['-c:v','libx264','-preset','medium','-crf','16'] if a.cpu else ['-c:v','h264_nvenc','-preset','p6','-rc','vbr','-cq','15','-b:v','0']
  dest=ROOT/('silent.mp4' if a.silent else '蝴蝶-完整版.mp4')
  args=['ffmpeg','-y','-v','error','-f','rawvideo','-s','%dx%d'%f.size,'-pix_fmt','rgb24','-framerate','60','-i','pipe:0',*audio,*codec,'-vf','vflip,scale=out_color_matrix=bt709,format=yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movie_timescale','48000','-movflags','+faststart',str(dest)]
  with sp.Popen(args,stdin=sp.PIPE) as enc:
   for i in range((END-START)*40):
    enc.stdin.write(f.frame(i/40+START,a.samples))
    if not i%160:print(i,flush=True)
   enc.stdin.close()
   if enc.wait():raise RuntimeError("Encoding failed")
if __name__=='__main__':main()
