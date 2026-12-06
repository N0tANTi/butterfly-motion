
vec2 track(float t){return vec2(617.*sin(t*TAU),-221.*sin(2.*t*TAU));}
vec3 flower(vec3 c,vec2 p,float size,float lag,float n,float variant){
 float u=b-lag;
 if(u<=0.||length(p)>size*1.48)return c;
 float h=spring(u*.86);
 float a=(1.-h)*1.14+.112*u+lag;
 float r=max(.1,size*h);
 vec2 d=foldSector(p,a,n)/r;
 float fat=.87*sin(PI/n);
 vec2 q=vec2((d.x-.51)/.49,d.y/(fat*(.55+.5*d.x)));
 float k=sat(d.x+.16*sin(7.*q.y+2.*a));
 vec3 petal=variant<1.?solar(.18+.67*k):(variant==1.?dusk(k*.83):mix(rose,coral,k));
 float vein=atan(d.y,d.x+.001)*191.;
 petal+=.063*cos(vein)*sm(2.8,1.,fwidth(vein))*sm(1.,.51,d.x);
 c=mix(c,petal,circle(q,1.));
 c=mix(c,ink,circle(p,r*.217));
 c=mix(c,paper,star(turn(p,2.*a),r*.19));
 return c;
}
vec3 leaves(vec3 c,vec2 q,float a,float r,float lag){
 float k=spring((b-lag)*1.1);
 if(k<.01)return c;
 q=turn(q,-a-(1.-k)*.9)/(k*r);
 q.y+=.36*q.x*(q.x-1.4);
 float halfW=.9*q.x*(1.-q.x);
 float leaf=inside(abs(q.y)-halfW);
 vec3 dye=two(iris,ink,q.x*.6+q.y+.2);
 dye=mix(dye,paper,line(q.y,.01)*sat(1.-q.x*q.x));
 return mix(c,dye,leaf);
}
vec3 pathArt(vec3 c,vec2 p,float v){
 // Invert the parametric curve near the pixel; two possible branches at the crossing.
 // Minimise distance with four bounded steps of tangent projection.
 float x=asin(clamp(p.x/617.,-.999,.999))/TAU;
 for(int j=0;j<2;j++){
  float a=j==0?x:.5-x;
  for(int i=0;i<5;i++){
   vec2 d=TAU*vec2(617.*cos(TAU*a),-442.*cos(2.*TAU*a));
   a+=clamp(dot(p-track(a),d)/dot(d,d),-.04,.04);
  }
  a=fract(a);
  float dist=length(p-track(a));
  float cut=sm(0.,.026,v-a)*sm(.89,.63,v-a);
  // signed distance (keeps subpixel curves from sparkling)
  float sd=dot(p-track(a),normalize(vec2(442.*cos(2.*TAU*a),617.*cos(TAU*a))));
  float l=line(sd,1.65)*sm(7.,3.,dist);
  float dot1=circle(p-track(floor(a*96.+.5)/96.),3.);
  c=mix(c,ink,cut*max(.69*l,dot1));
 }
 return c;
}
vec3 garden(vec2 q,float v){
 vec3 c=pathArt(paper,q,v);
 for(int i=0;i<2;i++){
  float a=float(i);
  vec2 p=i==0?q:vec2(-q.x,q.y);
  float lag=25.+4.15*a;
  p.y+=a*38.;
  p.x-=285.*ease(33.60+.15*a,35.27,b);
  c=leaves(c,p-vec2(320,-292),-2.91,192.,lag+.23);
  c=leaves(c,p-vec2(340,-268),-1.97,173.,lag+.45);
  c=flower(c,p-vec2(356,-294),123.,lag+.32,10.-a*3.,a);
  c=flower(c,p-vec2(526,-349),52.,lag+.55,6.,2.-a*2.);
  c=leaves(c,p-vec2(717,65),-1.4,249.,lag+1.36);
  c=leaves(c,p-vec2(707,50),-.43,183.,lag+1.33);
  c=flower(c,p-vec2(700,101),173.,lag+1.58,8.+a*4.,1.-a);
  c=flower(c,p-vec2(578,286),65.,lag+2.14,5.,a);
  c=leaves(c,p-vec2(300,278),.44,189.,lag+2.76);
  c=flower(c,p-vec2(278,277),94.,lag+2.87,7.,2.);
  c=flower(c,p-vec2(139,257),33.,lag+3.25,10.,1.-a);
  for(int j=0;j<4;j++){
   float f=float(j),t=(f+.52)*.11;
   vec2 z=p-track(t)*vec2(.7,.63);
   float h=spring(b-lag-f*.77);
   c=mix(c,j%2==0?ink:honey,star(turn(z,h*.8+phase()*.26),h*(12.+5.*f)));
  }
 }
 return c;
}
vec3 flight(vec2 p){
 float v=sm(24.,34.75,b);
 // accelerate through the straightaways
 v+=.056*sin(TAU*v);
 vec2 pos=track(v);
 vec2 dir=normalize(vec2(617.*cos(TAU*v),-442.*cos(2.*TAU*v)));
 float stop=ease(33.35,35.12,b);
 float ang=atan(dir.x,-dir.y);
 if(v<.19)ang*=sm(24.,24.84,b);
 if(v>.88)ang*=1.-stop;
 float stroke=beatwing(2.14*b+.13*sin(b*6.));
 float flap=(-.26+1.59*stroke)*(1.-stop);
 float bank=.19*sin(v*TAU*2.)*(1.-stop);
 float s=.428+.064*sin(b*3.24)+.24*gauss((v-.5)*30.);
 s=mix(s,1.18,stop);
 float follow=.44+.18*sin(phase()*.51);
 float zoom=mix(2.53,1.,sm(24.02,28.5,b))-.37*gauss((b-25.53)*1.38)+.36*gauss((v-.60)*9.);
 follow=max(follow,1.-1./zoom*.65);
 float dive=ease(35.,37.27,b);
 zoom*=exp(2.76*dive);
 vec2 q=p/zoom+follow*pos+vec2(248,-119)*s*ease(34.77,36.44,b);
 vec3 c=garden(q,v);
 vec2 rel=q-pos;
 c=mix(c,vec3(.47,.21,.34),puff((rel-vec2(23,70))/(vec2(305,185)*s))*.27);
 vec2 wing=turn(rel,-ang)/s;
 c=butterfly(c,wing,flap,bank,0.);
 // Pupil opens like an aperture onto the flying insect.
 if(b<24.80){
  float opening=1140.*ease(23.95,24.79,b);
  vec3 cover=jewel(p/(1110.+1280.*opening/1140.),0.);
  c=mix(cover,c,circle(p,opening));
 }
 return c;
}
vec3 drawScene(vec2 p){
 if(b<4.58){
  vec3 c=opening(p,b);
  if(b>4.08)c=mix(c,bloom(p),sm(4.08,4.58,b));
  return c;
 }
 if(b<10.){
  vec3 c=bloom(p);
  if(b>9.56){
   // unmask the wing radially, starting behind the pupil
   c=mix(c,reveal(p),circle(p,mix(14.,1140.,ease(9.56,10.,b))));
  }
  return c;
 }
 if(b<20.)return reveal(p);
 if(b<24.)return printScene(p);
 if(b<37.25)return flight(p);
 float z=exp(2.23237*(1.-ease(37.25,38.85,b)));
 return opening(p/z,b-40.);
}
void main(){
 vec2 p=(gl_FragCoord.xy-.5*res)*1000./res.y;
 vec3 c=drawScene(p);
 float contrast=1.-dot(c,vec3(.28,.60,.12));
 vec2 uv=floor(p*1.17);
 float grain=hash(uv)+hash(floor(p*.84)+vec2(31.,514.))-1.;
 float dust=hash(uv*.141+37.);
 float g=.012+.075*sat(5.*contrast)*sat(2.*(1.-contrast));
 c+=g*(grain+.16*(dust-.5));
 result=vec4(c,1.);
}
