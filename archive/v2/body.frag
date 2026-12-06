in vec3 N,P,X;
in float m;
out vec4 outColor;
void main(){
 float seed=hash(floor(X.xy*1804.));
 if(cloud>.01&&seed<S(.01,.39,cloud))discard;
 vec3 n=normalize(N);
 vec3 e=normalize(flip(camera)-P),r=reflect(-e,n);
 float edge=pow(1.-abs(dot(n,e)),2.9);
 float k=pow(max(0.,dot(n,normalize(e+source()))),mix(23.,246.,sat(m)));
 vec3 c=black*.66+vec3(.002,.028,.053)*sq(dot(n,vec3(.3,0.,.88)));
 c+=sky(r)*(.018+edge*.13)+vec3(.28,.205,.13)*edge;
 if(m>2.5)c+=.19*gold;
 if(m>.5&&m<1.5)c+=.25*blue*G((X.z-.011)*55.)*pow(.5+.5*cos(152.*X.y),9.);
 c+=k*(m>1.5?2.:.15)*vec3(1.,.87,.46);
 c*=.74+seed*.57;
 outColor=vec4(c,mirror==1?1.:coc(1./gl_FragCoord.w));
}
