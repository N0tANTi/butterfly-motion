uniform sampler2D reflection;
out vec4 outColor;
vec2 ripple(vec2 p){
 float phase=beat*pi*.25;
 vec2 flatWave=.012*cos(phase+vec2(p.y*.7,p.y*2.+p.x))+.007*cos(phase*2.-vec2(p.y*3.1,p.y*4.-p.x));
 for(int i=0;i<8;i++){
  vec4 s=drops[i];
  vec2 h=p-s.xy;
  float r=length(h)+.0001,age=s.z;
  float k=(r-age*2.16-.24)/(1.+age*.26);
  float wave=sin(k*43.)*G(k*4.)+.28*sin(k*22.+.7)*G(k*2.);
  flatWave+=h/r*wave*.21*s.w/(1.+age)*S(0.,.14,age)*S(4.,2.62,age);
 }
 return flatWave;
}
void main(){
 vec2 uv=gl_FragCoord.xy/size;
 vec2 p=(uv-.5-jitter*.5)*vec2(16./9.,1.);
 vec3 ray=transpose(view)*normalize(vec3(p,lens)); 
 vec3 mist=sky(ray);
 float dist=min(120.,-camera.z/min(-.00001,ray.z));
 vec3 world=camera+ray*dist;
 bool action=beat<0.||beat>38.55;
 vec2 tip=vec2(0.);
 if(action)tip=jet(ray,world,dist);
 vec2 xy=world.xy;
 vec2 slope=ripple(xy);
 if(action){
  if(beat>37.)slope*=1.-.81*S(38.69,39.99,beat);
  slope+=wave(xy-splash.xy,splash.z,beat<0.?.847:.61)+.36*wave(xy-splash.xy,splash.z-1.04,.53);
  slope+=tip;
 }
 vec3 n=normalize(vec3(slope,1.));
 vec3 rd=reflect(ray,n);
 float fr=.22+.78*pow(1.-abs(dot(ray,n)),3.);
 vec3 dark=vec3(.006,.012,.024);
 vec3 pale=vec3(1.22,1.10,.98);
 vec3 c=mix(dark,pale,day)+sky(rd)*fr;
 // Sky and reflected softboxes grade from ivory to pearl in the light passage.
 float wash=S(-.45,.60,rd.x-.42*rd.y+.11*sin(rd.z*6.));
 c=mix(c,mix(vec3(.39,.55,.82),pale,wash)+sky(rd)*fr*.25,day);
 c*=1.-.60*cloud;
 // grazing strip lights pick out the wave crests
 c+=vec3(.36,.67,1.)*(.3+day*.8)*G((rd.x-.63)*6.0)*G((rd.y-.02)*1.42);
 c+=vec3(1.01,.61,.25)*G((rd.x+.38)*9.)*G((rd.y-.49)*3.);
 vec2 d=(xy-center.xy)*vec2(.78,1.06);
 c*=1.-mix(.64,.72,day)*exp(-dot(d,d));
 c*=1.-day*sat((slope.y+slope.x)*3.15+.12);
 c+=mix(blue,gold*1.43,day)*clamp(length(slope)*.71-.02,0.,.2);
 vec3 l=view*vec3(slope,0.);
 vec2 wr=uv+vec2(.57,1.)*l.xy*.56*lens*center.z/max(.85,dist);
 vec4 ref=textureLod(reflection,clamp(wr,.001,.999),1.15+1.9*day+length(slope)*6.);
 float power=mix(.56,.59,day);
 if(beat>38.74)power*=1.-S(38.74,39.77,beat);
 c=c*(1.-ref.a*power)+ref.rgb*power*(1.-.62*day);
 float fog=S(6.,31.,dist);
 c=mix(c,mist,fog)*(1.-.70*cloud);
 float darkwater=max(S(-3.1,-5.64,beat),S(38.,39.85,beat));
 if(darkwater>0.){
  vec3 sapphire=vec3(.004,.012,.028)+vec3(.021,.065,.16)*exp(-sq(rd.y-.75)*7.-sq(rd.x-.2)*12.);
  sapphire+=vec3(1.,.67,.34)*2.7*G((rd.x+.39)*13.)*G((rd.z-.58)*12.);
  sapphire+=vec3(.063,.53,1.27)*G((rd.x+.04)*5.)*G((rd.z-.52)*20.);
  sapphire+=sky(rd)*.17+studio(rd)*S(.13,1.,length(tip))*.42;
  c=mix(c,sapphire,darkwater*.957);
 }
 vec4 water=vec4(c,coc(dist+.33*(1.-darkwater))+1.);
 if(action)water=dropshot(water,ray,slope,world.z);
 outColor=water;
}
