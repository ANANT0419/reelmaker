// Models for "The room you can't leave". One ship, built round one point: the deck under the divers' room.
// x runs to the bow, y up (deck = 0), z out over the side where the lifeboat hangs. Metres.
//   room (z 0) -> tunnel (z 1.2 to 3.9) -> clamp (z 2.55) -> lifeboat with its own steel room (z 4.8)
import * as THREE from 'three';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
import {V,clamp,ease,lerp,rnd,M,tex,box,merged,mesh,rbox,cyl,grime,sit} from '/lib/kit.js';
import {R,NOISE} from '/lib/stage.js';
import {person} from '/lib/body.js';
import {half,stem,D as HD,XS} from '/repo/reels3d/ship/hull.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos,G=()=>new THREE.Group();
export const AMB='#ffb224';
const pm=new THREE.PMREMGenerator(R),TL=new THREE.TextureLoader();
const load=async n=>{const t=await TL.loadAsync('assets/'+n);t.colorSpace=THREE.SRGBColorSpace;t.mapping=THREE.EquirectangularReflectionMapping;t.wrapS=THREE.RepeatWrapping;return t};
export const stormSky=await load('mud_road_puresky.jpg'),daySky=await load('kloofendal_48d_partly_cloudy_puresky.jpg');
export const stormEnv=pm.fromEquirectangular(stormSky).texture,dayEnv=pm.fromEquirectangular(daySky).texture;
const hdr=await new RGBELoader().loadAsync('assets/studio_small_09_1k.hdr');hdr.mapping=THREE.EquirectangularReflectionMapping;export const studioEnv=pm.fromEquirectangular(hdr).texture;
/* ---------- sea: one long swell with chop. The surface sits at the mesh's own y ---------- */
export const seaU={ph:{value:0},H:{value:3},kx:{value:2*PI/70},t:{value:0},chop:{value:.5}};
const WAVE=`uniform float ph,H,kx,t,chop;float eta(vec2 p){return .5*H*cos(kx*(p.x*.82+p.y*.57)+ph)+chop*(.8*sin(.21*p.x+.15*p.y+t*1.7)+.6*sin(-.15*p.x+.27*p.y+t*1.3+1.)+.35*sin(.48*p.x+.33*p.y+t*2.6+2.)+.3*sin(.39*p.x-.57*p.y+t*2.9));}
vec2 dEta(vec2 p){float e=.4;return vec2(eta(p+vec2(e,0.))-eta(p-vec2(e,0.)),eta(p+vec2(0.,e))-eta(p-vec2(0.,e)))/(2.*e);}`;
export const eta=(x,z)=>{const u=seaU,t=u.t.value;return .5*u.H.value*cos(u.kx.value*(x*.82+z*.57)+u.ph.value)+u.chop.value*(.8*sin(.21*x+.15*z+t*1.7)+.6*sin(-.15*x+.27*z+t*1.3+1)+.35*sin(.48*x+.33*z+t*2.6+2)+.3*sin(.39*x-.57*z+t*2.9))};
const col=c=>({value:new THREE.Color(c)});
export const seaC={deep:col('#0a2430'),mid:col('#1d5563'),skyC:col('#7e95a6'),fogC:col('#39495a'),fogR:{value:new THREE.Vector2(60,420)},foam:{value:1},lit:{value:0},lp:{value:V(0,6,8)}};
export function sea(){const n=300,g=new THREE.PlaneGeometry(2,2,n,n).rotateX(-PI/2),p=g.attributes.position;const f=q=>Math.sign(q)*Math.abs(q)**2.4*480;for(let i=0;i<p.count;i++)p.setXYZ(i,f(p.getX(i)),0,f(p.getZ(i)));
 const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,clipping:true,uniforms:{...seaU,...seaC},
 vertexShader:`${WAVE}varying vec3 vW;varying float vE;
#include <clipping_planes_pars_vertex>
void main(){vec4 w=modelMatrix*vec4(position,1.);vE=eta(w.xz);w.y+=vE;vW=w.xyz;vec4 mvPosition=viewMatrix*w;gl_Position=projectionMatrix*mvPosition;
#include <clipping_planes_vertex>
}`,
 fragmentShader:`${WAVE}varying vec3 vW;varying float vE;uniform vec3 deep,mid,skyC,fogC,lp;uniform vec2 fogR;uniform float foam,lit;${NOISE}
#include <clipping_planes_pars_fragment>
void main(){
#include <clipping_planes_fragment>
vec2 d=dEta(vW.xz);float D=length(cameraPosition-vW),fd=1./(1.+D*.012);vec3 q=vec3(vW.x*.33+t*.9,vW.z*.33,t*.35);float e=.2,a=fb(q);vec2 g=vec2(fb(q+vec3(e,0,0))-a,fb(q+vec3(0,e,0))-a)/e;vec3 q2=q*4.3;float a2=gn(q2);vec2 g2=vec2(gn(q2+vec3(e,0,0))-a2,gn(q2+vec3(0,e,0))-a2)/e;vec3 N=normalize(vec3(-d.x-(g.x*.5+g2.x*.16)*fd,1.,-d.y-(g.y*.5+g2.y*.16)*fd));vec3 E=normalize(cameraPosition-vW);if(dot(N,E)<0.)N=normalize(N-1.02*dot(N,E)*E);vec3 Ld=normalize(vec3(.35,.7,.55));
float dif=max(dot(N,Ld),0.),f=pow(1.-max(dot(N,E),0.),4.),s=pow(max(dot(N,normalize(Ld+E)),0.),60.);float hgt=vE/max(H*.5,.8);vec3 c=mix(deep,mid,clamp(.1+.5*dif+.24*hgt,0.,1.));c=mix(c,skyC*(.72+.4*N.y),clamp(f*.75+.04,0.,.8));c+=skyC*s*.5;
vec3 L2=lp-vW;float l2=length(L2);c+=lit*vec3(1.,.72,.42)*(max(dot(N,L2/l2),0.)*.35+pow(max(dot(N,normalize(L2/l2+E)),0.),40.)*1.6)/(1.+l2*l2*.012);
float w=fb(vec3(vW.x*.15+t*.35,vW.z*.06,t*.1))*.55+fb(vec3(vW.x*.7+t*.6,vW.z*.5,t*.3))*.33+fb(vec3(vW.x*2.4+t*.8,vW.z*2.1,t*.5))*.12;
float fo=smoothstep(.6-.13*foam*clamp(hgt,-.6,1.),.76,w+.06*foam)*foam;c=mix(c,mix(skyC,vec3(1.),.35)*(.62+.45*dif),clamp(fo*.8,0.,1.)*fd);
c=mix(c,fogC,smoothstep(fogR.x,fogR.y,D));gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});const o=new THREE.Mesh(g,m);o.frustumCulled=false;return o}
// the cut side of the water, for the cut-open view (x = 0)
export function seaFace(z0,z1,dep){const n=120,P=[],K=[],I=[];for(let i=0;i<=n;i++)for(const k of[0,1]){P.push(0,0,lerp(z0,z1,i/n));K.push(k)}for(let i=0;i<n;i++)I.push(2*i,2*i+2,2*i+1,2*i+1,2*i+2,2*i+3);const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('k',new THREE.Float32BufferAttribute(K,1));g.setIndex(I);
 const m=new THREE.ShaderMaterial({side:THREE.DoubleSide,uniforms:{...seaU,dep:{value:dep}},vertexShader:`${WAVE}uniform float dep;attribute float k;varying float vd;void main(){vec4 w=modelMatrix*vec4(position,1.);float e=eta(w.xz);vd=(1.-k)*(dep+e);w.y+=mix(-dep,e,k);gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`varying float vd;void main(){float l=1.-smoothstep(0.,.14,vd);gl_FragColor=vec4(mix(mix(vec3(.012,.075,.105),vec3(.004,.022,.040),clamp(vd/9.,0.,1.)),vec3(.55,.75,.82),l*.8),1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});const o=new THREE.Mesh(g,m);o.frustumCulled=false;return o}
/* ---------- looks ---------- */
const paint=(c,o={},a=.22,sc=1.3,st=.45)=>grime(M(c,{roughness:.5,...o}),a,sc,st);
const steel=M('#9aa4aa',{roughness:.35,metalness:.75}),dark=M('#20272d',{roughness:.6,metalness:.3}),yel=()=>paint('#f0b51f',{roughness:.45,metalness:.1},.3,2.5,.3);
export const glow=(c,i=1)=>new THREE.MeshStandardMaterial({color:'#111',emissive:c,emissiveIntensity:i,roughness:.4});
const LT=new THREE.LineBasicMaterial();
// a round steel wall lying along x, with round holes cut in it. th 0 points to +z
function shell(r,x0,x1,holes,mat){const nt=260,nx=Math.round((x1-x0)/.025),P=[],N=[],U=[],I=[];for(let i=0;i<=nt;i++){const a=i/nt*2*PI;for(let j=0;j<=nx;j++){const x=lerp(x0,x1,j/nx);P.push(x,r*sin(a),r*cos(a));N.push(0,sin(a),cos(a));U.push(x,a*r)}}
 for(let i=0;i<nt;i++)for(let j=0;j<nx;j++){const a=(i+.5)/nt*2*PI,x=lerp(x0,x1,(j+.5)/nx);if(holes.some(h=>{let d=a-h.th;d-=2*PI*Math.round(d/(2*PI));return cos(d)>0&&Math.hypot(r*sin(d),x-h.x)<h.r}))continue;const q=i*(nx+1)+j,w=q+nx+1;I.push(q,q+1,w,w,q+1,w+1)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);return g}
// inside walls: normals point in
function inner(g){g=g.clone();const n=g.attributes.normal;for(let i=0;i<n.count;i++)n.setXYZ(i,-n.getX(i),-n.getY(i),-n.getZ(i));const I=g.index.array;for(let i=0;i<I.length;i+=3){const a=I[i];I[i]=I[i+1];I[i+1]=a}return g}
const dome=(r,d,s)=>{const g=new THREE.SphereGeometry(1,48,20,0,2*PI,0,PI/2);g.rotateZ(-PI/2);g.scale(d*s,r,r);if(s<0){const I=g.index.array;for(let i=0;i<I.length;i+=3){const a=I[i];I[i]=I[i+1];I[i+1]=a}g.computeVertexNormals()}return g};
const ringZ=(r0,r1,d,n=56)=>{const s=new THREE.Shape();s.absarc(0,0,r1,0,2*PI);const h=new THREE.Path();h.absarc(0,0,r0,0,2*PI,true);s.holes.push(h);const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:true,bevelSize:.008,bevelThickness:.008,bevelSegments:2,curveSegments:n});g.translate(0,0,-d/2);return g};
const bolts=(r,n,s=.022,z=0,d=.05)=>{const L=[];for(let i=0;i<n;i++){const a=i/n*2*PI;L.push(new THREE.CylinderGeometry(s,s,d,6).rotateX(PI/2).translate(r*cos(a),r*sin(a),z))}return L};
/* ---------- a hatch door. Its group turns round the hinge; the disc hangs at -x ---------- */
export function door(r=.42,c='#e9e2cf',s=1){const p=G(),d=G();d.position.x=-r-.03;p.add(d);const m=paint(c,{metalness:.15},.25,3,.3);
 d.add(mesh(cyl(r,r,.07,56).rotateX(PI/2),m));const b=new THREE.SphereGeometry(r*.93,40,16,0,2*PI,0,PI/2);b.scale(1,.28,1);b.rotateX(-s*PI/2);d.add(mesh(b,m,0,0,-s*.03));
 d.add(mesh(ringZ(r*.86,r*.99,.03),steel,0,0,-s*.045));d.add(merged(bolts(r*.925,18,.014,-s*.065,.03),steel));
 const w=G();w.position.z=-s*(r*.28+.1);w.add(mesh(new THREE.TorusGeometry(.15,.016,12,44),M('#b3261c',{roughness:.4})));for(let i=0;i<3;i++){const q=mesh(cyl(.01,.01,.3,8),M('#b3261c',{roughness:.4}));q.rotation.z=i*PI/3;w.add(q)}w.add(mesh(cyl(.028,.028,.14,14).rotateX(PI/2),steel,0,0,s*.05));d.add(w);
 p.add(mesh(cyl(.03,.03,.34,14),steel,0,0,0),mesh(box(.12,.09,.05,-.05,.1,0),steel),mesh(box(.12,.09,.05,-.05,-.1,0),steel));p.userData={d,w};return p}
/* ---------- dial: pressure 0 to 12 ---------- */
export function dial(r=.17,label='TUNNEL'){const g=G();const f=tex(768,768,g=>{const c=384;g.fillStyle='#f6f1e2';g.fillRect(0,0,768,768);g.textAlign='center';g.textBaseline='middle';const A=v=>(-225+v/12*270)*PI/180;g.lineWidth=34;g.strokeStyle='#d8362a';g.beginPath();g.arc(c,c,322,A(.25),A(12));g.stroke();g.strokeStyle='#1f9d55';g.beginPath();g.arc(c,c,322,A(-.35),A(.25));g.stroke();for(let v=0;v<=12;v+=.5){const a=A(v),l=v%1?22:44;g.strokeStyle='#17212b';g.lineWidth=v%1?6:11;g.beginPath();g.moveTo(c+cos(a)*300,c+sin(a)*300);g.lineTo(c+cos(a)*(300-l),c+sin(a)*(300-l));g.stroke()}g.fillStyle='#17212b';g.font='800 84px M';for(const v of[0,5,10]){const a=A(v);g.fillText(v,c+cos(a)*205,c+sin(a)*205)}g.font='800 40px M';g.fillText(label,c,c+180);g.font='700 32px M';g.fillText('PRESSURE',c,c+222)});
 g.add(mesh(cyl(r*1.12,r*1.12,.07,56).rotateX(PI/2),M('#b98a3a',{metalness:.85,roughness:.28}),0,0,-.02));g.add(mesh(new THREE.CircleGeometry(r,56),M('#fff',{map:f,roughness:.6,emissive:'#fff',emissiveMap:f,emissiveIntensity:.18}),0,0,.018,false));g.add(mesh(new THREE.TorusGeometry(r*1.05,r*.075,14,60),M('#b98a3a',{metalness:.85,roughness:.28}),0,0,.02));
 const n=G();n.position.z=.032;const s=new THREE.Shape();s.moveTo(-r*.22,-r*.035);s.lineTo(r*.80,-r*.012);s.lineTo(r*.80,r*.012);s.lineTo(-r*.22,r*.035);n.add(mesh(new THREE.ExtrudeGeometry(s,{depth:.004,bevelEnabled:false}),M('#c8271b',{roughness:.4})));n.add(mesh(cyl(r*.08,r*.08,.02,24).rotateX(PI/2),dark,0,0,.004));g.add(n);g.userData={set:v=>n.rotation.z=(225-v/12*270)*PI/180};g.userData.set(10);return g}
/* ---------- the clamp: two heavy jaws, hinged at the bottom ---------- */
export function clampRing(){const g=G(),ri=.455,ro=.68,w=.2,J=[];const m=yel();
 for(const s of[1,-1]){const p=G();p.position.y=-ro-.02;const q=G();q.position.y=ro+.02;p.add(q);const sh=new THREE.Shape(),a=PI/2-.10,b=-PI/2+.05;sh.absarc(0,0,ro,b,a);sh.absarc(0,0,ri,a,b,true);sh.closePath();const e=new THREE.ExtrudeGeometry(sh,{depth:w,bevelEnabled:true,bevelSize:.014,bevelThickness:.014,bevelSegments:2,curveSegments:44});e.translate(0,0,-w/2);const o=mesh(e,m);const hold=G();hold.add(o);
  for(const aa of[-.9,0,.85]){const rr=mesh(rbox(.16,.17,w+.07,.02),m,cos(aa)*(ro+.01),sin(aa)*(ro+.01),0);rr.rotation.z=aa;hold.add(rr);const bt=mesh(cyl(.034,.034,w+.12,6).rotateX(PI/2),steel,cos(aa)*(ro+.03),sin(aa)*(ro+.03),0);hold.add(bt)}
  hold.add(mesh(rbox(.11,.30,w+.02,.02),m,.125,ro+.08,0));if(s<0){hold.scale.x=-1;hold.children.forEach(c=>{if(c.material===m){c.material=m}})}q.add(hold);p.userData.s=s;g.add(p);J.push(p)}
 const hinge=mesh(cyl(.06,.06,w+.14,20).rotateX(PI/2),steel,0,-ro-.02,0);g.add(hinge);
 // the lock across the top: a thick pin, a ram and a lamp
 const pin=G();pin.position.set(0,ro+.12,0);pin.add(mesh(cyl(.038,.038,.56,20).rotateZ(PI/2),steel),mesh(cyl(.07,.07,.2,22).rotateZ(PI/2),dark,.33,0,0),mesh(cyl(.062,.062,.04,6).rotateZ(PI/2),steel,-.26,0,0));g.add(pin);
 const lm=glow('#ff2a1a',3);const lamp=mesh(new THREE.SphereGeometry(.045,20,14),lm,0,ro+.33,0,false);g.add(mesh(rbox(.13,.12,.12,.02),dark,0,ro+.25,0),lamp);
 g.userData={J,pin,lm,open:k=>{for(const p of J)p.rotation.z=-p.userData.s*k*1.0;pin.position.x=clamp(k*4)*.5}};return g}
/* ---------- people ---------- */
const SK=['#e2ab87','#b9805c','#d9a27f','#8f5d40','#e9b999','#a56d4a'],HR=['#2b1d15','#1a1310','#3a2618','#14100e','#5a3a22','#211611'],SH=['#e5762a','#2f4b66','#46606b','#6a7078','#3c4f5a','#54606e'];
export function diver(i,o={}){const p=person({lod:0,shirt:SH[i],pants:'#2a323c',hair:HR[i],skin:SK[i],rolled:true,worry:true,grip:!!o.grip});{const st=M('#f2c12e',{roughness:.7}),bl=G();for(const k of[-1,1]){const a=mesh(rbox(.05,.42,.012,.005),st,k*.095,.255,.137);a.rotation.set(-.07,0,k*.17);bl.add(a);const b=mesh(rbox(.05,.02,.2,.006),st,k*.13,.478,.04);b.rotation.x=.25;bl.add(b)}bl.add(mesh(rbox(.36,.05,.012,.005),st,0,.06,.132),mesh(rbox(.09,.09,.03,.012),M('#c8271b',{roughness:.4}),0,.08,.145));p.userData.spine.add(bl);p.userData.belt=bl}return p}
export const seat=(p,h)=>sit(p,h);
/* ---------- the divers' room (r 1.15), inside and out ---------- */
const O=V(0,1.5,0);
export const RR=1.15,BR=.95,BZ=4.8;
function insides(R0,x0,x1,holes,c,o={}){const g=G();g.add(mesh(inner(shell(R0,x0,x1,holes,0)),paint(c,{roughness:.55,metalness:.05},.2,1.6,.3),0,0,0,false));
 for(const s of[-1,1]){const d=mesh(dome(R0,.28,s),paint(c,{side:THREE.BackSide},.2,1.6,.3),s>0?x1:x0,0,0,false);g.add(d);const h=door(.36,'#d9d2bf',s>0?1:-1);h.rotation.y=PI/2;h.position.set((s>0?x1+.16:x0-.16),0,-.39*1);g.add(h)}
 const rb=[];for(let x=x0+.5;x<x1;x+=o.rib||1.15)if(!holes.some(h=>Math.abs(h.x-x)<h.r+.08))rb.push(new THREE.TorusGeometry(R0-.012,.022,8,80).rotateY(PI/2).translate(x,0,0));g.add(merged(rb,paint(c,{},.3,2),false));
 const f=o.floor;const fw=Math.sqrt(R0*R0-f*f);const gt=tex(128,128,q=>{q.fillStyle='#59636a';q.fillRect(0,0,128,128);q.fillStyle='#20272d';for(let i=0;i<4;i++)for(let j=0;j<4;j++)q.fillRect(i*32+5,j*32+5,22,22)},5,5);g.add(mesh(box(x1-x0,.04,fw*2-.03,(x0+x1)/2,-f-.02,0),M('#fff',{map:gt,roughness:.5,metalness:.4})));
 const pp=[],pc=['#7f8b92','#b3261c','#3f6f8f'];[[.72,.04],[.60,.028],[.88,.022]].forEach(([a,r],i)=>{for(const s of[-1,1])g.add(mesh(cyl(r,r,x1-x0,10).rotateZ(PI/2),M(pc[i],{roughness:.4,metalness:.3}),(x0+x1)/2,(R0-.07)*sin(a),s*(R0-.07)*cos(a)))});
 const lm=glow('#ffe2b0',2.6),L=[];for(let x=x0+.9;x<x1;x+=o.lamp||1.9){L.push(rbox(.55,.05,.12,.02).translate(x,R0-.07,0))}const lam=merged(L,lm,false);g.add(lam);g.userData.lm=lm;return g}
export function room(){const g=G();g.position.copy(O);const H=[{th:0,x:0,r:.40},{th:PI-.12,x:-1.15,r:.178}];const inn=insides(RR,-3.4,3.4,H,'#dcd6c4',{floor:.86});g.add(inn);const io=G();inn.add(io);
 // bunks, blankets and the small things people live with
 const wd=M('#8c97a0',{roughness:.5,metalness:.3});for(const s of[-1,1])for(const[xa,xb]of s>0?[[-3.2,-.75],[.75,3.2]]:[[-3.2,3.2]]){io.add(mesh(rbox(xb-xa,.07,.52,.02),wd,(xa+xb)/2,-.50,s*.70));io.add(mesh(rbox(xb-xa-.06,.10,.48,.04),paint(s>0?'#3d5a72':'#47606a',{roughness:.95},.3,4,0),(xa+xb)/2,-.42,s*.70))}
 const bl=['#b3532a','#6f7f5c','#a8894c'];[[-2.4,-1],[1.9,-1],[2.3,1]].forEach(([x,s],i)=>{const b=mesh(rbox(.75,.09,.5,.04),paint(bl[i],{roughness:1},.35,9,0),x,-.34,s*.70);io.add(b);io.add(mesh(rbox(.3,.12,.4,.05),M('#e8e4d8',{roughness:1}),x+.62,-.31,s*.70))});
 const ph=[];const r=rnd(4);for(let i=0;i<5;i++)ph.push(i);const pic=i=>tex(96,120,q=>{q.fillStyle='#f5f0e2';q.fillRect(0,0,96,120);const l=q.createLinearGradient(0,8,0,90);l.addColorStop(0,['#7fb4d8','#f0b070','#89b890'][i%3]);l.addColorStop(1,['#d9c08a','#7b4f6a','#3d6a48'][i%3]);q.fillStyle=l;q.fillRect(8,8,80,82);q.fillStyle='#3a2a22';q.beginPath();q.arc(38+8*(i%2),56,9,0,7);q.arc(58,60,7,0,7);q.fill();q.fillRect(29+8*(i%2),64,18,26);q.fillRect(51,66,14,24)});ph.forEach(i=>{const a=.18+.13*(i%2),m=mesh(new THREE.PlaneGeometry(.13,.165),M('#fff',{map:pic(i),roughness:.7}),-2.7+i*.19,(RR-.03)*sin(a),-(RR-.03)*cos(a),false);m.lookAt(m.position.x,0,0);io.add(m)});
 // a towel and a cup on a cord: they hang straight down while the ship leans
 const hang=[];for(const[x,z,c,h]of[[-1.9,.62,'#d8d2c2',.42],[1.35,-.62,'#5f8a94',.40]]){const h0=G();h0.position.set(x,.80,z);const t=mesh(new THREE.BoxGeometry(.24,h,.015,6,8,1),M(c,{roughness:1}),0,-h/2,0);h0.add(t);io.add(h0);hang.push(h0)}
 const lampH=G();lampH.position.set(-.55,RR-.09,0);lampH.add(mesh(cyl(.006,.006,.28,6),dark,0,-.14,0),mesh(new THREE.ConeGeometry(.09,.10,24,1,true),M('#c8271b',{roughness:.4,side:THREE.DoubleSide}),0,-.30,0),mesh(new THREE.SphereGeometry(.042,16,12),glow('#fff0cf',5),0,-.335,0,false));io.add(lampH);hang.push(lampH);
 // hatch frame and door
 const fr=mesh(ringZ(.375,.52,.16),yel(),0,0,1.10);io.add(fr);io.add(merged(bolts(.47,14,.018,1.01,.03),steel));const dr=door(.42,'#e9e2cf',1);dr.position.set(.45,0,.98);inn.add(dr);
 const gd=dial(.13,'ROOM');gd.position.set(-.78,.30,1.0);gd.rotation.y=PI;gd.rotation.x=.25;io.add(gd);
 // window
 const wy=(RR)*sin(PI-.12),wz=RR*cos(PI-.12);const wf=mesh(ringZ(.135,.215,.24),yel(),-1.15,wy,wz-.02);wf.rotation.x=-.12;g.add(wf);const gl=mesh(new THREE.CircleGeometry(.14,40),new THREE.MeshPhysicalMaterial({color:'#9fc6d8',transparent:true,opacity:.16,roughness:.05,side:THREE.DoubleSide}),-1.15,wy,wz-.03,false);gl.rotation.x=-.12;g.add(gl);{const b=merged(bolts(.178,10,.015,0,.29),steel);b.position.set(-1.15,wy,wz-.02);b.rotation.x=-.12;g.add(b)}
 io.add(mesh(ringZ(.135,.20,.10),yel(),-1.15,(RR-.04)*sin(PI-.12),(RR-.02)*cos(PI-.12)));const out=G();g.add(out);const white=paint('#e6e8e6',{roughness:.42},.22,.9,.75);out.add(mesh(shell(RR+.09,-3.4,3.4,H,0),white));for(const s of[-1,1])out.add(mesh(dome(RR+.09,.42,s),white,s*3.4,0,0));for(const x of[-2.6,2.6]){out.add(mesh(new THREE.TorusGeometry(RR+.1,.035,10,90).rotateY(PI/2),white,x,0,0),mesh(rbox(.34,.75,2.1,.03),paint('#39566b'),x,-1.12,0))}out.add(mesh(rbox(7.4,.14,2.3,.03),paint('#39566b'),0,-1.42,0));
 const pl=[];for(const a of[1.9,2.15,2.4])out.add(mesh(cyl(.035,.035,6.6,10).rotateZ(PI/2),steel,0,(RR+.16)*sin(a),(RR+.16)*cos(a)));
 const lab=tex(1024,200,q=>{q.clearRect(0,0,1024,200);q.fillStyle='#b3261c';q.font='800 120px M';q.textAlign='center';q.textBaseline='middle';q.fillText('DIVERS',512,104)});const lb=mesh(new THREE.CylinderGeometry(RR+.095,RR+.095,1.7,30,1,true,-.22,.44).rotateZ(-PI/2),new THREE.MeshStandardMaterial({map:lab,transparent:true,roughness:.5}),1.2,0,0,false);lb.visible=false;out.add(lb);
 const beam=mesh(new THREE.ConeGeometry(.5,1.6,30,1,true).translate(0,-.8,0),new THREE.MeshBasicMaterial({color:'#bcd8ee',transparent:true,opacity:.1,blending:THREE.AdditiveBlending,depthWrite:false,side:THREE.DoubleSide}),-1.15,wy,wz,false);beam.rotation.x=-PI/2-.5;beam.visible=false;inn.add(beam);
 g.userData={inn,out,door:dr,hang,dial:gd,lm:inn.userData.lm,beam};return g}
/* ---------- tunnel: the ship's half ends at the clamp, the boat carries the other half ---------- */
export const CZ=2.55;
function tun(z0,z1){const g=G(),w=paint('#e3ddcb',{side:THREE.BackSide,roughness:.5},.3,3,.2);g.add(mesh(cyl(.38,.38,z1-z0,48,1).rotateX(PI/2),[w,new THREE.MeshBasicMaterial({visible:false}),new THREE.MeshBasicMaterial({visible:false})],0,1.5,(z0+z1)/2,false));const rb=[];for(let z=z0+.12;z<z1-.03;z+=.22)rb.push(new THREE.TorusGeometry(.375,.014,8,50).translate(0,1.5,z));g.add(merged(rb,M('#b9b19c',{roughness:.5}),false));return g}
export function tunnelA(){const g=tun(1.04,CZ);const p=paint('#c9d0d3',{roughness:.45},.3,2,.5);g.add(mesh(new THREE.CylinderGeometry(.445,.445,CZ-1.1,56,1,true).rotateX(PI/2),p,0,1.5,(CZ+1.1)/2));g.add(mesh(ringZ(.38,.60,.07),steel,0,1.5,CZ-.045),merged(bolts(.545,16,.02,CZ-.095,.06).map(b=>b.translate(0,1.5,0)),dark));for(const z of[1.42,1.72])g.add(mesh(ringZ(.44,.50,.05),p,0,1.5,z));return g}
/* ---------- control panel beside the tunnel ---------- */
export function panel(){const g=G();g.position.set(.92,0,1.80);const p=paint('#2d4252',{roughness:.5});g.add(mesh(cyl(.05,.06,1.2,14),dark,0,.6,0),mesh(rbox(.10,.86,.62,.03),p,0,1.42,0));const d=dial(.18);d.rotation.y=PI/2;d.position.set(.075,1.60,0);g.add(d);
 g.add(mesh(cyl(.022,.022,.55,10).rotateZ(PI/2),steel,-.3,1.42,-.05));
 const w=G();w.position.set(.13,1.24,-.17);const red=M('#c8271b',{roughness:.4});w.add(mesh(new THREE.TorusGeometry(.085,.013,10,36).rotateY(PI/2),red),mesh(cyl(.012,.012,.12,10).rotateZ(PI/2),steel,-.05,0,0));for(let i=0;i<2;i++){const s=mesh(cyl(.008,.008,.17,8),red);s.rotation.x=i*PI/2;w.add(s)}g.add(w);
 const l=G();l.position.set(.08,1.16,.17);l.add(mesh(cyl(.014,.017,.30,12),steel,0,.15,0),mesh(rbox(.05,.14,.05,.02),M('#f0b51f',{roughness:.4}),0,.32,0));g.add(l);const slot=mesh(rbox(.02,.36,.10,.01),dark,.055,1.2,.17);g.add(slot);
 g.userData={dial:d,wheel:w,lever:l,knob:l.children[1]};return g}
/* ---------- the lifeboat ---------- */
const BL=5.4,bw=s=>1.72*Math.max(0,1-Math.abs(s)**3.4)**.55,bt=s=>(1.95-.35*s*s)*Math.max(0,1-Math.abs(s)**5)**.5,bb=s=>1.62*Math.max(0,1-Math.abs(s)**(s>0?2.6:4))**.6;
const bPt=(s,a)=>{const c=cos(a),n=sin(a);return[Math.sign(c)*Math.abs(c)**.72*bw(s),n>0?n**.85*bt(s)-.05:-((-n)**.9)*bb(s)-.05]};
export function boat(){const g=G();g.position.set(0,1.5,BZ);const hull=G();g.add(hull);{const nx=90,na=96,P=[],I=[],C=[];const cO=new THREE.Color('#f2570f'),cB=new THREE.Color('#d2470a');for(let i=0;i<=nx;i++){const u=i/nx*2-1,s=Math.sign(u)*(1-(1-Math.abs(u))**1.35);for(let j=0;j<=na;j++){const[z,y]=bPt(s,j/na*2*PI);P.push(s*BL,y,z);const c=y<-.55?cB:cO;C.push(c.r,c.g,c.b)}}for(let i=0;i<nx;i++)for(let j=0;j<na;j++){const a=i*(na+1)+j,b=a+na+1;I.push(a,a+1,b,b,a+1,b+1)}const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setAttribute('color',new THREE.Float32BufferAttribute(C,3));q.setIndex(I);q.computeVertexNormals();hull.add(mesh(q,grime(new THREE.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:.38,side:THREE.DoubleSide}),.14,.8,.5)))}
 const line=(a,r,m,x0=-.97,x1=.97)=>{const P=[];for(let i=0;i<=60;i++){const s=lerp(x0,x1,i/60),[z,y]=bPt(s,a);P.push(V(s*BL,y,z))}return mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P),90,r,8),m)};
 const rub=M('#1b2127',{roughness:.8}),wt=M('#f4f4ee',{roughness:.5,emissive:'#fff',emissiveIntensity:.12});for(const a of[0,PI])hull.add(line(a,.085,rub));for(const a of[.62,PI-.62])hull.add(line(a,.028,wt,-.9,.9));
 // helmsman's cabin, hooks, rails, propeller
 hull.add(mesh(rbox(1.5,.85,1.3,.22),grime(M('#f2570f',{roughness:.38}),.14,.8,.5),-2.6,2.02,0));const wm=new THREE.MeshStandardMaterial({color:'#101a22',roughness:.12,metalness:.5,emissive:'#ffc777',emissiveIntensity:1.0});hull.add(merged([box(.04,.34,.95,-1.86,2.14,0),box(.95,.32,.04,-2.6,2.14,.66),box(.95,.32,.04,-2.6,2.14,-.66)],wm,false));const st=mesh(cyl(.02,.03,.7),steel,-3.0,2.75,0);hull.add(st,mesh(new THREE.SphereGeometry(.05,14,10),glow('#fff',4),-3.0,3.1,0,false));
 for(const x of[-4.15,4.15])hull.add(mesh(rbox(.42,.4,.3,.05),dark,x,1.52,0),mesh(new THREE.TorusGeometry(.13,.04,10,24),steel,x,1.82,0));
 for(const s of[-1,1])hull.add(mesh(cyl(.018,.018,4.2,8).rotateZ(PI/2),steel,.9,1.72,s*.95));hull.add(mesh(new THREE.TorusGeometry(.42,.06,12,36).rotateY(PI/2),dark,-5.35,-1.0,0),mesh(rbox(.9,.5,.1,.03),dark,-4.95,-.85,0));for(let i=0;i<4;i++){const b=mesh(rbox(.05,.36,.15,.03),M('#b98a3a',{metalness:.8,roughness:.3}),-5.35,-1.0,0);b.geometry=b.geometry.clone().translate(0,.2,0).rotateY(.5);b.rotation.x=i*PI/2;hull.add(b)}
 // the warning, on both sides of the boat and on the outboard side it is what the story ends on
 const sg=tex(1024,640,q=>{q.fillStyle='#fbfaf4';q.fillRect(0,0,1024,640);q.strokeStyle='#c8271b';q.lineWidth=26;q.strokeRect(20,20,984,600);q.fillStyle='#17212b';q.textAlign='center';q.textBaseline='middle';q.font='800 76px M';q.fillText('DIVERS INSIDE',512,120);q.fillText('UNDER PRESSURE',512,205);q.fillStyle='#c8271b';q.fillRect(60,275,904,190);q.fillStyle='#fff';q.font='800 124px M';q.fillText('DO NOT OPEN',512,376);q.fillStyle='#17212b';q.font='800 50px M';q.fillText('DO NOT TOUCH ANY VALVE',512,545)});
 const hz=y=>{let a=0;while(a<1.5&&bPt(.11,a)[1]<y)a+=.004;return bPt(.11,a)[0]},z0=hz(.08),z1=hz(1.16),sz=(z0+z1)/2+.10;const sign=mesh(rbox(1.75,1.09,.05,.02),M('#e9e7df',{roughness:.5}),0,0,-.03),sf=mesh(new THREE.PlaneGeometry(1.7,1.0625),M('#fff',{map:sg,roughness:.45}),0,0,.0,false);const sgn=G();sgn.add(sign,sf);sgn.position.set(1.5,.62,sz);sgn.rotation.x=-Math.atan2(z0-z1,1.08);hull.add(sgn);const stp=G();
 // small window in the outboard side, looking into the boat's room
 const wz=bPt(-.12,.15)[0];const wr=mesh(ringZ(.13,.21,.10),M('#1b2127',{roughness:.5}),-.75,.30,wz-.02);hull.add(wr);hull.add(mesh(new THREE.CircleGeometry(.135,36),M('#0c151c',{roughness:.05,metalness:.4,emissive:'#ffcf8a',emissiveIntensity:.35}),-.75,.30,wz+.035,false));
 // the steel room inside
 const HB=[{th:PI,x:0,r:.40}],inn=insides(BR,-2.7,2.7,HB,'#d3d8d6',{floor:.72,rib:.9,lamp:1.6});g.add(inn);const io=G();inn.add(io);const sh=mesh(shell(BR+.07,-2.7,2.7,HB,0),paint('#c9d0d3'));sh.visible=false;g.add(sh);
 for(const s of[-1,1])for(let i=0;i<8;i++){const x=-2.45+i*.62+(i>3?.55:0);if(s<0&&Math.abs(x)<.6)continue;const m=paint('#26333d',{roughness:.8},.2,5,0);io.add(mesh(rbox(.50,.07,.40,.03),m,x,-.40,s*.60));const b=mesh(rbox(.50,.62,.07,.03),m,x,-.05,s*.80);b.rotation.x=s*.12;io.add(b)}
 io.add(mesh(ringZ(.375,.50,.14),yel(),0,0,-.90),merged(bolts(.45,14,.017,-.82,.03),steel));const dr=door(.42,'#e9e2cf',-1);dr.position.set(.45,0,-.78);inn.add(dr);
 const T=tun(CZ,BZ-.88);T.position.set(0,-1.5,-BZ);g.add(T);g.add(mesh(new THREE.CylinderGeometry(.445,.445,BZ-1-CZ,56,1,true).rotateX(PI/2),paint('#c9d0d3',{},.3,2,.5),0,0,(BZ-1+CZ)/2-BZ),mesh(ringZ(.38,.60,.07),steel,0,0,CZ+.045-BZ),merged(bolts(.545,16,.02,CZ+.095-BZ,.06),dark));
 g.userData={hull,inn,door:dr,lm:inn.userData.lm,sign:sgn,sz};return g}
/* ---------- what the cut-open view adds: bright cut edges, and the pressure itself in amber ---------- */
export function section(shipSide){const g=G(),b=G();const cut=new THREE.MeshBasicMaterial({color:'#eef3f5',side:THREE.DoubleSide}),cutO=new THREE.MeshBasicMaterial({color:'#ff7a33',side:THREE.DoubleSide});const ring=(r0,r1,z,m=cut)=>{const q=new THREE.Mesh(new THREE.RingGeometry(r0,r1,96).rotateY(-PI/2),m);q.position.set(.006,1.5,z);return q};const rect=(z0,z1,y0,y1,m=cut)=>{const q=new THREE.Mesh(new THREE.PlaneGeometry(z1-z0,y1-y0).rotateY(-PI/2),m);q.position.set(.006,(y0+y1)/2,(z0+z1)/2);return q};
 // rings with the tunnel's mouth left open
 const arc=(r0,r1,z,mid)=>{const h=Math.asin(.40/r0);const q=new THREE.Mesh(new THREE.RingGeometry(r0,r1,96,1,h,2*PI-2*h).rotateY(-PI/2),cut);q.position.set(.006,1.5,z);if(mid)q.rotation.x=PI;return q};
 g.add(arc(RR,RR+.10,0),rect(1.08,CZ,1.88,1.95),rect(1.08,CZ,1.05,1.12),rect(CZ-.08,CZ,1.95,2.1),rect(CZ-.08,CZ,.9,1.05));
 b.add(arc(BR,BR+.09,BZ,1),rect(CZ,BZ-.88,1.88,1.95),rect(CZ,BZ-.88,1.05,1.12),rect(CZ,CZ+.08,1.95,2.1),rect(CZ,CZ+.08,.9,1.05));
 {const P=[],I=[],n=140;for(let i=0;i<=n;i++){const a=i/n*2*PI,[z,y]=bPt(0,a),l=Math.hypot(z,y);P.push(.006,y+1.5,z+BZ,.006,y*(1-.075/l)+1.5,z*(1-.075/l)+BZ)}for(let i=0;i<n;i++)I.push(2*i,2*i+1,2*i+2,2*i+2,2*i+1,2*i+3);const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setIndex(I);b.add(new THREE.Mesh(q,cutO))}
 const am=o=>new THREE.MeshBasicMaterial({color:AMB,transparent:true,opacity:o,depthWrite:false,side:THREE.DoubleSide});const disc=(r,z)=>{const q=new THREE.Mesh(new THREE.CircleGeometry(r,80).rotateY(-PI/2),am(.3));q.position.set(1.2,1.5,z);q.renderOrder=5;return q};
 const A=disc(RR,0),B=disc(BR,BZ),TT=rect(1.12,BZ-.90,1.12,1.88,am(.42));TT.position.x=.02;TT.renderOrder=6;g.add(A,TT);b.add(B);A.position.x=B.position.x=.02;
 const r=rnd(31),mk=(n,f)=>{const m=new THREE.InstancedMesh(new THREE.SphereGeometry(.021,8,6),new THREE.MeshBasicMaterial({color:'#ffe0a0'}),n);m.userData.p=Array.from({length:n},()=>({...f(),a:r()*7,b:r()*7,c:3+r()*5}));m.frustumCulled=false;return m};
 const inC=(R0,z)=>()=>{const a=r()*7,q=Math.sqrt(r())*(R0-.06);return{x:.05+r()*.9,y:1.5+q*sin(a),z:z+q*cos(a),R0,cz:z}};const dA=mk(230,inC(RR,0)),dB=mk(170,inC(BR,BZ)),dT=mk(110,()=>({x:.03+r()*.3,y:1.5+(r()*2-1)*.33,z:1.15+r()*(BZ-2.1),T:1}));g.add(dA,dT);b.add(dB);
 // white bars: the two shut doors
 const bar=z=>{const q=rect(z-.05,z+.05,1.08,1.92,new THREE.MeshBasicMaterial({color:'#ffffff',side:THREE.DoubleSide}));q.position.x=.03;q.renderOrder=8;return q};const d1=bar(1.05),d2=bar(BZ-.83);g.add(d1);b.add(d2);
 const o=new THREE.Object3D();const upd=(m,t,k,sp=1)=>{m.userData.p.forEach((p,i)=>{o.position.set(p.x,p.y+.05*sin(t*p.c*sp+p.a),p.z+.05*cos(t*p.c*1.13*sp+p.b));o.scale.setScalar(i/m.count<k?1:1e-4);o.updateMatrix();m.setMatrixAt(i,o.matrix)});m.instanceMatrix.needsUpdate=true};
 const set=(t,o={})=>{A.material.opacity=.26*(o.a??1);B.material.opacity=.26*(o.b??1);TT.material.opacity=.44*(o.tn??1);upd(dA,t,o.a??1);upd(dB,t,o.b??1);upd(dT,t,o.tn??1,1.3);d1.visible=o.d1??true;d2.visible=o.d2??true};
 return{g,b,set}}
/* ---------- the ship round it ---------- */
export const DS=.34,HZ=-4.6,HX=20;
export function ship(){const g=G();const H=G();H.scale.setScalar(DS);H.position.set(HX,-HD*DS,HZ);g.add(H);
 {const nx=120,ys=[0,.4,1,1.8,3,4.5,6,8,10,11,12,13,14.5,16,18,20,22,24.45],P=[],I=[],ny=ys.length;for(const s of[1,-1])for(let j=0;j<ny;j++){const y=ys[j],xe=stem(y);for(let i=0;i<=nx;i++){const u=i/nx,x=lerp(XS,xe,1-(1-u)**1.15);P.push(x,y,s*half(x,y))}}const id=(s,j,i)=>s*ny*(nx+1)+j*(nx+1)+i;for(const s of[0,1])for(let j=0;j<ny-1;j++)for(let i=0;i<nx;i++){const a=id(s,j,i),b=id(s,j,i+1),c=id(s,j+1,i),d=id(s,j+1,i+1);s?I.push(a,c,b,b,c,d):I.push(a,b,c,b,d,c)}const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(P,3));q.setIndex(I);q.computeVertexNormals();
  const hm=new THREE.MeshStandardMaterial({color:'#fff',roughness:.5,metalness:.2,side:THREE.DoubleSide});hm.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;');s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vO;${NOISE}`).replace('#include <color_fragment>',`#include <color_fragment>
{float y=vO.y;vec3 c=y<12.6?vec3(.42,.055,.045):y<13.4?vec3(.75):vec3(.045,.13,.20);float n=fb(vO*.35)*.5+gn(vec3(vO.x*1.6,vO.y*.16,vO.z*1.6))*.5;c*=.65+.7*n;c=mix(c,vec3(.23,.10,.045),smoothstep(.62,.8,gn(vec3(vO.x*.9,vO.y*.12,vO.z*.9)))*.55);float fw=1.-smoothstep(.2,1.2,length(fwidth(vO)));c*=1.-fw*(.28*smoothstep(.485,.5,abs(fract(vO.x/9.)-.5))+.22*smoothstep(.48,.5,abs(fract(vO.y/4.2)-.5)));diffuseColor.rgb=c;}`)};H.add(mesh(q,hm));
  const dk=new THREE.Shape(),xs=[];for(let i=0;i<=80;i++)xs.push(lerp(XS,stem(HD),i/80));xs.forEach((x,i)=>i?dk.lineTo(x,half(x,HD)):dk.moveTo(x,half(x,HD)));xs.reverse().forEach(x=>dk.lineTo(x,-half(x,HD)));dk.closePath();const dm=grime(M('#4b6157',{roughness:.42,metalness:.15,side:THREE.DoubleSide}),.45,.16,0);H.add(mesh(new THREE.ShapeGeometry(dk).rotateX(-PI/2),dm,0,HD-.02,0));
  const ts=new THREE.Shape();[0,2,4,8,12,16,20,24.4].forEach((y,i)=>i?ts.lineTo(half(XS,y),y):ts.moveTo(half(XS,y),y));[24.4,20,16,12,8,4,2,0].forEach(y=>ts.lineTo(-half(XS,y),y));H.add(mesh(new THREE.ShapeGeometry(ts).rotateY(-PI/2),hm,XS,0,0))}
 // accommodation forward, helideck, crane aft, containers and stores on deck
 const bk=G();g.add(bk);const wt=grime(M('#dfe3e2',{roughness:.5}),.2,.5,.7);const A=[box(17,8.5,12.4,24,4.25,HZ),box(13,3,11,25,10,HZ),box(8.5,2.8,14,26.5,12.9,HZ)];bk.add(merged(A,wt));const wn=[];const wr=rnd(8);for(let k=0;k<3;k++)for(let i=0;i<9;i++){if(wr()>.28)wn.push(box(.08,.55,.5,15.47,1.8+k*2.6,HZ-5.2+i*1.3));if(wr()>.28)wn.push(box(.5,.55,.08,16.6+i*1.75,1.8+k*2.6,HZ+6.22))}wn.push(box(.08,1.2,13,22.22,13.1,HZ),box(7.5,1.1,.08,26.5,13.1,HZ+7.02));const winM=new THREE.MeshStandardMaterial({color:'#16212b',roughness:.15,metalness:.5,emissive:'#ffc777',emissiveIntensity:1.4});bk.add(merged(wn,winM,false));
 bk.add(mesh(cyl(9,9,.4,8),paint('#55636a'),41,15,HZ),merged([box(.5,8,.5,38,11,HZ+3),box(.5,8,.5,38,11,HZ-3),box(.5,14,.5,28,20,HZ)],wt),mesh(cyl(.9,1.1,5.5,20),yel(),-17,2.7,HZ-3.4));{const j=merged([box(17,.8,.9,8,0,0),box(3,1.8,1.8,-.6,.4,0)],yel());j.position.set(-17,6.2,HZ-3.4);j.rotation.set(0,.35,.42);bk.add(j)}
 const cs=['#8a3a2a','#2f5a78','#7d8386'];[[-8.5,-7.6,0],[-8.5,-4.9,1],[9.5,-8,2],[9.8,-4.6,1]].forEach(([x,z,c])=>{const m=mesh(rbox(5.8,2.5,2.35,.05),paint(cs[c],{},.3,1,.6),x,1.27,z);bk.add(m)});
 // rail along the side, with a gap where the boat hangs, and the coaming under it
 const rl=[];for(const[x0,x1]of[[-26,-1.6],[2.3,15]])for(let x=x0;x<=x1;x+=1.4)rl.push(cyl(.022,.022,1.05,8).translate(x,.52,2.02));for(const y of[.55,1.05]){rl.push(cyl(.02,.02,24.4,8).rotateZ(PI/2).translate(-13.8,y,2.02));rl.push(cyl(.02,.02,12.7,8).rotateZ(PI/2).translate(8.65,y,2.02))}g.add(merged(rl,M('#d9b23a',{roughness:.5})));
 // the arms that hold the lifeboat
 const am=paint('#cfd5d6',{roughness:.45},.25,.8,.6);for(const x of[-4.15,4.15]){g.add(merged([box(.38,6.3,.46,x,3.15,1.55),box(.38,.5,4.1,x,6.2,3.3),box(.5,.5,1.4,x,.25,1.2)],am));const br=mesh(rbox(.26,2.9,.26,.03),am,x,5.05,2.35);br.rotation.x=.85;g.add(br);g.add(mesh(cyl(.2,.2,.5,24).rotateZ(PI/2),dark,x,5.92,BZ),mesh(cyl(.32,.32,.7,26).rotateZ(PI/2),paint('#39566b'),x,.95,1.05))}
 g.userData={winM,bk};return g}
export const wires=()=>{const L=[];for(const x of[-4.15,4.15])for(const d of[-.07,.07]){const m=mesh(cyl(.022,.022,1,8),dark);m.userData={x,d};L.push(m)}return L};
/* ---------- soft sprites: spray, breath, smoke ---------- */
const soft=tex(128,128,(g)=>{const l=g.createRadialGradient(64,64,2,64,64,62);l.addColorStop(0,'rgba(255,255,255,.95)');l.addColorStop(.35,'rgba(255,255,255,.45)');l.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=l;g.fillRect(0,0,128,128)});
export function drops(n,o={}){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('a',new THREE.BufferAttribute(new Float32Array(n*2),2));const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,uniforms:{map:{value:soft},c:col(o.c||'#dbe7ee'),px:{value:1920}},vertexShader:`attribute vec2 a;varying float vA;uniform float px;void main(){vec4 p=modelViewMatrix*vec4(position,1.);vA=a.y*mix(1.,smoothstep(.5,7.,-p.z),step(.5,a.x));gl_Position=projectionMatrix*p;gl_PointSize=min(a.x*px/max(-p.z,.3),px*.35);}`,fragmentShader:`uniform sampler2D map;uniform vec3 c;varying float vA;void main(){float k=texture2D(map,gl_PointCoord).a*vA;if(k<.004)discard;gl_FragColor=vec4(c,k);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});const p=new THREE.Points(g,m);p.frustumCulled=false;p.renderOrder=9;const r=rnd(o.seed||3);p.userData.r=Array.from({length:n},()=>[r(),r(),r(),r(),r()]);return p}
// f(i, r) -> [x,y,z,size,alpha] or null
export function setDrops(p,f){const P=p.geometry.attributes.position,A=p.geometry.attributes.a;p.userData.r.forEach((r,i)=>{const q=f(i,r);if(!q){A.setXY(i,0,0);return}P.setXYZ(i,q[0],q[1],q[2]);A.setXY(i,q[3],q[4])});P.needsUpdate=A.needsUpdate=true}
/* ---------- small sets ---------- */
export function helmets(){const g=G();const wood=paint('#5a4636',{roughness:.7},.4,3,.5);g.add(mesh(rbox(3.2,.09,.5,.02),wood,0,0,0));for(const x of[-1.3,1.3])g.add(mesh(rbox(.1,.6,.4,.02),wood,x,-.32,0));const cs=['#e8e4d8','#e8e4d8','#e8e4d8','#e8e4d8','#f0b51f'];for(let i=0;i<5;i++){const h=G(),m=grime(M(cs[i],{roughness:.35}),.35,7,.2);const s=new THREE.SphereGeometry(.135,40,20,0,2*PI,0,PI/2);s.scale(1,1.0,1.18);h.add(mesh(s,m));const br=new THREE.CylinderGeometry(.165,.17,.014,44);br.scale(1,1,1.22);br.translate(0,.004,.014);h.add(mesh(br,m));for(const q of[-.04,0,.04]){const t=new THREE.TorusGeometry(.137,.008,8,30,PI*.86).rotateY(PI/2).rotateX(-0+PI*.07);t.scale(1,1,1.18);h.add(mesh(t,m,q,0,0))}h.position.set(-1.16+i*.58,.05,.02);h.rotation.y=[.15,-.1,.05,.2,-.15][i];g.add(h)}return g}
export function rig(){const g=G(),m=paint('#3a4650',{},.3,.05,.3),L=[];for(const s of[-1,1]){L.push(box(90,8,14,0,-2,s*28));for(const x of[-34,0,34])L.push(cyl(4.6,4.6,34,20).translate(x,16,s*28))}L.push(box(86,9,74,0,36,0),box(24,14,22,-26,47,-18),box(20,9,30,26,45,12));for(let i=0;i<9;i++){const y=41+i*6.2,w=9-i*.8;for(const a of[-1,1])for(const b of[-1,1])L.push(box(.9,6.4,.9,a*w,y+3,b*w));L.push(box(w*2,.7,.7,0,y,w),box(w*2,.7,.7,0,y,-w),box(.7,.7,w*2,w,y,0),box(.7,.7,w*2,-w,y,0))}g.add(merged(L,m));const r=rnd(5),q=[];for(let i=0;i<46;i++)q.push(box(1,1,1,-42+r()*84,33+r()*8,37.2));for(let i=0;i<9;i++)q.push(box(.9,.9,.9,(i%2?1:-1)*(9-i*.8),44+i*6.2,(9-i*.8)));g.add(merged(q,glow('#ffc26a',5),false));return g}
// the rescuers' rubber boat
export function rib(){const g=G(),b=paint('#3b444b',{roughness:.7},.2,2,0);const P=[V(-2,0,.75),V(1.2,0,.75),V(2.1,.12,.45),V(2.4,.2,0),V(2.1,.12,-.45),V(1.2,0,-.75),V(-2,0,-.75)];g.add(mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P,false,'catmullrom',.3),80,.24,20),b),mesh(rbox(3.4,.08,1.3,.03),dark,-.3,-.05,0),mesh(rbox(.5,.75,.4,.08),dark,-2.1,.35,0));for(const s of[-1,1])g.add(mesh(new THREE.SphereGeometry(.24,20,14),b,-2,0,s*.75));return g}
