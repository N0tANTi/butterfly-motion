in vec3 xyz,norm;
in float mat;
out vec3 N,P,X;
out float m;
void main(){
 X=xyz;
 X.z+=.58*pow(max(.0,X.y-.2),2.)*(fold+lag);
 X.z-=.18*pow(max(.0,-X.y-.14),2.)*fold;
 m=mat;N=model*norm;P=center+model*X;
 gl_Position=project(P);
}
