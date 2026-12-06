in vec2 xy,uv;
in float hind;
out vec3 P,N,U;
out vec2 pos;
void main(){
 vec3 p=panel(xy,hind);
 vec3 tangent=panel(xy+vec2(.001,0),hind)-p;
 vec3 speed=panel(xy+vec2(0,.001),hind)-p;
 N=normalize(model*cross(tangent,speed));
 P=model*p+center;U=vec3(uv,hind);pos=vec2(abs(xy.x),xy.y);
 gl_Position=project(P);
}
