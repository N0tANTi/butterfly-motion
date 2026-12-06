uniform sampler2D src;
out vec4 outColor;
void main(){
 vec2 u=gl_FragCoord.xy*2./size;
 vec4 here=textureLod(src,u,1.);
 float r=here.a;
 vec3 sum=here.rgb;
 float w=1.;
 float f=hash(gl_FragCoord.xy)*6.28;
 for(int i=0;i<56;i++){
  float a=float(i)*2.39996+f;
  float l=sqrt((float(i)+.5)/56.);
  vec2 dst=r*l*vec2(cos(a)*.5625,sin(a))/1080.;
  vec4 at=textureLod(src,u+dst,max(0.,log2(max(r,1.)/6.)));
  float s=S(-.7,.35,at.a+.82-l*r);
  sum+=s*at.rgb;w+=s;
 }
 vec3 glow=textureLod(src,u,3.).rgb*.045+textureLod(src,u,4.7).rgb*.052+textureLod(src,u,6.35).rgb*.05+textureLod(src,u,7.7).rgb*.052;
 float weight=S(.75,2.67,r);
 outColor=vec4(glow*mix(1.,.35,day)+sum*(weight/w),weight);
}
