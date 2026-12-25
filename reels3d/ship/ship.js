// "Why Is This Ship Falling Over?" version 2: the same storm, told from the bridge. Every frame is a pure function of time.
// The shape, the steadiness and the roll all come from hull.js, so what the picture shows is what the sums say.
// One person, one chain of events. The only words on screen are the captions; numbers are on things in the room (tilt gauge, engine lever).
import * as THREE from 'three';
import {grime,V,clamp,ease,lerp,seg,rnd,M,tex,box,rbox,mesh,merged,cyl} from '/lib/kit.js';
import {K,W,H,X,R,cam,look,mix,cue,end,run,tl} from '/lib/stage.js';
import * as h from './hull.js';
import {stormSky,stormEnv,daySky,dayEnv,studioEnv,GREEN,ORANGE,stateCol,waveU,sea,face,ship,pose,setBox,fallers,BOX} from './models.js';
import {bridge,act} from './bridge.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos,exp=Math.exp,abs=Math.abs,DEG=180/PI,{half,DR,D}=h;
const pop=(t,a,d=.16)=>clamp((t-a)/d);
/* ---------- how the ship rolls ---------- */
const SIM=h.roll({start:3,n:14,z:.025});                       // two waves per roll: it builds
const FAST=h.roll({waves:2.54,start:9,n:14,z:.025});           // 22 knots: the beat does not match, it dies
const EX=[];for(let i=1;i<SIM.R.length-1;i++)if((SIM.R[i]-SIM.R[i-1])*(SIM.R[i+1]-SIM.R[i])<=0&&abs(SIM.R[i])>.01)EX.push(i/600); // the ends of each swing
const BIG=38/(Math.max(...SIM.R.slice(600*5,600*7).map(abs))*DEG); // the crew's 35 to 40 degrees
const track=(P)=>t=>{let i=0;while(i<P.length-2&&t>P[i+1][0])i++;const a=P[i],b=P[i+1];return lerp(a[1],b[1],clamp((t-a[0])/(b[0]-a[0]),-9,9))};
const strack=(P)=>t=>{let i=0;while(i<P.length-2&&t>P[i+1][0])i++;const a=P[i],b=P[i+1];return lerp(a[1],b[1],ease((t-a[0])/(b[0]-a[0])))};
/* ================= the storm, at night ================= */
const tint=(tx,c,f=1)=>{const im=tx.image,k=document.createElement('canvas');k.width=2048;k.height=1024;const g=k.getContext('2d');g.drawImage(im,0,0,2048,1024);g.globalCompositeOperation='multiply';g.fillStyle=c;g.fillRect(0,0,2048,1024);const t=new THREE.CanvasTexture(k);t.colorSpace=THREE.SRGBColorSpace;t.mapping=THREE.EquirectangularReflectionMapping;t.wrapS=THREE.RepeatWrapping;return t};
const nightSky=tint(stormSky,'#4a6c9c'),dawnSky=tint(daySky,'#ffd9b8');
const S=new THREE.Scene();S.backgroundRotation=new THREE.Euler(0,2.0,0);const HEMI=new THREE.HemisphereLight('#9fc0ee','#142430',.6);S.add(HEMI);
const sunOn=(s,c,i,p)=>{const d=new THREE.DirectionalLight(c,i);d.position.set(...p);d.castShadow=true;d.shadow.mapSize.set(2048,2048);const q=d.shadow.camera;q.left=-150;q.right=150;q.bottom=-90;q.top=110;q.near=10;q.far=700;d.shadow.normalBias=.35;d.shadow.bias=-.0005;s.add(d);return d};
const MOON=sunOn(S,'#a9c8ff',1.7,[150,230,-170]);
const uS=waveU();const sS=ship(uS);S.add(sS);const wS=sea(uS,{foam:1});S.add(wS);
// deck floodlights and the bridge
const g0=sS.userData.g,FLOOD=[];for(const z of[-15,15]){const l=new THREE.SpotLight('#ffdca8',9000,190,.85,.7,1.75);l.position.set(-68,D+30,z);l.target.position.set(60,D+2,z*.7);g0.add(l,l.target);FLOOD.push(l)}
{const l=new THREE.SpotLight('#ffdca8',2600,120,.9,.8,1.75);l.position.set(121,D+17,0);l.target.position.set(70,D+6,0);g0.add(l,l.target);FLOOD.push(l)}
const lampT=tex(64,64,g=>{const q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'rgba(255,240,210,1)');q.addColorStop(.18,'rgba(255,225,170,.75)');q.addColorStop(1,'rgba(255,210,140,0)');g.fillStyle=q;g.fillRect(0,0,64,64)});const LAMPS=[];for(const p of[[-69,D+30,-15],[-69,D+30,15],[121,D+18,0],[-77,D+51,0]]){const s=new THREE.Sprite(new THREE.SpriteMaterial({map:lampT,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));s.position.set(...p);s.scale.setScalar(p[1]>D+40?5:9);g0.add(s);LAMPS.push(s)}
const BR=bridge();BR.position.set(-74.2,D+32.6,0);g0.add(BR);
const COL={night:{deep:'#071c2a',mid:'#1d5a70',skyC:'#7f9cb8',fogC:'#2b3b50'},dawn:{deep:'#1a4a5c',mid:'#3f8a94',skyC:'#ffd9bd',fogC:'#e3c3ae'}};
let MOOD='';function mood(m){if(MOOD===m)return;MOOD=m;const n=m==='night';for(const k in COL[m])wS.material.uniforms[k].value.set(COL[m][k]);S.background=n?nightSky:dawnSky;S.backgroundIntensity=n?.75:1;S.environment=n?stormEnv:dayEnv;HEMI.color.set(n?'#9fc0ee':'#ffe6d2');HEMI.groundColor.set(n?'#142430':'#5c7480');MOON.color.set(n?'#a9c8ff':'#ffd2a0');MOON.position.set(...(n?[150,230,-170]:[190,95,170]));const q=sS.userData;q.cabins.material.emissiveIntensity=n?1.1:.1;q.whw.material.emissiveIntensity=n?.9:.05;FLOOD.forEach(l=>l.visible=n);LAMPS.forEach(l=>l.visible=n)}
// lightning: a list of moments, each a double flash
let BOLTS=[];const strike=t=>{let a=0;for(const b of BOLTS){const k=t-b;if(k>=0&&k<.7)a=Math.max(a,exp(-k*9)+(k>.13?.75*exp(-(k-.13)*7):0))}return a};
const inside=on=>{const q=sS.userData;q.wh.visible=q.whw.visible=!on;BR.visible=on;};
const puffT=tex(128,128,g=>{const r=rnd(4);for(let i=0;i<46;i++){const a=r()*6.283,d=r()*34,x=64+cos(a)*d,y=64+sin(a)*d,s=8+r()*17,q=g.createRadialGradient(x,y,0,x,y,s);q.addColorStop(0,'rgba(255,255,255,.4)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,128,128)}});
const puffs=(s,n)=>{const a=[];for(let i=0;i<n;i++){const m=new THREE.Sprite(new THREE.SpriteMaterial({map:puffT,color:'#eef5f8',transparent:true,opacity:0,depthWrite:false}));m.visible=false;s.add(m);a.push(m)}return a};
const spr=puffs(S,46);
// spray at the bow each time a crest gets there
function spray(ph,amp=1){const q=((ph+h.kw*131)/(2*PI)%1+1)%1,r=rnd(9);spr.forEach((m,i)=>{const a=r(),b=r(),c=r(),s=i%2?1:-1,k=q-.03*a;const l=k/(.16+.12*b);m.visible=k>0&&l<1&&amp>.05;if(!m.visible){return}m.position.set(133-40*l*(.5+c)-10*a,4+44*(a*.8+.25)*l*(1.7-l*1.5)*amp,s*(3+(6+38*b)*l));m.scale.setScalar(4+17*l*(.5+c));m.material.opacity=.55*(1-l)**1.3*clamp(l*6);m.material.rotation=a*6+l})}
function storm(t,o){const{ph,roll=0,amp=1,yaw=0,wake=1}=o;uS.ph.value=ph;uS.H.value=h.HW*amp;uS.t.value=t*1.5;uS.chop.value=o.chop??1.1;uS.yaw.value=yaw;uS.wake.value=wake;pose(sS,ph,roll,{amp:amp*cos(yaw),yaw});sS.userData.glow.gl.value=o.glow||0;if(o.gc)sS.userData.glow.gc.value.set(o.gc);spray(yaw?0:ph,yaw>.2?0:amp);sS.updateMatrixWorld(true);const n=MOOD==='night',L=n?strike(t):0;HEMI.intensity=(n?.62:.9)+L*3.2;MOON.intensity=(n?1.7:2.9)+L*3;S.backgroundIntensity=(n?.75:1)+L*1.3;S.environmentIntensity=(n?.32:.8)+L*.5;for(const k of['deep','mid','skyC'])wS.material.uniforms[k].value.set(COL[MOOD][k]).multiplyScalar(1+L*.9)}
function rain(t,a=.5){X.save();X.strokeStyle=`rgba(220,232,240,${.26*a})`;X.lineWidth=2.4*K;const r=rnd(5);X.beginPath();for(let i=0;i<130;i++){const x=r()*1300-100,v=2300+r()*1400,y=(r()*2100+t*v)%2100-120,l=60+r()*70;X.moveTo(x*K,y*K);X.lineTo((x-l*.2)*K,(y+l)*K)}X.stroke();X.restore()}
// containers going over the side
const NF=230,F=fallers(NF);S.add(F);const pick=[];{const r=rnd(41);const c=BOX.map((b,i)=>({...b,j:i})).filter(b=>b.x>-60&&(b.i<4||b.i>b.n-5)&&b.k>=1&&[3,4,5,7,8,9,10].includes(b.b-3));c.sort((a,b)=>a.b-b.b||a.i-b.i);const by={};c.forEach(b=>{const k=b.b+'_'+(b.i<4?'L':'R');(by[k]||(by[k]=[])).push(b)});for(const k in by){const T=r();by[k].forEach(b=>pick.push({...b,s:b.z>0?1:-1,T:T*.8+.035*b.k+.05*Math.min(b.i,b.n-1-b.i)+r()*.06,r1:r()*2-1,r2:r()*2-1}))}}
const FP=pick.slice(0,NF);{const q=new THREE.Color();FP.forEach((b,i)=>F.setColorAt(i,q.set(b.c)))}const spl=puffs(S,90);
const _o=new THREE.Object3D(),_v=V(0,0,0),_q=new THREE.Quaternion();let gone=null;
const lost=on=>{if(gone===on)return;gone=on;FP.forEach(b=>setBox(sS,b.j,!on))};
// t0L, t0R: when the stacks on each side start to go; rollAt gives the roll at a time, so each box leaves from where it was
function falling(t,t0,rollAt,phAt){const g=sS.userData.g;let n=0;const T0=b=>t0[b.s>0?0:1]+b.T;FP.forEach((b,i)=>{const a=T0(b),k=t-a;if(k<=0){pose(sS,phAt(t),rollAt(t));_v.set(b.x,b.y,b.z);g.localToWorld(_v);g.getWorldQuaternion(_q);_o.position.copy(_v);_o.quaternion.copy(_q);_o.scale.setScalar(1)}else{pose(sS,phAt(a),rollAt(a));_v.set(b.x,b.y,b.z);g.localToWorld(_v);g.getWorldQuaternion(_q);const vx=b.r1*7,vz=b.s*(19+6*b.r2),y0=_v.y;_o.position.set(_v.x+vx*k,_v.y+4*k-24*k*k,_v.z+vz*k);_o.quaternion.copy(_q);_o.rotateX(b.s*k*(1.8+b.r1));_o.rotateY(k*b.r2*1.4);const e=h.eta(_o.position.x,phAt(t));_o.scale.setScalar(_o.position.y<e-4?1e-4:1);
   if(i%3===0&&n<spl.length){const kk=(4+Math.sqrt(16+96*(y0-e)))/48,l=(k-kk)/.75,m=spl[n++];m.visible=l>0&&l<1;if(m.visible){m.position.set(_v.x+vx*kk,e+2+15*l*(1.6-l),_v.z+vz*kk);m.scale.setScalar(9+22*l);m.material.opacity=.9*(1-l)}}}
  _o.updateMatrix();F.setMatrixAt(i,_o.matrix)});for(;n<spl.length;n++)spl[n].visible=false;F.instanceMatrix.needsUpdate=true;pose(sS,phAt(t),rollAt(t))}
const noFall=()=>{lost(false);F.visible=false;spl.forEach(m=>m.visible=false)};
/* ================= the cut-open tank: clean blue, so the shape reads ================= */
const C=new THREE.Scene();C.background=tex(8,512,(g,w,q)=>{const l=g.createLinearGradient(0,0,0,q);l.addColorStop(0,'#35587a');l.addColorStop(.5,'#1f3b56');l.addColorStop(1,'#0c1a29');g.fillStyle=l;g.fillRect(0,0,w,q)});C.environment=studioEnv;C.environmentIntensity=.85;sunOn(C,'#fff1dc',2.2,[160,230,190]);C.add(new THREE.HemisphereLight('#dcebff','#2a4258',.6));
const uC=waveU({chop:{value:.12}});const sC=ship(uC);C.add(sC);const TX=[-215,215],TZ=[-62,62],DP=30;const wC=sea(uC,{x:TX,z:TZ,pow:1,n:200,nz:50,op:.5,foam:0,rough:.5,deep:'#1f86b8',mid:'#6fd0ee',sky:'#d8f1fb',fogR:[1e4,2e4],order:4});C.add(wC);const fA=face(uC,[TX[0],TZ[1]],[TX[1],TZ[1]],DP,{op:.22}),fB=face(uC,[TX[1],TZ[1]],[TX[1],TZ[0]],DP,{op:.22}),fD=face(uC,[TX[0],TZ[0]],[TX[1],TZ[0]],DP,{op:.55,order:1}),fE=face(uC,[TX[0],TZ[0]],[TX[0],TZ[1]],DP,{op:.55,order:1});C.add(fA,fB,fD,fE);
const tank=v=>[wC,fA,fB,fD,fE].forEach(m=>m.visible=v);
function cut(t,o){const{ph=0,roll=0}=o;uC.ph.value=ph;uC.H.value=h.HW*(o.amp??1);uC.t.value=t;pose(sC,ph,roll,{amp:o.amp??1,y:o.y||0});const g=sC.userData.glow;g.gl.value=o.glow??0;const f=h.firm(ph);g.gc.value.set(o.gc||stateCol(f));const b=o.band;g.hi.value.set(...(b?[b[0],b[1],b[2]]:[0,1,0]));if(b)g.hc.value.set(b[3]);g.hx.value=b&&b[4]||35;tank(!o.dry);bars.forEach(q=>q.visible=false);sprC.forEach(m=>m.visible=false);return f}
// how wide the bow is up top and down below, as bars in front of it (real widths at this slice)
const SX=112;const bar3=(y,c)=>{const w=half(SX,y),m=new THREE.MeshStandardMaterial({color:c,emissive:c,emissiveIntensity:.7,roughness:.5,depthTest:false,transparent:true});const g=new THREE.Group(),x=139;g.add(mesh(box(.9,1.1,2*w),m,x,y,0,false),mesh(box(.9,4.2,.9),m,x,y,w,false),mesh(box(.9,4.2,.9),m,x,y,-w,false));g.children.forEach(m=>m.renderOrder=50);sC.userData.g.add(g);return g};
const bars=[bar3(22.5,GREEN),bar3(8,ORANGE)];
/* ================= a four-storey building standing in the sea: 14 m, the average height of the waves in the ship's log ================= */
const FLAT=new THREE.Group();{const w=grime(M('#c9a184',{roughness:.85}),.2,.4,.4),tr=M('#efe6d6',{roughness:.7});FLAT.add(mesh(box(15,14,11,0,7,0),w),mesh(box(15.8,.7,11.8,0,14.1,0),tr),mesh(rbox(3,2.4,3,.2),M('#8d979c'),3,15.6,1));for(let k=1;k<4;k++)FLAT.add(mesh(box(15.3,.3,11.3,0,k*3.5,0),tr));const lit=[],off=[],fr=[],r=rnd(21);for(let k=0;k<4;k++){for(let i=0;i<4;i++)for(const s of[-1,1]){const q=box(1.9,1.9,.12,(i-1.5)*3.5,k*3.5+1.95,s*5.52);(r()<.72?lit:off).push(q);fr.push(box(2.3,2.3,.06,(i-1.5)*3.5,k*3.5+1.95,s*5.5))}for(let i=0;i<3;i++)for(const s of[-1,1]){const q=box(.12,1.9,1.9,s*7.52,k*3.5+1.95,(i-1)*3.5);(r()<.72?lit:off).push(q);fr.push(box(.06,2.3,2.3,s*7.5,k*3.5+1.95,(i-1)*3.5))}}
FLAT.add(merged(fr,tr,false),merged(lit,new THREE.MeshStandardMaterial({color:'#fff',emissive:'#ffc46b',emissiveIntensity:1.5}),false),merged(off,M('#22303c',{roughness:.2,metalness:.4}),false));S.add(FLAT)}
FLAT.visible=false;
/* ================= camera helpers ================= */
const ext=(p,q,f,roll=0)=>{cam.near=1;look(p,q,f,roll)};
const sway=(t,a,s=1)=>V(sin(t*1.7*s)+.5*sin(t*3.1*s+1),sin(t*1.3*s+2)+.5*sin(t*2.7*s),cos(t*1.5*s)).multiplyScalar(a);
const kick=(k,a=.5)=>k>0&&k<.6?V(0,cos(k*61)*a,sin(k*73)*a).multiplyScalar(exp(-k*8)):V(0,0,0);
// inside the bridge: p and q in the room; keep 0 = the camera leans with the ship, 1 = it stays level
const _u=V(0,1,0),_w=V(0,0,0);
function lookIn(p,q,f,keep=.5){cam.near=.04;BR.updateWorldMatrix(true,false);const P=BR.localToWorld(p.clone()),Q=BR.localToWorld(q.clone());_u.set(0,1,0).transformDirection(BR.matrixWorld).lerp(_w.set(0,1,0),keep).normalize();cam.position.copy(P);cam.up.copy(_u);cam.fov=f;cam.lookAt(Q);cam.updateProjectionMatrix();cam.updateMatrixWorld(true)}
// a close shot of the captain that stays on the face while the room tips. p: camera in the room, d: what to look at, from the head
const _h=V(0,0,0);function lookAtHead(p,d,f,keep=.5,follow=.7){BR.updateWorldMatrix(true,true);const q=BR.worldToLocal(BR.userData.cap.userData.head.getWorldPosition(_h)).add(V(0,.08,0));const m=q.clone().sub(V(.62,1.6,0)).multiplyScalar(follow);lookIn(p.clone().add(m),q.clone().add(d),f,keep)}
const night=(t,o)=>{mood('night');inside(false);FLAT.visible=false;noFall();FLOAT.visible=false;gaps(false);storm(t,o)};
const room=(t,o,a)=>{mood(o.mood||'night');inside(true);FLAT.visible=false;noFall();FLOAT.visible=false;gaps(o.mood==='dawn');storm(t,o);act(BR,o.roll||0,a)};
// a fast pan smears the picture for a moment, as a real camera does
const smear=(k,dx,dy=0)=>()=>{const a=1-k/.13;if(a<=0)return;for(let i=1;i<7;i++){X.globalAlpha=1/(i+1);X.drawImage(R.domElement,dx*a*i*14*K,dy*a*i*14*K,W,H)}X.globalAlpha=1};
/* ---------- the morning after: a third of the boxes are gone, some still float ---------- */
const GAP=[];{const r=rnd(90),by={};BOX.forEach((b,i)=>{const k=b.b+'_'+(b.i<b.n/2?0:1);(by[k]||(by[k]=[])).push(i)});const hit={};for(const k in by)hit[k]=r();const dead=r2=>r2;let n=0;const order=BOX.map((b,i)=>({i,s:(b.b>=3&&b.b<=13?0:.7)+(hit[b.b+'_'+(b.i<b.n/2?0:1)]>.55?.9:0)+Math.min(b.i,b.n-1-b.i)*.05-b.k*.09+r()*.12})).sort((a,b)=>a.s-b.s);for(const o of order){if(n++>=BOX.length/3)break;GAP.push(o.i)}}
let gapOn=false;const gaps=on=>{if(on===gapOn)return;gapOn=on;GAP.forEach(i=>setBox(sS,i,!on))};
const FLOAT=fallers(46);S.add(FLOAT);{const r=rnd(33),q=new THREE.Color();for(let i=0;i<46;i++)FLOAT.setColorAt(i,q.set(['#c8372d','#1f6fb8','#e07b28','#2b8f86','#e9e4d8','#d9a62b'][i%6]))}
function floatBoxes(t,ph,H){const r=rnd(34);for(let i=0;i<46;i++){const s=i%2?1:-1,x=lerp(-230,210,r()),z=s*(34+r()*105);_o.position.set(x,h.eta(x,ph,H)-.2+.25*sin(t+i),z);_o.rotation.set(.12*sin(t*.9+i*2),r()*6.28,.1*cos(t*.8+i)+(r()-.5)*.3);_o.scale.setScalar(1);_o.updateMatrix();FLOAT.setMatrixAt(i,_o.matrix)}FLOAT.instanceMatrix.needsUpdate=true;FLOAT.visible=true}
const sprC=puffs(C,34);function sprayC(k){const r=rnd(12);sprC.forEach((m,i)=>{const a=r(),b=r(),s=i%2?1:-1,l=(k-a*.12)/(.7+.4*b);m.visible=l>0&&l<1;if(!m.visible)return;m.position.set(118+14*(r()-.5)+10*l,4+26*(.4+a)*l*(1.7-1.5*l),s*(12+(10+26*b)*l));m.scale.setScalar(4+14*l);m.material.opacity=.75*(1-l)})}
/* ================= shots ================= */
const T=i=>tl[i].s-.05,shots=[],add=(t,draw)=>shots.push({t,draw});
const up=(i)=>{let q=EX[i];while(SIM.roll(q)*SIM.roll(EX[i])>0)q-=.002;return q}; // upright just before the i-th swing
const ER=EX.findIndex((e,i)=>e>5&&SIM.roll(e)<0); // a big swing that leans right, seen from the front
const st=(t,q,k=1)=>({ph:SIM.ph(q),roll:SIM.roll(q)*k});
/* 0. the hook: the boxes are already going */
{const rq=track([[0,EX[ER]-.09],[.5,EX[ER]],[T(1)+.2,EX[ER]+.17]]);const rl=t=>SIM.roll(rq(t))*BIG,ph=t=>SIM.ph(rq(t));BOLTS.push(-.02,1.05);
add(0,(t,k,u)=>{night(t,{ph:ph(t),roll:rl(t)});F.visible=true;lost(true);falling(t+.95,[9,.05],q=>rl(q-.95),q=>ph(q-.95));storm(t,{ph:ph(t),roll:rl(t)});ext(V(150-10*u,20,-118+6*u).add(sway(t,.5)),V(4,16,-8),52,.05);return{scene:S,post(){rain(t,1)}}});
const r2=track([[T(1),EX[ER+1]-.2],[end(1)+.2,EX[ER+1]]]);
add(T(1),(t,k,u)=>{const s=st(t,r2(t),BIG*.85);room(t,s,{mug:null,lever:-1,bend:.12,turn:-.1,nod:-.05,crouch:.25});lookAtHead(V(2.3,1.66,-.42+.1*u),V(0,-.16,0),44,.55);return{scene:S,under:smear(k,1)}})}
/* 1. night, waves, the rule */
add(T(2),(t,k,u)=>{BOLTS[2]=T(2)+.05;night(t,{ph:-1.9+k*1.5,roll:.05*sin(k*2),yaw:.95,wake:1});ext(V(370-20*u,100-10*u,-285).add(sway(t,.8)),V(-10,6,0),40);return{scene:S,post(){rain(t,.8)}}});
{const a=T(3),b=cue(3,'four'),c=end(3);const ph=strack([[a,PI-.2],[b,PI+.35],[cue(3,'building')+.5,2*PI-.25],[c+.6,2*PI+.05]]);
add(a,(t,k,u)=>{const FX=150,q=ph(t)-h.kw*FX;night(t,{ph:q,yaw:0,roll:.03*sin(k),wake:.4});FLAT.visible=true;FLAT.position.set(FX,-7.1,-150);FLAT.rotation.y=.5;const w=h.eta(FX,q);ext(V(FX+36,Math.max(3.5,w+4.5)+1.5,-207).add(sway(t,.25)),V(FX-1,lerp(1.5,5.5,(w+7)/14),-150),50);return{scene:S,under:smear(k,0,1),post(){rain(t,.8)}}})}
{const a=T(4),p=cue(5,'slow')-.05;const lv=t=>lerp(.95,-.95,ease((t-p)/.55));
add(a,(t,k,u)=>{room(t,{ph:k*2,roll:.05*sin(k*1.4)},{mug:{z:-1.9},lever:.95,hands:['lever',[1.17,1.03,-.2]],z:.3,turn:.05});lookIn(V(-1.9+.25*u,1.95,.95),V(2.2,1.25,-.05),58,.4);return{scene:S,under:smear(k,-1)}});
add(p-.35,(t,k,u)=>{room(t,{ph:k*2+3,roll:.04*sin(k*1.4+1)},{mug:{z:-1.9},lever:lv(t),hands:['lever',[1.17,1.03,-.2]],z:.42,x:.7});lookIn(V(1.42,1.42,2.08-.12*u),V(1.34,1.29,.9),58,.2);return{scene:S}})}
{const a=cue(5,'point')-.08;add(a,(t,k,u)=>{BOLTS[3]=a+.75;const y=1.05*(1-ease((k-.05)/1.35));night(t,{ph:.4+k*2.1,yaw:y,roll:.04*sin(k*1.9),wake:.9});ext(V(lerp(-110,-95,u),455-75*u,0),V(22,0,0),40);return{scene:S,under:smear(k,0,-1),post(){rain(t,.35)}}})}
{const a=T(6);add(a,(t,k,u,d)=>{const f=cue(6,'front');night(t,{ph:-h.kw*131-.9+(t-f)*2.3+.5,roll:.015*sin(k*2),wake:.7});ext(V(262-14*u,15+3*u,-88).add(kick(t-f-.2,1.1)).add(sway(t,.4)),V(96,16,0),46);return{scene:S,under:smear(k,1),post(){rain(t,1)}}})}
/* 2. the coffee */
const TX0=-.75,Z0=-1.9;
{const a=T(7),b=cue(8,'left'),c=cue(9,'right'),d=cue(10,'off'),fall=d+.12;const rr=strack([[a,.0],[a+.55,.03],[b+.35,.21],[c+.35,-.27],[fall+.1,.36],[fall+1.2,.33]]);const z=t=>t<fall?strack([[a+.75,Z0],[b+.45,Z0+.2],[b+.6,Z0+.2],[c+.42,Z0-.22],[c+.55,Z0-.22],[fall,-1.13]])(t):-1.13+(t-fall)*1.15;
const ry=t=>{const f=Math.max(0,t-fall);return .965-4.9*f*f};const land=fall+.445;window.LAND=land;window.FALL=fall;
const mug=t=>({x:TX0,z:z(t),y:ry(t),tip:t>fall?(t-fall)*4.2:0,turn:.5+.6*(z(t)-Z0)});
const S1=t=>({ph:.6+(t-a)*1.7,roll:rr(t)});
add(a,(t,k,u)=>{room(t,S1(t),{mug:mug(t),lever:-.95,z:.2});lookIn(V(.42-.1*u,1.2,-1.86),V(-.9,1.02,-1.88+.35*(z(t)-Z0)),42,.75);return{scene:S,under:smear(k,-1)}});
add(fall-.22,(t,k,u)=>{const L=t>=land;room(t,S1(t),{mug:L?null:mug(t),broke:L?t-land:-1,bx:TX0,bz:-.62,lever:-.95,z:3});lookIn(V(.85,.55,-.1).add(kick(t-land,.02)),V(-.75,L?.2:.36,-.62),56,.7);return{scene:S}})}
/* 3. what is tipping you? */
add(T(11),(t,k,u)=>{const q=EX[7]-.3+k*.16;night(t,{...st(t,q,.9),wake:.6});ext(V(lerp(-60,70,u),13,-96+6*u).add(sway(t,.3)),V(lerp(-20,96,u),13,0),50);return{scene:S,under:smear(k,1),post(){rain(t,.8)}}});
add(T(12),(t,k,u)=>{const q=EX[8]-.28+k*.2;room(t,st(t,q,.9),{mug:null,lever:-.95,turn:lerp(-.75,.7,ease((k-.15)/.8)),nod:-.04,bend:.14,crouch:.15});lookAtHead(V(2.1,1.62,.34),V(0,-.1,0),36-5*u,.5);return{scene:S}});
/* 4. under the bow: wide up here, thin down here */
add(T(13),(t,k,u)=>{const l=ease(k/1.0);cut(t,{ph:-2.2+k*.3,amp:.35});ext(mix(V(318,46,-96),V(262,-15,-62),l),mix(V(80,20,0),V(108,6,0),l),40);return{scene:C,under:smear(k,0,1)}});
{const b=T(15);const f=(t,k,u)=>{const w=t<b,e=ease(pop(t,w?cue(14,'here')-.12:cue(15,'here')-.12,.25));cut(t,{ph:-2.0+(t-T(14))*.2,amp:.25,band:w?[13.6,27,e,GREEN]:[-2,11.2,e,ORANGE,86],dry:!w});const n=w?0:1;bars[n].visible=e>.02;bars[n].scale.z=Math.max(.02,e);bars[0].visible=!w||e>.02;if(!w)bars[0].scale.z=1;if(w)ext(mix(V(262,-15,-62),V(268,20,-5),ease(k/.4)).add(V(-13*k,2*k,4*k)),V(118,13,0),38);else ext(mix(V(262,22,0),V(250,27,3),ease(k/.45)).add(V(-10*k,3*k,-6*k)),V(118,9,0),36);return{scene:C}};add(T(14),f);add(b,f)}
const E7=7,Z7=up(E7);
{const hg=cue(16,'wide')-.12,ph=strack([[T(16)-.1,-3.0],[cue(16,'middle')+.1,-.25],[hg+.2,-.02],[end(16)+.3,.1]]);
add(T(16),(t,k,u)=>{cut(t,{ph:ph(t),glow:.55});ext(V(lerp(44,78,u),lerp(18,7,u),lerp(-345,-300,u)),V(lerp(46,74,u),-1,0),38);return{scene:C}});
add(hg,(t,k,u)=>{cut(t,{ph:ph(t),band:[13.6,27,1,GREEN]});ext(V(256-26*u,-9+8*u,-136+34*u),V(108,4,0),40);return{scene:C,under:smear(k,-1)}})}
const tipEnd=end(18)+.12;const q17=track([[T(17),Z7-.05],[T(18),Z7+.02],[tipEnd,EX[E7]]]);
add(T(17),(t,k,u)=>{const q=q17(t),s=st(t,q);if(t<T(18))s.roll+=.045*sin((t-T(17))*5.2);cut(t,{...s,band:[-2,11.2,1,ORANGE]});ext(V(338-44*u,-4,-14+20*u),V(60,4,0),31);return{scene:C,under:smear(k,1)}});
/* 5. the wave moves on: the wide part drops in and throws it back, past the middle */
{const dr=cue(20,'drops')-.05,sh=cue(20,'shoves')-.05,ou=cue(21,'other')+.25;const q=track([[T(19),EX[E7]],[dr+.35,EX[E7]+.12],[sh+.1,EX[E7]+.15],[T(21)+.1,up(E7+1)-.02],[cue(21,'past')+.1,up(E7+1)+.05],[ou,EX[E7+1]],[ou+1,EX[E7+1]+.1]]);
add(T(19),(t,k,u)=>{cut(t,{...st(t,q(t)),glow:.55});ext(V(74-16*u,8+4*u,-300-20*u),V(72-14*u,-1,0),38);return{scene:C}});
add(cue(20,'wide')-.12,(t,k,u)=>{const e=ease((t-dr)/.5);cut(t,{...st(t,q(t)),band:[13.6,27,1,GREEN]});sprayC(t-dr-.12);ext(V(236,2+4*u,-104).add(kick(t-dr-.25,1.2)),V(110,6-3*e,0),40);return{scene:C,under:smear(k,-1)}});
add(sh-.08,(t,k,u)=>{const s=st(t,q(t),1.05);cut(t,{...s,band:[13.6,27,1-ease((t-T(21)-.3)/.4),GREEN]});ext(V(318-14*u,8,0),V(60,6,0),33);return{scene:C}})}
/* 6. tip, shove, tip, shove */
{const q22=track([[T(22),EX[8]],[T(23),up(9)-.02]]),B=1.02;
add(T(22),(t,k,u)=>{night(t,{...st(t,q22(t),B)});ext(V(-60,66,0).add(sway(t,.5)),V(150,2,0),56);return{scene:S,under:smear(k,1),post(){rain(t,1)}}});
const q23=track([[T(23),up(9)],[T(24),EX[9]]]);add(T(23),(t,k,u)=>{room(t,st(t,q23(t),1.05),{mug:null,lever:-.95,crouch:.35*u,bend:.16,turn:-.2});lookIn(V(-2.2,1.6,.5),V(2.4,1.3,0),60,1);return{scene:S,under:smear(k,0,1)}});
const q24=track([[T(24),EX[9]+.06],[T(25),up(10)]]);add(T(24),(t,k,u)=>{BOLTS[4]=T(24)+.02;const q=q24(t);night(t,st(t,q,B));spray(PI*2-h.kw*131+.15+k*1.1,1.25);ext(V(228,10,-74).add(kick(k-.05,1.6)),V(104,16,0),46);return{scene:S,post(){rain(t,1)}}});
const q25=track([[T(25),up(10)],[T(26),EX[10]]]);add(T(25),(t,k,u)=>{room(t,st(t,q25(t),1.05),{mug:null,lever:-.95,crouch:.4*u,bend:.2,turn:.3});lookAtHead(V(2.2,1.62,-.5),V(0,-.18,0),44,1,.55);return{scene:S,under:smear(k,0,-1)}});
const q26=track([[T(26),EX[10]+.05],[T(27),up(11)]]);add(T(26),(t,k,u)=>{BOLTS[5]=T(26)+.02;const q=q26(t);night(t,st(t,q,B));spray(PI*2-h.kw*131+.15+k*1.1,1.25);ext(V(236,12,70).add(kick(k-.05,1.6)),V(104,16,0),46);return{scene:S,post(){rain(t,1)}}});
const a=T(27),q27=track([[a,EX[8]-.1],[a+.35,EX[8]+.02],[a+.95,EX[9]],[end(27)+.45,EX[10]]]);add(a,(t,k,u)=>{room(t,st(t,q27(t),1.02),{mug:null,lever:-.95});lookIn(V(1.15,1.98,0),V(2.48,2.2,0),38,0);return{scene:S,under:smear(k,1)}})}
/* 7. the twist: you slowed down */
{const a=T(28);add(a,(t,k,u)=>{const q=1.2+k/1.5;night(t,{ph:FAST.ph(q),roll:FAST.roll(q)*.5,wake:2});ext(V(lerp(290,235,u),30,-170).add(sway(t,.7,1.6)),V(40-20*u,10,0),46);return{scene:S,under:smear(k,-1),post(){rain(t,1)}}});
const p=cue(29,'slowed')-.05;add(T(29),(t,k,u)=>{room(t,{ph:k*2+3,roll:.12*sin(k*1.4+1)},{mug:null,lever:lerp(.95,-.95,ease((t-p)/.6)),hands:['lever',[1.17,1.03,-.2]],z:.42,x:.7});lookIn(V(1.42,1.42,2.08-.12*u),V(1.34,1.29,.9),58,.2);return{scene:S}});
const b=T(30),q=track([[b,up(9)],[end(30)+.4,EX[10]]]);add(b,(t,k,u)=>{room(t,st(t,q(t),.75),{mug:null,lever:-.95,turn:lerp(.55,-.12,ease(k/1.0)),nod:lerp(.25,-.02,ease(k/1.0)),bend:.1});lookAtHead(V(1.95-.2*u,1.62,-.26),V(0,-.05,0),34-6*u,.5);return{scene:S}})}
/* 8. nearly forty degrees */
{const f=cue(31,'forty'),q=track([[T(31),up(ER)+.03],[f+.3,EX[ER]],[T(32),EX[ER]+.04]]);add(T(31),(t,k,u)=>{BOLTS[6]=f+.1;night(t,st(t,q(t),BIG));ext(V(322-16*u,22,0).add(kick(t-f-.15,1.2)),V(60,15,0),34);return{scene:S,under:smear(k,0,1),post(){rain(t,1)}}});
const q2=track([[T(32),EX[ER+1]-.1],[T(32)+.4,EX[ER+1]],[T(33),EX[ER+1]+.05]]);add(T(32),(t,k,u)=>{const s=st(t,q2(t),BIG),sl=ease(k/.7);room(t,s,{mug:null,lever:-.95,crouch:.9*sl,bend:.5*sl,lean:-s.roll*(1-.9*sl),z:.0+.12*sl,hands:[[1.17,1.03,.12],[1.17,1.03,-.32]],nod:-.3});lookIn(V(-2.6,1.35,.2),V(1.6,1.05,0),58,1);return{scene:S}})}
/* 9. it really happened */
{const a=T(33),q=track([[a,EX[ER+2]-.12],[a+.8,EX[ER+2]],[T(34)+.2,EX[ER+3]-.15]]);const rl=t=>SIM.roll(q(t))*BIG,ph=t=>SIM.ph(q(t));add(a,(t,k,u)=>{BOLTS[7]=a+.35;BOLTS[8]=a+1.6;night(t,{ph:ph(t),roll:rl(t)});F.visible=true;lost(true);storm(t,{ph:ph(t),roll:rl(t)});falling(t,[99,a-.15],rl,ph);ext(V(215-24*u,46,-150+12*u).add(sway(t,.6)),V(10,10,-12),46);return{scene:S,under:smear(k,1),post(){rain(t,1)}}});
const m=T(34),n=cue(34,'one')-.1;const dw={ph:0,amp:.12,chop:.45,wake:.3};
add(m,(t,k,u)=>{room(t,{...dw,ph:k*.5,roll:.02*sin(k),mood:'dawn'},{mug:null,lever:-.95,hands:[[1.17,1.03,.3],[1.17,1.03,-.3]],nod:.2,bend:.12});lookIn(V(-1.5+.25*u,1.95,.55),V(2.6,1.15,-.1),62,.5);return{scene:S,flash:.5*(1-clamp(k/.35))}});
add(n,(t,k,u)=>{mood('dawn');inside(false);FLAT.visible=false;noFall();gaps(true);storm(t,{...dw,ph:k*.5,roll:.02*sin(k)});floatBoxes(t,k*.5,h.HW*.12);ext(V(lerp(215,175,u),lerp(78,96,u),-190),V(2,8,-4),44);return{scene:S}})}
/* 10. the way out */
{const c=cue(36,'change')-.1,tu=cue(36,'turn')-.15;
add(T(35),(t,k,u)=>{const q=EX[9]-.2+k*.35;room(t,st(t,q,.8),{mug:null,lever:-.95,turn:lerp(-.1,-.35,ease(k/.7)),nod:.05,bend:.12,z:.2,hands:['lever',[1.17,1.03,-.2]],crouch:.1});lookAtHead(V(2.3,1.62,.62),V(0,-.15,.06),44,.5);return{scene:S,under:smear(k,1)}});
add(c,(t,k,u)=>{room(t,{ph:k*2,roll:.22*sin(k*1.8+.4)},{mug:null,lever:lerp(-.95,.8,ease((k-.12)/.6)),hands:['lever',[1.17,1.03,-.2]],z:.42,x:.7});lookIn(V(1.42,1.42,2.08-.12*u),V(1.34,1.29,.9),58,.2);return{scene:S}});
add(tu,(t,k,u)=>{const y=.55*ease(k/1.2);night(t,{ph:.8+k*2.2,yaw:y,roll:.3*exp(-k*.5)*sin(k*2.4+1),wake:1.4});ext(V(lerp(-110,-80,u),410,0),V(16,0,0),42);return{scene:S,under:smear(k,0,1),post(){rain(t,.35)}}});
const br=T(37);add(br,(t,k,u)=>{night(t,{ph:.5+k*2.7,roll:.5*exp(-k*2.1)*cos(k*3.6),wake:1});ext(V(330-14*u,26,0),V(60,15,0),34);return{scene:S,post(){rain(t,.9)}}});
add(T(38),(t,k,u)=>{BOLTS[9]=T(38)+.12;night(t,{ph:-1.4+k*2,yaw:.3,roll:.03*sin(k*2),wake:1.2});ext(V(350,80,-260).add(sway(t,.8)),V(0,8,0),40);return{scene:S,under:smear(k,-1),post(){rain(t,.9)}}});
add(T(39),(t,k,u)=>{night(t,{ph:-h.kw*131-.2+k*2.4,roll:.02*sin(k*2),wake:1});ext(V(250-10*u,14,-84).add(kick(k-.3,1)),V(98,16,0),46);return{scene:S,under:smear(k,1),post(){rain(t,1)}}});
const mg=T(40),z=t=>Z0+.008*sin((t-mg)*2);add(mg,(t,k,u)=>{const g=ease((t-cue(40,'stays')+.3)/.7);room(t,{ph:k*1.8,roll:.035*sin(k*1.5)},{calm:1,mug:{x:-1.0,z:z(t),turn:.5},lever:.8,x:-1.56,z:-1.78,face:PI/2-.12,hands:[[-1.2,1.0,-1.42],mix(V(-1.05,1.05,-2.3),V(-1.03,1.03,-1.99),g).toArray()],bend:.2,nod:.14});lookIn(V(.62-.16*u,1.3,-1.86),V(-1.0,1.2,-1.88),46,.75);return{scene:S,under:smear(k,0,1)}})}
run(shots,end(40)+1.15);
