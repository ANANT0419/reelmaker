// Reusable kit: materials, sized boxes with real-world UVs, simple articulated people with 2-bone arm IK.
import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export const V=(x,y,z)=>new THREE.Vector3(x,y,z);
export const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
export const ease=x=>{x=clamp(x);return x*x*(3-2*x)};
export const lerp=(a,b,t)=>a+(b-a)*t;
export const seg=(t,a,b)=>ease((t-a)/(b-a));
export function rnd(seed){let s=seed;return()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296}}
export const M=(color,o={})=>new THREE.MeshStandardMaterial({color,roughness:.8,metalness:0,...o});
export function tex(w,h,draw,rx=1,ry=1){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=8;return t}
export function box(w,h,d,x=0,y=0,z=0){const g=new THREE.BoxGeometry(w,h,d);const p=g.attributes.position,n=g.attributes.normal,u=g.attributes.uv;
  for(let i=0;i<p.count;i++){const X=p.getX(i)+x,Y=p.getY(i)+y,Z=p.getZ(i)+z;if(Math.abs(n.getX(i))>.5)u.setXY(i,Z,Y);else if(Math.abs(n.getY(i))>.5)u.setXY(i,X,Z);else u.setXY(i,X,Y)}
  g.translate(x,y,z);return g}
export function merged(list,mat,sh=true){const m=new THREE.Mesh(mergeGeometries(list),mat);m.castShadow=sh;m.receiveShadow=true;return m}
export function mesh(g,mat,x=0,y=0,z=0,sh=true){const m=new THREE.Mesh(g,mat);m.position.set(x,y,z);m.castShadow=sh;m.receiveShadow=true;return m}
export const rbox=(w,h,d,r=.05)=>new RoundedBoxGeometry(w,h,d,3,r);
export const cyl=(r1,r2,h,n=20)=>new THREE.CylinderGeometry(r1,r2,h,n);
export function brick(c1,c2,mortar){return tex(512,512,(g,w,h)=>{const r=rnd(5);g.fillStyle=mortar;g.fillRect(0,0,w,h);const rows=16,cols=8;for(let j=0;j<rows;j++)for(let i=-1;i<cols;i++){const k=r();const a=new THREE.Color(c1).lerp(new THREE.Color(c2),k);g.fillStyle='#'+a.getHexString();g.fillRect((i+(j%2)/2)*w/cols+2,j*h/rows+2,w/cols-4,h/rows-4)}},.5,.5)}
export function planks(c1,c2){return tex(512,512,(g,w,h)=>{const r=rnd(9);for(let j=0;j<8;j++){const a=new THREE.Color(c1).lerp(new THREE.Color(c2),r());g.fillStyle='#'+a.getHexString();g.fillRect(0,j*64,w,64);g.fillStyle='rgba(40,20,5,.55)';g.fillRect(0,j*64,w,3);for(let k=0;k<14;k++){g.fillStyle=`rgba(60,30,10,${.05+.1*r()})`;g.fillRect(r()*w,j*64+4+r()*56,60+r()*240,1.5)}}},.5,.5)}
const SK=['#e9b999','#d9a27f','#f0c6a8','#b9805c'];
export function person(o={}){
  const {shirt='#f3efe6',pants='#3b4252',hair='#3a2618',skin=SK[0],hat=null,vest=null,woman=false,skirt=null,tie=null,cig=0}=o;
  const g=new THREE.Group();const S=M(shirt),P=M(pants),K=M(skin,{roughness:.65}),H=M(hair,{roughness:.6}),B=M('#22201f',{roughness:.45});
  const cap=(r,l,m)=>mesh(new THREE.CapsuleGeometry(r,l,6,14),m);
  const hips=new THREE.Group();hips.position.y=.95;g.add(hips);
  const pel=mesh(new THREE.SphereGeometry(.17,18,14),skirt?M(skirt):P);pel.scale.set(1.05,.8,.8);hips.add(pel);
  const spine=new THREE.Group();hips.add(spine);
  const prof=woman?[[.0,-.02],[.145,0],[.135,.14],[.165,.32],[.17,.42],[.12,.52],[.05,.56]]:[[0,-.03],[.16,0],[.165,.15],[.195,.33],[.2,.43],[.14,.54],[.055,.58]];
  const lat=(k,m)=>{const q=mesh(new THREE.LatheGeometry(new THREE.SplineCurve(prof.map(p=>new THREE.Vector2(p[0]*k,p[1]))).getPoints(24),24),m);q.scale.z=.68;return q};
  spine.add(lat(1,S));if(vest){const v=mesh(new THREE.LatheGeometry(new THREE.SplineCurve(prof.slice(1,5).map(p=>new THREE.Vector2(p[0]*1.07,p[1]))).getPoints(18),24,.35,Math.PI*2-.7),M(vest,{side:THREE.DoubleSide}));v.scale.z=.72;spine.add(v)}
  if(tie){const q=mesh(rbox(.055,.3,.02,.008),M(tie),0,.37,.135);q.rotation.x=-.12;spine.add(q)}
  if(!woman){const c=mesh(new THREE.TorusGeometry(.062,.018,8,18),S,0,.575,0);c.rotation.x=Math.PI/2;spine.add(c)}
  const neck=mesh(cyl(.05,.056,.12),K,0,.6,0);spine.add(neck);
  const head=new THREE.Group();head.position.y=.66;spine.add(head);
  const sk=mesh(new THREE.SphereGeometry(.112,28,22),K,0,.1,0);sk.scale.set(.88,1.13,.98);head.add(sk);
  const jaw=mesh(new THREE.SphereGeometry(.078,20,16),K,0,.035,.02);jaw.scale.set(.92,.8,1);head.add(jaw);
  const nose=mesh(new THREE.SphereGeometry(.018,12,10),K,0,.09,.112);nose.scale.set(.8,1.3,1.1);head.add(nose);
  for(const s of[-1,1]){const e=mesh(new THREE.SphereGeometry(.0175,14,12),M('#ffffff',{roughness:.3}),s*.038,.115,.093);e.scale.z=.55;head.add(e);const p=mesh(new THREE.SphereGeometry(.0095,10,10),M('#2a1a10',{roughness:.2}),s*.038,.115,.1025);p.scale.z=.5;head.add(p);
    const b=mesh(rbox(.036,.008,.01,.003),H,s*.039,.146,.101);b.rotation.z=-s*.12;head.add(b);const ear=mesh(new THREE.SphereGeometry(.024,10,10),K,s*.1,.1,0);ear.scale.set(.45,1.1,.8);head.add(ear)}
  const mo=mesh(rbox(.042,.009,.01,.004),M(woman?'#b5333a':'#a5604f'),0,.043,.0965);head.add(mo);
  const hr=mesh(new THREE.SphereGeometry(.122,26,18,0,Math.PI*2,0,Math.PI*.56),H,0,.115,-.012);hr.scale.set(.92,1.08,1);hr.rotation.x=-.34;head.add(hr);
  if(woman){for(const s of[-1,1]){const c=mesh(new THREE.SphereGeometry(.052,14,12),H,s*.085,.045,-.03);c.scale.set(.75,1.15,1.1);head.add(c)}const c=mesh(new THREE.SphereGeometry(.09,16,14),H,0,.06,-.06);head.add(c)}
  if(hat){const hm=M(hat);const c=mesh(new THREE.SphereGeometry(.135,22,12,0,Math.PI*2,0,Math.PI/2),hm,0,.165,-.01);c.scale.set(1,.55,1.08);head.add(c);const br=mesh(cyl(.09,.1,.014,20),hm,0,.17,.1);br.scale.z=.8;head.add(br)}
  const arms=[];for(const s of[-1,1]){const a=new THREE.Group();a.position.set(s*(woman?.175:.205),.455,0);spine.add(a);a.add(mesh(new THREE.SphereGeometry(.062,14,12),S));const u=cap(.05,.2,S);u.position.y=-.14;a.add(u);
    const f=new THREE.Group();f.position.y=-.28;a.add(f);f.add(mesh(new THREE.SphereGeometry(.047,12,10),S));const l=cap(.041,.17,o.rolled?K:S);l.position.y=-.12;f.add(l);const h=mesh(new THREE.SphereGeometry(.043,14,12),K,0,-.27,0);h.scale.set(.8,1.2,1);f.add(h);arms.push({a,f,s})}
  const legs=[];for(const s of[-1,1]){const a=new THREE.Group();a.position.set(s*.09,-.02,0);hips.add(a);const u=cap(.072,.3,skirt?M(skirt):P);u.position.y=-.2;a.add(u);const f=new THREE.Group();f.position.y=-.43;a.add(f);f.add(mesh(new THREE.SphereGeometry(.063,14,12),skirt?K:P));const l=cap(.056,.3,skirt?K:P);l.position.y=-.2;f.add(l);const sh=mesh(rbox(.095,.08,.25,.035),B,0,-.455,.05);f.add(sh);legs.push({a,f})}
  g.userData={hips,spine,head,arms,legs};return g}
export function sit(p,h=.5){const u=p.userData;u.hips.position.y=h+.09;for(const l of u.legs){l.a.rotation.x=-Math.PI/2+.06;l.f.rotation.x=Math.PI/2-.06}return p}
const _q=new THREE.Quaternion(),_m=new THREE.Matrix4();
export function reach(p,i,target,hint=null){ // target in world space
  p.updateWorldMatrix(true,true);const {a,f,s}=p.userData.arms[i];const par=a.parent;const T=par.worldToLocal(target.clone()).sub(a.position);const L1=.28,L2=.27;let d=clamp(T.length(),.06,L1+L2-.004);const dir=T.normalize();
  const h=(hint||V(s*.5,-1,-.35)).clone();h.sub(dir.clone().multiplyScalar(h.dot(dir))).normalize();const ca=(L1*L1+d*d-L2*L2)/(2*L1*d),sa=Math.sqrt(1-ca*ca);
  const el=dir.clone().multiplyScalar(ca*L1).add(h.clone().multiplyScalar(sa*L1));const wr=dir.clone().multiplyScalar(d);
  const y1=el.clone().normalize().negate();const x=new THREE.Vector3().crossVectors(el,wr).normalize();if(x.lengthSq()<.5)x.set(1,0,0);const z1=new THREE.Vector3().crossVectors(x,y1);_m.makeBasis(x,y1,z1);a.quaternion.setFromRotationMatrix(_m);
  const y2=wr.clone().sub(el).normalize().negate();const z2=new THREE.Vector3().crossVectors(x,y2);_m.makeBasis(x,y2,z2);f.quaternion.copy(_q.copy(a.quaternion).invert()).multiply(new THREE.Quaternion().setFromRotationMatrix(_m))}
export const skins=SK;
