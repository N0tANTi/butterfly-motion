in vec2 xy,uv;
in float hind;
in vec3 rnd;
in float seed;
out vec3 shine;
out float opacity;
void main(){
 float a=scatter(uv);
 float z=beat-16.;
 vec3 p=panel(xy,hind);
 // a curved sheet of loose scales; curl is continuous over the wing
 float s=sign(xy.x),x=abs(xy.x),y=xy.y;
 float spin=3.6*y-1.4*x+sin(2.*y)*1.4+z*.71+hind*.64;
 float theta=2.4*x-3.4*y+.82*sin(1.9*x+z*.23);
 float t=cloud*S(0.,.65,uv.x);
 float sd=mix(.024,.43,pow(seed,11.));
 vec3 plume=vec3(s*(.43+.59*sin(spin)+.24*x),
   .16*y+.44*cos(spin)+.44*sin(theta),.42+.61*sin(spin+theta)+.19*cos(5.*x+z));
 p+=a*(t*plume+sd*rnd+.048*sin(vec3(theta*5.,spin,spin*5.)+rnd*.47));
 p.z=abs(p.z+.32)-.32;
 float bright=.51+1.47*pow(sin(seed*1825.+beat*3.)*.5+.5,11.);
 shine=mix(blue*1.26,aqua,S(.5,1.,sin(x*5.+z+y)));
 if(uv.x>.862||seed>.95)shine=mix(gold,vec3(2.,1.72,.92),seed*.6);
 vec3 w=center+model*p;
 gl_Position=project(w);
 float dia=(1.05+1.43*seed*seed+13.*S(.994,1.,seed))*focus/gl_Position.w;
 float blur=abs(gl_Position.w-focus)*2.57;
 gl_PointSize=max(1.,length(vec2(blur,dia))*size.y/1080.);
 opacity=bright*a*dia*dia/(.01+blur*blur+dia*dia);
 if(a<.001)gl_Position.x=1.e3;
}
