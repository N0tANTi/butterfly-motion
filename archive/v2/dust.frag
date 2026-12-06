in vec3 shine;
in float opacity;
out vec4 outColor;
void main(){
 float d=length(2.*gl_PointCoord-1.);
 outColor=vec4(shine*opacity*S(1.,0.,d),0.);
}
