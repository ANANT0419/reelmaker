// The people, and how they stand, hang and walk. Every pose is worked out from the figure's own limb lengths (dim), so feet stay
// planted and knees never cross, whatever the character's proportions. Swap the character here only.
import * as THREE from 'three';
import {V,clamp,ease,lerp,mesh,cyl} from '/lib/kit.js';
import {wonder} from './cast.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos,G=()=>new THREE.Group();
export const CLOCK={t:0};
const make=(o,k)=>{const p=wonder(o);p.scale.setScalar(k);const D0=p.userData.dim;p.userData.dim={hip:D0.HY,drop:-D0.hd,th:D0.T1,sh:D0.T2+D0.foot,ua:D0.A1,fa:D0.A2+.055,k,waist:[.116,.102],wy:.105};const d=p.userData.dim,h=G(),or=new THREE.MeshStandardMaterial({color:'#12a594',roughness:.55});const b=mesh(new THREE.TorusGeometry(1,.10,10,44).rotateX(PI/2),or);b.scale.set(d.waist[0],.13,d.waist[1]);h.add(b);const ring=mesh(new THREE.TorusGeometry(.026,.007,8,20),new THREE.MeshStandardMaterial({color:'#e8eef2',metalness:.9,roughness:.2}),0,.02,-d.waist[1]-.03);h.add(ring);h.position.y=d.wy;p.userData.spine.add(h);h.visible=!!o.belt;p.userData.belt=h;p.userData.hasBelt=!!o.belt;p.visible=false;return p};
export const you=make({belt:true},1.34);
export const man=make({coat:'#3f9a78',lining:'#f3e6cc',ink:'#6b3f2a',skin:'#c98f63',iris:'#7a9a4a'},1.38);
export const sci=make({coat:'#f7f4ec',lining:'#d9c9a8',ink:'#8d95a3',skin:'#f3cfae',iris:'#4f86b8'},1.42);
// faces. The curl is a "?" at rest and a "!" when frightened
const FACE={happy:{smile:.8,lid:.14},joy:{smile:1,open:.55,wide:1.1,lid:.10,up:.35},cross:{smile:-.45,lid:.36,up:-.35,tilt:-.75},flat:{smile:-.12,lid:.34,up:0},think:{smile:.35,up:.5,gx:.5,gy:.6,lid:.1},worry:{smile:-.5,up:.7,tilt:.9,big:1.06,lid:.02,droop:.25},wow:{smile:-.3,open:.8,wide:.6,big:1.18,lid:0,up:1,tilt:.9,fright:1}};const ZERO={smile:0,open:0,wide:1,big:1,lid:.14,gx:0,gy:0,up:0,tilt:0,fright:0,droop:0};
export const mood=(p,m,k=1,from='happy',x={})=>{const a={...ZERO,...FACE[from]},b={...ZERO,...FACE[m]},o={};for(const q in ZERO)o[q]=lerp(a[q],b[q],clamp(k));const t=CLOCK.t+(p===man?1.3:p===sci?2.1:0);const c=(t*.31)%1;o.blink=Math.max(0,1-Math.abs(c-.5)*.31**-1/.085)*(o.fright>.4?0:1);o.bend=.10*sin(t*2.1)+(x.bend||0);o.back=.08*sin(t*1.7+1)+(x.back||0);p.userData.expr({...o,...x})};
// foot target (z forward, y down from the hip joint) to thigh and knee angles
function leg(d,z,y){const L=Math.min(Math.hypot(z,y),d.th+d.sh-.002),ph=Math.atan2(z,-y),A=Math.acos(clamp((d.th*d.th+L*L-d.sh*d.sh)/(2*d.th*L),-1,1)),K=PI-Math.acos(clamp((d.th*d.th+d.sh*d.sh-L*L)/(2*d.th*d.sh),-1,1));return[-(ph+A),K]}
const Q=(ry=0,rx=0,rz=0)=>new THREE.Quaternion().setFromEuler(new THREE.Euler(rx,ry,rz,'YXZ'));
/* o: A/B arms [forward, out, elbow]; l/r legs as angles [thigh, knee], or F: feet [[z,y up],[z,y up]] as shares of leg length;
   h: standing height share (1 straight); ln lean, sd side, tw twist, nd nod, tn turn, tl tilt */
export function pose(p,pos,o={}){p.visible=true;const u=p.userData,d=u.dim,LL=d.th+d.sh;p.position.copy(pos);p.quaternion.copy(o.q||Q(o.ry,o.rx,o.rz));u.belt.visible=o.belt??u.hasBelt;mood(p,'happy');let hy=d.hip+(o.dy||0);const h=o.h??.985;
 if(o.F||!o.l){const F=o.F||[[.0,0],[.0,0]];hy=LL*h+d.drop;u.legs.forEach((l,i)=>{const[a,k]=leg(d,F[i][0]*LL-(o.hz||0)*LL,-(LL*h)+F[i][1]*LL);l.a.rotation.set(a-(o.hr||0),0,(i?1:-1)*(o.w??.05));l.f.rotation.set(k,0,0)})}
 else[o.l,o.r].forEach((q,i)=>{const l=u.legs[i];l.a.rotation.set(q[0],0,(i?1:-1)*(o.w??.05));l.f.rotation.set(q[1],0,0)});
 u.hips.position.set(0,hy,(o.hz||0)*LL);u.hips.rotation.set(o.hr||0,o.hy||0,0);u.spine.rotation.set(o.ln||0,o.tw||0,o.sd||0);u.head.rotation.set(o.nd||0,o.tn||0,o.tl||0,'YXZ');
 [o.A||[.05,.12,.25],o.B||[.05,.12,.25]].forEach((q,i)=>{const a=u.arms[i];a.a.rotation.set(-q[0],a.s*(q[3]||0),a.s*(q[1]+.06),'YZX');a.f.rotation.set(-q[2],0,a.s*-(q[4]||0))});p.updateMatrixWorld(true)}
// dist = metres walked; the planted foot does not move over the ground
export const STR=.62;export const gait=(p,dist,k=1)=>{const d=p.userData.dim,LL=(d.th+d.sh)*d.k,st=STR*k,c=dist/(2*st*LL);const f=x=>{x=((x%1)+1)%1;if(x<.5)return[st*(.5-2*x),0];const u=(x-.5)*2,e=u*u*(3-2*u);return[st*(-.5+e),.17*k*sin(PI*u)*(1-.25*u)]};const s=sin(c*2*PI);return{F:[f(c),f(c+.5)],h:.955-.012*cos(c*4*PI),A:[-.42*s*k,.13,.38],B:[.42*s*k,.13,.38],tw:.07*s,sd:.02*sin(c*2*PI+.6),ln:.04}};
export const walk=(p,pos,dist,o={})=>pose(p,pos,{...gait(p,dist,o.k??1),...o});
export const mixP=(a,b,u)=>{const o={...b};for(const k in b){const x=a[k],y=b[k];if(x===undefined)continue;o[k]=Array.isArray(y)?y.map((v,i)=>Array.isArray(v)?v.map((w,j)=>lerp(x[i][j],w,u)):lerp(x[i]??0,v??0,u)):typeof y==='number'?lerp(x,y,u):y}return o};
export const hand=(p,i,k=1)=>p.userData.arms[i].f.localToWorld(V(0,-p.userData.dim.fa*k,0));
export const head=p=>p.userData.head.localToWorld(V(0,.165,0));
export const hook=p=>p.userData.belt.localToWorld(V(0,.02,-p.userData.dim.waist[1]-.03));
// arms folded, seen from the front
export const FOLD={A:[.55,-.10,1.95,.55,.0],B:[.62,-.10,1.85,.55,.0]};
export function cloudOf(p,n,seed=5){const P=[];const v=new THREE.Vector3();const ms=[];p.updateMatrixWorld(true);p.traverse(m=>{if(m.isMesh&&m.geometry.attributes.position.count>60)ms.push(m)});let tot=0;ms.forEach(m=>{m.geometry.computeBoundingSphere();tot+=m.geometry.attributes.position.count});let s=seed;const r=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};const inv=p.matrixWorld.clone().invert();for(const m of ms){const c=m.geometry.attributes.position.count,k=Math.round(n*c/tot);const cc=m.material.color,vc=m.material.vertexColors&&m.geometry.attributes.color;for(let i=0;i<k;i++){const j=Math.floor(r()*c);m.getVertexPosition(j,v);v.applyMatrix4(m.matrixWorld).applyMatrix4(inv);const q=[0,1,2].map(e=>vc?vc.getComponent(j,e):1);P.push([v.x,v.y,v.z,r(),r(),r(),cc.r*q[0],cc.g*q[1],cc.b*q[2]])}}return P}
