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
export function merged(list,mat,sh=true){if(list.some(g=>!g.index)&&list.some(g=>g.index))list=list.map(g=>g.index?g.toNonIndexed():g);const m=new THREE.Mesh(mergeGeometries(list),mat);m.castShadow=sh;m.receiveShadow=true;return m}
export function mesh(g,mat,x=0,y=0,z=0,sh=true){const m=new THREE.Mesh(g,mat);m.position.set(x,y,z);m.castShadow=sh;m.receiveShadow=true;return m}
export const rbox=(w,h,d,r=.05)=>new RoundedBoxGeometry(w,h,d,3,r);
export const cyl=(r1,r2,h,n=20)=>new THREE.CylinderGeometry(r1,r2,h,n);
export function brick(c1,c2,mortar,bump=false){return tex(1024,1024,(g,w,h)=>{const r=rnd(5);g.fillStyle=bump?'#000':mortar;g.fillRect(0,0,w,h);const rows=32,cols=16;for(let j=0;j<rows;j++)for(let i=-1;i<cols;i++){const k=r(),q=r(),head=j%6===5;const a=new THREE.Color(c1).lerp(new THREE.Color(c2),k);if(q>.93)a.multiplyScalar(.62);else if(q<.06)a.lerp(new THREE.Color('#d99a78'),.5);const n=head?2:1;for(let m=0;m<n;m++){g.fillStyle=bump?`rgb(${190+60*k},${190+60*k},${190+60*k})`:'#'+a.getHexString();g.fillRect((i+m/n+(j%2)/2)*w/cols+2,j*h/rows+2.5,w/cols/n-4,h/rows-5)}}},.25,.25)}
// breaks up flat colour: soft stains, streaks and speckle in the object's own space (no texture files)
export function grime(m,amt=.35,sc=.35,streak=0){m.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vGp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvGp=position;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vGp;float gh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float gn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(gh(i),gh(i+vec3(1,0,0)),f.x),mix(gh(i+vec3(0,1,0)),gh(i+vec3(1,1,0)),f.x),f.y),mix(mix(gh(i+vec3(0,0,1)),gh(i+vec3(1,0,1)),f.x),mix(gh(i+vec3(0,1,1)),gh(i+vec3(1,1,1)),f.x),f.y),f.z);}`)
  .replace('#include <color_fragment>',`#include <color_fragment>
{vec3 q=vGp*${sc.toFixed(3)};float a=gn(q)*.5+gn(q*2.7+5.)*.3+gn(q*7.3+9.)*.2;float st=gn(vec3(vGp.x*3.,vGp.y*.25,vGp.z*3.));a=mix(a,st,${(+streak).toFixed(2)});float fw=length(fwidth(vGp))*${sc.toFixed(3)}*7.;diffuseColor.rgb*=1.+${amt.toFixed(2)}*(a-.5)*2.*clamp(1.5-fw,.25,1.);}`)};m.customProgramCacheKey=()=>`g${amt},${sc},${streak}`;return m}
export function planks(c1,c2){return tex(512,512,(g,w,h)=>{const r=rnd(9);for(let j=0;j<8;j++){const a=new THREE.Color(c1).lerp(new THREE.Color(c2),r());g.fillStyle='#'+a.getHexString();g.fillRect(0,j*64,w,64);g.fillStyle='rgba(40,20,5,.55)';g.fillRect(0,j*64,w,3);for(let k=0;k<14;k++){g.fillStyle=`rgba(60,30,10,${.05+.1*r()})`;g.fillRect(r()*w,j*64+4+r()*56,60+r()*240,1.5)}}},.5,.5)}
const SK=['#e9b999','#d9a27f','#f0c6a8','#b9805c'];
export function sit(p,h=.5){const u=p.userData;u.hips.position.y=h+.09;for(const l of u.legs){l.a.rotation.x=-Math.PI/2+.06;l.f.rotation.x=Math.PI/2-.06}return p}
const _q=new THREE.Quaternion(),_m=new THREE.Matrix4();
export function reach(p,i,target,hint=null){ // target in world space
  p.updateWorldMatrix(true,true);const {a,f,s}=p.userData.arms[i];const par=a.parent;const T=par.worldToLocal(target.clone()).sub(a.position);const L1=.28,L2=.3;let d=clamp(T.length(),.06,L1+L2-.004);const dir=T.normalize();
  const h=(hint||V(s*.5,-1,-.35)).clone();h.sub(dir.clone().multiplyScalar(h.dot(dir))).normalize();const ca=(L1*L1+d*d-L2*L2)/(2*L1*d),sa=Math.sqrt(1-ca*ca);
  const el=dir.clone().multiplyScalar(ca*L1).add(h.clone().multiplyScalar(sa*L1));const wr=dir.clone().multiplyScalar(d);
  const y1=el.clone().normalize().negate();const x=new THREE.Vector3().crossVectors(el,wr).normalize();if(x.lengthSq()<.5)x.set(1,0,0);const z1=new THREE.Vector3().crossVectors(x,y1);_m.makeBasis(x,y1,z1);a.quaternion.setFromRotationMatrix(_m);
  const y2=wr.clone().sub(el).normalize().negate();const z2=new THREE.Vector3().crossVectors(x,y2);_m.makeBasis(x,y2,z2);f.quaternion.copy(_q.copy(a.quaternion).invert()).multiply(new THREE.Quaternion().setFromRotationMatrix(_m))}
export const skins=SK;
