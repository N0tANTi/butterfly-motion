#version 330
uniform vec2 size, jitter;
uniform float beat,lens,focus,defocus,fold,lag,hit,day,cloud;
uniform int mirror;
uniform mat3 model,view;
uniform vec3 camera,center;
uniform vec4 drops[8];
const float pi=3.14159265;
const vec3 blue=vec3(.028,.285,1.5),aqua=vec3(.24,1.12,1.72),gold=vec3(2.,.76,.17),black=vec3(.006,.008,.017);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float G(float x){return exp(-x*x);}
float S(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3.-2.*t);}
float hash(vec2 p){
 vec3 a=fract(vec3(p.xyx)*vec3(.1031,.103,.0973));
 a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);
}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);
 f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
vec3 flip(vec3 q){if(mirror==1)q.z*=-1.;return q;}
vec4 project(vec3 q){
 vec3 p=view*(flip(q)-camera);
 return vec4(p.xy*vec2(1.125,2)*lens+jitter*p.z,.999*p.z-.09,p.z);
}
vec3 source(){return normalize(vec3(-.58,.42,.7));}
vec3 sky(vec3 d){
 float l=dot(d,source());
 vec3 amb=mix(vec3(.003,.007,.017),vec3(.89,.83,.76),day);
 float s=dot(d,normalize(vec3(.22,.75,.39)));
 return amb+vec3(.44,.59,.92)*(.82*pow(max(0.,s),8.)+.28*G(d.z*5.)*(.62+.38*d.y))
   +vec3(1.,.58,.29)*(16.*exp(170.*(l-1.))+.46*exp(9.*(l-1.)));
}
float coc(float d){return min(22.,defocus*abs(1.-focus/max(.02,d)));}
vec3 panel(vec2 xy,float hind){
 float x=abs(xy.x)-.022,y=xy.y;
 float a=fold+.56*x*lag+.032*y+.022*sign(xy.x)*sin(beat*pi*.5625);
 float camber=.043*sin(x*3.1)*cos(y*2.5)+.032*sin(y*4.)*min(x,1.)-.039*hind;
 return vec3(sign(xy.x)*(.022+x*cos(a)-camber*sin(a)),y,.014+x*sin(a)+camber*cos(a));
}
float scatter(vec2 uv){return S(.32,1.24,1.67*cloud-.36*uv.x+.14*sin(6.*uv.y));}
