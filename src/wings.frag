in vec3 P,N,U;
in vec2 pos;
out vec4 outColor;
float ink(float d,float w){
 float f=max(.00004,fwidth(d));
 return sat(.5-(d-w)/f)-sat(.5-(d+w)/f);
}
void main(){
 float u=U.x,v=U.y,h=U.z;
 vec3 eye=normalize(flip(camera)-P);
 vec3 normal=normalize(N);
 bool back=dot(eye,normal)<0.;
 if(back)normal=-normal;
 vec2 sh=pos+3.*h;
 float stain=noise(sh*38.)-.5,rough=noise(sh*155.)-.5;
 // arc and spoke coordinates for rows of staggered imbricate scales
 float arc=length(pos)+.013*noise(sh*7.)+.003*noise(sh*21.);
 vec2 tile=vec2(arc*356.,atan(pos.y,pos.x)*497.*(.46+.53*arc)+stain*.62);
 tile.y+=.52*mod(floor(tile.x),2.);
 vec2 uv=fract(tile)-.5;
 vec2 id=floor(tile);
 float ran=hash(id),dust=hash(id+13.);
 float ridge=.25-uv.x-.38*uv.y*uv.y;
 float scale=1.+.58*(ran-.5)+.25*ridge-.38*S(.32,.5,abs(uv.y))+.21*rough;
 if(cloud>0.&&dust<scatter(U.xy))discard;
 if(u>.995+dust*.005||v<.002*ran)discard;
 // discal cell and fan of branching secondary veins
 float bend=(.026*sin(7.*u+5.*v)+.027*sin(4.*u))*sin(pi*v)+.0009*stain;
 float a=v+bend;
 float cell=.46+.14*cos(6.*(a-.35))+.019*sin(39.*a);
 float f=a*(9.-h),q=fract(f);
 float tip=u-cell;
 float mid=S(.21,.24,a)*S(.68,.64,a);
 float d=(fract(f+.5)-.5)*(.167*u+.01);
 float ribs=ink(d,.0023+.001*S(.83,0.,u))*(1.-mid*S(.011,-.008,tip));
 ribs=max(ribs,ink(tip,.0036)*mid);
 ribs=max(ribs,ink((a-.264+.036*sin(pi*u*1.3))*u,.0026)*S(.025,-.01,tip));
 ribs=max(ribs,ink((a-.624-.047*sin(pi*u*1.3))*u,.0026)*S(.025,-.01,tip));
 // distortion of the reflected light across each membrane pocket
 vec3 B=normalize(cross(normal,model[1]));
 vec3 T=cross(normal,B);
 float valleys=sin(2.*pi*f)*(1.-mid*S(.02,-.04,tip));
 normal=normalize(normal+B*(.035*sin(11.*u+3.*v)+.031*stain)
          +T*(.034*valleys+.046*sin(f*2.6)+.025*rough));
 vec3 refl=reflect(-eye,normal);
 float face=max(.0,dot(normal,eye));
 float skyLight=dot(refl,normalize(vec3(-.36,.24,1.)));
 float heat=.22*refl.x+.74*refl.y-.26*refl.z+.25*u;
 float bands=u+.09*sin(pos.y*4.+3.*pos.x)+.032*valleys+.98*heat+.062*stain;
 // blue multilayer lobe, soft turquoise tips, indigo at oblique angles
 vec3 dye=mix(vec3(.026,.018,.37),vec3(.014,.148,1.04),S(-.22,.44,skyLight+u*.41));
 dye=mix(dye,vec3(.012,.74,1.18),.68*S(-.13,.26,sin(pos.y*3.2+2.*heat)-.22)*S(.19,.70,face));
 dye*=.35+.40*G((bands-.97)*2.4)+.67*pow(max(skyLight,0.),3.)+.24*hit;
 dye=mix(dye,vec3(.108,.037,.74)*(.45+.54*u),.64*S(.61,.17,face+.19*sin(pos.y*4.))+.25*h*(1.-u));
 dye+=aqua*.37*G((bands-.69)*12.);
 float glaze=G((bands-.74)*22.);
 float edge=1.-u+.015*stain+.012*rough+.014*(ran-.5);
 float margin=mix(.066+.13*G((v-.136)*5.1),.061+.018*sin(3.*pi*v),h);
 margin+=.009*cos(2.*pi*f)+.006*cos(4.*pi*f)+.038*G(d*151.);
 float active=S(-.017,.017,edge-margin)*S(0.,.11,u)*S(.004,.049,a)*S(.998,.978,a);
 float blackdust=G((edge-margin-.032)*23.)*S(.48,.64,dust)*.58;
 active*=1.-blackdust;
 float under=.5+.5*sin(bands*8.);
 if(back){dye=mix(vec3(.102,.052,.036),vec3(1.13,.48,.115),.11+.57*under)*(.48+face);glaze*=.55;}
 vec3 c=mix(black*(.7+.57*day+.52*u),dye,active);
 c+=glaze*mix(blue,vec3(1.24,1.93,2.1),active)*.27;
 // ragged ivory spots broaching the dark edging
 float oval=length(vec2((q-.48)*3.94,(edge-margin*.44)*40.));
 float edgeMarks=S(1.11,.92,oval+.26*stain+.31*rough+.29*(ran-.5));
 edgeMarks*=mix(.82,.27+.34*S(.25,.62,v),h)*S(.07,.24,v);
 edgeMarks=max(edgeMarks,S(1.08,.85,length(vec2((edge-.031)*115.,(fract(f*2.)-.5)*6.7))+.48*rough)*.74);
 c=mix(c,mix(vec3(.82,.73,.43),aqua,ran*.33),edgeMarks);
 float thread=G((edge-margin+.019)*139.)*.65*S(.62,0.,dust);
 c+=mix(gold,blue,h)*thread;
 c=mix(c,black*(.66+face),ribs*.84);
 float sheen=pow(max(0.,dot(refl,source())),26.);
 vec3 coat=mix(vec3(.78,.53,.22),vec3(1.,.97,.8),active);
 c+=coat*(sheen*(1.62-.97*day)+pow(1.-face,3.)*.26)*(1.-ribs*.62);
 // Sparse platelets flash only at a grazing alignment, with a finer copper edge.
 float angle=refl.x*.88+refl.y*.48+.03*stain;
 float flash=G((angle-1.97*(ran-.5))*18.);
 c+=mix(gold,aqua,S(.02,.63,active))*(1.+hit)*flash*S(.884,.974,dust)*(2.1+8.*sheen);
 c+=gold*pow(ran,12.)*G((1.-u)*252.)*(1.+3.*flash);
 c*=scale*S(-.08,.30,u)*(.75+.26*face);
 if(h>.5)c*=.43+.57*S(-.06,-.23,pos.y);
 outColor=vec4(c,mirror==1?1.:coc(1./gl_FragCoord.w));
}
