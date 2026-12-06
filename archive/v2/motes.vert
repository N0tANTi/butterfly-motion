in vec3 xyz,velocity;
in vec2 event;
in float seed;
out vec3 shine;
out float opacity;
void main(){
 float age=mod(beat-event.x+32.,32.);
 vec3 p=xyz+(1.-exp(-age*1.2))*velocity+vec3(0.,0.,-.19*age*age);
 gl_Position=project(p);
 float dia=(.0018+.008*pow(seed,8.))*lens*1080./max(.3,gl_Position.w);
 float blur=coc(gl_Position.w);
 gl_PointSize=clamp(length(vec2(blur,dia))*size.y/1080.,1.,79.);
 float glint=.12+2.35*pow(.5+.5*cos(age*10.+seed*3680.),8.);
 shine=mix(aqua,gold,step(.5,fract(seed*71.)));
 opacity=.83*event.y*glint*S(0.,.086,age)*S(1.85,.32,age)*S(0.,.07,p.z)*sq(dia)/(.0001+sq(dia)+sq(blur));
 if(age>1.85||p.z<0.)gl_Position.x=1.e3;
}
