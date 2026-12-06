from pathlib import Path
import argparse,subprocess,tempfile
from PIL import Image
import moderngl as gl
ROOT=Path(__file__).resolve().parent
vertex="""#version 330
void main(){gl_Position=vec4(-1+4*(gl_VertexID&1),-1+2*(gl_VertexID&2),0.,1.);}"""
class Render:
 def __init__(self,h=1080):
  self.size=size=(h*16//9,h)
  self.g=g=gl.create_standalone_context()
  code='\n'.join((ROOT/(f+'.glsl')).read_text() for f in ('ink','scenes','flight'))
  self.p=p=g.program(vertex_shader=vertex,fragment_shader=code.replace('uniform float b;', 'uniform float b;uniform float weight;').replace('result=vec4(c,1.);','result=vec4(c*weight,1.);'))
  p['res']=size
  self.va=g.vertex_array(p,[])
  self.fb=g.simple_framebuffer(size,components=4,dtype='f2')
  self.fb.use()
  self.g.enable(gl.BLEND)
  self.g.blend_func=(gl.ONE,gl.ONE)
  m=Image.open(ROOT/'separation.png').convert('RGBA')
  self.tex=g.texture(m.size,4,m.tobytes())
  self.tex.repeat_x=self.tex.repeat_y=False
  self.tex.build_mipmaps()
  self.tex.anisotropy=4.
  self.tex.use(0)
 def frame(self,beat,n=1):
  self.fb.clear()
  self.p['weight']=1/n
  for j in range(n):
   self.p['b']=beat+j*.38/(n*36)
   self.va.render(vertices=3)
  return self.fb.read(components=3)
 def proof(self,beats,cols=4):
  sheet=Image.new('RGB',(cols*416,234*((len(beats)+cols-1)//cols)))
  for i,b in enumerate(beats):
   im=Image.frombytes('RGB',self.size,self.frame(b))
   sheet.paste(im.resize((416,234),Image.Resampling.LANCZOS),(416*(i%cols),234*(i//cols)))
  sheet.save(ROOT/'proof.jpg',quality=95)
def render(h,n,cpu,quiet):
 r=Render(h)
 with tempfile.TemporaryDirectory() as d:
  audio=[]
  if not quiet:
   from score import compose
   wav=Path(d)/'score.wav';compose(wav)
   audio=['-i',str(wav),'-c:a','aac','-b:a','320k']
  dst=ROOT/('silent.mp4' if quiet else ('蝴蝶.mp4' if h==1080 else f'蝴蝶-{h}p.mp4'))
  codec=['-c:v','libx264','-crf','16','-preset','medium'] if cpu else ['-c:v','h264_nvenc','-preset','p6','-rc','vbr','-cq','15','-b:v','0']
  args=['ffmpeg','-y','-v','error','-f','rawvideo','-s','%dx%d'%r.size,'-pix_fmt','rgb24','-framerate','60','-i','pipe:0',*audio,*codec,
        '-vf','scale=out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-movflags','+faststart',str(dst)]
  with subprocess.Popen(args,stdin=subprocess.PIPE) as out:
   for i in range(1440):
    out.stdin.write(r.frame(i/36,n))
    if i%180==0:print(i,flush=True)
   out.stdin.close()
   if out.wait():raise RuntimeError("FFmpeg error")
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--height',type=int,choices=[540,720,1080,1440,2160],default=1080)
 ap.add_argument('--samples',type=int,default=7)
 ap.add_argument('--proof',action='store_true')
 ap.add_argument('--cpu',action='store_true')
 ap.add_argument('--silent',action='store_true')
 args=ap.parse_args()
 if args.proof:Render(720).proof([0,1.55,5.3,7.45,9.4,10.5,11.95,13.1,14.3,16.45,17.13,18,20.6,22,22.9,24.36,25.35,27.24,29.35,31.8,33.5,35,36,38.4])
 else:render(args.height,args.samples,args.cpu,args.silent)
