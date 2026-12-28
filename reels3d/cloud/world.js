// The sky, the fields far below, and every cloud. A cloud is a few hundred small billows, each a picture ray-marched once at the
// start, lit by where it sits on the cloud, sorted back to front. Metres, y up; y = 0 is `alt` metres above the fields.
import * as THREE from 'three';
import {V,clamp,lerp,ease,rnd} from '/lib/kit.js';
import {R,NOISE,cam} from '/lib/stage.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos;
export const S=new THREE.Scene(),SUN=V(-.46,.72,.52).normalize();
const U={alt:{value:1000},off:{value:new THREE.Vector2()},px:{value:.0006},sun:{value:SUN},warm:{value:0},t:{value:0}};
export const SKY=`uniform vec3 sun;uniform float warm;
vec3 skyc(vec3 v){float h=max(v.y,0.);vec3 hz=mix(vec3(.70,.86,.95),vec3(1.15,.72,.40),warm),mid=mix(vec3(.30,.60,.90),vec3(.78,.48,.56),warm),top=mix(vec3(.055,.24,.62),vec3(.13,.17,.50),warm);
vec3 c=mix(hz,mid,smoothstep(0.,.26,h));c=mix(c,top,smoothstep(.16,.9,h));float s=max(dot(v,sun),0.);return c+vec3(1.,.90,.72)*(pow(s,6.)*.12+pow(s,48.)*.25);}`;
const domeM=new THREE.ShaderMaterial({uniforms:U,side:THREE.BackSide,depthWrite:false,depthTest:false,vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position,1.);gl_Position=p.xyww;}`,
 fragmentShader:`uniform float alt,px,t;uniform vec2 off;varying vec3 d;${NOISE}${SKY}
vec3 pal(float k){return k<.24?vec3(.20,.42,.10):k<.44?vec3(.34,.52,.13):k<.60?vec3(.74,.62,.22):k<.72?vec3(.12,.31,.10):k<.82?vec3(.88,.76,.16):k<.92?vec3(.52,.40,.22):vec3(.46,.38,.62);}
void main(){vec3 v=normalize(d);vec3 c;if(v.y>-.0008){c=skyc(v);c+=vec3(1.,.96,.86)*smoothstep(.9994,.9999,dot(v,sun))*6.;}
else{float D=alt/-v.y;vec2 p=off+v.xz*D;float w=D*px/max(sqrt(-v.y),.06);
 vec2 q=p+110.*vec2(gn(vec3(p*.0016,1.)),gn(vec3(p*.0016,6.)));q=mat2(.92,-.39,.39,.92)*q;float row=floor(q.y/210.);float wd=230.+130.*gh(vec3(row,3.,1.));vec2 g=vec2(q.x/wd+gh(vec3(row,1.,1.))*9.,q.y/210.);vec2 id=floor(g),f=fract(g);float k=gh(vec3(id,5.));
 vec3 l=pal(k);l*=.84+.32*gn(vec3(p*.012,2.));float a=gh(vec3(id,8.))*3.14;float st=sin(dot(q,vec2(cos(a),sin(a)))*.9);l*=1.+.10*st*(1.-smoothstep(1.2,3.5,w));
 float e=min(min(f.x,1.-f.x)*wd,min(f.y,1.-f.y)*210.);float hd=1.-smoothstep(3.5,3.5+max(w,2.),e);float tr=smoothstep(.45,.62,gn(vec3(p*.045,3.)));l=mix(l,vec3(.055,.17,.05),hd*(.45+.55*tr)*(1.-smoothstep(14.,60.,w)));
 float wood=smoothstep(.60,.63,fb(vec3(p*.0021+4.,1.)));l=mix(l,vec3(.05,.17,.055)*(.65+.8*gn(vec3(p*.07,2.))*(1.-smoothstep(8.,30.,w))+.4*smoothstep(8.,30.,w)),wood);
 float rx=p.x-420.-240.*sin(p.y*.0023)-90.*sin(p.y*.0071+1.);float rv=abs(rx)-26.-8.*sin(p.y*.01);l=mix(l,vec3(.66,.60,.42),1.-smoothstep(5.,8.+w,rv));l=mix(l,mix(vec3(.12,.34,.46),skyc(vec3(v.x,.35,v.z)),.35),1.-smoothstep(0.,1.+w,rv));
 float rd=abs(p.y+300.+120.*sin(p.x*.003))-4.;l=mix(l,vec3(.80,.77,.68),(1.-smoothstep(0.,1.+w,rd))*(1.-smoothstep(4.,16.,w)));
 float cs=fb(vec3((p+vec2(t*8.,0.))*.0011,9.));l*=1.-.38*smoothstep(.56,.66,cs);
 l=mix(l*mix(vec3(1.),vec3(1.12,.90,.74),warm),skyc(vec3(v.x,.02,v.z)),1.-exp(-pow(D/15000.,.9)));c=l;}
gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});
export const dome=new THREE.Mesh(new THREE.SphereGeometry(10,48,32),domeM);dome.frustumCulled=false;dome.renderOrder=-10;S.add(dome);
/* ---------- the billows ---------- */
const TS=256,atlas=new THREE.WebGLRenderTarget(TS*4,TS*2,{type:THREE.UnsignedByteType,generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter});
{const q=new THREE.Scene(),oc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);const m=new THREE.ShaderMaterial({depthTest:false,uniforms:{s:{value:0}},vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:`uniform float s;varying vec2 u;${NOISE}
float den(vec3 p){float d=-3.;for(int i=0;i<9;i++){float k=float(i);vec3 c=i==0?vec3(0.):(vec3(gh(vec3(k,s,1.)),gh(vec3(k,s,2.)),gh(vec3(k,s,3.)))-.5)*1.0;float r=i==0?.56:.24+.18*gh(vec3(k,s,4.));vec3 q=(p-c)/r;d=max(d,(1.-dot(q,q))*r*2.2);}vec3 q=p*2.6+s*7.;float n=fb(q)*.66+fb(q*2.9+4.)*.26+gn(q*9.)*.08;return clamp((d+(n-.52)*.80)*3.4,0.,1.);}
void main(){vec3 p=vec3((u-.5)*2.1,-1.05);vec3 L=normalize(vec3(-.42,.80,-.42));float T=1.;vec2 c=vec2(0.);for(int i=0;i<46;i++){p.z+=.046;float d=den(p);if(d>.01){float sh=0.;for(int j=1;j<6;j++)sh+=den(p+L*.075*float(j));float a=1.-exp(-d*.55);c+=T*a*vec2(exp(-sh*.60),exp(-sh*.16));T*=1.-a;if(T<.02)break;}}
vec2 e2=abs(u-.5)*2.;float e=smoothstep(1.,.82,length(e2));float A=1.-T;gl_FragColor=vec4(A>0.?c/A:vec2(1.),0.,A*e);}`});q.add(new THREE.Mesh(new THREE.PlaneGeometry(2,2),m));const tm=R.toneMapping;R.toneMapping=THREE.NoToneMapping;R.autoClear=false;for(let i=0;i<8;i++){m.uniforms.s.value=i*1.37+1;atlas.viewport.set((i%4)*TS,Math.floor(i/4)*TS,TS,TS);atlas.scissor.copy(atlas.viewport);atlas.scissorTest=true;R.setRenderTarget(atlas);R.render(q,oc)}R.setRenderTarget(null);R.autoClear=true;R.toneMapping=tm}
export class Puffs{ // each: {x,y,z,s size,v picture 0-7,a alpha,l light 0..1,r roll,c [r,g,b] or none}
 constructor(n,o={}){this.n=n;const g=new THREE.InstancedBufferGeometry(),b=new THREE.PlaneGeometry(1,1);g.index=b.index;g.attributes.position=b.attributes.position;g.attributes.uv=b.attributes.uv;const A=()=>{const q=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4);q.setUsage(THREE.DynamicDrawUsage);return q};this.p=A();this.q=A();this.c=A();g.setAttribute('ip',this.p);g.setAttribute('iq',this.q);g.setAttribute('ic',this.c);
  this.u={sun:U.sun,warm:U.warm,map2:{value:atlas.texture},lit:{value:new THREE.Color(1.06,1.02,.97)},shd:{value:new THREE.Color(.47,.58,.80)},haze:{value:o.haze??9000},nf:{value:o.nf??1.2}};
  this.m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:this.u,vertexShader:`attribute vec4 ip,iq,ic;uniform float nf;varying vec2 u;varying float a,l,D;varying vec3 dir,cc;void main(){float t=floor(iq.x+.5);u=(uv*.985+.0075+vec2(mod(t,4.),floor(t/4.)))/vec2(4.,2.);l=iq.z;cc=ic.rgb;vec4 c=viewMatrix*vec4(ip.xyz,1.);float cs=cos(iq.w),sn=sin(iq.w);vec2 q=position.xy*ip.w;c.xy+=vec2(cs*q.x-sn*q.y,sn*q.x+cs*q.y);D=-c.z;a=iq.y*smoothstep(nf*.25,nf+ip.w*.35,D);dir=normalize(ip.xyz-cameraPosition);gl_Position=projectionMatrix*c;if(a<.003)gl_Position=vec4(2.,2.,2.,1.);}`,
  fragmentShader:`uniform sampler2D map2;uniform vec3 lit,shd;uniform float haze;varying vec2 u;varying float a,l,D;varying vec3 dir,cc;${SKY}
void main(){vec4 c=texture2D(map2,u);float A=c.a*a;if(A<.004)discard;float k=clamp(c.r*.70+c.g*.34,0.,1.)*mix(.10,1.10,l)+.16*l;vec3 o=mix(shd*mix(.86,1.16,l),lit,clamp(k,0.,1.));o=mix(o,mix(vec3(.50,.36,.58),vec3(1.12,.85,.63),clamp(k*1.15,0.,1.)),warm*.85);float back=pow(max(dot(dir,sun),0.),5.);o+=vec3(1.,.9,.7)*back*(1.-c.a*.8)*.35;o*=cc;float hz=1.-exp(-D/haze);o=mix(o,skyc(vec3(dir.x,.03,dir.z)),hz);gl_FragColor=vec4(o,A);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));this.m.frustumCulled=false;this.m.renderOrder=o.order??5}
 set(L){const p=cam.position,f=cam.getWorldDirection(new THREE.Vector3());for(const c of L)c.d=(c.x-p.x)*f.x+(c.y-p.y)*f.y+(c.z-p.z)*f.z;L=L.filter(c=>c.a>.004&&c.d>-c.s*.2);L.sort((a,b)=>b.d-a.d);const m=Math.min(this.n,L.length),k=L.length-m;for(let i=0;i<m;i++){const c=L[k+i];this.p.setXYZW(i,c.x,c.y,c.z,c.s);this.q.setXYZW(i,c.v,c.a,c.l,c.r||0);const q=c.c;q?this.c.setXYZW(i,q[0],q[1],q[2],1):this.c.setXYZW(i,1,1,1,1)}this.m.geometry.instanceCount=m;this.p.needsUpdate=this.q.needsUpdate=this.c.needsUpdate=true;this.m.visible=m>0}}
// one cumulus: round lobes on a flat base. Returns billows in its own space, base at y = 0
export function cumulus(seed,W,H,o={}){const r=rnd(seed),B=[],n=o.lobes??15;for(let i=0;i<n;i++){const u=(i+.5)/n,a=i*2.399+r()*.5,d=Math.sqrt(u)*.40*W,k=1-u*.62;const R=W*(.15+.07*r())*(.72+.45*k)*(o.fat??1),y=Math.max(R*.42,(H-R)*k*(.55+.45*r()));B.push([cos(a)*d,y,sin(a)*d*(o.deep??.8),R])}if(!o.flat)B.push([0,H*.42,0,W*.24],[W*.05,H-W*.15,-W*.03,W*.15]);
 const L=[],q=o.dens??1;for(const[x,y,z,R]of B){const m=Math.round(22*q);for(let i=0;i<m;i++){const h=1-2*(i+.5)/m,a=i*2.399+r(),e=Math.sqrt(1-h*h),nx=cos(a)*e,ny=h,nz=sin(a)*e;const px=x+nx*R*.80,py=y+ny*R*.80,pz=z+nz*R*.80;if(py<-R*.05)continue;let ins=false;for(const b of B)if(b[3]!==R||b[0]!==x){if(Math.hypot(px-b[0],py-b[1],pz-b[2])<b[3]*.62)ins=true}if(ins)continue;const s=R*(1.02+.50*r())/Math.sqrt(q)**.7;const nl=clamp(.5+.5*(nx*SUN.x+ny*SUN.y+nz*SUN.z));L.push({x:px,y:Math.max(py,s*.18),z:pz,s,v:Math.floor(r()*8),a:.96,l:clamp(((nl-.36)*1.45)*.72+.50*clamp(py/H)-.06),r:(r()-.5)*.9,b:r()})}L.push({x,y:Math.max(y,R*.5),z,s:R*1.75,v:Math.floor(r()*8),a:1,l:clamp(.12+.5*y/H),r:0,b:.1*r()})}return L}
export const at=(L,x,y,z,k=1,a=1,o={})=>L.map(c=>({...c,x:x+c.x*k,y:y+c.y*k,z:z+c.z*k,s:c.s*k,a:c.a*a,l:clamp(c.l+(o.l||0)),c:o.c}));
export const far=new Puffs(900,{order:-5,haze:9000,nf:30});S.add(far.m);export const near=new Puffs(1500,{order:5,haze:12000});S.add(near.m);
// a sky of small fair-weather clouds round about, bases at the height `base` over the fields
const KIND=[11,12,13,14].map((s,i)=>cumulus(s,1,[.42,.52,.36,.60][i],{lobes:7,dens:.42}));const PL=[];{const r=rnd(31);for(let i=0;i<60&&PL.length<26;i++){const a=r()*2*PI,d=900+r()*6000;const x=cos(a)*d,z=sin(a)*d;if(PL.some(q=>Math.hypot(q.x-x,q.z-z)<900))continue;PL.push({x,z,s:420+r()*620,k:i%4,y:(r()-.5)*90})}}
export function skyClouds(alt,base,o={}){let L=[];const run=o.run||0;for(const c of PL){const y=base-alt+c.y;L=L.concat(at(KIND[c.k],c.x+run,y,c.z,c.s,o.a??1))}far.set(L)}
/* ---------- light ---------- */
export const key=new THREE.DirectionalLight('#fff0d8',3.2);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0004;export const hemi=new THREE.HemisphereLight('#d6e6ff','#c4ae96',.85);S.add(key,key.target,hemi);
const pm=new THREE.PMREMGenerator(R);const mk=w=>{U.warm.value=w;const q=new THREE.Scene();q.add(new THREE.Mesh(new THREE.SphereGeometry(10,40,24),new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:U,vertexShader:`varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec3 d;${SKY}void main(){vec3 v=normalize(d);vec3 c=v.y>0.?skyc(v):mix(skyc(vec3(v.x,.001,v.z)),vec3(.46,.43,.36),smoothstep(0.,-.4,v.y));c+=vec3(1.,.93,.8)*pow(max(dot(v,sun),0.),300.)*14.;gl_FragColor=vec4(c,1.);}`})));return pm.fromScene(q,.01).texture};export const ENV={day:mk(0),warm:mk(1)};U.warm.value=0;
export function lightAt(k,h,a,z,o={}){k.target.position.copy(a);k.position.copy(a).addScaledVector(o.dir||SUN,z*4+20);k.intensity=o.ki??3.2;k.color.set(o.warm?'#ffd9a4':'#fff0d8');h.intensity=o.hi??.8;const c=k.shadow.camera;c.left=c.bottom=-z;c.right=c.top=z;c.near=1;c.far=z*8+60;c.updateProjectionMatrix();k.shadow.normalBias=Math.min(.3,z*.004);k.target.updateMatrixWorld()}
// call after the camera is set. alt = height of y = 0 over the fields
export function world(alt,t,o={}){U.alt.value=Math.max(2,alt+cam.position.y);U.off.value.set(cam.position.x+(o.ox||0),cam.position.z+(o.oz||0));U.px.value=2*Math.tan(cam.fov*PI/360)/1920;U.warm.value=o.warm||0;U.t.value=t;S.environment=o.warm>.5?ENV.warm:ENV.day;S.environmentIntensity=o.env??.7;cam.far=20000;cam.updateProjectionMatrix();if(o.clouds!==0)skyClouds(alt,o.base??1100,{run:(t*3)%4000,a:o.clouds});else far.m.visible=false;lightAt(key,hemi,o.at||V(0,0,0),o.size||8,{...o,warm:o.warm>.5})}
/* ---------- fat lines: threads and ropes, never thinner than minPx on screen ---------- */
export class Threads{constructor(n,o={}){this.n=n;const g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([0,-1,0,1,-1,0,1,1,0,0,1,0],3));g.setIndex([0,1,2,0,2,3]);const A=k=>{const q=new THREE.InstancedBufferAttribute(new Float32Array(n*k),k);q.setUsage(THREE.DynamicDrawUsage);return q};this.a=A(4);this.b=A(4);this.c=A(4);g.setAttribute('ia',this.a);g.setAttribute('ib',this.b);g.setAttribute('ic',this.c);
  this.u={res:{value:new THREE.Vector2(1080,1920)},mn:{value:o.min??1.6},glow:{value:o.glow??0}};this.m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:this.u,vertexShader:`attribute vec4 ia,ib,ic;uniform vec2 res;uniform float mn;varying float s;varying vec4 c;void main(){vec4 A=viewMatrix*vec4(ia.xyz,1.),B=viewMatrix*vec4(ib.xyz,1.);float n=-.06;if(A.z>n&&B.z>n){gl_Position=vec4(2.,2.,2.,1.);return;}if(A.z>n)A=mix(B,A,(n-B.z)/(A.z-B.z));if(B.z>n)B=mix(A,B,(n-A.z)/(B.z-A.z));vec4 P=projectionMatrix*A,Q=projectionMatrix*B;vec2 a=P.xy/P.w*res*.5,b=Q.xy/Q.w*res*.5;vec2 d=b-a;float L=length(d);d=L>1e-4?d/L:vec2(1.,0.);vec4 p=position.x<.5?P:Q;float r=position.x<.5?ia.w:ib.w;float w=r*projectionMatrix[1][1]*res.y*.5/p.w;float W=max(w,mn);c=ic;c.a*=mix(.55,1.,clamp(w/mn,0.,1.));s=position.y;p.xy+=(vec2(-d.y,d.x)*position.y*(W+.7)+d*(position.x-.5)*W*.6)/(res*.5)*p.w;gl_Position=p;}`,
  fragmentShader:`uniform float glow;varying float s;varying vec4 c;void main(){float q=abs(s);float a=c.a*smoothstep(1.,.62,q);gl_FragColor=vec4(c.rgb*(1.-.45*q*q)*(1.+glow),a);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));this.m.frustumCulled=false;this.m.renderOrder=o.order??3;this.k=0;const v=new THREE.Vector2();this.m.onBeforeRender=()=>{R.getDrawingBufferSize(v);this.u.res.value.copy(v);this.u.mn.value=(o.min??1.6)*v.y/1920}}
 begin(){this.k=0;return this}
 seg(p,q,r,c,a=1,r2=r){if(this.k>=this.n)return;const i=this.k++;this.a.setXYZW(i,p.x,p.y,p.z,r);this.b.setXYZW(i,q.x,q.y,q.z,r2);this.c.setXYZW(i,c.r,c.g,c.b,a)}
 path(P,r,c,a=1){for(let i=0;i<P.length-1;i++)this.seg(P[i],P[i+1],r,c,a)}
 end(){this.m.geometry.instanceCount=this.k;this.a.needsUpdate=this.b.needsUpdate=this.c.needsUpdate=true;this.m.visible=this.k>0}}
