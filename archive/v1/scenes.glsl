
// On paper. All timings in 100 BPM quarters.
float blink(float t){return ease(-.22,0.,t)-ease(0.,.35,t);}
vec3 opening(vec2 p,float t){
 vec3 c=paper;
 float k=ease(3.22,4.62,t);
 float w=270.+28.*cos(t*TAU*.5)+785.*k;
 float closed=blink(t-.44)+blink(t-2.74)+blink(t+1.06);
 float h=141.*(1.-closed)+590.*k;
 float x=abs(p.x)/w;
 float bow=1.-x*x;
 float edge=abs(p.y)-h*bow;
 float vis=inside(edge);
 float gaze=(-105.*spring((t-.82)*1.86)+200.*spring((t-1.69)*2.2)-95.*spring((t-2.69)*1.61))*(1.-k);
 vec2 look=p-vec2(gaze,-18.*gauss((t-1.49)*2.4));
 vec3 e=gem(mix(vec3(1.),paper,k),look,124.,0.);
 c=mix(c,e,vis);
 float edgeWidth=mix((p.y<0.?19.:6.)*sat(bow)+.8,1.4,k);
 c=mix(c,ink,line(edge,edgeWidth)*inside(abs(p.x)-w)*(1.-k*k));
 // three hairs extend the outer lid
 for(int j=0;j<3;j++){
  float z=.66+.106*float(j);
  vec2 u=turn(vec2(abs(p.x)-w*z,p.y+h*(1.-z*z)),.88-.16*float(j)-.55*closed);
  float l=50.-float(j)*6.;
  float m=line(u.y-.003*u.x*u.x,8.*sat(1.-u.x/l))*inside(-u.x)*inside(u.x-l);
  c=mix(c,ink,m*(1.-k));
 }
 // orbital constructions set the scale and snap into the next scene
 float rr=w+31.+8.*closed;
 vec2 q=turn(p,.5*PI+.31*sin(PI*t*.5));
 c=mix(c,ink,ring(p,rr,1.2)*(.16+.55*sm(-.4,.2,cos(2.*atan(q.y,q.x+.01))))*(1.-k));
 for(int j=-1;j<=1;j+=2){
  vec2 u=q-vec2(rr*float(j),0.);
  c=mix(c,ink,circle(u,8.+7.*closed));
  u=p-vec2(float(j)*(w+106.),0);
  c=mix(c,j<0?iris:coral,star(turn(u,.35*sin(t*PI)),23.+20.*closed));
 }
 return c;
}
vec2 foldSector(vec2 p,float a,float count){
 float stepA=TAU/count;
 float n=floor((atan(p.y,p.x+.00001)-a)/stepA+.5);
 return turn(p,-a-n*stepA);
}
vec3 orb(vec2 q,float a){
 q=turn(q,a);
 float d=length(q);
 float h=-q.y-.35*q.x*q.x+.08*sin(4.*q.x+phase());
 vec3 c=solar(.37+.39*h-.22*q.x+.11*cos(3.7*q.x));
 c=mix(c,pearl,sm(-.21,.15,h)*.56);
 c=mix(c,paper,.7*gauss(h/.104)*gauss(q.x/.5));
 return mix(c,lilac,.25*pow(sat(d),4.));
}
vec3 petals(vec3 c,vec2 p,float a,float grow,float len,float n,float color){
 vec2 s=foldSector(p,a,n);
 float width=sin(PI/n)*.73;
 vec2 q=s/len;
 float h=sm(0.,.73,q.x);
 vec2 m=vec2((q.x-.51)/.49,q.y/(width*(.35+.57*h)));
 float mask=circle(m,1.);
 vec3 dye=mix(dusk(h),orb(m,a),color);
 float rib=sin(atan(q.y,q.x+.01)*245.);
 dye+=.044*sm(1.6,.1,fwidth(rib))*rib;
 dye=mix(dye,ink,inside(.92-length(m)));
 dye=mix(dye,pearl,oval(q-vec2(.80,0),vec2(.044,.024)));
 return mix(c,dye,grow*mask);
}
vec3 bloom(vec2 p){
 float wake=sm(4.10,4.65,b);
 float zoom=exp(1.34*ease(8.05,9.96,b));
 p/=zoom;
 vec3 c=paper;
 float un=spring(b-4.15);
 float ang=1.91*ease(4.06,6.29,b)+.193*b-.87*ease(6.5,7.7,b)+2.7*ease(8.13,10.,b);
 float t=ease(5.6,6.82,b);
 for(int j=-1;j<=1;j+=2){
  vec2 q=p-float(j)*polar(.85*sin(b-4.2))*mix(490.,281.,un);
  c=orbits(c,q,286.,ang*2.,ink);
 }
 c=orbits(c,p,mix(111.,428.,un),-ang,ink);
 c=petals(c,p,ang+PI/8.,1.,mix(92.,365.,t),8.,0.);
 c=petals(c,p,ang,1.,mix(100.,407.,t),8.,1.);
 vec2 q=foldSector(p,ang,8.);
 float r=mix(mix(88.,257.,un),319.,t);
 vec2 ball=q-vec2(r,0.);
 float sz=mix(12.,77.,un)*(1.-.63*t);
 c=mix(c,mix(orb(ball/sz,-ang),ink,t),circle(ball,sz));
 c=mix(c,paper,star(turn(ball,ang),mix(0.,22.,t)));
 q=foldSector(p,ang+PI/8.,8.);
 c=mix(c,ink,star(q-vec2(418.,0.),18.*t));
 float r0=124.-22.*sin((b-4.3)*4.)*sm(6.,4.4,b);
 c=mix(c,ink,ring(p,r0+21.,1.76)*t);
 c=mix(c,pearl,circle(p,r0+8.*t));
 c=gem(c,p,r0,0.);
 return c;
}
float beatwing(float speed){
 return pow(.5-.5*cos(speed*TAU),1.37);
}
vec3 haloArt(vec2 p,vec3 bg,vec3 col){
 float l=sm(12.,13.4,b)*(1.-sm(18.98,19.5,b));
 float a=phase()*.4;
 vec3 c=bg;
 for(int j=-1;j<=1;j+=2){
  vec2 ctr=float(j)*vec2(245.,0.)*l;
  c=orbits(c,p-ctr,401.,(j>0?0.:PI)-float(j)*a,col);
 }
 c=orbits(c,p,384.,a,col);
 vec2 q=abs(p)-vec2(727.,0.);
 c=mix(c,col,star(turn(q,a),26.));
 q=abs(p)-vec2(0,385);
 c=mix(c,col,circle(q,12.));
 return mix(bg,c,l);
}
vec3 reveal(vec2 p){
 float reveal=ease(10.56,13.36,b);
 float z=exp(mix(log(7.634),log(1.22),reveal));
 float f=sm(12.13,12.94,b);
 float fold=(beatwing((b-13.)*1.23+.14*sin(b*4.2))*1.46-.24)*f;
 fold+=.13*beatwing(.8*b)*f;
 float ang=.9*sin((1.-reveal)*PI)-.09*sin((b-13.1)*2.)*f;
 // On the beat, swap the inks like consecutive prints from the same plate.
 vec3 bg=paper;
 float dye=0.;
 if(b>=16. && b<17.){bg=lilac;dye=2.;}
 if(b>=17. && b<17.75){bg=honey;dye=3.;}
 if(b>=17.75 && b<19.){bg=ink;dye=1.;}
 z*=1.+.13*spring(b-16.)+.105*spring(b-17.)+.32*spring(b-17.75)-.54*spring(b-19.);
 float dive=ease(19.21,20.22,b);
 z*=1.+1.95*dive;
 vec2 q=turn(p,-ang)/z+vec2(248,-119)*(1.-reveal);
 q.y-=f*(21.*fold+9.*sin(phase()));
 vec3 c=haloArt(p,bg,b>=17.75&&b<19.?paper:ink);
 return butterfly(c,q,fold,.07*sin(b*4.)*f,dye);
}
// Macro graphic interlude constructed from the same wing, without raster backdrops
vec3 printScene(vec2 p){
 float t=b-20.;
 if(t<1.5){
  vec2 q=foldSector(p,PI*.5+.27*t+.21*spring(t),10.);
  q=vec2(q.x,abs(q.y));
  q=turn(q,-.16)/mix(2.4,1.62,sm(0.,1.7,t))+vec2(45,-87);
  vec3 c=butterfly(lilac,q,.065*sin(t*6.),0.,0.);
  return gem(c,p,82.+40.*cos(t*4.),0.);
 }
 if(t<2.5){
  vec2 q=turn(p,-.31)/(.96+.14*t);
  vec2 cell=vec2(465.,362.);
  q.y+=t*163.;
  float row=floor(q.y/cell.y+.5);
  q.x+=row*.5*cell.x;
  float n=mod(floor(q.x/cell.x+.5)+row,2.);
  q=mod(q+.5*cell,cell)-.5*cell;
  vec3 c=mix(vec3(1.,.56,.67),paper,star(vec2(abs(q.x)-cell.x*.5,q.y),30.));
  return butterfly(c,q/.51,.96*beatwing(b*1.62+n*.5),0.,n+1.);
 }
 vec2 q=foldSector(p,.37*t-.32*ease(2.6,4.,t),8.);
 q=vec2(q.x,abs(q.y));
 q=turn(q,-.38)/mix(1.94,2.93,ease(2.5,3.99,t))+vec2(67,-65);
 vec3 c=butterfly(honey,q,.08,0.,3.);
 return gem(c,p,mix(116.,1125.,ease(3.22,4.12,t)),0.);
}
