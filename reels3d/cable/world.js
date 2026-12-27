// The place: sea, sky, rain and light. One scene, three looks: night rain (Oregon), dusk (Hawaii), dawn (the end).
// Metres. x runs to the ship's bow, y is up from the calm sea, z is to the ship's right (starboard).
import * as THREE from 'three';
import {V,clamp,lerp,rnd} from '/lib/kit.js';
import {R,NOISE,cam} from '/lib/stage.js';
const col=c=>({value:new THREE.Color(c)});
export const S=new THREE.Scene();
const LOOK={
 night:{hz:'#30475f',mid:'#14253a',top:'#070e19',sun:'#a9c8f0',dir:[-.45,.62,-.55],deep:'#04101b',mids:'#12303f',key:1.15,keyC:'#a8c6f2',hemi:.62,hs:'#5f7fa6',hg:'#101a24',env:.5,cl:.55,disc:0,ex:1.12},
 dusk:{hz:'#f0965a',mid:'#7d6a8f',top:'#1e2f58',sun:'#ffc58a',dir:[-.62,.16,-.72],deep:'#0a1d33',mids:'#2c4a63',key:2.3,keyC:'#ffbd88',hemi:.85,hs:'#8d93bd',hg:'#1d2a3a',env:.75,cl:.6,disc:1,ex:1.05},
 dawn:{hz:'#f7c79a',mid:'#8fa9c4',top:'#3c5f8c',sun:'#ffe2b8',dir:[.80,.17,-.50],deep:'#123145',mids:'#3b6a7c',key:2.5,keyC:'#ffd9ab',hemi:.95,hs:'#a9bfdb',hg:'#2a3844',env:.85,cl:.5,disc:1,ex:1.02}};
const U={hz:col('#000'),mid:col('#000'),top:col('#000'),sunC:col('#000'),sd:{value:V(0,1,0)},cl:{value:.5},disc:{value:0},t:{value:0}};
const SKY=`uniform vec3 hz,mid,top,sunC,sd;uniform float cl,disc;
vec3 skyc(vec3 v){float h=max(v.y,0.);vec3 c=mix(hz,mid,smoothstep(0.,.24,h));c=mix(c,top,smoothstep(.14,.8,h));float s=max(dot(v,sd),0.);return c+sunC*(pow(s,6.)*.16+pow(s,40.)*.35);}`;
const dome=new THREE.Mesh(new THREE.SphereGeometry(10,48,32),new THREE.ShaderMaterial({uniforms:U,side:THREE.BackSide,depthWrite:false,depthTest:false,
 vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
 fragmentShader:`varying vec3 d;uniform float t;${NOISE}${SKY}
void main(){vec3 v=normalize(d);vec3 c=skyc(v);float h=max(v.y,.0);vec2 q=v.xz/(h+.16);float n=fb(vec3(q*1.1+t*.01,1.))*.65+fb(vec3(q*3.1,4.))*.35;float k=smoothstep(.42,.72,n)*smoothstep(.0,.12,v.y);float s=max(dot(v,sd),0.);vec3 lit=mix(c*.55,c*1.35+sunC*(.05+.55*pow(s,5.)),smoothstep(.75,.45,n));c=mix(c,lit,k*cl*1.3);c+=sunC*smoothstep(.9992,.9996,s)*3.*disc;
gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));dome.frustumCulled=false;dome.renderOrder=-10;S.add(dome);
/* ---------- the sea. The ship stands still in x and the water runs past it ---------- */
export const RUN=7;
const WV=[[.030,.008,1.0,.62],[.052,-.022,.62,.85],[.083,.041,.38,1.1],[.13,-.09,.2,1.45],[.21,.12,.11,1.9]];
export const eta=(x,z,t,A=1,run=RUN)=>{let y=0;const X=x+run*t;WV.forEach(([a,b,h,w],i)=>{y+=h*Math.sin(a*X*1.6+b*z*1.6+w*t+i*1.7)});return y*A};
const W={A:{value:1},run:{value:RUN},deep:col('#000'),mids:col('#000'),sp:{value:V(0,0,0)},sdir:{value:V(0,-1,0)},sc:{value:.95},si:{value:0},hull:{value:0},hy:{value:0},warm:{value:0},fogN:{value:120},fogF:{value:900},calm:{value:1}};
{const n=260,g=new THREE.PlaneGeometry(2,2,n,n).rotateX(-Math.PI/2),p=g.attributes.position;const f=q=>Math.sign(q)*Math.abs(q)**3.4*5000;for(let i=0;i<p.count;i++)p.setXYZ(i,f(p.getX(i)),0,f(p.getZ(i)));
const WG=`uniform float t,A,run;float eta(vec2 p){float X=p.x+run*t;return A*(${WV.map(([a,b,h,w],i)=>`${h.toFixed(2)}*sin(${(a*1.6).toFixed(4)}*X+${(b*1.6).toFixed(4)}*p.y+${w.toFixed(2)}*t+${(i*1.7).toFixed(2)})`).join('+')});}
vec2 dE(vec2 p){float e=.5;return vec2(eta(p+vec2(e,0.))-eta(p-vec2(e,0.)),eta(p+vec2(0.,e))-eta(p-vec2(0.,e)))/(2.*e);}`;
const m=new THREE.ShaderMaterial({uniforms:{...U,...W},vertexShader:`${WG}uniform vec2 c;varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);w.y+=eta(w.xz);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
fragmentShader:`${WG}varying vec3 vW;uniform vec3 deep,mids,sp,sdir;uniform float sc,si,hull,hy,warm,fogN,fogF,calm;${NOISE}${SKY}
void main(){vec2 P=vec2(vW.x+run*t,vW.z);vec2 d=dE(vW.xz);float D=length(cameraPosition-vW),fd=1./(1.+D*.012);
vec3 q=vec3(P*.33,t*.5);float e=.2,a=fb(q);vec2 g=vec2(fb(q+vec3(e,0,0))-a,fb(q+vec3(0,e,0))-a)/e;vec3 q2=vec3(P*1.7,t*1.1);float a2=gn(q2);vec2 g2=vec2(gn(q2+vec3(e,0,0))-a2,gn(q2+vec3(0,e,0))-a2)/e;
vec3 N=normalize(vec3(-d.x-(g.x*.55+g2.x*.2)*fd*calm,1.,-d.y-(g.y*.55+g2.y*.2)*fd*calm)),E=normalize(cameraPosition-vW);if(dot(N,E)<.02)N=normalize(N+(.02-dot(N,E))*E);
float f=.03+.97*pow(1.-max(dot(N,E),0.),5.);vec3 r=reflect(-E,N);r.y=abs(r.y);
vec3 c=mix(deep,mids,clamp(.25+.30*vW.y+.5*max(dot(N,sd),0.),0.,1.));c=mix(c,skyc(r),clamp(f,0.,.85));if(D<60.){vec3 q3=vec3(P*6.,t*1.6);float a3=gn(q3);N=normalize(N-vec3(gn(q3+vec3(e,0,0))-a3,0.,gn(q3+vec3(0,e,0))-a3)*1.1*(1.-D/60.));}vec3 H=normalize(sd+E);c+=sunC*(pow(max(dot(N,H),0.),90.)*1.1+pow(max(dot(N,H),0.),14.)*.10);
float hs=vW.y/max(A*1.6,.2);float w=fb(vec3(P*vec2(.16,.10),t*.12))*.6+fb(vec3(P*vec2(.7,.5),t*.3))*.4;float add=0.;
if(hull>0.){float b=20.*(1.-pow(clamp((vW.x-18.)/112.,0.,1.),1.9));b*=step(vW.x,131.)*step(-131.,vW.x);float o=abs(vW.z)-b;float bow=exp(-abs(vW.x-128.)/9.);add+=hull*(.34*exp(-max(o,0.)/5.)*step(vW.x,134.)*step(-134.,vW.x)+.30*bow*exp(-max(o,0.)/8.));}
float fo=smoothstep(.60-.13*clamp(hs,-.6,1.),.74,w+add);vec3 fc=mix(hz,top,.35)*1.25+sunC*.28*max(sd.y,.1)+vec3(.02);
vec3 L=sp-vW;float ld=length(L);L/=ld;float cone=smoothstep(sc-.02,sc+.03,dot(-L,sdir))*si/(1.+ld*ld*.0016);
c+=vec3(.95,.97,1.)*cone*(.07*pow(max(dot(N,L),0.),3.)+pow(max(dot(N,normalize(L+E)),0.),60.)*.8+.06*fo);fc+=vec3(.75,.86,.95)*cone*.42;
c=mix(c,fc,clamp(fo*.8,0.,1.)*mix(.35,1.,fd));vec3 v=-E;c=mix(c,skyc(normalize(vec3(v.x,.012,v.z))),smoothstep(fogN,fogF,D));gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});m.uniforms.t=U.t;const sea=new THREE.Mesh(g,m);sea.frustumCulled=false;S.add(sea);S.userData.sea=sea}
/* ---------- light ---------- */
const key=new THREE.DirectionalLight('#fff',1);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.normalBias=.04;key.shadow.bias=-.0004;const hemi=new THREE.HemisphereLight('#fff','#000',1);S.add(key,key.target,hemi);
const fill=new THREE.DirectionalLight('#fff',1);S.add(fill,fill.target);
export const spot=new THREE.SpotLight('#eaf2ff',0,90,.16,.5,1.2);spot.castShadow=true;spot.shadow.mapSize.set(1024,1024);spot.shadow.bias=-.0006;spot.shadow.normalBias=.03;S.add(spot,spot.target);
// the light beam you can see, because of the rain in it
const beam=new THREE.Mesh(new THREE.CylinderGeometry(.12,1,1,40,1,true).translate(0,-.5,0),new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{o:{value:.3}},vertexShader:`varying float h;varying vec3 n,w;void main(){h=-position.y;n=normalize(mat3(modelMatrix)*vec3(normal.x,0.,normal.z));vec4 q=modelMatrix*vec4(position,1.);w=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`,fragmentShader:`uniform float o;varying float h;varying vec3 n,w;void main(){float r=abs(dot(normalize(n),normalize(cameraPosition-w)));gl_FragColor=vec4(vec3(.70,.82,1.)*o*pow(r,1.7)*pow(1.-h,1.15)*(1.-exp(-h*14.)),1.);}`}));beam.frustumCulled=false;beam.renderOrder=20;S.add(beam);
export const ENV={};{const pm=new THREE.PMREMGenerator(R),q=new THREE.Scene(),d=new THREE.Mesh(new THREE.SphereGeometry(10,40,24),new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:U,vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec3 d;${SKY}void main(){vec3 v=normalize(d);vec3 c=v.y>0.?skyc(v):skyc(vec3(v.x,.001,v.z))*mix(.8,.12,smoothstep(0.,-.4,v.y));gl_FragColor=vec4(c,1.);}`}));q.add(d);for(const k in LOOK){setLook(k);ENV[k]=pm.fromScene(q,.01).texture}}
function setLook(k){const L=LOOK[k];U.hz.value.set(L.hz);U.mid.value.set(L.mid);U.top.value.set(L.top);U.sunC.value.set(L.sun);U.sd.value.set(...L.dir).normalize();U.cl.value=L.cl;U.disc.value=L.disc;W.deep.value.set(L.deep);W.mids.value.set(L.mids);key.color.set(L.keyC);key.intensity=L.key;hemi.color.set(L.hs);hemi.groundColor.set(L.hg);hemi.intensity=L.hemi}
/* ---------- rain: streaks in a box that follows the camera ---------- */
const NR=1500,rg=new THREE.BufferGeometry();{const r=rnd(9),P=[],E=[];for(let i=0;i<NR;i++){const a=[r(),r(),r()];P.push(...a,...a);E.push(0,1)}rg.setAttribute('position',new THREE.Float32BufferAttribute(P,3));rg.setAttribute('e',new THREE.Float32BufferAttribute(E,1))}
const quad=new THREE.InstancedBufferGeometry();{const b=new THREE.PlaneGeometry(1,1);quad.index=b.index;quad.setAttribute('position',b.attributes.position);const r=rnd(9),o=new Float32Array(NR*4);for(let i=0;i<o.length;i++)o[i]=r();quad.setAttribute('o',new THREE.InstancedBufferAttribute(o,4));quad.instanceCount=NR}
export const RU={t:U.t,box:{value:16},vel:{value:V(-5,-11,1.5)},op:{value:.5},sp:W.sp,sdir:W.sdir,sc:W.sc,si:W.si,len:{value:.045},slow:{value:0}};
const rain=new THREE.Mesh(quad,new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,uniforms:RU,vertexShader:`attribute vec4 o;uniform float t,box,len;uniform vec3 vel,sp,sdir;uniform float sc,si;varying float a;varying vec2 u;void main(){u=uv;vec3 c=cameraPosition;vec3 p=o.xyz*box+vel*(.8+.4*o.w)*t;p=mod(p-c+box*.5,box)-box*.5+c;vec3 dir=vel*len*(.7+.6*o.w);vec3 w=p+dir*position.y;vec3 vd=normalize(p-c);vec3 s=normalize(cross(dir,vd));float D=length(p-c);w+=s*position.x*(.0022+D*.0011);float k=smoothstep(sc-.02,sc+.02,dot(normalize(p-sp),sdir))*min(si,1.);a=smoothstep(.5,1.6,D)*smoothstep(box*.5,box*.32,D)*(.42+2.2*k);gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,fragmentShader:`uniform float op;varying float a;varying vec2 u;void main(){float f=(1.-abs(u.x*2.-1.))*sin(u.y*3.1416);gl_FragColor=vec4(vec3(.62,.72,.85)*a*op*f,1.);}`}));rain.frustumCulled=false;rain.renderOrder=30;S.add(rain);
/* look: night | dusk | dawn. o: rain 0..1, at + size (shadow box), spot {p, q, a, i, beam}, hull (foam round the ship), A (wave height) */
export function world(look,t,o={}){setLook(look);U.t.value=t;W.A.value=o.A??1;W.run.value=o.run??RUN;W.hull.value=o.hull??0;W.fogF.value=o.fogF??900;W.fogN.value=o.fogN??120;S.environment=ENV[look];S.environmentIntensity=(o.env??1)*LOOK[look].env;R.toneMappingExposure=LOOK[look].ex*(o.ex??1);
 const a=o.at||V(0,0,0),z=o.size||20;key.target.position.copy(a);key.position.copy(a).addScaledVector(U.sd.value.y<.3?V(U.sd.value.x,.42,U.sd.value.z).normalize():U.sd.value,120);const c=key.shadow.camera;if(c.right!==z){c.left=c.bottom=-z;c.right=c.top=z;c.near=10;c.far=260;c.updateProjectionMatrix()}key.shadow.normalBias=Math.min(.06,z*.003);if(o.ki)key.intensity*=o.ki;if(o.hi)hemi.intensity*=o.hi;
 fill.target.position.copy(a);fill.position.copy(cam.position).add(V(0,14,0));fill.color.set({night:'#bcd3f2',dusk:'#c9b6d8',dawn:'#c4d6ea'}[look]);fill.intensity=(o.fill??1)*{night:.75,dusk:.8,dawn:.7}[look];
 const s=o.spot;spot.visible=!!s;beam.visible=!!s&&(s.beam??.3)>0;if(s){spot.position.copy(s.p);spot.target.position.copy(s.q);spot.angle=s.a||.16;spot.intensity=s.i??260;const dir=s.q.clone().sub(s.p),L=dir.length();dir.normalize();W.sp.value.copy(s.p);W.sdir.value.copy(dir);W.sc.value=Math.cos(spot.angle);W.si.value=s.w??1;const l=(s.len??1.05)*L;beam.position.copy(s.p);beam.quaternion.setFromUnitVectors(V(0,-1,0),dir);const r=Math.tan(spot.angle)*l;beam.scale.set(r,l,r);beam.material.uniforms.o.value=s.beam??.3}else W.si.value=0;
 rain.visible=(o.rain??0)>0;RU.op.value=.55*(o.rain??0);RU.box.value=o.rbox||16}
