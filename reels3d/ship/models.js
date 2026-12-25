// Models for "Why Is This Ship Falling Over?": the container ship (its shape comes from hull.js), the sea, a cut-open tank of water,
// two test floats and a child on a swing. Metres.
import * as THREE from 'three';
import {RGBELoader} from 'three/addons/loaders/RGBELoader.js';
import {V,clamp,ease,lerp,rnd,M,tex,box,merged,mesh,rbox,cyl,grime,reach} from '/lib/kit.js';
import {R,NOISE} from '/lib/stage.js';
import {person} from '/lib/body.js';
import {L,D,DR,XS,half,stem,at,kw,HW} from './hull.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos;
const TL=new THREE.TextureLoader(),load=async n=>{const t=await TL.loadAsync('assets/'+n);t.colorSpace=THREE.SRGBColorSpace;t.mapping=THREE.EquirectangularReflectionMapping;t.wrapS=THREE.RepeatWrapping;return t};
const pm=new THREE.PMREMGenerator(R);
export const stormSky=await load('mud_road_puresky.jpg'),daySky=await load('kloofendal_48d_partly_cloudy_puresky.jpg');
export const stormEnv=pm.fromEquirectangular(stormSky).texture,dayEnv=pm.fromEquirectangular(daySky).texture;
const hdr=await new RGBELoader().loadAsync('assets/studio_small_09_1k.hdr');hdr.mapping=THREE.EquirectangularReflectionMapping;export const studioEnv=pm.fromEquirectangular(hdr).texture;
export const GREEN='#2fd07a',ORANGE='#ff8a1f';
const cG=new THREE.Color(GREEN),cO=new THREE.Color(ORANGE);export const stateCol=f=>'#'+cO.clone().lerp(cG,ease(clamp((f-.3)/.4))).getHexString();
/* ---------- water: one long wave (phase ph, height H) with small chop on it ---------- */
const WAVE=`uniform float ph,H,kx,t,chop;float eta(vec2 p){return .5*H*cos(kx*p.x+ph)+chop*(.8*sin(.071*p.x+.052*p.y+t*1.7)+.6*sin(-.05*p.x+.09*p.y+t*1.3+1.)+.35*sin(.16*p.x+.11*p.y+t*2.6+2.)+.3*sin(.13*p.x-.19*p.y+t*2.9));}
vec2 dEta(vec2 p){float e=.6;return vec2(eta(p+vec2(e,0.))-eta(p-vec2(e,0.)),eta(p+vec2(0.,e))-eta(p-vec2(0.,e)))/(2.*e);}`;
export const waveU=(o={})=>({ph:{value:0},H:{value:HW},kx:{value:kw},t:{value:0},chop:{value:1},yaw:{value:0},wake:{value:0},...o});
const col=c=>({value:new THREE.Color(c)});
export function sea(u,o={}){const S=o.size||1300,n=o.n||300,g=new THREE.PlaneGeometry(2,2,n,o.nz||n).rotateX(-PI/2),p=g.attributes.position;const w=o.x||[-S,S],d=o.z||[-S,S],pw=o.pow||2;const f=(q,a)=>(a[0]+a[1])/2+Math.sign(q)*Math.abs(q)**pw*(a[1]-a[0])/2;for(let i=0;i<p.count;i++)p.setXYZ(i,f(p.getX(i),w),0,f(p.getZ(i),d));
 const m=new THREE.ShaderMaterial({transparent:(o.op??1)<1,depthWrite:(o.op??1)>=1,side:THREE.DoubleSide,uniforms:{...u,deep:col(o.deep||'#123c4c'),mid:col(o.mid||'#2c7a86'),skyC:col(o.sky||'#c3cbd2'),fogC:col(o.fog||'#8d949b'),fogR:{value:new THREE.Vector2(...(o.fogR||[480,1250]))},op:{value:o.op??1},foam:{value:o.foam??1},rough:{value:o.rough??1}},
 vertexShader:`${WAVE}varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);w.y+=eta(w.xz);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
 fragmentShader:`${WAVE}varying vec3 vW;uniform vec3 deep,mid,skyC,fogC;uniform vec2 fogR;uniform float op,foam,rough,yaw,wake;${NOISE}
void main(){vec2 d=dEta(vW.xz);float D=length(cameraPosition-vW),fd=1./(1.+D*.004);vec3 q=vec3(vW.x*.11+t*.9,vW.z*.11,t*.35);float e=.2,a=fb(q);vec2 g=vec2(fb(q+vec3(e,0,0))-a,fb(q+vec3(0,e,0))-a)/e;vec3 q2=q*4.3;float a2=gn(q2);vec2 g2=vec2(gn(q2+vec3(e,0,0))-a2,gn(q2+vec3(0,e,0))-a2)/e;vec3 N=normalize(vec3(-d.x-(g.x*.42+g2.x*.13)*rough*fd,1.,-d.y-(g.y*.42+g2.y*.13)*rough*fd));vec3 E=normalize(cameraPosition-vW);if(dot(N,E)<0.)N=normalize(N-1.02*dot(N,E)*E);vec3 Ld=normalize(vec3(.35,.7,.55));
float dif=max(dot(N,Ld),0.),f=pow(1.-max(dot(N,E),0.),4.),s=pow(max(dot(N,normalize(Ld+E)),0.),60.);float hgt=vW.y/max(H*.5,2.);vec3 c=mix(deep,mid,clamp(.18+.5*dif+.22*hgt,0.,1.));c=mix(c,skyC*(.72+.4*N.y),clamp(f*.75+.05,0.,.8));c+=vec3(1.)*s*.35;
float w=fb(vec3(vW.x*.05+t*.35,vW.z*.02,t*.1))*.55+fb(vec3(vW.x*.23+t*.6,vW.z*.16,t*.3))*.33+fb(vec3(vW.x*.85+t*.8,vW.z*.7,t*.5))*.12;{vec2 r=vec2(cos(yaw)*vW.x-sin(yaw)*vW.z,sin(yaw)*vW.x+cos(yaw)*vW.z);float hz=19.5*(1.-pow(clamp(abs(r.x+4.)/134.,0.,1.),3.));float b=max(abs(r.y)-hz,0.);float al=smoothstep(-150.,-120.,r.x)*smoothstep(150.,128.,r.x);w+=wake*(.34*exp(-b/6.)*al+.3*(1.-al)*step(r.x,0.)*exp(-b/16.)*exp(-max(0.,-r.x-131.)/170.));}
float fo=smoothstep(.6-.13*foam*clamp(hgt,-.6,1.),.74,w+.06*foam)*foam;c=mix(c,vec3(.9,.95,.98)*(.62+.45*dif),clamp(fo*.85,0.,1.)*fd);
c=mix(c,fogC,smoothstep(fogR.x,fogR.y,D));gl_FragColor=vec4(c,mix(op,1.,clamp(fo*.6+f*.4,0.,1.)));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});const o2=new THREE.Mesh(g,m);o2.frustumCulled=false;o2.renderOrder=o.order??2;return o2}
// the cut side of the tank of water
export function face(u,a,b,depth,o={}){const n=160,P=[],I=[],Y=[];for(let i=0;i<=n;i++)for(const k of[0,1]){P.push(lerp(a[0],b[0],i/n),0,lerp(a[1],b[1],i/n));Y.push(k)}for(let i=0;i<n;i++)I.push(2*i,2*i+2,2*i+1,2*i+1,2*i+2,2*i+3);const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('k',new THREE.Float32BufferAttribute(Y,1));g.setIndex(I);
 const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,uniforms:{...u,dep:{value:depth},c1:col(o.c1||'#6fd3f2'),c2:col(o.c2||'#0f5d94'),op:{value:o.op??.4}},vertexShader:`${WAVE}uniform float dep;attribute float k;varying float vk,vd;void main(){vec4 w=modelMatrix*vec4(position,1.);float e=eta(w.xz);w.y=mix(-dep,e,k);vd=(e-w.y);vk=k;gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`uniform vec3 c1,c2;uniform float op,dep;varying float vk,vd;void main(){float l=1.-smoothstep(0.,1.1,vd);gl_FragColor=vec4(mix(mix(c1,c2,clamp(vd/dep*1.1,0.,1.)),vec3(.92,.99,1.),l*.85),mix(op,.95,l));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});const o2=new THREE.Mesh(g,m);o2.frustumCulled=false;o2.renderOrder=o.order??6;return o2}
/* ---------- the ship ---------- */
const CC=['#c8372d','#c8372d','#1f6fb8','#1f6fb8','#e07b28','#2b8f86','#e9e4d8','#8d959c','#d9a62b','#7d2f3a','#2f4f7a','#3f9a57'];
const corr=tex(256,64,(g,w,h)=>{g.fillStyle='#fff';g.fillRect(0,0,w,h);for(let i=0;i<32;i++){g.fillStyle=i%2?'rgba(0,0,0,.2)':'rgba(255,255,255,.1)';g.fillRect(i*8,4,4,h-8)}g.fillStyle='rgba(0,0,0,.42)';g.fillRect(0,0,w,3);g.fillRect(0,h-3,w,3);g.fillRect(0,0,4,h);g.fillRect(w-4,0,4,h)});
const contG=new THREE.BoxGeometry(12.1,2.5,2.36),contM=()=>new THREE.MeshStandardMaterial({map:corr,roughness:.62,metalness:.1});
export const BOX=[];{const r=rnd(77);const bays=[-122,-108,-94];for(let i=0;i<12;i++)bays.push(-59+i*14.1);bays.forEach((x,b)=>{const w=Math.min(half(x-6,24),half(x+6,24)),n=Math.floor(2*w/2.5),T=b<3?5:x>88?4:x>70?5:6;for(let i=0;i<n;i++)for(let k=0;k<T;k++){if(k===T-1&&r()<.12)continue;BOX.push({x,z:(i-(n-1)/2)*2.5,y:D+1.6+1.27+k*2.56,c:CC[Math.floor(r()*CC.length)],b,i,k,n,T})}})}
const _o=new THREE.Object3D();
function hullGeo(){const nx=130,ys=[0,.4,1,1.8,3,4.5,6,7,8,9,10,11,12,13,14.5,16,18,20,22,24.45,26],P=[],I=[];const ny=ys.length;for(const s of[1,-1])for(let j=0;j<ny;j++){const y=ys[j],xe=stem(y);for(let i=0;i<=nx;i++){const u=i/nx,x=lerp(XS,xe,1-(1-u)**1.15);let w=half(x,Math.min(y,24.45));if(y>24.5&&x<70)P.push(x,24.45,s*w);else P.push(x,y,s*w)}}
 const id=(s,j,i)=>s*ny*(nx+1)+j*(nx+1)+i;for(const s of[0,1])for(let j=0;j<ny-1;j++)for(let i=0;i<nx;i++){const a=id(s,j,i),b=id(s,j,i+1),c=id(s,j+1,i),d=id(s,j+1,i+1);s?I.push(a,c,b,b,c,d):I.push(a,b,c,b,d,c)}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();return g}
const outline=(x,y1=D,s=.5)=>{const P=[];for(let y=0;y<=y1+.01;y+=s)P.push([half(x,y),Math.min(y,y1)]);return P};
const secShape=(x)=>{const o=outline(x),sh=new THREE.Shape();o.forEach(([w,y],i)=>i?sh.lineTo(w,y):sh.moveTo(w,y));[...o].reverse().forEach(([w,y])=>sh.lineTo(-w,y));sh.closePath();return sh};
export function ship(u,env=null){const top=new THREE.Group(),pit=new THREE.Group(),rol=new THREE.Group(),g=new THREE.Group();top.add(pit);pit.add(rol);rol.position.y=14-DR;rol.add(g);g.position.y=-14;
 const glow={gl:{value:0},gc:col(ORANGE),band:{value:1}};
 const hm=new THREE.MeshStandardMaterial({color:'#fff',roughness:.55,metalness:.15,side:THREE.DoubleSide});hm.onBeforeCompile=s=>{Object.assign(s.uniforms,u,glow);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vO,vWo;').replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;vWo=(modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vO,vWo;uniform float gl,band;uniform vec3 gc;${WAVE}${NOISE}`).replace('#include <color_fragment>',`#include <color_fragment>
{float y=vO.y;vec3 c=y<12.6?vec3(.52,.07,.055):y<13.3?vec3(.85):vec3(.028,.115,.25);float n=fb(vO*.12)*.5+gn(vec3(vO.x*.7,vO.y*.07,vO.z*.7))*.5;c*=.8+.42*n;c*=1.-.22*smoothstep(.47,.5,abs(fract(vO.x/12.)-.5))-.14*smoothstep(.46,.5,abs(fract(vO.y/3.1)-.5));diffuseColor.rgb=c;}`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
{float h=vWo.y-eta(vWo.xz);float b=1.-smoothstep(.55,1.1,abs(h));float un=smoothstep(.4,-.4,h);diffuseColor.rgb=mix(diffuseColor.rgb,gc,gl*un*.85);totalEmissiveRadiance+=gc*gl*(b*band*1.1+un*.5);}`)};
 const hull=mesh(hullGeo(),hm);g.add(hull);
 const tr=mesh(new THREE.ShapeGeometry(secShape(XS)).rotateY(-PI/2),hm,XS,0,0);g.add(tr);
 const dk=new THREE.Shape();{const xs=[];for(let i=0;i<=80;i++)xs.push(lerp(XS,stem(D),i/80));xs.forEach((x,i)=>i?dk.lineTo(x,half(x,D)):dk.moveTo(x,half(x,D)));xs.reverse().forEach(x=>dk.lineTo(x,-half(x,D)));dk.closePath()}g.add(mesh(new THREE.ShapeGeometry(dk).rotateX(-PI/2),M('#6d3a33',{roughness:.9,side:THREE.DoubleSide}),0,D+.02,0));
 const bulb=new THREE.SphereGeometry(1,28,20);bulb.scale(11,5,3.4);bulb.translate(126,5.6,0);g.add(mesh(bulb,hm));
 const st=[];const H=[];for(const x of[...new Set(BOX.map(b=>b.x))]){const w=Math.min(half(x-6,24),half(x+6,24));H.push(box(12.6,1.5,2*w-1,x,D+.8,0));st.push(box(.5,9,2*w,x-7.05,D+4.5,0))}g.add(merged(H,M('#5b6670',{roughness:.7})));g.add(merged(st,M('#aab3b8',{roughness:.6})));
 const wht=grime(M('#eef0ee',{roughness:.5}),.12,.2,.4),W2=[];W2.push(box(11,33,30,-77,D+16.5,0),box(11.5,3.4,40,-77,D+34,0),box(7,2,22,-78,D+36.6,0));g.add(merged(W2,wht));const wn=[];for(let k=0;k<8;k++)for(let i=0;i<9;i++)wn.push(box(.2,1.1,1.5,-71.4,D+4+k*3.5,(i-4)*3));wn.push(box(.2,1.5,37,-71.2,D+34.4,0),box(9,1.4,.2,-77,D+34.4,20.1),box(9,1.4,.2,-77,D+34.4,-20.1));g.add(merged(wn,new THREE.MeshStandardMaterial({color:'#1b2833',roughness:.15,metalness:.6}),false));
 g.add(mesh(rbox(8,16,9,.8),M('#1f5f8f',{roughness:.5}),-88,D+26,0),mesh(box(8.1,3,9.1),M('#f0c33a'),-88,D+29,0),mesh(cyl(.35,.5,14),wht,-77,D+44,0),mesh(cyl(.5,.8,20),wht,120,D+10,0),mesh(box(.5,.5,7),wht,120,D+17,0));
 const pr=[];for(let i=0;i<5;i++){const b=new THREE.SphereGeometry(1,12,8);b.scale(.35,2.1,1);b.rotateY(.5);b.translate(0,2.3,0);b.rotateX(i/5*2*PI);b.translate(-124,5,0);pr.push(b)}pr.push(cyl(.8,.8,8).rotateZ(PI/2).translate(-120,5,0));g.add(merged(pr,new THREE.MeshStandardMaterial({color:'#c98f3a',metalness:.7,roughness:.35})));g.add(mesh(box(5,9.5,.9),M('#7d1712'),-129,5.4,0));
 const cm=new THREE.InstancedMesh(contG,contM(),BOX.length);const cc=new THREE.Color();BOX.forEach((b,i)=>{_o.position.set(b.x,b.y,b.z);_o.rotation.set(0,0,0);_o.scale.setScalar(1);_o.updateMatrix();cm.setMatrixAt(i,_o.matrix);cm.setColorAt(i,cc.set(b.c))});cm.castShadow=cm.receiveShadow=true;cm.frustumCulled=false;g.add(cm);
 top.userData={pit,rol,g,hull,hm,glow,cm};return top}
// put the ship on the wave with phase ph, rolled by roll (radians)
export function pose(s,ph,roll=0,o={}){const k=o.amp??1,q=s.userData;s.position.y=at(ph,'h')*k+(o.y||0);s.rotation.y=o.yaw||0;q.pit.rotation.z=at(ph,'p')*k;q.rol.rotation.x=roll;s.updateMatrixWorld(true)}
export const setBox=(s,i,on)=>{const b=BOX[i];_o.position.set(b.x,b.y,b.z);_o.rotation.set(0,0,0);_o.scale.setScalar(on?1:1e-4);_o.updateMatrix();s.userData.cm.setMatrixAt(i,_o.matrix);s.userData.cm.instanceMatrix.needsUpdate=true};
export function fallers(n){const m=new THREE.InstancedMesh(contG,contM(),n);m.frustumCulled=false;m.castShadow=true;return m}
/* ---------- slices of the hull, to look at from the front ---------- */
const hatch=(a,b)=>tex(128,128,g=>{g.fillStyle=a;g.fillRect(0,0,128,128);g.strokeStyle=b;g.lineWidth=15;for(let i=-128;i<256;i+=64){g.beginPath();g.moveTo(i-10,138);g.lineTo(i+138,-10);g.stroke()}},.16,.16);
const hF=hatch('#f0d9a4','#dcb668');
export function slice(x,d=9){const g=new THREE.Group(),e=new THREE.ExtrudeGeometry(secShape(x),{depth:d,bevelEnabled:false});const side=new THREE.MeshStandardMaterial({color:'#fff',roughness:.5});side.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying float vY;').replace('#include <begin_vertex>','#include <begin_vertex>\nvY=position.y;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vY;').replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb=vY<12.6?vec3(.6,.08,.06):vY<13.3?vec3(.9):vec3(.035,.15,.32);')};side.customProgramCacheKey=()=>'slice';
 e.translate(0,0,-d);const m=new THREE.Mesh(e,[new THREE.MeshStandardMaterial({map:hF,roughness:.8,envMapIntensity:.4}),side]);m.castShadow=m.receiveShadow=true;g.add(m);const P=[...outline(x).map(([w,y])=>V(w,y,.1))],Q=P.map(p=>V(-p.x,p.y,.1)).reverse();const ln=new THREE.CatmullRomCurve3([...Q,...P],false,'catmullrom',.1);g.add(mesh(new THREE.TubeGeometry(ln,220,.28,8),new THREE.MeshStandardMaterial({color:'#17212b',roughness:.5})));return g}
/* ---------- floats ---------- */
export function floatBox(w,c){const g=new THREE.Group();g.add(mesh(rbox(w,16,16,.7),grime(M(c,{roughness:.5}),.1,.2),0,0,0));const q=[],r=rnd(Math.round(w));g.add(mesh(box(w+.4,1,16.4),M('#f4f1e8'),0,1.2,0));const m=Math.max(2,Math.floor(w/5));const cs=['#c8372d','#1f6fb8','#e9e4d8','#e07b28'];for(let i=0;i<m;i++)for(let k=0;k<2;k++){const b=mesh(new THREE.BoxGeometry(4.7,4.2,12),new THREE.MeshStandardMaterial({color:cs[(i+k)%4],map:corr,roughness:.6}),(i-(m-1)/2)*4.85,10.2+k*4.3,0);g.add(b)}return g}
/* ---------- swing ---------- */
export const PIV=2.85;
export function swing(){const s=new THREE.Scene();s.background=daySky;s.backgroundRotation=new THREE.Euler(0,.9,0);s.environment=dayEnv;s.environmentIntensity=.8;s.fog=new THREE.Fog('#cfe2ee',40,160);const d=new THREE.DirectionalLight('#fff0d2',2.6);d.position.set(5,9,7);d.castShadow=true;d.shadow.mapSize.set(2048,2048);const c=d.shadow.camera;c.left=-6;c.right=6;c.bottom=-5;c.top=6;d.shadow.normalBias=.02;s.add(d);s.add(new THREE.HemisphereLight('#cfe6ff','#7a9a58',.6));
 const gt=tex(512,512,g=>{const r=rnd(3);g.fillStyle='#6fa544';g.fillRect(0,0,512,512);for(let i=0;i<9000;i++){g.strokeStyle=['rgba(60,110,40,.5)','rgba(150,200,90,.45)','rgba(90,140,50,.5)'][i%3];const x=r()*512,y=r()*512;g.beginPath();g.moveTo(x,y);g.lineTo(x+(r()-.5)*6,y-4-r()*7);g.stroke()}},60,60);s.add(mesh(new THREE.CircleGeometry(150,48).rotateX(-PI/2),M('#fff',{map:gt,roughness:1}),0,0,0,false));s.add(mesh(cyl(1.9,1.9,.02,40),M('#c79f6a',{roughness:1}),0,.01,0,false));
 const r=rnd(12);for(let i=0;i<26;i++){const a=-PI*(.02+.96*i/25),q=22+r()*16,h=3+r()*3;const x=cos(a)*q*1.2,z=sin(a)*q;s.add(mesh(cyl(.25,.35,h),M('#6b4a32'),x,h/2,z));const f=new THREE.SphereGeometry(2.6+r()*1.6,26,18),p=f.attributes.position;for(let k=0;k<p.count;k++){const n=1+.16*sin(p.getX(k)*2.1+i)*cos(p.getY(k)*2.7)*sin(p.getZ(k)*2.4+1);p.setXYZ(k,p.getX(k)*n,p.getY(k)*n,p.getZ(k)*n)}f.computeVertexNormals();s.add(mesh(f,M(['#4f8a3c','#5d9a45','#427a38'][i%3],{roughness:1}),x,h+1.4,z))}
 // it hangs from the branch of a big tree behind the child, so nothing stands in front
 const bk=grime(M('#6b4a32',{roughness:1}),.35,3,.6),tr=[cyl(.27,.42,4.4,18).translate(0,2.1,-2.7),cyl(.13,.24,3.6,14).rotateX(PI/2).translate(0,PIV+.13,-1.1)];s.add(merged(tr,bk));for(const[x,y,z,q]of[[0,4.9,-2.9,1.7],[-1.7,4.6,-3.1,1.3],[1.7,4.7,-3,1.4],[.5,4.35,-.9,.95],[-.8,4.3,-1.4,.9]]){const f=new THREE.SphereGeometry(q,30,22),p=f.attributes.position;for(let k=0;k<p.count;k++){const n=1+.13*sin(p.getX(k)*4.1+x)*cos(p.getY(k)*4.7)*sin(p.getZ(k)*4.4+1);p.setXYZ(k,p.getX(k)*n,p.getY(k)*n,p.getZ(k)*n)}f.computeVertexNormals();s.add(mesh(f,M('#4f8f3a',{roughness:1}),x,y,z))}for(const z of[-.3,.3])s.add(mesh(new THREE.TorusGeometry(.17,.028,8,20),M('#e9ddc0'),0,PIV+.13,z));
 const sw=new THREE.Group();sw.position.y=PIV;s.add(sw);const LR=2.2;for(const z of[-.3,.3])sw.add(mesh(cyl(.014,.014,LR),M('#e9ddc0'),0,-LR/2,z));sw.add(mesh(rbox(.3,.05,.72,.02),M('#2f7fc4',{roughness:.5}),0,-LR,0));
 const kid=person({lod:0,shirt:'#ffc83a',pants:'#2f5f9a',hair:'#3a2618',rolled:true,grip:true});const kg=new THREE.Group();kg.add(kid);kg.scale.setScalar(.84);kg.rotation.y=PI/2;kg.position.y=-LR+.03;sw.add(kg);kid.userData.head.scale.setScalar(1.35);s.userData={sw,kid,kg,LR};return s}
// c: 0 standing, 1 crouched
export function kidPose(s,th,c){const{sw,kid,LR}=s.userData,u=kid.userData;sw.rotation.z=th;const a=1.25*c,k=2.15*c;for(const l of u.legs){l.a.rotation.x=-a;l.f.rotation.x=k}const an=a-k; // shin angle from vertical
 const y=.43*cos(a)+.43*cos(an)+.11,z=-(.43*sin(a)+.43*sin(an));u.hips.position.set(0,y,-(.43*sin(a)-.43*sin(k-a)));u.spine.rotation.x=.35*c;u.head.rotation.x=-.3*c;s.updateMatrixWorld(true);for(const i of[0,1]){const w=V(.0,-LR+lerp(1.02,.72,c),i?-.3:.3);sw.localToWorld(w);reach(kid,i,w)}}
