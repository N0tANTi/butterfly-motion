#version 330
uniform vec2 res;
uniform sampler2D plate;
uniform float b;
out vec4 result;
const float TAU=6.2831853,PI=3.14159265;
const vec3 paper=vec3(.988,.967,.929), ink=vec3(.066,.038,.08), honey=vec3(1.,.735,.075),
 rose=vec3(.99,.287,.565), coral=vec3(1.,.281,.035), lilac=vec3(.755,.652,1.), iris=vec3(.269,.24,.925),
 pearl=vec3(1.,.956,.67);
float sat(float x){return clamp(x,0.,1.);}
float ramp(float a,float z,float t){return sat((t-a)/(z-a));}
float sm(float a,float z,float t){float v=ramp(a,z,t);return v*v*(3.-2.*v);}
float ease(float a,float z,float t){float q=ramp(a,z,t);return q*q*q/(q*q*q+pow(1.-q,3.));}
float spring(float x){return x<=0.?0.:1.-cos(6.8*x)*exp(-5.3*x);}
float sq(float x){return x*x;}
float gauss(float x){return exp(-x*x);}
float puff(vec2 p){return exp(-dot(p,p));}
vec2 turn(vec2 p,float a){return mat2(cos(a),sin(a),-sin(a),cos(a))*p;}
vec2 polar(float a){return vec2(cos(a),sin(a));}
float hash(vec2 p){
 vec3 h=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 h+=dot(h,h.yzx+33.33);
 return fract((h.x+h.y)*h.z);
}
float inside(float d){return sat(.5-d/max(.00001,fwidth(d)));}
float line(float d,float w){float aa=max(fwidth(d),.00001);return sat(.5-(d-w*.5)/aa)-sat(.5-(d+w*.5)/aa);}
float circle(vec2 p,float r){return inside(length(p)-r);}
float ring(vec2 p,float r,float w){return line(length(p)-r,w);}
float oval(vec2 p, vec2 r){return circle(p/r,1.);}
float star(vec2 p,float r){
 vec2 v=abs(p);
 return inside(v.x+v.y+sqrt(v.x*v.y)*3.58-r);
}
vec3 two(vec3 c,vec3 d,float v){return mix(c,d,sat(v));}
vec3 solar(float x){
 vec3 c=two(vec3(.585,.008,.185),coral,x*2.9);
 c=two(c,honey,x*2.6-1.);
 return two(c,pearl,x*3.7-2.45);
}
vec3 dusk(float x){
 vec3 c=two(iris,lilac,x*2.);
 return two(c,rose,x*2.2-1.05);
}
float phase(){return b*TAU*.25;}
// The same iris at three scales: eye, rosette, wing.
vec3 jewel(vec2 p,float hue){
 float t=phase(),a=atan(p.y,p.x+.00001),r=length(p);
 vec2 q=turn(p,t*.4-.7+hue);
 float v=.53+.34*q.x-.14*q.y+.12*sin(4.*q.y+cos(q.x*4.7+t));
 vec3 c=solar(v);
 c=mix(c,dusk(.42+.49*q.x),sm(-.15,.67,q.y+.22*sin(3.*q.x+t)));
 c=mix(c,pearl,ring(p,.897,.013)*.7);
 float rays=sin(a*96.+2.8*r+t);
 c=mix(c,pearl,.33*sm(.68,1.,rays)*sm(.83,.54,r)*sm(1.1,.2,fwidth(rays)));
 c=mix(c,ink,inside(.943-r));
 float pr=.495+.043*cos(t*2.);
 vec3 dark=mix(ink,vec3(.22,.12,.33),puff((p-vec2(.14,-.37))/.25));
 c=mix(c,dark,circle(p,pr));
 c=mix(c,pearl,star(turn(p-vec2(.225,-.23),t*.5),.175+.048*cos(t*4.)));
 c=mix(c,paper,circle(p-vec2(.035,-.37),.038));
 return c;
}
vec3 gem(vec3 c,vec2 p,float r,float hue){return mix(c,jewel(p/r,hue),circle(p,r));}
vec3 orbits(vec3 c,vec2 p,float r,float a,vec3 k){
 c=mix(c,k,ring(p,r,1.15)*.8);
 return mix(c,k,circle(p-r*polar(a),5.4));
}
// An animated colour separation printed onto a bending wing.
vec3 paintwing(vec2 p,vec4 m,float fold,float variant){
 float t=phase();
 float x=p.x*.008,y=p.y*.008;
 float v=.5+.20*sin(y*2.+.89*t+x)+.26*sin(x*2.14+.72*t-2.*fold-y)+.135*sin(3.91*y-1.55*x-.73*t);
 vec3 c0=solar(v),c1=dusk(v),c2=two(rose,pearl,v*1.3-.28),c3=two(honey,paper,v*1.42-.42);
 if(variant==1.){c0=dusk(1.-v);c1=solar(v);c2=two(iris,lilac,v);c3=rose;}
 if(variant==2.){c0=two(vec3(.91,.12,.35),coral,v);c1=two(rose,pearl,v);c2=solar(v);c3=paper;}
 if(variant==3.){c0=two(iris,vec3(.48,.83,1.),v);c1=two(lilac,paper,v);c2=two(iris,rose,v);c3=honey;}
 float black=m.g,white=m.b;
 float id=3.*m.r/max(.01,1.-black-white);
 vec3 c=two(two(two(c0,c1,id),c2,id-1.),c3,id-2.);
 // interference lines follow the fan of veins
 float a=atan(p.y-15.,p.x+.001);
 float stripe=470.*a+sin(x*3.)*5.;
 c+=vec3(.05)*sin(stripe)*sm(2.7,.7,fwidth(stripe));
 float ribbon=v-.719;
 c=mix(c,pearl,.31*gauss(ribbon*29.));
 c=mix(mix(c,ink,black),paper,white);
 vec2 o=p-vec2(248,-119);
 float r=length(o);
 c=mix(c,ink,ring(o,74.,1.25));
 c=mix(c,pearl,ring(o,64.,7.));
 c=gem(c,o,62.,0.);
 float s=sin(atan(o.y,o.x+.001)*28.);
 c=mix(c,pearl,inside(length(vec2(75.-r,s*2.65))-1.16));
 // silk reflections, moving relative to the pigment as the wing turns
 float h=p.x*.0025+.12*sin(y+1.2*fold)-.8*fold-.08;
 float gloss=gauss(h*9.)*.28+gauss((h-.28)*2.3)*.083;
 c=mix(c,vec3(1.,.94,.84),gloss*(.5+.5*cos(fold))*(1.-sm(70.,59.,r)));
 c*=.98-.1*fold-.24*gauss(p.x*.026);
 return c;
}
vec3 butterfly(vec3 c,vec2 p,float flap,float bank,float dye){
 // Orthographic view. A quadratic wing section provides a flexible tip.
 float side=sign(p.x);
 p.x=abs(p.x);
 float fold=clamp(flap+side*bank,-.59,1.44);
 float A=cos(fold);
 float B=.00026*sq(sin(fold));
 float x=2.*p.x/(A+sqrt(A*A+4.*B*p.x));
 float y=p.y+.26*x*sin(fold)*(1.-x*.00046);
 vec2 q=vec2(x,y);
 vec2 uv=vec2(x/460.,.5+y/700.);
 vec2 gx=dFdx(uv),gy=dFdy(uv);
 if(length(gx)>.08)gx=vec2(.004,0);
 if(length(gy)>.08)gy=vec2(0,.004);
 vec4 m=textureGrad(plate,uv,gx,gy);
 c=mix(c,paintwing(q,m,fold,dye),m.a);
 // antennae with changing tip angles and club endings
 float t=sat((-p.y-53.)/123.);
 float ext=71.+11.*flap+6.*sin(phase()*2.5);
 float ax=7.+ext*t*(.27+.73*t);
 float an=line(p.x-ax,2.65+.8*t)*inside(abs(p.y+114.5)-61.5);
 c=mix(c,ink,max(an,oval(turn(p-vec2(7.+ext,-176.),.73),vec2(10.,3.9))));
 float body=max(oval(p-vec2(0,68),vec2(12,88)),oval(p,vec2(19,42)));
 body=max(body,circle(p-vec2(0,-43),15.));
 vec3 ch=mix(ink,vec3(.33,.215,.37),gauss(p.x/7.)*.56);
 ch=mix(ch,honey,.82*sm(.8,.98,cos(p.y*.46+.018*p.x*p.x))*sm(39.,55.,p.y)*sm(153.,142.,p.y));
 ch=mix(ch,paper,circle(p-vec2(8,-49),2.8));
 ch=mix(ch,lilac,oval(p-vec2(8,1),vec2(1.2,22.))*.8);
 return mix(c,ch,body);
}
