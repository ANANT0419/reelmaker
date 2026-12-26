// "Tow me home": two dead engines, another jet, a rope. One idea: up high the rope can't save you, so both planes sink into thicker air.
// Every frame is a pure function of time. On screen: captions, and one number, the height. Two arrows, once, for the one sum that matters.
import * as THREE from 'three';
import {V,clamp,ease,lerp,seg,rnd,M,tex,box,merged,mesh,cyl,reach} from '/lib/kit.js';
import {K,W,H,X,R,cam,look,mix,cue,end,pill,proj,arrow,hot,run,tl} from '/lib/stage.js';
import {person} from '/lib/body.js';
import {jet,paint,elev,engines,wind,halo,puff} from './planes.js';
import {S,SUN,world} from './world.js';
import {rope,drawRope,drogue,hook,dots,air,CK,crew,CB,LA,LB,RW} from './models.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos,exp=Math.exp,FT=.3048;cam.far=90000;
hot('dead','150','ocean','20','minutes','hour','another','tow','rope','catch','wings','gentle','4','tons','thinner','thumb','tight','falling','both','thin','air','not','scariest','down','together','30000','20000','thicker','harder','10000','stops','flying','nobody','nasa','really','catching','go','glider','one','try');
const pop=(t,a,d=.16)=>clamp((t-a)/d);
const T=i=>tl[i].s-.05,shots=[],add=(t,draw)=>shots.push({t,draw});
const sway=(t,a,s=1)=>V(sin(t*1.7*s)+.5*sin(t*3.1*s+1),sin(t*1.3*s+2)+.5*sin(t*2.7*s),cos(t*1.5*s)).multiplyScalar(a);
const kick=(k,a=.5)=>k>0&&k<.7?V(0,cos(k*58)*a,sin(k*71)*a).multiplyScalar(exp(-k*8)):V(0,0,0);
/* ---------- the two planes: ours has the blue tail, the one that helps has the orange tail ---------- */
const Z=.65,MY=jet('#1b62c9'),TW=jet('#f4761a');for(const p of[MY,TW]){p.scale.setScalar(Z);p.rotation.order='YZX';S.add(p)}
hook.scale.setScalar(1/Z);hook.position.set(26.55,-.78,0);MY.add(hook);
const NOSE=V(26.55+1.26/Z,-.78,0),TAIL=V(-31.6,1.75,0);const w3=(p,v)=>p.localToWorld(v.clone());
const over=(z,y,lift,L)=>{const P=[];for(let i=0;i<=10;i++){const x=L-i/10*2*L;P.push(V(x,y+lift*exp(-(((x+1)/(L*.38))**2))-(x<0?lift*.35*clamp(-x/L):0),z))}return P};
const aw=wind([-24,-19.5,-15,-10.8,-6.5,6.5,10.8,15,19.5,24].map(z=>over(z,.7+Math.abs(z)*.07,2.1,36)),.12,'#bfeaff');MY.add(aw);
const smk=[];for(let i=0;i<14;i++){const m=puff('#8d9299');S.add(m);smk.push(m)}
const tyre=[];for(let i=0;i<16;i++){const m=puff('#e6e3de');S.add(m);tyre.push(m)}
// speed over the sea, in metres a second; the film's clock is squeezed, the planes' speed is not
const RUN=t=>t*215;
// height of our plane in feet: the one number of the story
const f0=T(13),f1=cue(22,'thirty'),f2=cue(23,'twenty'),f3=cue(26,'ten'),fs=cue(27,'stops')+.12;
const HT=t=>{const P=[[0,33000],[f0,31200],[f1,30050],[f2,20300],[f3,10900]];if(t>=f3){const u=clamp((t-f3)/(fs-f3));return 10000+900*(1-u)**2.2}let i=0;while(i<P.length-2&&t>P[i+1][0])i++;const a=P[i],b=P[i+1];return lerp(a[1],b[1],(t-a[0])/(b[0]-a[0]))};
function height(t,p=1){if(p<=0)return;const hold=clamp((t-fs)/.2),ft=Math.round(HT(t)/10)*10,x=540,y=300;X.save();X.globalAlpha=clamp(p);const s=1+.16*sin(clamp((t-fs)/.35)*PI);X.translate(x*K,y*K);X.scale(s,s);X.shadowColor='rgba(0,0,0,.35)';X.shadowBlur=22*K;X.fillStyle=hold>.5?'#1f9d55':'rgba(14,22,31,.92)';X.beginPath();X.roundRect(-330*K,-82*K,660*K,164*K,36*K);X.fill();X.shadowColor='transparent';X.fillStyle='#fff';X.textBaseline='middle';X.textAlign='right';X.font=`800 ${104*K}px M`;const str=ft.toLocaleString('en-US');X.fillText(str,118*K,6*K);X.textAlign='left';X.font=`800 ${56*K}px M`;X.fillText('FT',138*K,20*K);
 X.fillStyle=hold>.5?'#fff':'#ff5a48';X.beginPath();if(hold>.5){X.strokeStyle='#fff';X.lineWidth=15*K;X.lineCap=X.lineJoin='round';X.moveTo(236*K,4*K);X.lineTo(256*K,26*K);X.lineTo(294*K,-24*K);X.stroke();X.beginPath()}else{const q=((t*1.6)%1)*10-5;X.moveTo(232*K,(-22+q)*K);X.lineTo(294*K,(-22+q)*K);X.lineTo(263*K,(28+q)*K)}X.fill();X.restore();X.globalAlpha=1}
/* ---------- put things back to a known state ---------- */
function reset(){for(const o of[MY,TW,rope,drogue,dots,CK,CB,RW])o.visible=false;aw.userData.set(0,0);smk.forEach(m=>m.visible=false);tyre.forEach(m=>m.visible=false);LA.intensity=LB.intensity=0;hook.visible=true;MY.userData.parts.gear.visible=TW.userData.parts.gear.visible=false}
function pose(p,o){p.visible=true;p.position.copy(o.pos||V(0,0,0));p.rotation.set(o.roll||0,o.yaw||0,o.pitch||0);p.updateMatrixWorld(true)}
const bob=(t,a=.25)=>V(0,sin(t*1.5)*a,cos(t*.9)*a*.7);
const me=(t,o={})=>{pose(MY,{pitch:-.045,...o});engines(MY,t,o.l||0,o.r||0,o.fl??t*1.6,o.fr??t*1.4)};
const him=(t,o={})=>{pose(TW,{pos:V(128,13,0),pitch:-.045,...o});engines(TW,t,o.pw??.55,o.pw??.55,t*26,t*26+1)};
let LN=null;const line=(t,sag=3,o={})=>{LN=[t,sag,o]};
const flush=()=>{if(!LN)return;const[t,sag,o]=LN;LN=null;const b=o.to||w3(MY,NOSE),a=w3(TW,TAIL);const c=drawRope(a,b,sag,{t,...o});if(o.ring!==false){drogue.visible=true;drogue.position.copy(b);const u=c.getPoint(.985).sub(b).normalize();drogue.quaternion.setFromUnitVectors(V(1,0,0),u)}};
// the cockpit sits in our plane's nose; the outside of our own plane is hidden from in here
const inCockpit=(t,o={})=>{pose(MY,{pitch:-.045,...o});MY.visible=false;CK.visible=true;CK.position.copy(MY.localToWorld(V(21.6,-.55,0)));CK.quaternion.copy(MY.quaternion);CK.updateMatrixWorld(true);LA.position.copy(CK.localToWorld(V(.1,1.85,.2)));LA.intensity=.9;LB.position.copy(CK.localToWorld(V(.75,1.3,-.2)));LB.intensity=.5;return crew(o)};
const lookIn=(p,q,f,roll=0)=>{const P=CK.localToWorld(p.clone()),Q=CK.localToWorld(q.clone());look(P,Q,f,roll)};
const ckWorld=(t,o={})=>{flush();world(HT(t)*FT,RUN(t),t,{at:CK.position.clone().add(V(0,1,0)),size:2.6,env:.72,hi:.95,ki:2.7,...o})};
const out=(t,o={})=>{flush();world(HT(t)*FT,RUN(t),t,{size:32,...o})};
const E0=V(6.6,-3.25,9.4); // middle of the right engine's fan, in the plane's own units
/* ================= 1. dead engines ================= */
const dead=cue(0,'dead')-.04;
add(0,(t,k,u)=>{reset();const f=Math.max(0,1-t/.35);me(t,{pos:bob(t,.1),r:f*.9*(.6+.4*sin(t*70)),fr:-(26*.45*(1-exp(-t/.45))+t*1.6)});const e=w3(MY,E0);smk.forEach((m,i)=>{const q=((t*.9+i/14)%1);m.visible=true;m.position.set(e.x-3.4-q*20,e.y+q*1.2+sin(i*5)*.2*q,e.z+sin(i*3)*.5*q);m.scale.setScalar(1.3+5*q);m.material.opacity=.5*(1-q)**1.5*clamp(q*6);m.material.rotation=i});look(e.clone().add(V(8.6-u*.7,.9,4.6+.2*u)).add(sway(t,.03)),e.clone().add(V(-2.0,.35,-1.5)),43);out(t,{at:e,size:22});return{scene:S}});
add(dead,(t,k,u)=>{reset();const p=.1+.9*ease((t-dead+.02)/.28);inCockpit(t,{hand:'lever',throttle:p,nod:.18,look:-.18,fo:{nod:.2,look:.35}});lookIn(V(-.42+.05*u,1.42,.12).add(sway(t,.004)),V(.66,.70,-.02),50);ckWorld(t);return{scene:S}});
/* ================= 2. the ocean, the people ================= */
const ppl=cue(1,'with')-.05;
add(T(1),(t,k,u)=>{reset();me(t,{pos:bob(t)});look(V(-74,66-6*u,40).add(sway(t,.2)),V(34,-26,-4),47);out(t,{clouds:.9});return{scene:S}});
const CBP=V(0,0,0);
add(ppl,(t,k,u)=>{reset();CB.visible=true;CB.position.copy(CBP);CB.updateMatrixWorld(true);LA.position.set(-1.0,1.7,0);LA.intensity=4.2;LB.position.set(-4.6,1.7,0);LB.intensity=4;look(V(1.05-.18*u,1.42,.10).add(sway(t,.006)),V(-3.4,.93,0),62);world(9400,RUN(t),t,{at:V(-3,0,0),size:9,ki:0,hi:1.0,env:.55,clouds:0});return{scene:S}});
/* ================= 3. twenty minutes of glide, an hour to land: one picture, true to scale along the line ================= */
const mA=T(2),mB=T(3),LAND=750000,GL=190000;
add(mA,(t,k,u)=>{reset();const q=ease((t-cue(2,'glide')+.1)/(cue(2,'minutes')+.35-cue(2,'glide'))),z=ease((t-mB+.18)/.95);const cz=lerp(480000,795000,z),cx=lerp(41000,202000,z);const s=1;cam.near=1000;cam.far=3e6;look(V(cx-lerp(1000,1000,z),cz,0),V(cx,0,0),lerp(46,86,z),PI/2);cam.near=1000;cam.updateProjectionMatrix();U0(t);return{scene:S,post(){const P=x=>{const[a,b]=proj(V(x,0,0));return[a*K,b*K]};const a=P(-20000),b=P(-20000+GL*Math.max(.02,q));X.lineCap='round';const dash=(p,r,c,w,d)=>{X.setLineDash(d||[]);X.strokeStyle=c;X.lineWidth=w*K;X.beginPath();X.moveTo(...p);X.lineTo(...r);X.stroke();X.setLineDash([])};if(z>.02){X.globalAlpha=clamp(z*2);dash(b,P(lerp(GL,LAND-20000,ease((t-mB-.1)/.8))-10000),'rgba(255,255,255,.85)',9,[4*K,30*K]);X.globalAlpha=1}dash(a,b,'rgba(10,16,24,.75)',30);dash(a,b,'#ffd23f',18);
   if(q>.96){const r=30*K,[x,y]=b,v=pop(t,cue(2,'minutes')+.33);X.save();X.translate(x,y);X.scale(.6+.4*v,.6+.4*v);for(const[c,w]of[['#fff',26],['#e23b2c',15]]){X.strokeStyle=c;X.lineWidth=w*K;X.beginPath();X.moveTo(-r,-r);X.lineTo(r,r);X.moveTo(r,-r);X.lineTo(-r,r);X.stroke()}X.restore()}
   plan(a[0]+(b[0]-a[0])*0,a[1],lerp(1.9,1.35,z));cam.near=.05;cam.far=90000;cam.updateProjectionMatrix()}}});
function U0(t){world(0,0,t,{clouds:0,land:LAND,map:1,low:.4})}
function plan(x,y,m){const w='#fff';X.save();X.translate(x,y);X.scale(m,m);X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=14*K;const poly=(P,c)=>{X.fillStyle=c;X.beginPath();P.forEach(([a,b])=>X.lineTo(a*K,b*K));X.closePath();X.fill()};for(const s of[1,-1]){poly([[s*7,-16],[s*64,20],[s*64,31],[s*7,14]],w);poly([[s*4,46],[s*26,61],[s*26,69],[s*3,64]],'#1b62c9')}X.fillStyle=w;X.beginPath();X.roundRect(-9*K,-72*K,18*K,138*K,9*K);X.fill();X.restore()}
/* ================= 4. the idea ================= */
const an=cue(4,'another')-.12;
const faceCam=(t,u,f=33,d=0,dy=0)=>{const h=CK.worldToLocal(crewHead());lookIn(V(1.02-d,1.24,h.z+.30-.05*u).add(sway(t,.004)),h.clone().add(V(0,-.045+dy,.02)),f)};
let HD=null;const crewHead=()=>HD.localToWorld(V(0,.11,.05));
const face=(t,u,o={},f,d,dy=0)=>{const c=inCockpit(t,o);HD=c.userData.head;HD.updateWorldMatrix(true,false);faceCam(t,u,f,d,dy);ckWorld(t,{hi:.8,...(o.w||{})})};
add(T(4),(t,k,u)=>{reset();face(t,u,{nod:lerp(.1,-.12,ease((t-an+.45)/.4)),look:lerp(.15,-.05,ease((t-an+.45)/.4)),fo:{look:.1}},34);return{scene:S}});
const back=(t,o={})=>lookIn(V(-.86,1.45,-.17).add(sway(t,o.sw??.005)),V(1.2,o.y??1.19,-.24),o.f??60);
add(an,(t,k,u)=>{reset();const q=ease((t-an)/1.15);him(t,{pos:V(lerp(62,125,q),lerp(17,-.5,q),lerp(17,-1,q)),roll:-.32*sin(q*PI),pw:.6});inCockpit(t,{nod:-.1,fo:{nod:-.12,look:.05}});back(t);ckWorld(t);return{scene:S}});
/* ================= 5. rope out, and the catch ================= */
const ctch=cue(6,'catch')+.04;
const chase=(t,u,o={})=>look(V(-84,34,13).add(V(6*u,-2*u,0)).add(sway(t,.22)),V(o.x??52,o.y??1,0),o.f??44);
add(T(5),(t,k,u)=>{reset();me(t,{pos:bob(t)});him(t,{pos:V(136-8*ease(u),13,1.5).add(bob(t+2))});const L=ease((t-cue(5,'trailing')+.55)/1.2);const a=w3(TW,TAIL);const e=a.clone().lerp(w3(MY,NOSE).add(V(9,2.5,2.2)),Math.max(.03,L));e.add(V(0,sin(t*3.1)*.8,cos(t*2.3)*.9).multiplyScalar(L));line(t,4*L,{to:e,wob:.7*L,px:7});drogue.scale.setScalar(1.8);chase(t,u);out(t);return{scene:S}});
add(T(6),(t,k,u)=>{reset();me(t,{pos:V(0,0,0)});him(t,{pos:V(128,13,0)});const n=w3(MY,NOSE),q=1-ease((t-T(6))/(ctch-T(6))),b=t-ctch;const e=n.clone().add(V(4.2*q+.02,1.5*q*cos(t*5)+.5*q,1.5*q*sin(t*4.2+.5)));line(t,b<0?6:5.2,{to:e,wob:.35+.5*exp(-Math.max(0,b)*3)*(b>0?1:0),k:9,px:9});drogue.scale.setScalar(1);look(n.clone().add(V(3.4-.6*u,2.6,8.6-.7*u)).add(sway(t,.04)).add(kick(b,.10)),n.clone().add(V(-.3,.1,0)),46);out(t,{at:n,size:12});return{scene:S,flash:b>0?.28*exp(-b*14):0}});
/* ================= 6. good news: wings carry the weight, the rope only pulls ================= */
add(T(7),(t,k,u)=>{reset();inCockpit(t,{calm:true,nod:-.02+.07*sin(clamp(k/.6)*PI),look:lerp(.1,.45,ease((k-.1)/.35)),fo:{look:lerp(.1,-.75,ease((k-.2)/.35))*-1,nod:.05}});lookIn(V(.74,1.36,-1.02+.04*u).add(sway(t,.004)),V(-.06,1.12,-.36),58);ckWorld(t,{hi:1.1});return{scene:S}});
// an arrow that grows whole, head and all
const arw=(x,y,c,d,p,o)=>{const e=Math.max(.02,ease(p));arrow(x,y,c,d,p,{...o,w:o.w*e,h:o.h*e})};
const carr=(a,b,p,o)=>{const[x,y]=proj(a),[c,d]=proj(b);arw(x,y,c,d,p,o);return[c,d]};
const wg=cue(8,'wings')-.05,ft4=cue(10,'four')-.05;
const sideCam=(t,u)=>look(V(64,14,70).add(V(-4*u,0,-3*u)).add(sway(t,.1)),V(8,2.5,0),42);
add(T(8),(t,k,u)=>{reset();me(t,{pos:bob(t,.15)});him(t);line(t,4,{px:8});aw.userData.set(t,.9*ease(k/.3),1.3);look(V(66-5*u,15,66).add(sway(t,.1)),V(5,3.5,0),43);out(t);return{scene:S,post(){for(const s of[1,-1]){const a=w3(MY,V(-3,1.6,s*15));carr(a,a.clone().add(V(0,11,0)),pop(t,wg,.25),{w:50,h:112,bg:'#36c46f'})}pill('64 TONS',540,470,pop(t,wg+.12),{s:88,bg:'#1f9d55'})}}});
add(T(9),(t,k,u)=>{reset();me(t,{pos:bob(t,.15)});him(t);line(t,3,{px:10});look(V(50-3*u,9.5,30).add(sway(t,.08)),V(21,1.6,0),44);out(t);return{scene:S,post(){const a=w3(MY,NOSE).add(V(1.5,1.6,0));const q=pop(t,ft4-.25,.3);const[x,y]=proj(a);const[x2,y2]=proj(w3(TW,TAIL).lerp(w3(MY,NOSE),.88)),l=Math.hypot(x2-x,y2-y);arw(x+30,y-60,x+30+(x2-x)/l*250,y-60+(y2-y)/l*250,q,{w:40,h:94,bg:'#ffc42e'});pill('4 TONS',540,470,pop(t,ft4),{s:88,bg:'#ffc42e',fg:'#17212b'})}}});
/* the rope in a hand */
const HA=person({lod:0,shirt:'#f4f6f8',pants:'#1c2433',skin:'#e2ab87',hair:'#3a2a20',grip:true});HA.position.set(0,0,0);S.add(HA);HA.visible=false;const bit=new THREE.Group();{const g=tex(64,512,c=>{c.fillStyle='#ffc42e';c.fillRect(0,0,64,512);for(let i=-3;i<34;i++)for(const s of[1,-1]){c.strokeStyle=s>0?'rgba(150,80,0,.65)':'rgba(255,240,190,.6)';c.lineWidth=6;c.beginPath();c.moveTo(s>0?0:64,i*16);c.lineTo(s>0?64:0,i*16+40);c.stroke()}},1,9);bit.add(mesh(cyl(.0065,.0065,1.6,18).rotateX(PI/2),new THREE.MeshStandardMaterial({map:g,roughness:.75})))}
const ha=HA.userData.arms[1];bit.position.set(-.035,-.255-.082,.0);ha.f.add(bit);
add(T(11),(t,k,u)=>{reset();HA.visible=true;reach(HA,1,V(.16,1.36,.42),V(.6,-1,-.2));HA.updateWorldMatrix(true,true);const c=ha.f.localToWorld(V(-.02,-.33,.012));const ax=V(0,0,1).transformDirection(ha.f.matrixWorld);const p=ha.f.localToWorld(V(-1.05,-.42,.62+.1*u));look(p.add(sway(t,.002)),c,13);world(HT(t)*FT,RUN(t),t,{at:c,size:.8,hi:.9,env:.8,ki:2.6,key:V(-.4,.8,.7).normalize()});return{scene:S,post(){HA.visible=false}}});
/* ================= 7. tight, and still falling ================= */
const tg=cue(12,'tight')+.03;
add(T(12),(t,k,u)=>{reset();const b=t-tg,s=b<0?lerp(9,.4,ease((t-T(12)+.1)/(tg-T(12)+.1))**2):.25+.5*exp(-b*5)*cos(b*40);me(t,{pos:V(b>0?.5*(1-exp(-b*5)):0,0,0)});him(t);line(t,s,{wob:b>0?.22*exp(-b*3.2):.12,f:46,k:14,px:9});const n=w3(MY,NOSE);look(V(-30,20,17).add(sway(t,.08)).add(kick(b,.5)),V(56,2.5,0),44);out(t);return{scene:S}});
add(T(13),(t,k,u)=>{reset();him(t,{pos:V(126,-3,-1).add(bob(t)),pitch:-.075});inCockpit(t,{nod:-.02,look:lerp(0,.25,ease((k-.5)/.5)),fo:{nod:.12},pull:.4,pitch:-.075});line(t,.8,{px:6,ring:false});back(t,{y:1.13,f:62});ckWorld(t);return{scene:S,post(){height(t,pop(t,T(13)+.05))}}});
const sink=(t,a,v)=>-v*(t-a);
add(T(14),(t,k,u)=>{reset();const y=lerp(17,-13,u);me(t,{pos:V(0,y,0),pitch:-.07});him(t,{pos:V(100,y+10,0),pitch:-.07});line(t,.6,{px:7});look(V(-112,26,82).add(sway(t,.2)),V(32,0,4),50);out(t,{size:70,at:V(50,0,0)});return{scene:S,post(){height(t)}}});
/* ================= 8. why: thin air ================= */
const engCam=(t,u,e)=>look(e.clone().add(V(10.5-1.0*u,1.6,8.6-.8*u)).add(sway(t,.03)),e.clone().add(V(1.2,.1,-.6)),44);
const breathe=(t,k,u,dens,pw)=>{him(t,{pos:V(0,0,0).add(bob(t,.06)),pw});const e=w3(TW,E0);air(e,1.62*Z,dens,t*17,{});engCam(t,u,e);out(t,{at:e,size:16});return e};
add(T(15),(t,k,u)=>{reset();breathe(t,k,u*.5,.30*ease(k/.35+.4),.4);return{scene:S,post(){height(t)}}});
add(T(16),(t,k,u)=>{reset();him(t,{pos:V(0,0,0).add(bob(t,.06)),pw:.4});const e=w3(TW,E0);air(e,1.62*Z,.30,t*17,{L:16,W:5});look(e.clone().add(V(6.6-.6*u,.35,1.6)).add(sway(t,.02)),e.clone().add(V(-.5,0,0)),40);out(t,{at:e,size:10});return{scene:S,post(){height(t)}}});
add(T(17),(t,k,u)=>{reset();me(t,{pos:V(-128,-13,0),pitch:-.06});him(t,{pos:V(0,0,0),pw:.6});line(t,.6,{px:7});look(V(-62+3*u,17,34).add(sway(t,.1)),V(2,-1,0),43);out(t,{size:32});return{scene:S,post(){height(t)}}});
add(T(18),(t,k,u)=>{reset();me(t,{pos:V(0,0,0),pitch:-.06});him(t);line(t,.6,{px:9});look(V(78-3*u,7.5,7).add(sway(t,.1)),V(8,-1.5,0),34);out(t);return{scene:S,post(){height(t)}}});
/* ================= 9. down, on purpose ================= */
add(T(19),(t,k,u)=>{reset();face(t,u,{nod:.02,look:lerp(-.12,.02,ease((k-.3)/.5)),pull:.3,fo:{look:.35}},31,.05*u,.05);return{scene:S,post(){height(t)}}});
const kg=T(20);
add(kg,(t,k,u)=>{reset();const q=ease(k/.9);const pi=lerp(-.06,-.17,q);him(t,{pos:V(126,-3-10*q,-1).add(bob(t)),pitch:pi});inCockpit(t,{pitch:pi,pull:lerp(.3,-.55,q),nod:.03,fo:{nod:.05}});line(t,1,{px:6,ring:false});back(t,{y:1.15,f:62});ckWorld(t);return{scene:S,post(){height(t)}}});
const dive=(t,o)=>{const p=o.p??-.14;me(t,{pos:V(0,0,0).add(bob(t,.3)),pitch:p});him(t,{pos:V(126,o.dy??-6,0).add(bob(t+1,.3)),pitch:p,pw:o.pw});line(t,.7,{px:7})};
add(T(21),(t,k,u)=>{reset();dive(t,{});look(V(226-6*u,34,-54).add(sway(t,.2)),V(60,-6,6),46);out(t,{size:75,at:V(55,0,0)});return{scene:S,post(){height(t)}}});
add(T(22),(t,k,u)=>{reset();dive(t,{dy:-9});look(V(-80+6*u,36,-15).add(sway(t,.3)),V(56,-10,0),46);out(t);return{scene:S,post(){height(t)}}});
/* a layer of cloud between 20,000 and 10,000 feet */
add(T(23)-.32,(t,k,u)=>{reset();dive(t,{dy:-9});const c=sin(clamp(k/1.15)*PI);look(V(-80+6*u,33-3*u,-13).add(sway(t,.45)),V(56,-10,0),46);out(t,{near:clamp(c*1.5)});const e=clamp((c-.45)/.55);return{scene:S,under(){if(e>0){X.fillStyle=`rgba(226,235,243,${.82*e})`;X.fillRect(0,0,W,H)}},post(){height(t)}}});
/* ================= 10. thicker air ================= */
add(T(24),(t,k,u)=>{reset();breathe(t,k,u*.5,lerp(.34,.72,ease(k/1.0)),.5);return{scene:S,post(){height(t)}}});
const hd=cue(25,'harder')-.35;
add(T(25),(t,k,u,D)=>{reset();const g=lerp(.5,1,ease((t-T(25))/(hd+.3-T(25))));me(t,{pos:V(-124,-11,0),pitch:-.08});him(t,{pos:V(0,0,0).add(bob(t,.05+.04*g)),pitch:-.05,pw:g});line(t,.25,{px:8});look(V(-66+5*u,11,36-2*u).add(sway(t,.07+.06*g)),V(2,-1.2,2),42);out(t);return{scene:S,post(){height(t)}}});
/* ================= 11. ten thousand feet, and the sea stops ================= */
const lvl=t=>ease((t-T(27)+.35)/(fs-T(27)+.45));
add(T(26),(t,k,u)=>{reset();me(t,{pos:V(0,lerp(7,-3,u),0),pitch:-.10});him(t,{pos:V(122,lerp(7,-3,u)+2,0),pitch:-.10,pw:.95});line(t,.3,{px:7});look(V(-116,30,80).add(sway(t,.2)),V(30,-3,2),50);out(t,{size:75,at:V(50,0,0)});return{scene:S,post(){height(t)}}});
add(T(27)-.02,(t,k,u)=>{reset();const q=lvl(t),pi=lerp(-.15,.028,q);him(t,{pos:V(126,lerp(-6,12,q),-1).add(bob(t,.12)),pitch:pi,pw:1});inCockpit(t,{pitch:pi,pull:lerp(-.2,.35,q),nod:0,calm:false,fo:{nod:0}});line(t,.25,{px:6,ring:false});lookIn(V(-.80+.10*u,1.43,-.17).add(sway(t,lerp(.007,.0015,q))),V(1.2,1.19,-.24),60);ckWorld(t);return{scene:S,post(){height(t)}}});
/* ================= 12. flying ================= */
const LV=.028;
const both=(t,o={})=>{me(t,{pos:bob(t,.2),pitch:LV});him(t,{pos:V(o.x??118,12,0).add(bob(t+1.4,.2)),pitch:LV,pw:1,...(o.h||{})});line(t,.3,{px:o.px??7})};
add(T(28),(t,k,u)=>{reset();both(t);look(V(-108+10*u,5,-82).add(sway(t,.12)),V(30,8,-2),50);out(t,{size:75,at:V(50,0,0)});return{scene:S,post(){height(t,1-pop(t,T(28)+.7,.3))}}});
add(T(29),(t,k,u)=>{reset();both(t);look(V(178-3*u,24,25).add(sway(t,.08)),V(99,8,3),45);out(t,{at:V(112,10,0)});return{scene:S}});
/* ================= 13. what is real ================= */
const E1=new THREE.Scene(),IM={};for(const n of['tow-below','rope']){const i=new Image();i.src='assets/nasa-'+n+'.jpg';await i.decode();IM[n]=i}
// a real photograph, full frame, drifting slowly. c: centre in the photo (0..1), z: how much of its height is shown
const photo=(n,c0,c1,z0,z1,u)=>{const i=IM[n],z=lerp(z0,z1,u),h=i.height*z,w=h*9/16,x=clamp(lerp(c0[0],c1[0],u)*i.width-w/2,0,i.width-w),y=clamp(lerp(c0[1],c1[1],u)*i.height-h/2,0,i.height-h);X.imageSmoothingQuality='high';X.drawImage(i,x,y,w,h,0,0,W,H)};
const credit=()=>pill('REAL PHOTO: NASA, 1998',540,250,1,{s:42,bg:'rgba(14,22,31,.85)'});
add(T(30),(t,k,u)=>{reset();both(t);look(V(54-6*u,205,.0).add(sway(t,.15)),V(60-6*u,0,0),50,PI/2);out(t,{size:75,at:V(50,0,0)});return{scene:S}});
const ro=cue(31,'fighter')-.05;
add(T(31),(t,k,u)=>({scene:E1,under(){photo('tow-below',[.47,.52],[.47,.55],1,.93,u)},post:credit}));
add(ro,(t,k,u)=>({scene:E1,under(){photo('rope',[.47,.5],[.45,.52],1,.90,u)},post:credit}));
add(T(32),(t,k,u)=>{reset();me(t,{pitch:LV});him(t,{pw:1,pitch:LV});line(t,.2,{wob:.03,f:30,px:9});const n=w3(MY,NOSE);look(n.clone().add(V(10-.8*u,2.6,8.2)).add(sway(t,.02)),n.clone().add(V(-.6,.35,0)),44);out(t,{at:n,size:16});return{scene:S}});
add(T(33),(t,k,u)=>{reset();him(t,{pos:V(116,7,-1).add(bob(t,.8)),pw:1,roll:.05*sin(t*2)});inCockpit(t,{nod:-.05,look:.1*sin(t*2.6),pull:.1*sin(t*4),roll:.03*sin(t*3.1),pitch:.01,fo:{nod:-.05,look:-.1}});const e=w3(MY,NOSE).add(V(7.5+1.2*sin(t*2.1),1.75+.85*sin(t*3.4+.6),-.55+1.0*sin(t*2.7+1)));line(t,-1.5,{to:e,wob:.8,k:3,f:5,px:6});drogue.scale.setScalar(1);back(t,{sw:.012,f:56,y:1.24});ckWorld(t);return{scene:S}});
/* ================= 14. let go, one try ================= */
const go=cue(34,'let')+.08,tryy=cue(36,'try');
const RX=4200;   // the runway starts this far ahead of x = 0 at the moment we let go
const shore=(t,h,run,o={})=>{RW.visible=true;RW.position.set(RX-run,-h,0);flush();return world(h,run,t,{land:RX-900,low:1,warm:.55,clouds:.5,...o})};
add(T(34),(t,k,u)=>{reset();const b=t-go;me(t,{pitch:-.03});him(t,{pos:V(124+Math.max(0,b)*9,12+Math.max(0,b)*7,Math.max(0,b)*-7),pw:1,pitch:.05,roll:b>0?-.12*ease(b):0});const n=w3(MY,NOSE);if(b<0)line(t,.6,{px:8});else line(t,1.5+b*9,{to:n.clone().add(V(9*b+1,-4*b*b-1.2*b,-.8*b)),wob:.9*clamp(b*3),k:9,f:14,px:8});drogue.scale.setScalar(1.2);look(V(-30+2*u,13,14).add(sway(t,.1)),V(60,-1,0),50);shore(t,520,(t-go)*80,{});return{scene:S,flash:b>0?.2*exp(-b*14):0}});
add(T(35),(t,k,u)=>{reset();me(t,{pitch:-.05,pos:bob(t,.2)});MY.userData.parts.gear.visible=true;look(V(56-7*u,-6,74).add(sway(t,.1)),V(2,1,0),42);shore(t,330,1500+k*75,{});return{scene:S}});
add(T(36),(t,k,u)=>{reset();const d=t-tryy;const h=lerp(120,34,clamp((t-T(36))/(tryy-T(36)))),run=RX-lerp(1650,520,clamp((t-T(36))/(tryy-T(36))));inCockpit(t,{pitch:-.035,nod:.0,look:0,pull:.2,fo:{nod:0}});back(t,{sw:.006,f:56,y:1.13});ckWorld(t);shore(t,h,run,{at:CK.position.clone().add(V(0,1,0)),size:2.6,env:.62,hi:.6,ki:2.7});return{scene:S}});
const DUR=end(36)+1.0,TD=tryy+.30;
add(tryy-.02,(t,k,u)=>{reset();const gy=-MY.userData.gy*Z,b=t-TD;me(t,{pos:V(0,gy+(b<0?9*b*b-2.2*b:0),0),pitch:b<0?.07:.07*exp(-b*1.3),fl:t*2,fr:t*2});MY.userData.parts.gear.visible=true;tyre.forEach((m,i)=>{const q=b-(i%8)*.03;m.visible=q>0&&q<1.2;if(!m.visible)return;const s=i%2?1:-1;m.position.set(-3-q*(22+i*2.4),.3+q*2,s*3.2+sin(i*3)*q*1.6);m.scale.setScalar(1+4.6*q);m.material.opacity=.8*clamp(q*14)*(1-q/1.2)});look(V(46-3*u,3.4,27).add(sway(t,.04)).add(kick(b,.14)),V(2,3.0,0),44);RW.position.set(0,0,0);world(0.02,0,t,{land:-1e7,low:1,warm:.55,clouds:0});RW.visible=true;RW.position.set(-(420+k*68),0,0);return{scene:S}});
run(shots,DUR);
