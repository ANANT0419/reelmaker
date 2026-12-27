// "The Box That Moves Itself": a child in a cardboard box, a lander stuck on its head on an asteroid, a capsule in the gut. One trick.
// Every frame is a pure function of time. Slow one way, and the ground holds the box. Stop dead, and the box goes.
import * as THREE from 'three';
import {V,clamp,ease,lerp,seg,rnd,M,tex,box,mesh,rbox,cyl,sit,reach} from '/lib/kit.js';
import {K,W,H,X,R,cam,look,cue,end,pill,proj,arrow,hot,run,tl} from '/lib/stage.js';
import {person} from '/lib/body.js';
import * as m from './models.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos,exp=Math.exp,G=()=>new THREE.Group(),{YEL}=m;cam.far=2000;
hot('box','moves',"shouldn't",'nowhere','who','floor','slowly','still','stop','dead','slides','slow','snap','mascot','wheels','legs','arm','asteroid','300','million','one','battery','16','hours','hits','tumbles','head','sky','nobody','swing','18','minutes','6','gone','lifts','right','way','up','ground','17','swallow','magnet','knocks','crawls','gut','inside','you');
const T=i=>tl[i].s-.05,shots=[],add=(t,draw)=>shots.push({t,draw}),pop=(t,a,d=.16)=>clamp((t-a)/d);
const sway=(t,a)=>V(sin(t*1.3)+.4*sin(t*2.9+1),sin(t*1.1+2),cos(t*.9)).multiplyScalar(a);
const hit=(k,a,f=22,d=6)=>k>0&&k<1.5?a*sin(k*f)*exp(-k*d):0;
const key=(t,P)=>{if(t<=P[0][0])return P[0][1];let i=0;while(i<P.length-2&&t>P[i+1][0])i++;const a=P[i],b=P[i+1];return lerp(a[1],b[1],ease((t-a[0])/(b[0]-a[0])))};
const black=a=>{if(a>0){X.fillStyle=`rgba(3,5,8,${clamp(a)})`;X.fillRect(0,0,W,H)}};
const sunny=(s,c,i,p,q,b,far=60)=>{const l=new THREE.DirectionalLight(c,i);l.position.copy(p);l.target.position.copy(q);l.castShadow=true;l.shadow.mapSize.set(2048,2048);l.shadow.normalBias=.012*b;l.shadow.bias=-.0004;Object.assign(l.shadow.camera,{left:-b,right:b,top:b,bottom:-b,near:.1,far});s.add(l,l.target);return l};
/* ================= the scoot =================
   s: the moments the child stops dead. The box slides d metres after each, slowing evenly, as friction does.
   Check: 25 kg child, 1 kg box, grip .35. Thrown to 1.2 m/s, the pair starts at 1.15 m/s and slides .19 m in .34 s. */
const TH=.36,SL=.36;
function scoot(t,s,d=.2){let x=0,n=-1;s.forEach((q,i)=>{const k=clamp((t-q)/SL);x+=d*(1-(1-k)**2);if(t>=q)n=i});const nx=s[n+1],pv=s[n];let l;const B=-.52,F=.55;
  const st=pv??(s[0]-1.9),en=(nx??(pv+2.2))-TH;if(nx!==undefined&&t>en)l=lerp(B,F,clamp((t-en)/TH)**1.7);else{const a=n<0?s[0]-1.7:pv+.30;l=lerp(n<0?0:F,B,ease((t-a)/Math.max(.2,en-.06-a)));if(n>=0)l+=hit(t-pv,-.10,20,7)}return{x,l,since:pv===undefined?9:t-pv}}
/* ================= scenes ================= */
// the room
const S1=new THREE.Scene();S1.background=new THREE.Color('#9fb9bd');S1.environment=m.studio;S1.environmentIntensity=.34;S1.add(m.room());const HL1=new THREE.HemisphereLight('#fff1dc','#6b4a2c',.75);S1.add(HL1);const SU1=sunny(S1,'#ffe0b0',3.2,V(-3.2,4.2,4.4),V(0,.2,0),3.2,16);
const BOX=G(),CT=m.carton(),KID=m.child();KID.rotation.y=PI/2;KID.position.y=.02;BOX.add(CT,KID);S1.add(BOX);
const kidAt=(t,s,o={})=>{const q=scoot(t,s,o.d??.2);BOX.position.set((o.x0||0)+q.x,0,o.z||0);BOX.rotation.set(0,o.ry||0,0);const l=o.lean??q.l;KID.userData.sit(l,l*.05);if(o.turn!==undefined)KID.userData.head.rotation.y=o.turn;else KID.userData.head.rotation.y=0;S1.updateMatrixWorld(true);const h=m.BX.H+.015;reach(KID,0,CT.localToWorld(V(.13+.05*l,h,-m.BX.W/2)),V(-.6,.2,-1));reach(KID,1,CT.localToWorld(V(.13+.05*l,h,m.BX.W/2)),V(.6,.2,-1));return q};
const PUF=new THREE.InstancedMesh(new THREE.SphereGeometry(1,10,8),new THREE.MeshBasicMaterial({color:'#e9d3ae',transparent:true,opacity:.16,depthWrite:false}),24);PUF.frustumCulled=false;S1.add(PUF);const rp=rnd(5),PR=Array.from({length:24},()=>[rp(),rp(),rp()]);const mm=new THREE.Matrix4();
const puffs=(k)=>PR.forEach(([a,b,c],i)=>{const q=k-.02-a*.10,o=q>0&&q<.6?1:0,s=o*(.012+.055*q)*(1-q/.6)**.5;PUF.setMatrixAt(i,mm.makeScale(s,s,s).setPosition(BOX.position.x-.42+b*.5-q*.5,.02+.09*q*c,BOX.position.z+(c>.5?.33:-.33)));PUF.instanceMatrix.needsUpdate=true});
// the car
const S2=new THREE.Scene();S2.background=m.day;S2.backgroundIntensity=.95;S2.environment=m.dayEnv;S2.environmentIntensity=.55;S2.add(m.street());const CAR=m.car();S2.add(CAR);sunny(S2,'#fff0d6',3.0,V(-4,7,7),V(0,.5,0),5,30);
const DRV=person({lod:0,shirt:YEL,pants:'#33507c',hair:'#2a1a12',skin:'#c68a62'});DRV.rotation.y=PI/2;S2.add(DRV);
// the asteroid's ground
const S3=new THREE.Scene();S3.background=new THREE.Color('#010103');S3.environment=m.studio;S3.environmentIntensity=.05;const ST3=m.stars(),RY=m.ryugu();S3.add(ST3,RY);const HL3=new THREE.HemisphereLight('#8fa3c0','#6b5a48',.16);S3.add(HL3);const SU3=sunny(S3,'#fff1de',4.6,V(-7,6,6),V(0,0,0),2.6,40);const MA=m.mascot();S3.add(MA);const FILL=new THREE.PointLight('#cfe0ff',0,3,1.6),INL=new THREE.PointLight('#ffe2a8',0,.8,1.4);S3.add(FILL,INL);
const Y0=m.gh(0,0)+m.MS.h/2+.018;
const sun3=(x,y,z,i=4.6,b=2.6)=>{SU3.position.set(x,y,z);SU3.intensity=i*1.4;Object.assign(SU3.shadow.camera,{left:-b,right:b,top:b,bottom:-b});SU3.shadow.camera.updateProjectionMatrix();SU3.shadow.normalBias=.010*b};
const ma=(o={})=>{MA.position.set(o.x||0,Y0+(o.y||0),o.z||0);MA.rotation.set(o.rx||0,o.ry??.0,o.r??0,'YXZ');MA.userData.arm.rotation.z=o.a??0;MA.userData.ghost(o.g||0);FILL.intensity=0;INL.intensity=(o.g||0)*.16;INL.position.set(MA.position.x+.05,MA.position.y+.05,.32);HL3.intensity=.16;MA.visible=true};
// space: the whole asteroid, the mother ship, the Earth far away
const S4=new THREE.Scene();S4.background=new THREE.Color('#010103');S4.environment=m.studio;S4.environmentIntensity=.12;S4.add(m.stars());const AST=m.rock900();S4.add(AST);const SHIPH=m.hayabusa();S4.add(SHIPH);const MB=m.mascot();S4.add(MB);const SU4=sunny(S4,'#fff2e0',4.4,V(-6,3,5),V(0,0,0),1.3,30);S4.add(new THREE.HemisphereLight('#8fa3c0','#3a3028',.10));
const EARTH=mesh(new THREE.SphereGeometry(1,64,40),new THREE.MeshStandardMaterial({roughness:.6,map:tex(1024,512,(c,w,h)=>{c.fillStyle='#1c4f8f';c.fillRect(0,0,w,h);const r=rnd(6);for(let i=0;i<26;i++){c.fillStyle=['#4d7a3f','#7d7a48','#3f6d3c'][i%3];const x=r()*w,y=h*.2+r()*h*.6;for(let k=0;k<16;k++){c.beginPath();c.arc(x+(r()-.5)*130,y+(r()-.5)*90,10+r()*26,0,7);c.fill()}}c.fillStyle='rgba(255,255,255,.5)';for(let i=0;i<150;i++){c.beginPath();c.ellipse(r()*w,r()*h,30+r()*60,4+r()*9,r()*.5,0,7);c.fill()}c.fillStyle='#fff';c.fillRect(0,0,w,26);c.fillRect(0,h-30,w,30)})}),0,0,0,false);EARTH.receiveShadow=false;S4.add(EARTH);
// the control room
const S5=new THREE.Scene();S5.background=new THREE.Color('#141b22');S5.environment=m.studio;S5.environmentIntensity=.16;const CR=m.control();S5.add(CR);S5.add(new THREE.HemisphereLight('#9fc0dc','#1b222a',.55));const L5=new THREE.SpotLight('#a9d4f0',26,12,.9,.7,1.3);L5.position.set(0,2.6,-2.9);L5.target.position.set(0,.9,.8);S5.add(L5,L5.target);const W5=new THREE.SpotLight('#ffd6a0',34,14,.55,.7,1.3);W5.position.set(2.6,3.8,2.8);W5.target.position.set(0,.8,-.4);W5.castShadow=true;W5.shadow.mapSize.set(2048,2048);W5.shadow.normalBias=.02;S5.add(W5,W5.target);
const ENG=[['#e6eaec','#2b3440','#3a2618','#e2ab87',-1.62,0],['#3e6f9a','#2b3440','#1d1512','#b9805c',-.70,1],['#d9dde0','#39424e','#7a5a36','#e9b999',.70,0],['#59746a','#2b3440','#2a1a12','#c98f68',1.62,0]].map(([a,b,h,s,x,w])=>{const p=person({lod:0,shirt:a,pants:b,hair:h,skin:s,woman:!!w});p.position.set(x,0,-.02);p.rotation.y=PI;p.userData.x=x;S5.add(p);const c=G(),cm=M('#22282e',{roughness:.8});c.add(mesh(rbox(.50,.09,.48,.04),cm,0,.47,0),mesh(rbox(.46,.52,.07,.04),cm,0,.86,.27),mesh(cyl(.03,.03,.4),cm,0,.24,0),mesh(cyl(.26,.28,.04,24),cm,0,.03,0));c.position.set(x,0,.04);S5.add(c);p.userData.chair=c;return p});
const engSit=(p,o={})=>{sit(p,.47);const u=p.userData;p.position.y=0;u.spine.rotation.set(o.b??.12,0,0);u.head.rotation.set(o.n??-.10,o.t||0,0);p.updateWorldMatrix(true,true);const x=u.x;for(const i of[0,1])reach(p,i,V(x+(i?-1:1)*.14,.80,-.50))};
// the send key
const S6=new THREE.Scene();S6.background=new THREE.Color('#0b1015');S6.environment=m.studio;S6.environmentIntensity=.18;S6.add(new THREE.HemisphereLight('#9fc0dc','#1b222a',.5));const KB=m.enterKey();S6.add(KB,mesh(box(3,.02,3),M('#39434d',{roughness:.7}),0,-.045,0,false));const L6=new THREE.SpotLight('#ffdcae',2.8,3,.7,.6,1.4);L6.position.set(-.5,.8,-.15);L6.target.position.set(.1,0,0);L6.castShadow=true;L6.shadow.mapSize.set(2048,2048);L6.shadow.normalBias=.004;L6.shadow.camera.near=.1;S6.add(L6,L6.target);
const HND=person({lod:0,shirt:'#e6eaec',pants:'#2b3440',skin:'#e2ab87',grip:false});S6.add(HND);
// the capsule: 1 unit is 1 cm
const S7=new THREE.Scene();S7.background=new THREE.Color('#2a0c0c');S7.environment=m.studio;S7.environmentIntensity=.30;const GUT=m.gut(),CAP=m.capsule();S7.add(GUT,CAP);S7.add(new THREE.HemisphereLight('#ffd9cc','#4a1512',.55));const L7=new THREE.PointLight('#fff0dd',11,14,1.5);S7.add(L7);const KEY7=new THREE.DirectionalLight('#ffe8d8',1.0);KEY7.position.set(-3,5,8);S7.add(KEY7);S7.fog=new THREE.Fog('#2a0c0c',12,24);
const POL=mesh(new THREE.SphereGeometry(1,40,28),new THREE.MeshPhysicalMaterial({color:'#8e2430',roughness:.3,clearcoat:.8,emissive:'#ff3b30',emissiveIntensity:0}),0,0,0,false);S7.add(POL);
const S8=new THREE.Scene();S8.background=new THREE.Color('#c9b79f');S8.environment=m.studio;S8.environmentIntensity=.55;S8.fog=new THREE.Fog('#c9b79f',34,70);S8.add(new THREE.HemisphereLight('#fff3e0','#7a5a3c',.7));sunny(S8,'#ffe6c0',3.0,V(-14,22,16),V(0,0,0),18,80);S8.add(mesh(box(120,.5,80),new THREE.MeshStandardMaterial({map:(()=>{const t=m_pl();return t})(),roughness:.55}),0,-1.25,0,false));function m_pl(){const t=tex(512,512,(c,w,h)=>{const r=rnd(9);for(let j=0;j<4;j++){c.fillStyle=['#a8743f','#b07c46','#a06d3a','#b58149'][j];c.fillRect(0,j*128,w,128);for(let k=0;k<40;k++){c.fillStyle=`rgba(60,30,10,${.04+.08*r()})`;c.fillRect(r()*w,j*128+r()*128,80+r()*240,2)}c.fillStyle='rgba(40,20,5,.5)';c.fillRect(0,j*128,w,3)}},.03,.03);return t}
const SPN=m.spoon(),GLS=m.glass();SPN.position.set(0,-.38,0);GLS.position.set(3.0,4.0,-7.5);S8.add(SPN,GLS);
// you, grown up
const S9=new THREE.Scene();S9.background=new THREE.Color('#0a0e13');S9.environment=m.studio;S9.environmentIntensity=.10;S9.add(new THREE.HemisphereLight('#8fa9c4','#20160f',.35));const L9=new THREE.SpotLight('#ffe0b4',26,14,.6,.8,1.3);L9.position.set(-2.4,3.2,3.2);L9.target.position.set(0,1.1,0);S9.add(L9,L9.target);const B9=new THREE.SpotLight('#7fb2e6',60,14,.7,.7,1.3);B9.position.set(2.4,2.8,-2.8);B9.target.position.set(0,1.1,0);S9.add(B9,B9.target);const YOU=person({lod:0,shirt:YEL,pants:'#33507c',hair:'#2a1a12',skin:'#c68a62'});S9.add(YOU);const WINB=mesh(new THREE.PlaneGeometry(.34,.34),new THREE.MeshBasicMaterial({transparent:true,depthWrite:false,map:tex(256,256,c=>{const g=c.createRadialGradient(128,128,0,128,128,126);g.addColorStop(0,'rgba(120,24,26,1)');g.addColorStop(.62,'rgba(120,24,26,.95)');g.addColorStop(1,'rgba(120,24,26,0)');c.fillStyle=g;c.fillRect(0,0,256,256)})}),0,1.13,.150,false);S9.add(WINB);
/* ================= overlays ================= */
// the battery: sixteen blocks, one for each hour it was built for
function battery(left,p,o={}){if(p<=0)return;const x=120,y=300,w=840,h=104,n=16,q=ease(p);X.save();X.globalAlpha=q;X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=20*K;X.fillStyle='rgba(12,17,23,.92)';X.beginPath();X.roundRect(x*K,y*K,w*K,h*K,22*K);X.fill();X.shadowColor='transparent';X.beginPath();X.roundRect((x+w+4)*K,(y+30)*K,18*K,44*K,6*K);X.fill();X.strokeStyle='#fff';X.lineWidth=5*K;X.beginPath();X.roundRect(x*K,y*K,w*K,h*K,22*K);X.stroke();const cw=(w-32)/n;for(let i=0;i<n;i++){const k=clamp(left-i);X.fillStyle='rgba(255,255,255,.12)';X.beginPath();X.roundRect((x+16+i*cw+3)*K,(y+17)*K,(cw-6)*K,(h-34)*K,7*K);X.fill();if(k>0){X.globalAlpha=q*k;X.fillStyle=left<=4?'#ff5a3c':'#46d17a';X.fill();X.globalAlpha=q}}
  X.font=`800 ${50*K}px M`;X.textAlign='center';X.fillStyle='#fff';X.lineJoin='round';X.strokeStyle='rgba(8,12,16,.9)';X.lineWidth=12*K;if(o.txt){X.strokeText(o.txt,540*K,(y+h+74)*K);X.fillText(o.txt,540*K,(y+h+74)*K)}X.restore()}
// what the lander's camera sees
function finder(p){if(p<=0)return;X.save();X.globalAlpha=clamp(p);X.strokeStyle='rgba(255,255,255,.9)';X.lineWidth=7*K;const a=90,b=250,c=990,d=1340,l=110;for(const[x,y,sx,sy]of[[a,b,1,1],[c,b,-1,1],[a,d,1,-1],[c,d,-1,-1]]){X.beginPath();X.moveTo((x+sx*l)*K,y*K);X.lineTo(x*K,y*K);X.lineTo(x*K,(y+sy*l)*K);X.stroke()}X.restore()}
/* ================= pictures for the control room's big screen, taken by the lander's own camera ================= */
const pov=(up,t=0)=>{if(up){ma({r:PI});MA.visible=false;sun3(-7,2.6,3,4.6,4);const a=.5+.02*t;look(V(.1,Y0+.10,.1),V(-1.3,Y0+1.75+.05*sin(t),-1.25),74,.25)}else{ma({r:0});MA.visible=false;sun3(-6,4.5,5,5.2,2);look(V(.04,Y0+.05,-.02),V(.40,Y0-.14,.55),66,.12)}};
const grab=f=>{const c=document.createElement('canvas');c.width=768;c.height=512;f();const a=cam.aspect;cam.aspect=1.5;cam.updateProjectionMatrix();S3.updateMatrixWorld(true);const old=R.getSize(new THREE.Vector2());R.setSize(768,512);R.render(S3,cam);c.getContext('2d').drawImage(R.domElement,0,0,768,512);R.setSize(old.x,old.y);cam.aspect=a;const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;return t};
const SKYT=grab(()=>pov(true)),GRT=grab(()=>pov(false));const ORD=k=>tex(768,512,(c,w,h)=>{c.fillStyle='#0b1a26';c.fillRect(0,0,w,h);c.font='800 54px M';c.textAlign='center';c.fillStyle='#8fc3dc';c.fillText('NEW ORDER',w/2,150);c.fillStyle='#fff';c.font='800 92px M';c.fillText('SWING ARM',w/2,280);c.fillStyle=k?'#46d17a':YEL;c.beginPath();c.roundRect(234,340,300,84,18);c.fill();c.fillStyle='#17212b';c.font='800 50px M';c.fillText(k?'SENT':'READY',w/2,400)}),OR0=ORD(0),OR1=ORD(1);
const screen=t=>{CR.userData.screen.map=t;CR.userData.screen.needsUpdate=true};
/* ================= 1. a box, and a child inside it ================= */
const h0=[.62,cue(0,'box')+.0>1.0?cue(0,'box'):1.35];const HK=[.55,1.62,2.72,3.75,4.75].map(x=>x);
add(0,(t,k,u)=>{const q=kidAt(t,HK,{x0:-.55,d:.24});puffs(q.since);const e=ease(u);look(V(2.35-.25*e,.62,1.65).add(sway(t,.004)),V(BOX.position.x*.6+.12,.40,0),40);return{scene:S1}});
add(T(1),(t,k,u)=>{const q=kidAt(t,HK,{x0:-.55,d:.24});puffs(q.since);const c=BOX.position.x;look(V(c*.8+.30,.10,1.95).add(sway(t,.002)),V(c*.8-.02,.20,0),47);return{scene:S1}});
add(T(2),(t,k,u)=>{const q=kidAt(t,[...HK,cue(2,'moves')+.05],{x0:-.95,d:.24});puffs(q.since);look(V(BOX.position.x+1.75,.80,.42).add(sway(t,.004)),V(BOX.position.x,.42,0),38);return{scene:S1}});
add(T(3),(t,k,u)=>{const q=kidAt(t,[T(3)+.55,T(3)+1.6,T(3)+2.6,T(3)+3.7],{x0:-.42});puffs(q.since);const e=ease(u);look(V(-.35+.2*e,2.1-.2*e,2.7),V(-.12,.30,-.25),46);return{scene:S1}});
/* ================= 2. the car that won't ================= */
const drive=(t,push)=>{const u=DRV.userData;DRV.position.set(-.20,-.385+.0,.36);sit(DRV,.96);DRV.userData.hips.position.set(0,.965,0);u.legs.forEach((l,i)=>{l.a.rotation.set(-PI/2-.02,0,(i?1:-1)*.03);l.f.rotation.set(.50,0,0)});const e=push*(1+.04*sin(t*17));u.spine.rotation.set(.02+.20*e,0,0);u.head.rotation.set(.12*e,-.0,0);DRV.updateWorldMatrix(true,true);for(const i of[0,1])reach(DRV,i,V(.60,.99,.36+(i?-1:1)*.17*-1),V(i?.5:-.5,-.7,-.3))};
add(T(5),(t,k,u)=>{drive(t,ease((t-cue(5,'push')+.1)/.35));const e=ease(u);look(V(.35-.2*e,1.25,8.2-2.6*e).add(sway(t,.004)),V(.05*e,.72,0),40);return{scene:S2}});
add(T(6),(t,k,u)=>{drive(t,1);look(V(.35,.55,5.4-.3*u),V(.08,.62,0),44);return{scene:S2,post(){const q=pop(t,T(6)+.15,.3);const[a,b]=proj(V(.62,1.12,.8));arrow(a,b,a+230,b,q,{w:50,h:112,bg:YEL});const[c,d]=proj(V(-.40,1.0,.8));arrow(c,d,c-230,d,pop(t,cue(6,'nowhere')-.05,.3),{w:50,h:112,bg:'#ff5a3c'})}}});
/* ================= 3. the floor ================= */
add(T(7),(t,k,u)=>{const q=kidAt(t,[T(7)+.95,T(7)+9],{x0:-.1});puffs(q.since);look(V(BOX.position.x+1.55,.62,1.95-.2*u).add(sway(t,.003)),V(BOX.position.x+.05,.42,0),40);return{scene:S1}});
const fs=cue(8,'floor')+.05;
add(T(8)-.12,(t,k,u)=>{const q=kidAt(t,[fs+.55,fs+9],{x0:.1});puffs(q.since);const c=.18;look(V(c-.02,.12,2.35-.1*u),V(c-.05,.16,0),46);return{scene:S1,post(){const[x,y]=proj(V(BOX.position.x-.30,-.055,.30));arrow(x,y,x+380,y,pop(t,fs-.12,.3),{w:52,h:118,bg:'#46d17a'})}}});
/* ================= 4. slow, and snap ================= */
const dead=cue(10,'dead'),rip=cue(11,'rips');
add(T(9),(t,k,u)=>{const l=lerp(.45,-.54,ease((t-cue(9,'lean'))/(cue(9,'still')-cue(9,'lean')+.1)));kidAt(t,[T(9)+40],{x0:-.35,lean:l});puffs(9);look(V(-.40,.42,3.0-.15*u),V(-.40,.22,0),44);return{scene:S1,post(){const p=pop(t,cue(9,'holds')-.05);const[a,y]=proj(V(-.35-m.BX.L/2,-.0,.30)),[b]=proj(V(-.35+m.BX.L/2,0,.30));if(p>0){X.save();X.globalAlpha=p;X.strokeStyle='#46d17a';X.lineWidth=16*K;X.lineCap='round';X.beginPath();X.moveTo(a*K,(y+12)*K);X.lineTo(b*K,(y+12)*K);X.stroke();X.restore();pill('HELD',(a+b)/2,y+92,p,{s:52,bg:'#46d17a',fg:'#17212b'})}}}});
// he throws himself forward: in slow motion up to the stop, then the box goes on "rips"
const fz=t=>{const a=cue(10,'throw')-.1;return key(t,[[a,-.54],[dead-.02,.56]])};
const slide=t=>{const q=clamp((t-rip)/.75);return .42*(1-(1-q)**2)};
const fwd=(t)=>{const s=slide(t);kidAt(t,[T(9)+60],{x0:-.35+s,lean:fz(t)+hit(t-dead,-.06,24,8)});puffs(t-rip)};
add(T(10),(t,k,u)=>{fwd(t);look(V(-.36,.42+hit(t-dead,.012),2.85),V(-.36,.22,0),44);return{scene:S1}});
add(rip-.30,(t,k,u)=>{fwd(t);const s=slide(t);look(V(.35+.3*u,.12+hit(t-rip,.010),2.0),V(-.18+s*.8,.17,0),48);return{scene:S1}});
const SS=[cue(13,'snap')+.10,cue(15,'snap')+.10];
add(T(12),(t,k,u)=>{const q=kidAt(t,SS,{x0:-.2,d:.30});puffs(q.since);look(V(-.2+q.x*.6+.15,2.55,.95),V(-.15+q.x*.6,.2,0),42);return{scene:S1}});
add(T(14)-.03,(t,k,u)=>{const q=kidAt(t,SS,{x0:-.2,d:.30});puffs(q.since);look(V(BOX.position.x*.3+1.95,.50,.75),V(BOX.position.x*.5+.1,.42,0),40);return{scene:S1}});
/* ================= 5. the other box ================= */
const upside={r:PI};
add(T(16),(t,k,u)=>{ma({r:PI,ry:-.0});sun3(-7,3.6,4.5,4.6,3);const e=ease(u);look(V(-.55+.25*e,.34,2.1-.55*e),V(0,Y0+.10,0),42);return{scene:S3,under(){black(1-ease(k/.45))}}});
const g1=cue(20,'heavy')-.35;
add(T(17),(t,k,u,D)=>{const g=ease((t-g1)/.45),a=t>g1?-ease((t-g1-.35)/1.5)*PI*2:0;ma({r:0,ry:-.34+.24*u,g,a});sun3(-5,6,6,4.2,2);HL3.intensity=.5;FILL.intensity=.5;FILL.position.set(.8,.7,1.2);look(V(.03,Y0+.16,1.34-.12*ease((t-g1)/.8)),V(0,Y0-.01,0),36);return{scene:S3}});
/* ================= 6. where it is ================= */
const spaceOff=()=>{EARTH.visible=SHIPH.visible=MB.visible=false;AST.visible=true};
add(T(21),(t,k,u)=>{spaceOff();SHIPH.visible=true;SU4.position.set(-6,3,5);AST.position.set(.25,-.35,-1.2);AST.scale.setScalar(1);AST.rotation.set(.1,.3+t*.02,.12);SHIPH.scale.setScalar(.062);SHIPH.position.set(-.18,.88-.02*u,.55);SHIPH.rotation.set(.25,.5,.08);look(V(0,.35,4.6-.55*ease(u)),V(.02,.12,0),38);return{scene:S4,post(){pill('300,000,000 KM AWAY',540,330,pop(t,cue(21,'three')-.05),{s:60,bg:'rgba(14,20,28,.9)'})}}});
const mv=cue(21,'million')+.35;
add(mv,(t,k,u)=>{spaceOff();SHIPH.visible=MB.visible=true;AST.position.set(.4,-3.6,-6);AST.scale.setScalar(4.2);AST.rotation.set(.1,1.3,.1);SHIPH.scale.setScalar(.5);SHIPH.position.set(-.15,1.15+.10*u,-.6);SHIPH.rotation.set(.3,.45,.1);MB.scale.setScalar(1.25);MB.position.set(.10,.52-.55*u,.5);MB.rotation.set(.3+.4*u,.3,-.2-.5*u);MB.userData.ghost(0);look(V(0,.30,3.4),V(0,.10,0),40);return{scene:S4}});
add(T(22),(t,k,u)=>{ma({y:1.02-.50*u,x:-.12+.1*u,r:.5-.6*u,ry:.4,rx:.3});sun3(-5,5,6,4.8,3);look(V(.10,.22,1.9),V(-.03,Y0+.72-.3*u,0),50);const left=16*ease((t-T(22)-.05)/.7);return{scene:S3,post(){battery(left,pop(t,T(22)),{txt:t>T(23)?'16 HOURS':''})}}});
/* ================= 7. it hits, it tumbles, it ends up on its head ================= */
const hx=T(24)+.30,tb=T(26);
add(T(24)-.10,(t,k,u)=>{const b=t-hx;let o;if(b<0)o={x:-.95+.9*b,y:.02-1.5*b,r:-.9-2.2*b,z:0,rx:.2};else{const q=clamp(b/(tb-hx)),x=-.95+.95*q;const arc=Math.abs(sin(PI*clamp(q*2.0,0,2)))*(q<.5?.42:.20);o={x,y:.045+arc,r:lerp(-.9,-PI/2-2*PI,q**.95),z:0,rx:.2*(1-q)}}ma({ry:.05,...o});sun3(-6,4.2,5,4.8,3);look(V(-.10,.30+hit(b,.03),2.3).add(V(o.x*.5,0,0)),V(o.x*.82,.36+o.y*.35,0),46,hit(b,.03));return{scene:S3}});
const up1=cue(26,'arm')+.30,l1=cue(27,'head')-.05;
const roll=(t,a,b,r0,r1,hgt)=>{const q=clamp((t-a)/(b-a));return{r:lerp(r0,r1,q),y:hgt*4*q*(1-q),q}};
add(tb,(t,k,u)=>{const a=t<up1?key(t,[[tb+.1,PI/2],[up1-.45,PI/2+.8]])-(t>up1-.42?3.6*clamp((t-up1+.42)/.42)**2:0):PI/2+.8-3.6;const f=roll(t,up1,l1,-PI/2,-PI,.30);const side=.05*(1-f.q);ma({ry:.0,r:f.r,y:f.y+side,x:.10*f.q,g:t<up1+.2?ease((t-tb-.05)/.25):1-ease((t-up1-.2)/.6),a});sun3(-6,4.6,5,4.8,2.2);HL3.intensity=.35;look(V(.05,.26,1.55),V(.03,Y0+.12+f.y*.5+hit(t-l1,.01),0),40);return{scene:S3}});
add(l1+.42,(t,k,u)=>{ma({r:PI,x:0});sun3(-6,4.6,5,4.8,2.2);look(V(.0,Y0+.06,.92-.10*u),V(0,Y0+.015,0),34);return{scene:S3}});
/* ================= 8. the sky, where the ground should be ================= */
const sees=cue(28,'sees')-.15;
add(T(28),(t,k,u)=>{ma({r:PI});sun3(-6,4.2,5,4.6,2.2);const e=ease(u);look(V(.30-.1*e,Y0+.42-.05*e,.72),V(.03,Y0+.06,.05),34);return{scene:S3}});
add(sees,(t,k,u)=>{pov(true,k);return{scene:S3,post(){finder(pop(t,sees+.05))}}});
/* ================= 9. nobody can reach it ================= */
add(T(29),(t,k,u)=>{ma({r:PI});sun3(-7,3.0,3.5,4.6,9);const e=ease(u);look(V(.6+.8*e,.9+1.3*e,3.0+4.2*e),V(.0,.15+.4*e,-.4),44);return{scene:S3}});
/* ================= 10. Germany ================= */
add(T(30),(t,k,u)=>{screen(t<cue(30,'send')-.1?SKYT:OR0);ENG.forEach((p,i)=>engSit(p,{n:-.16,t:[-.15,.05,-.05,.15][i]*-1,b:.05+.02*sin(t*.8+i)}));look(V(.0,1.72,4.3-.7*ease(u)),V(0,1.62,-2),47);return{scene:S5}});
const prs=cue(31,'arm')+.18;
add(T(31)-.10,(t,k,u)=>{const d=t<prs?.085*(1-ease((t-prs+.24)/.22)):0,dn=t>prs-.02?ease((t-prs+.03)/.05)*(1-.8*ease((t-prs-.35)/.2)):0;KB.userData.send.position.y=.006-.007*dn;const kp=KB.userData.send.position;HND.position.set(.0,0,0);HND.position.set(.40,-1.16,.52);HND.rotation.y=PI;HND.userData.spine.rotation.x=.18;HND.updateWorldMatrix(true,true);reach(HND,1,V(kp.x-.007,.090+d-.007*dn,.094-.35*d),V(.35,.75,.55));HND.userData.arms[0].a.rotation.x=.3;look(V(-.10,.21,.25-.02*u),V(kp.x+.005,.018,.02),36);return{scene:S6}});
/* ================= 11. eighteen minutes ================= */
const EV=V(-1.05,-1.65,0),AV=V(1.0,1.95,-3);
add(T(32),(t,k,u,D)=>{spaceOff();EARTH.visible=true;SU4.position.set(-6,2,4);EARTH.position.copy(EV);EARTH.scale.setScalar(.72);EARTH.rotation.set(.3,1.2+t*.03,.2);AST.position.copy(AV);AST.scale.setScalar(.30);AST.rotation.set(.1,.6,.12);look(V(0,0,9.4),V(0,0,0),40);const q=clamp((k-.15)/(D-.35));return{scene:S4,post(){const[x0,y0]=proj(EV.clone().add(V(.45,.75,0))),[x1,y1]=proj(AV.clone().add(V(-.22,-.38,0)));X.save();X.setLineDash([4*K,26*K]);X.lineCap='round';X.strokeStyle='rgba(255,255,255,.4)';X.lineWidth=8*K;X.beginPath();X.moveTo(x0*K,y0*K);X.lineTo(x1*K,y1*K);X.stroke();X.setLineDash([]);const x=lerp(x0,x1,q),y=lerp(y0,y1,q);for(let i=0;i<4;i++){X.globalAlpha=[1,.55,.3,.14][i];X.strokeStyle=YEL;X.lineWidth=(13-2*i)*K;const a=Math.atan2(y1-y0,x1-x0);X.beginPath();X.arc((x-cos(a)*i*44)*K,(y-sin(a)*i*44)*K,(46-4*i)*K,a-.75,a+.75);X.stroke()}X.restore();pill(`${Math.round(18*q)} MIN`,340,620,pop(t,T(32)+.15),{s:104,bg:YEL,fg:'#17212b'})}}});
/* ================= 12. day, night, dawn: six hours gone ================= */
const dayN=(t,a,b)=>{const q=clamp((t-a)/(b-a));const an=lerp(.62,2.0*PI+.60,q),y=sin(an),x=-cos(an);sun3(x*8,Math.max(.25,y*7),4.6,y>0?4.8*clamp(y*7):0,3);HL3.intensity=y>0?.16:.10;return y};
const swg=end(33)+.32;
add(T(33),(t,k,u,D)=>{ma({r:PI});dayN(t,T(33)-.1,end(33)-.25);look(V(.35,.40,1.9-.12*u),V(0,Y0+.10,0),42);const left=16-6*ease((t-T(33)-.1)/(end(33)-T(33)-.1));return{scene:S3,post(){battery(left,pop(t,T(33)-.1,.2),{txt:left<10.2?'10 LEFT':''})}}});
/* ================= 13. the arm swings, and stops dead ================= */
const stop_=()=>cue(35,'dead')+.02,stop=stop_(),spin=stop_()-cue(34,'swings')+.05,land=T(37)-.25;
const armA=t=>t<stop-spin?key(t,[[swg+.12,0],[stop-spin,.95]]):.95-(PI*7+.6)*clamp((t-stop+spin)/spin)**2.4;
const low=()=>{sun3(-7,2.7,4.4,5.0,2.4);HL3.intensity=.26};
add(swg,(t,k,u)=>{const f=t>stop?fly(t):{r:-PI,y:0,x:0};ma({r:f.r,y:f.y,x:f.x,g:ease((t-swg-.05)/.4),a:armA(t)});low();pebbles(t);HL3.intensity=.42;INL.intensity=.22;look(V(.04,Y0+.06+hit(t-stop,.012,30,9),1.18-.10*ease(u)),V(0,Y0-.02+hit(t-stop,.012,30,9),0),34);return{scene:S3}});
/* ================= 14. it goes ================= */
const fly=t=>{const q=clamp((t-stop)/(land-stop));return{r:-PI-PI*lerp(q,ease(q),.25),y:.62*4*q*(1-q),x:.12*q-.06*0,q}};
const RKS=[];{const r=rnd(77),mt=M('#5d564e',{roughness:.95});for(let i=0;i<16;i++){const o=mesh(m.lump(40+i,1),mt);o.scale.setScalar(.006+.013*r());o.userData={x:(r()-.5)*.42,z:.02+(r()-.5)*.36,v:.03+.09*r(),vx:(r()-.5)*.07,s:r()*3};o.visible=false;S3.add(o);RKS.push(o)}}
const pebbles=t=>{const b=t-stop;for(const o of RKS){const d=o.userData;o.visible=b>0;o.position.set(d.x+d.vx*b,m.gh(d.x,d.z)+.004+d.v*b,d.z+.12*0);o.rotation.set(b*d.s,b*.7*d.s,0)}};
add(stop+.42,(t,k,u)=>{const f=fly(t);ma({r:f.r,y:f.y,x:f.x});pebbles(t);low();FILL.intensity=.35;FILL.position.set(.9,.5,1.4);look(V(-.12+.10*u,.13,1.72),V(.03,Y0+.12+f.y*.60,0),46);return{scene:S3}});
const mid=lerp(stop,land,.60);
add(mid,(t,k,u)=>{const f=fly(t);ma({r:f.r,y:f.y,x:f.x});pebbles(t);low();FILL.intensity=.5;FILL.position.set(-.6,.8,1.5);const b=t-land;look(V(.52-.06*u,.42+f.y*.35,1.35),V(f.x*.7,Y0+f.y*.72+hit(b,.008,18),0),38);return{scene:S3,post(){}}});
const rk0=()=>RKS.forEach(o=>o.visible=false);
/* ================= 15. the ground ================= */
const sg=cue(38,'see')-.12;
add(sg,(t,k,u)=>{rk0();pov(false);cam.position.x+=.01*k;return{scene:S3,post(){finder(pop(t,sg+.03))}}});
const eg=end(38)+.42;
add(eg,(t,k,u)=>{screen(GRT);ENG.forEach((p,i)=>{const s=ease((k-.25-.18*[1,0,2,3][i])/.7);engSit(p,{n:-.16,b:.10-.06*s});if(i===1||i===2){const uu=p.userData;p.position.z=-.02+.10*s;uu.chair.position.z=.04+.34*s;uu.hips.position.y=lerp(.56,.95,s);for(const l of uu.legs){l.a.rotation.x=lerp(-PI/2+.06,0,s);l.f.rotation.x=lerp(PI/2-.06,0,s)}uu.spine.rotation.x=lerp(.1,-.03,s);p.updateWorldMatrix(true,true);if(i===2){const h=uu.head.localToWorld(V(0,.16,0)),x=uu.x;if(s>.02)for(const j of[0,1])reach(p,j,V(x+(j?-1:1)*.14,.80,-.50).lerp(h.clone().add(V((j?-1:1)*.13,.05,.03)),ease((s-.2)/.8)),V((j?1:-1)*1,.1,-.1))}else for(const j of[0,1])reach(p,j,V(uu.x+(j?-1:1)*.14,.80,-.50).lerp(V(uu.x+(j?-1:1)*.16,.82,-.52),s))}else p.position.z=-.02});look(V(.0,1.66,3.7-.35*ease(u)),V(0,1.66,-2),47);return{scene:S5}});
/* ================= 16. seventeen ================= */
add(T(39),(t,k,u,D)=>{ma({r:0,x:.06});for(const p of ENG){p.position.z=-.02;p.userData.chair.position.z=.04}const e=ease(u);const s=lerp(1.0,.0,ease((t-cue(40,'seventeen')-.35)/1.5));sun3(-7,lerp(3.0,.5,1-s),4.6,4.8*clamp(s*1.6),6);HL3.intensity=.16*s+.03;look(V(-.6-.35*e,.42+.45*e,2.0+2.2*e),V(.04,.22+.12*e,0),42);const l=16*(1-ease((t-T(39)-.1)/(end(39)-T(39)+.05)));return{scene:S3,post(){const p=pop(t,T(39)-.0,.2)*(1-ease((t-end(40)-.55)/.4));battery(l,p,{txt:t<T(40)?'BUILT FOR 16':''});if(t>T(40)-.02)pill('17 HOURS',540,540,pop(t,cue(40,'seventeen')-.06)*(1-ease((t-end(40)-.55)/.4)),{s:96,bg:YEL,fg:'#17212b'})},under(){black(ease((t-end(40)-.55)/.5))}}});
/* ================= 17. small enough to swallow ================= */
add(T(41),(t,k,u)=>{S8.add(CAP);CAP.position.set(.05,.32,0);CAP.rotation.set(0,.42+.10*u,.02);CAP.userData.set(.30,0);const e=ease(u);look(V(1.6+1.0*e,5.6-.8*e,15-2.2*e),V(.2,.7,-.5),38);return{scene:S8,under(){black(1-ease(k/.3))}}});
/* the magnet: drawn back slowly, let go, it hits the stop, and the capsule jumps */
const KN=[cue(42,'knocks')+.02,tl[42].words.filter(w=>w[0].toLowerCase().startsWith('knocks'))[1][1]+.02,cue(42,'crawls')-.05,cue(42,'crawls')+.62,cue(42,'crawls')+1.18];
const knock=(t,s,d)=>{let x=0,n=-1;s.forEach((q,i)=>{const k=clamp((t-q)/.30);x+=d*(1-(1-k)**2);if(t>=q)n=i});const nx=s[n+1],pv=s[n];let p;const A=-.10,B=.34;if(nx!==undefined&&t>nx-.09)p=lerp(A,B,clamp((t-nx+.09)/.09)**1.6);else{const a=pv===undefined?(s[0]-.9):pv+.05,b=(nx??a+.9)-.12;p=lerp(pv===undefined?.1:B,A,ease((t-a)/Math.max(.12,b-a)))}return{x,p,since:pv===undefined?9:t-pv}};
const inGut=(t,s,x0,d)=>{S7.add(CAP);const q=knock(t,s,d),x=x0+q.x;const y=m.gy(x)-(1.12-.55)+.10;CAP.position.set(x,y,-.05);CAP.rotation.set(0,0,.13*cos(x*.33));CAP.userData.set(q.p,0);L7.position.set(x+1.6,y+1.2,1.6);return{...q,x,y}};
POL.scale.set(.36,.27,.30);
add(T(42),(t,k,u)=>{POL.visible=false;const q=inGut(t,KN,-1.6,.46);look(V(q.x*.8+.2,q.y*.6+.35+hit(q.since,.02),10-.7*u),V(q.x*.8,q.y*.6-.15,0),38);return{scene:S7}});
const pa=cue(43,'search');const K3=[T(43)+.35,T(43)+.95,T(43)+1.55,T(43)+2.2,T(43)+2.9];
add(T(43),(t,k,u)=>{const px=3.7;POL.visible=true;POL.position.set(px,m.gy(px)-.80,-.55);const g=ease((t-cue(43,'disease')+.35)/.3);POL.material.emissiveIntensity=.75*g;const q=inGut(t,K3,-.2,.42);look(V(1.2+1.15*ease(u),.6,10),V(1.2+1.15*ease(u),.0,0),38);return{scene:S7,post(){if(g>0){const[x,y]=proj(POL.position);X.save();X.strokeStyle=YEL;X.lineWidth=11*K;X.globalAlpha=g;X.beginPath();X.arc(x*K,y*K,(118+60*(1-g))*K,0,7);X.stroke();X.restore()}}}});
/* ================= 18. you, inside the box; the box, inside you ================= */
add(T(44),(t,k,u)=>{const q=kidAt(t,[T(44)+.55,T(44)+1.45,T(44)+9],{x0:-.35,d:.2});puffs(q.since);look(V(BOX.position.x+1.95,.60,.62-.1*u),V(BOX.position.x,.44,0),40);return{scene:S1}});
const EK=[T(45)+.75,T(45)+1.45,cue(45,'inside')+.10,cue(45,'you')+.05,cue(45,'you')+.95];
add(T(45),(t,k,u)=>{const p=YOU.userData;p.spine.rotation.x=.0+.006*sin(t*1.6);const lk=ease((t-cue(45,'inside'))/.5);p.head.rotation.set(.34*lk,0,0);S9.add(CAP);const q=knock(t,EK,.022);const x=-.06+q.x;CAP.scale.setScalar(.058);CAP.position.set(x,1.13+.008*sin(x*40),.185);CAP.userData.set(q.p,0);CAP.rotation.set(0,-.0,0);CAP.userData.set(q.p,0);const e=ease(u);look(V(0,1.34-.10*e,2.55-.75*e),V(0,1.27-.07*e,0),38);return{scene:S9,under(){},post(){CAP.scale.setScalar(1);const[px,py]=proj(V(x,1.13,.18));const r=190*K*(1+.25*exp(-q.since*5));const g=X.createRadialGradient(px*K,py*K,0,px*K,py*K,r);g.addColorStop(0,'rgba(255,206,70,.42)');g.addColorStop(1,'rgba(255,206,70,0)');X.fillStyle=g;X.fillRect(0,0,W,H);black(ease((t-end(45)-.75)/.35))}}});
window.EV={HK,fs,dead,rip,SS,hx,up1,l1,prs,swg,stop,spin,land,eg,KN,K3,EK,sg,car:T(5)};
run(shots,end(45)+1.15);
