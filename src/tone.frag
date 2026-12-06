uniform sampler2D src,soft;
out vec4 outColor;
void main(){
 vec2 uv=gl_FragCoord.xy/size;
 vec4 blur=texture(soft,uv);
 vec3 c=blur.rgb+(1.-blur.a)*textureLod(src,uv,0.).rgb;
 c*=mix(.77,1.07,day)*exp(-(.68-.43*day)*dot(uv-.5,uv-.5));
 c*=1.-.54*S(19.72,19.85,beat)*(1.-day)*step(beat,20.);
 c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),.0,1.);
 c=pow(c,vec3(.45));
 c=mix(vec3(.012,.012,.033),vec3(1.,.996,.98),c);
 float grain=hash(gl_FragCoord.xy)+hash(gl_FragCoord.yx-10.39)-1.;
 outColor=vec4((c+grain*.019)*(1.-S(42.77,43.98,beat)),1.);
}
