// From the tow reel, repainted for dusk (warm: 0) and dawn (warm: 1). The air and the sea: one backdrop that works out, for every pixel, where the line of sight meets the sea from the real height,
// so waves, haze and the horizon change by themselves as the planes come down. Clouds are ray-marched once into pictures at the start.
import * as THREE from 'three';
import {V,clamp,lerp,ease,rnd} from '/lib/kit.js';
import {R,NOISE,cam} from '/lib/stage.js';
export const S=new THREE.Scene(),SUN=V(.62,.16,.52).normalize(),MOON=V(.45,.55,.55).normalize();
const c3=c=>({value:new THREE.Color(c)});
const U={alt:{value:9450},off:{value:new THREE.Vector2()},t:{value:0},px:{value:.0006},sun:{value:SUN},land:{value:1e9},map:{value:0},warm:{value:0},low:{value:0}};
const SKY=`uniform vec3 sun;uniform float low,warm;
vec3 skyc(vec3 v){float h=max(v.y,0.),az=pow(max(dot(normalize(v.xz+1e-4),normalize(sun.xz)),0.),3.);
vec3 hz=mix(mix(vec3(.085,.135,.235),vec3(.95,.38,.12),az),mix(vec3(.52,.58,.68),vec3(1.,.72,.42),az),warm);
vec3 mid=mix(mix(vec3(.034,.066,.150),vec3(.20,.13,.20),az),vec3(.30,.47,.72),warm),top=mix(vec3(.007,.014,.050),vec3(.10,.24,.52),warm);
vec3 c=mix(hz,mid,smoothstep(0.,.17,h));c=mix(c,top,smoothstep(.10,.62,h));float s=max(dot(v,sun),0.);return c+vec3(1.,.80,.55)*(pow(s,8.)*.10+pow(s,60.)*.22)*warm;}`;

const domeM=new THREE.ShaderMaterial({uniforms:U,side:THREE.BackSide,depthWrite:false,depthTest:false,
 vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
 fragmentShader:`uniform float alt,t,px,land,map;uniform vec2 off;varying vec3 d;${NOISE}${SKY}
vec2 gr(vec2 p,float k,float sp){vec3 q=vec3(p*k,t*sp);float e=.18,a=gn(q);return vec2(gn(q+vec3(e,0,0))-a,gn(q+vec3(0,e,0))-a)/e;}
void main(){vec3 v=normalize(d);vec3 c;
if(v.y>-.0006){c=skyc(v);c+=vec3(1.,.95,.85)*smoothstep(.99985,.99996,dot(v,sun))*8.*warm;vec3 sq=v*190.,si=floor(sq);float sh=gh(si);c+=vec3(.75,.85,1.)*step(.988,sh)*smoothstep(.42,.10,length(fract(sq)-.5))*(.25+90.*(sh-.988))*(1.-warm)*smoothstep(.10,.32,v.y);float w=fb(vec3(v.x*2.2/(v.y+.22),v.z*7./(v.y+.22),3.));c=mix(c,mix(vec3(.11,.13,.20),vec3(.98,.90,.86),warm),smoothstep(.50,.86,w)*.30*smoothstep(.03,.2,v.y));}
else{float D=alt/-v.y;vec2 p=off+v.xz*D;float fx=D*px,fy=fx/max(-v.y,.02),f=sqrt(fx*fy);vec2 g=vec2(0.);float lost=0.;
 #define OCT(l,a,s) {float k=1.-smoothstep(.10,.42,f/l);if(k>0.)g+=gr(p+l*7.,1./l,s)*a*k;lost+=a*a*(1.-k);}
 OCT(420.,.035,.04) OCT(95.,.09,.12) OCT(31.,.14,.3) OCT(11.,.16,.6) OCT(4.,.13,1.)
 vec3 N=normalize(vec3(-g.x,1.,-g.y));vec3 E=-v;float nd=max(dot(N,E),0.);float fr=.02+.98*pow(1.-nd,5.);fr*=1.-.55*smoothstep(0.,.06,lost);
 float big=fb(vec3(p*.00035,2.))*.6+fb(vec3(p*vec2(.0016,.0011),5.))*.4;
 vec3 deep=mix(vec3(.002,.022,.060),vec3(.004,.048,.105),smoothstep(.3,.7,big));deep*=1.+warm;if(map>.5)deep=vec3(.006,.085,.20);deep+=vec3(.0,.03,.045)*max(dot(N,sun)-.35,0.);
 vec3 rf=reflect(v,N);rf.y=abs(rf.y);c=mix(deep,skyc(rf)*.9,clamp(fr,0.,.92));
 vec3 H=normalize(sun+E);float sl=max(1.-dot(N,H)*dot(N,H),0.)/max(dot(N,H)*dot(N,H),.01);float r2=.010+lost*.42;c+=vec3(1.,.93,.80)*min(exp(-sl/r2)*.020/r2,3.)*mix(.0,.75,warm)*(1.-map);
 float wk=1.-smoothstep(.02,.14,f/14.);float w=gn(vec3(p*vec2(.055,.10),t*.25))*.6+gn(vec3(p*vec2(.21,.34),t*.5))*.4;float cap=smoothstep(.70,.80,w)*smoothstep(.45,.62,gn(vec3(p*.006,7.)));c=mix(c,mix(vec3(.16,.21,.31),vec3(.86,.93,.97),warm),mix(.028,cap*.55,wk)*(1.-map));
 if(land<1e8){float n=fb(vec3(p*map*.00002+3.,1.))-.5+.35*(fb(vec3(p*map*.00009,4.))-.5);float z=p.x-land+n*(map>.5?160000.:900.);float gv=fb(vec3(p*(map>.5?.00004:.003),9.));vec3 l=mix(vec3(.10,.21,.075),vec3(.36,.31,.17),smoothstep(.35,.68,gv));l*=.75+.5*fb(vec3(p*(map>.5?.00016:.02),2.));if(map<.5){vec2 fp=floor(p/vec2(420.,300.)+.35*gn(vec3(p*.0011,1.)));float fk=gh(vec3(fp,5.));l=mix(l,mix(vec3(.13,.27,.07),vec3(.42,.38,.16),step(.62,fk)),.62);l*=.82+.3*fk;}float lk=mix(.055,1.,warm);l=mix(mix(vec3(.30,.27,.27),l,.35),l,warm)*lk;vec2 lc=floor(p/38.);float lh=gh(vec3(lc,3.)),town=smoothstep(.46,.66,gn(vec3(p*.00042,8.)));vec2 lq=(fract(p/38.)-.5+.62*(vec2(gh(vec3(lc,11.)),gh(vec3(lc,12.)))-.5))*38.;float lr=max(2.6,f*.9);l+=vec3(1.,.62,.28)*step(.62,lh)*town*exp(-dot(lq,lq)/(lr*lr))*min(1.,30./(f*f+1.)+.12)*3.2*(1.-warm);float ed=map>.5?9000.:40.;c=mix(c,vec3(.10,.42,.48)*lk,smoothstep(-ed*2.4,0.,z)*.7);c=mix(c,vec3(.80,.72,.52)*lk,smoothstep(-ed*.12,ed*.12,z));c=mix(c,l,smoothstep(ed*.25,ed*.6,z));}
 float hz=1.-exp(-pow(D/mix(210000.,75000.,low),1.1));c=mix(c,skyc(vec3(v.x,.001,v.z)),hz*(1.-map));}
gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});
const dome=new THREE.Mesh(new THREE.SphereGeometry(10,48,32),domeM);dome.frustumCulled=false;dome.renderOrder=-10;S.add(dome);
/* ---------- clouds: six pictures, ray-marched here ---------- */
const CW=512,CH=320,atlas=new THREE.WebGLRenderTarget(CW*3,CH*2,{type:THREE.UnsignedByteType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
{const q=new THREE.Scene(),oc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);const m=new THREE.ShaderMaterial({depthTest:false,uniforms:{s:{value:0}},vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:`uniform float s;varying vec2 u;${NOISE}
float blob(vec3 p){float d=-3.;for(int i=0;i<7;i++){float k=float(i);vec3 c=vec3((gh(vec3(k,s,1.))-.5)*1.9,(gh(vec3(k,s,2.))-.35)*.55-.12,(gh(vec3(k,s,3.))-.5)*.7);float r=.24+.30*gh(vec3(k,s,4.));vec3 q=(p-c)/vec3(r*1.25,r,r);d=max(d,1.-dot(q,q));}return d;}
float den(vec3 p){float b=blob(p);b=min(b,(p.y+.42)*5.);if(b<-.6)return 0.;vec3 q=p*3.1+s*9.;float n=fb(q)*.62+fb(q*3.3+4.)*.27+gn(q*13.)*.11;return clamp((b*.75+(n-.52)*2.1)*3.2,0.,1.);}
void main(){vec3 p=vec3((u-.5)*vec2(3.2,2.),-1.2);vec3 L=normalize(vec3(.35,.80,-.48));float T=1.;vec3 c=vec3(0.);for(int i=0;i<44;i++){p.z+=.055;float d=den(p);if(d>.01){float sh=0.;for(int j=1;j<6;j++)sh+=den(p+L*.085*float(j));float l=exp(-sh*.62);float a=1.-exp(-d*.62);vec3 k=mix(vec3(.50,.60,.74),vec3(1.06,1.02,.97),l*.85+.15*exp(-sh*.18));k*=.86+.22*smoothstep(-.4,.5,p.y);c+=T*a*k;T*=1.-a;if(T<.02)break;}}
float e=smoothstep(0.,.10,u.x)*smoothstep(1.,.90,u.x)*smoothstep(0.,.10,u.y)*smoothstep(1.,.90,u.y);float A=1.-T;gl_FragColor=vec4(A>0.?c/A:vec3(1.),A*e);}`});q.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),m));const tm=R.toneMapping;R.toneMapping=THREE.NoToneMapping;R.autoClear=false;for(let i=0;i<6;i++){m.uniforms.s.value=i*1.7+1;atlas.viewport.set((i%3)*CW,Math.floor(i/3)*CH,CW,CH);atlas.scissor.copy(atlas.viewport);atlas.scissorTest=true;R.setRenderTarget(atlas);R.render(q,oc)}R.setRenderTarget(null);R.autoClear=true;R.toneMapping=tm}
const NC=230,cg=new THREE.InstancedBufferGeometry();{const b=new THREE.PlaneGeometry(1,1);cg.index=b.index;cg.attributes.position=b.attributes.position;cg.attributes.uv=b.attributes.uv}
const iP=new THREE.InstancedBufferAttribute(new Float32Array(NC*4),4),iQ=new THREE.InstancedBufferAttribute(new Float32Array(NC*4),4);cg.setAttribute('ip',iP);cg.setAttribute('iq',iQ);
const cm=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{...U,map2:{value:atlas.texture}},vertexShader:`attribute vec4 ip,iq;varying vec2 u;varying float a,D;varying vec3 dir;void main(){u=(uv+vec2(mod(iq.x,3.),floor(iq.x/3.)))/vec2(3.,2.);if(iq.z>.5)u.x=(1.-uv.x+mod(iq.x,3.))/3.;a=iq.y;vec4 c=viewMatrix*vec4(ip.xyz,1.);vec3 up=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);vec2 w=length(up.xy)>.05?normalize(up.xy):vec2(0.,1.);vec2 q=position.xy*vec2(1.6,iq.w)*ip.w;c.xy+=vec2(w.y,-w.x)*q.x+w*q.y;D=length(ip.xyz-cameraPosition);dir=normalize(ip.xyz-cameraPosition);gl_Position=projectionMatrix*c;}`,
 fragmentShader:`uniform sampler2D map2;varying vec2 u;varying float a,D;varying vec3 dir;${SKY}
void main(){vec4 c=texture2D(map2,u);if(c.a<.004)discard;vec3 k=c.rgb*mix(vec3(.15,.19,.31),vec3(1.10,.88,.74),warm);float hz=1.-exp(-pow(D/mix(120000.,52000.,low),1.2));k=mix(k,skyc(vec3(dir.x,.001,dir.z)),hz);gl_FragColor=vec4(k,c.a*a*(1.-hz*.65));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});const clouds=new THREE.Mesh(cg,cm);clouds.frustumCulled=false;clouds.renderOrder=-5;S.add(clouds);
const CL=[];{const r=rnd(61);for(let i=0;i<NC;i++)CL.push({x:r(),z:r(),h:900+r()*900,s:700+r()*r()*2600,v:i%6,f:r()<.5?1:0,k:.75+.25*r(),q:.8+.35*r()})}
// near: extra cloud right beside the planes, 0..1, for the moment they drop through a layer
const NEAR=[];{const r=rnd(12);for(let i=0;i<26;i++)NEAR.push({x:r(),y:r(),z:r(),s:60+r()*120,v:i%6,f:r()<.5?1:0})}
const SPAN=64000;
function setClouds(run,alt,o){const L=[];if(o.clouds!==0)for(const c of CL){const x=((c.x*SPAN-run)%SPAN+SPAN)%SPAN-SPAN*.32,z=(c.z-.5)*SPAN;const y=c.h+c.s*.3-alt;const ed=clamp((SPAN*.32-Math.abs(x-SPAN*.18))/3000+3);L.push([x,y,z,c.s,c.v,c.k*ed*(o.clouds??1),c.f,c.q])}
 const n=o.near||0;if(n>0)for(const c of NEAR){const sp=900,x=((c.x*sp-run*1.0)%sp+sp)%sp-sp*.4;const zz=(c.z-.5)*2,z=Math.sign(zz)*(34+Math.abs(zz)*230);L.push([x,lerp(-90,110,c.y)+(o.rise||0),z,c.s,c.v,n*.85*clamp((sp*.5-Math.abs(x-sp*.1))/90),c.f,1])}
 const p=cam.position;for(const c of L)c.d=(c[0]-p.x)**2+(c[1]-p.y)**2+(c[2]-p.z)**2;L.sort((a,b)=>b.d-a.d);const m=Math.min(NC,L.length);for(let i=0;i<m;i++){const c=L[L.length-m+i];iP.setXYZW(i,c[0],c[1],c[2],c[3]);iQ.setXYZW(i,c[4],c[5],c[6],c[7])}cg.instanceCount=m;iP.needsUpdate=iQ.needsUpdate=true;clouds.visible=m>0}
/* ---------- light ---------- */
const key=new THREE.DirectionalLight('#fff3df',3.1);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.normalBias=.05;key.shadow.bias=-.0004;const hemi=new THREE.HemisphereLight('#bcd9ff','#2d5f8a',.75);S.add(key,key.target,hemi);
const pm=new THREE.PMREMGenerator(R);const mkEnv=(low,warm)=>{U.low.value=low;U.warm.value=warm;U.alt.value=4000;U.px.value=.03;const q=new THREE.Scene(),d=new THREE.Mesh(new THREE.SphereGeometry(10,40,24),new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:U,vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec3 d;${SKY}void main(){vec3 v=normalize(d);vec3 c=v.y>0.?skyc(v):mix(skyc(vec3(v.x,.001,v.z)),vec3(.02,.12,.24)*mix(.35,1.,warm),smoothstep(0.,-.35,v.y));c+=vec3(1.,.93,.8)*pow(max(dot(v,sun),0.),400.)*12.*warm+vec3(.6,.7,1.)*pow(max(dot(v,vec3(-.35,.75,.55)),0.),30.)*.35*(1.-warm);gl_FragColor=vec4(c,1.);}`}));q.add(d);return pm.fromScene(q,.01).texture};
const ENV={high:mkEnv(0,0),low:mkEnv(1,0),warm:mkEnv(1,1)};
// alt: metres above the sea of the point y = 0. run: metres flown. o: clouds, near, warm, land (metres ahead), map, at + size (shadow box), fov-based pixel size
export function world(alt,run,t,o={}){const low=clamp(1-(alt-2500)/6000);U.alt.value=Math.max(2,alt+cam.position.y);U.off.value.set(run+cam.position.x,cam.position.z);U.t.value=t;U.low.value=o.low??low;U.warm.value=o.warm||0;U.land.value=o.land??1e9;U.map.value=o.map?1:0;U.px.value=2*Math.tan(cam.fov*Math.PI/360)/1920;
 const dw=o.warm>.5;S.environment=dw?ENV.warm:low>.5?ENV.low:ENV.high;S.environmentIntensity=o.env??(dw?.85:1.5);const a=o.at||V(0,0,0),z=o.size||34;key.target.position.copy(a);key.position.copy(a).addScaledVector(o.key||(dw?SUN.clone().setY(.34).normalize():MOON),160);key.color.set(o.kc||(dw?'#ffcf9a':'#a9c4ff'));key.intensity=o.ki??(dw?3.2:1.7);hemi.color.set(dw?'#bcd9ff':'#6f8fc8');hemi.groundColor.set(dw?'#6b5a48':'#10243d');hemi.intensity=o.hi??.6;const c=key.shadow.camera;key.shadow.normalBias=Math.min(.05,z*.0035);if(c.right!==z){c.left=c.bottom=-z;c.right=c.top=z;c.near=20;c.far=360;c.updateProjectionMatrix()}setClouds(run,alt,o)}
