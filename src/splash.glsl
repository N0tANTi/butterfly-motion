// Additional close focus shots at the two ends of the film.
uniform vec4 splash;
vec3 studio(vec3 ray){
 vec3 col=sky(ray);
 float az=dot(ray,normalize(vec3(.38,.54,.75)));
 return col+.54*blue*G((ray.z-.32)*3.42)+vec3(1.2,1.36,1.75)*pow(max(az,0.),16.)+
    vec3(.93,.64,.22)*G((ray.x+.30)*6.)*G((ray.z+.36)*3.);
}
vec4 bead(vec4 old,vec3 ray,vec3 ctr,float rad,float mirrored){
 if(rad<.001)return old;
 vec3 delta=ctr-camera;
 float t=dot(ray,delta);
 vec3 v=t*ray-delta;
 float l=dot(v,v);
 if(l>=rad*rad)return old;
 float span=sqrt(rad*rad-l);
 vec3 N=(v-ray*span)/rad;
 if(mirrored>.5){ray.z=-ray.z;N.z=-N.z;}
 vec3 rd=reflect(ray,N);
 vec3 tr=refract(ray,N,.746);
 vec3 exitN=N-2.*tr*dot(tr,N);
 tr=refract(tr,-exitN,1.340);
 float F=.052+.948*pow(1.-sat(-dot(N,ray)),4.7);
 vec3 light=sky(tr)*.44+vec3(.006,.035,.10)*pow(1.-sat(tr.z),3.);
 light+=.21*blue*G((tr.x-.3)*3.)*G((tr.z-.29)*3.);
 light+=1.03*gold*G((tr.x+.36)*9.)*G((tr.z-.55)*4.);
 vec3 c=mix(light,studio(rd),F);
 c+=vec3(3.5,3.,2.6)*G((rd.x-.59)*13.)*G((rd.z-.68)*5.)*S(.2,-.1,rd.y);
 float k=mix(.99,.60,mirrored);
 return mix(old,vec4(c,coc(t)),k);
}
float mound(float r,float age){
 float bump=.112*G((age-.371)/.177)*G(r/.033);
 float crown=.068*G((age-.134)/.115)*G((r-.055-.182*age)/.024);
 float skirt=.031*G((age-.312)/.235)*G(r/.079);
 return (bump+crown+skirt)*S(-.06,.072,age);
}
vec2 jet(vec3 ray,inout vec3 world,inout float dist){
 float age=splash.z;
 if(age<-.06||age>.96||length(world.xy-splash.xy)>.87)return vec2(0);
 float stepD=.172/(38.*max(.1,-ray.z));
 float L=dist-stepD*38.,R=dist;
 for(int i=1;i<=38;i++){
  vec3 p=camera+ray*(L+stepD);
  if(p.z<mound(length(p.xy-splash.xy),age)){R=L+stepD;break;}
  L+=stepD;
 }
 for(int j=0;j<5;j++){
  float middle=(L+R)*.5;
  vec3 p=camera+ray*middle;
  if(p.z>mound(length(p.xy-splash.xy),age))L=middle;else R=middle;
 }
 dist=.5*(L+R);
 world=camera+ray*dist;
 vec2 d=world.xy-splash.xy;
 float r=length(d);
 return d/max(.00001,r)*(mound(r-.0001,age)-mound(r+.0001,age))*5000.;
}
vec2 wave(vec2 d,float t,float width){
 if(t<=0.)return vec2(0);
 float r=length(d),a=(r-t*width-.059)/(1.+t*.64);
 return (cos(117.*a)*G(10.*a)-.56*cos(60.*a)*G(5.*a))*.19/(1.+t*.49)*S(0.,.19,t)*d/max(.002,r);
}
vec4 dropshot(vec4 c,vec3 ray,vec2 slopes,float level){
 float age=splash.z;
 float r=beat<0.?.053:.064*S(38.55,38.84,beat);
 vec3 ctr=vec3(splash.xy,splash.w);
 if(beat>0.)ctr.x-=.24*sat(-age/1.35);
 if(age<.052){
  r*=S(.056,-.021,age);
 }else{
  r=.020*S(.308,.42,age)*S(1.07,.976,age);
  ctr.z=.216*(1.-sq((age-.606)/.438));
 }
 if(age>1.10 || r<.001)return c;
 vec3 mirrorPos=vec3(ctr.xy+ctr.z*slopes*1.2,-max(.008,ctr.z));
 if(level<.002)c=bead(c,ray,mirrorPos,r,1.);
 return bead(c,ray,ctr,r,0.);
}
