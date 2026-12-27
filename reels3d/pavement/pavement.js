// "A pavement at 60 km/h": twelve belts, a father ("you") on the fastest, his son on the seventh. Every frame is a pure function of time.
import * as THREE from 'three';
import {V,clamp,ease,lerp,rnd,M,box,mesh,reach} from '/lib/kit.js';
import {K,W,H,X,cam,look as look0,mix,cue,end,pill,proj,arrow,hot,run,tl} from '/lib/stage.js';
import {person} from '/lib/body.js';
import {rig,belts,HUE,speed,street,BL,crowd,rest,scarf,screen,paris,corridor,suitcase} from './models.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos,exp=Math.exp,abs=Math.abs,VS=5/3.6;
hot('whatif','70000','standing','still','60','car','walked','nobody','what-if','twelve','five','faster','step','ten','fifteen','same','difference','halfway','second','apart','flying','woman','barely','wind','glass','paris','1900','70,000','2002','fell','son','seven','falls','stop','40','moving','wrong','leaving','rule','alone','all','together','shrink','four','three','harder','down','17','easy','small','safe');
let SA=0,SB=1;const T=i=>tl[i].s-.05,shots=[],add=(t,draw)=>shots.push({t,draw:(q,k,u,d)=>{SA=t;SB=t+d;return draw(q,k,u,d)}}),pop=(t,a,d=.16)=>clamp((t-a)/d),out3=x=>1-(1-clamp(x))**3,sm=(a,b,x)=>ease((x-a)/(b-a)),mod=(a,b)=>((a%b)+b)%b;
let NEAR=.12;const look=(p,q,f,r=0)=>{cam.near=NEAR;cam.far=900;look0(p,q,f,r)};
const sway=(t,a=1)=>V(sin(t*.9)*.6+sin(t*2.3+1)*.25,sin(t*1.1+2)*.6+sin(t*2.7)*.25,sin(t*.8+4)*.5).multiplyScalar(.02*a);
/* ---------- the street ---------- */
const S=new THREE.Scene(),sun=rig(S);S.fog=new THREE.Fog('#d3dde2',60,210);const B=belts(),ST=street();S.add(B,ST);
const youL={shirt:'#e8edf0',pants:'#26324a',hair:'#2f2118',skin:'#d9a27f',lod:0},sonL={shirt:'#ffc21a',pants:'#2f5d8a',hair:'#2f2118',skin:'#d9a27f',lod:0};
const you=person(youL),son=person(sonL),wom=person({woman:true,shirt:'#2f7d5b',skirt:'#2b2f3a',hair:'#4a2c1a',skin:'#b9805c',lod:0}),sc=scarf();sc.position.set(0,-.045,.0);you.userData.head.add(sc);
const KID=.66;son.scale.setScalar(KID);son.userData.head.scale.setScalar(1.45);S.add(you,son,wom);
const stranger=person({shirt:'#5d6f52',pants:'#7a6a55',lod:0});S.add(stranger);
const CR=crowd(250,{seed:7}),ROW=crowd(12,{seed:3});S.add(CR,ROW);const GL=[screen(),screen(),screen()];S.add(...GL);
/* ---------- posing ---------- */
const _q=new THREE.Quaternion(),_m=new THREE.Matrix4();
function leg(p,i,target){p.updateWorldMatrix(true,true);const{a,f}=p.userData.legs[i],L1=.43,L2=.43,Tg=a.parent.worldToLocal(target.clone()).sub(a.position);const d=clamp(Tg.length(),.1,L1+L2-.002),dir=Tg.normalize(),h=V(0,.15,1);h.sub(dir.clone().multiplyScalar(h.dot(dir))).normalize();const ca=(L1*L1+d*d-L2*L2)/(2*L1*d),sa=Math.sqrt(1-ca*ca);const el=dir.clone().multiplyScalar(ca*L1).addScaledVector(h,sa*L1),wr=dir.clone().multiplyScalar(d);
 const y1=el.clone().normalize().negate(),x=new THREE.Vector3().crossVectors(el,wr).normalize();if(x.lengthSq()<.5)x.set(1,0,0);const z1=new THREE.Vector3().crossVectors(x,y1);_m.makeBasis(x,y1,z1);a.quaternion.setFromRotationMatrix(_m);const y2=wr.clone().sub(el).normalize().negate(),z2=new THREE.Vector3().crossVectors(x,y2);_m.makeBasis(x,y2,z2);f.quaternion.copy(_q.copy(a.quaternion).invert()).multiply(new THREE.Quaternion().setFromRotationMatrix(_m))}
// o: at, ry, tilt [x,z] about the feet, hip (height), lean, side, twist, nod, turn, k (arm pose), arms/hint (world), feet (world), wide, t (breathing), sit
function man(p,o={}){p.visible=true;rest(p,o.k||0);const u=p.userData,b=sin((o.t||0)*1.7)*.006;p.rotation.set(0,0,0);p.position.copy(o.at||V(0,0,0));p.quaternion.setFromEuler(new THREE.Euler(o.tilt?.[0]||0,o.ry||0,o.tilt?.[1]||0,'YXZ'));if(o.hip)u.hips.position.y=o.hip;
 u.hips.rotation.set(o.hx||0,0,0);u.spine.rotation.set((o.lean||0)+b,o.twist||0,o.side||0);u.head.rotation.x+=(o.nod||0);u.head.rotation.y=o.turn||0;u.head.rotation.z=o.roll||0;
 u.legs.forEach((l,i)=>{const q=o.legs?.[i];if(q){l.a.rotation.set(q[0],0,(i?1:-1)*(o.wide??.06));l.f.rotation.set(q[1],0,0)}else if(o.wide)l.a.rotation.z=(i?1:-1)*o.wide});if(o.swing!==undefined)u.arms.forEach((a,i)=>{const s=(i?1:-1)*o.swing;a.a.rotation.set(s*.42,0,a.s*.1);a.f.rotation.set(-.35-.2*Math.max(0,-s),0,0)});
 p.updateMatrixWorld(true);if(o.feet)o.feet.forEach((f,i)=>f&&leg(p,i,f));if(o.arms)o.arms.forEach((q,i)=>q&&reach(p,i,q,o.hint?.[i]))}
const wind=(t,w)=>sc.userData.set(t,w);
/* ---------- walking across: a small simulation, stored and then read back ---------- */
// dist(t): metres from the kerb (belt n is n-1 to n). v0: belts running or still. dir -1 walks away from the kerb, +1 back to it
function walker(dist,t0,t1,run=1){const N=Math.ceil((t1-t0)*240)+1,D=[],XB=[];const vb=d=>{let s=0;for(let n=0;n<12;n++)s+=sm(n-.28,n+.28,d);return s*VS*run},vl=d=>Math.max(0,Math.min(12,Math.floor(d)+1))*VS*run;let x=0;for(let i=0;i<N;i++){const d=dist(t0+i/240);D.push(d);if(i)x+=vb(d)/240;XB.push(x)}
 const sg=D[N-1]>D[0]?1:-1,when=d=>{for(let i=0;i<N;i++)if((D[i]-d)*sg>=0)return i/240;return 1e9},F=[];const base=D[0]*sg,k0=Math.floor(base/.5)-3;for(let k=k0;k<k0+80;k++){const P=(k*.5+.25)*sg;F.push({k,P,on:(P-D[0])*sg<-.28?-1:when(P-.28*sg),off:when(P+.34*sg),v:vl(P)})}
 const at=(A,s)=>{const i=clamp(s*240,0,N-1.001),j=Math.floor(i);return lerp(A[j],A[j+1]??A[j],i-j)};
 const plant=(f,s)=>{const on=Math.max(0,f.on);return at(XB,on)+(f.on<0?f.v*s:f.v*(s-on))};
 const fn=t=>{const s=clamp(t-t0,0,(N-1)/240),d=at(D,s),x=at(XB,s),feet=[0,1].map(i=>{const L=F.filter(f=>mod(f.k,2)===i);let a=L[0],b=null;for(let q=0;q<L.length;q++)if(L[q].on<=s){a=L[q];b=L[q+1]}const lat=(i?1:-1)*.085*sg;if(s<=a.off||!b||b.on>1e8)return V(plant(a,s)+lat,.075,-a.P);const u=clamp((s-a.off)/(b.on-a.off)),e=ease(u);return V(lerp(plant(a,a.off),plant(b,b.on),e)+lat,.075+.11*sin(u*PI),-lerp(a.P,b.P,e))});
  const ph=(d/.5-.25)*PI;return{d,x,z:-d,feet,sw:cos(ph),v:vb(d),n:Math.max(0,Math.min(12,Math.floor(d+.02)+1)),ry:sg>0?PI:0}};fn.on=F.filter(f=>f.on>0&&f.on<1e8).map(f=>f.on+t0);return fn}
const walkPose=(p,w,ox,o={})=>man(p,{at:V(w.x-ox,0,w.z),ry:w.ry+(o.yaw||0),hip:.915+.012*cos(w.sw*2),lean:.05,side:(w.ry?1:-1)*(o.bank??.05),swing:w.sw,feet:w.feet.map(f=>V(f.x-ox,f.y,f.z)),...o});
/* ---------- the state of the street ---------- */
// D(n): how far belt n has run (m); O: where the camera frame is; v(n), vo: speeds, for the smear. hide: [[belt,x,half width]...]
const RUNNING=t=>n=>speed(n)*t;
function world(o={}){const tt=o.tt??o.t,Df=o.Df||RUNNING,Of=o.Of||(()=>0),D=Df(tt),O=Of(tt),v=o.v||speed,vo=o.vo||0,u=B.userData;for(let n=1;n<=12;n++){u.off.value[n]=mod(D(n)-O,9);u.vel.value[n]=v(n)-vo}u.lit.value=o.lit??12;u.hot.value=o.hot??-1;ST.position.x=-mod(O,BL);ST.userData.near.visible=!o.open;ST.userData.poles.visible=!o.clear;for(const p of[you,son,wom,stranger,...GL])p.visible=false;
 const L=110,hd=o.hide||[];const way=[0,.125,.25,.375,.5,.625,.75,.875,1].map(u=>{const q=lerp(SA,SB,u),f=Df(q),c=Of(q);return Array.from({length:13},(_,n)=>f(n)-c)});CR.userData.put(d=>{if(o.crowd===0||d.i>=(o.crowd??250))return null;const n=d.i%12+1,x=mod(d.a*3+Math.floor(d.i/12)*(L/21)+n*1.7+D(n)-O+L/2,L)-L/2;let lo=1e9,hi=-1e9;for(const w of way){const q=x+w[n]-D(n)+O;lo=Math.min(lo,q);hi=Math.max(hi,q)}for(const[m,c,w,c2]of hd)if(m===n){const p=Math.min(c,c2??c)-w,q=Math.max(c,c2??c)+w;if(hi>p&&lo<q)return null}const f=o.face?.(x,n,d);return{x,z:-(n-.5)+(d.b-.5)*.22,ry:f??(PI/2+(d.c-.5)*1.1),rx:0,rz:sin((o.t||0)*(1+d.d)+d.a*9)*.008+(o.tip?o.tip(n,d):0)}});
 ROW.userData.put(d=>o.row?{x:o.row(d.i+1),z:-(d.i+.5),ry:PI/2+(d.c-.5)*.5,rz:o.tip?o.tip(d.i+1,d):0}:null);wind(o.t||0,0);NEAR=.12;sun(o.sun||V(0,0,-6),o.sr||13)}
const youTag=(p,q,txt='YOU',c='#1287d8',y=2.08,dy=-95,s=60)=>{if(q<=0)return;const[x,yy]=proj(V(p.position.x,p.position.y+y,p.position.z));X.globalAlpha=clamp(q*2);X.fillStyle=c;X.beginPath();X.moveTo((x-18)*K,(yy+dy+38)*K);X.lineTo((x+18)*K,(yy+dy+38)*K);X.lineTo(x*K,(yy-14)*K);X.fill();X.globalAlpha=1;pill(txt,x,yy+dy,q,{bg:c,s,fg:c==='#ffc21a'?'#17212b':'#fff'})};
const hex=c=>'#'+c.getHexString();const kmh=(v,p=1,y=300,s=112,n)=>pill(`${Math.round(v)} km/h`,540,y,p,{s,bg:hex(HUE(clamp(n??v/5,1,12))),fg:'#fff'});
/* ================= 1. standing still at sixty ================= */
const V12=speed(12),E={};window.EV=E;
const glass=(n,x,q)=>{const g=GL[n];g.visible=q>0;g.position.set(x,-2.05*(1-ease(q)),-11.5)};
const ride=(t,o={})=>world({t,Of:t=>V12*t,vo:V12,hide:[[12,0,3.6],[11,1.5,3]],...o});
add(0,(t,k,u)=>{ride(t,{sun:V(-3,0,-8)});man(you,{at:V(0,0,-11.5),ry:PI/2-.12,t,turn:-.1-.25*sm(.8,1.8,t),lean:.05,k:3});wind(t,.85);const e=ease(u);look(mix(V(2.0,1.72,-10.6),V(3.0,1.9,-10.0),e).add(sway(t)),mix(V(-.05,1.42,-11.42),V(-.12,1.2,-11.4),e),46);return{scene:S,post(){kmh(60,pop(t,cue(0,'sixty')-.05,.2))}}});
add(T(1),(t,k,u)=>{ride(t,{clear:1,sun:V(-2,0,-8),sr:12});man(you,{at:V(0,0,-11.5),ry:PI/2-.1,t,k:3});wind(t,.85);const e=ease(u);look(mix(V(1.5,.42,-12.6),V(2.2,2.7,-14.9),e).add(sway(t)),mix(V(0,.12,-11.4),V(-1.3,.6,-8.2),e),50);return{scene:S}});
/* ================= 2. the what-if ================= */
add(T(3),(t,k,u)=>{world({t,sun:V(4,0,-6),sr:26});const e=ease(u);NEAR=.5;look(mix(V(-13,8.6,4.0),V(-11,7.0,3.4),e),mix(V(7,.2,-6.6),V(8,.2,-6.4),e),56);return{scene:S,post(){pill('WHAT IF?',540,300,pop(t,cue(4,'what')-.08,.2),{s:120,bg:'#ffd23f',fg:'#17212b'})}}});
add(T(6),(t,k,u)=>{const a=cue(6,'twelve')-.1,z=end(6)-.15;world({t,crowd:0,lit:12*clamp((t-a)/(z-a)),sun:V(0,0,-6),sr:16});NEAR=1;look(V(0,17.5-.8*u,-1.2),V(0,0,-6.05),52);return{scene:S}});
// a row of twelve people sets off from one line
const FA=cue(7,'faster')-1.35;
add(T(7),(t,k,u)=>{const s=Math.max(0,t-T(7)-.5),q=.33*s,D=n=>speed(n)*q;world({t,Df:()=>D,v:n=>speed(n)*.33,crowd:0,row:n=>-6+D(n),sun:V(0,0,-6),sr:16});NEAR=1;const e=ease(u);look(mix(V(-7.6,11.5,4.8),V(-3.4,16.5,2.6),e),mix(V(-4.6,0,-5.2),V(-.4,0,-6.0),e),52);return{scene:S,post(){const p=pop(t,cue(7,'five')-.05);if(p>0){for(const n of[2,4,6,8,10,12]){const x=-6+D(n);const[a,b]=proj(V(x,2.0,-(n-.5)));pill(String(n*5),a,b-30,pop(t,cue(7,'five')+n*.05),{s:42,bg:hex(HUE(n))})}}}}});
/* ================= 3. stepping across ================= */
const W0=T(8),c5=cue(9),c10=cue(10),c15=cue(11),KT=[[W0-1,-1.5],[c5-.75,-.35],[c5+.05,.3],[c10+.05,1.3],[c15+.05,2.3],[c15+1.05,3.3],[c15+9,11.5]];
const pw=t=>{let i=0;while(i<KT.length-2&&t>KT[i+1][0])i++;const m=j=>{if(j<=0||j>=KT.length-1)return(KT[Math.min(j+1,KT.length-1)][1]-KT[Math.max(j-1,0)][1])/(KT[Math.min(j+1,KT.length-1)][0]-KT[Math.max(j-1,0)][0]);const a=(KT[j][1]-KT[j-1][1])/(KT[j][0]-KT[j-1][0]),b=(KT[j+1][1]-KT[j][1])/(KT[j+1][0]-KT[j][0]);return 2*a*b/(a+b)};const[a,p]=KT[i],[b,q]=KT[i+1],h=b-a,s=clamp((t-a)/h);return p*(1+2*s)*(1-s)**2+m(i)*h*s*(1-s)**2+q*s*s*(3-2*s)+m(i+1)*h*s*s*(s-1)};
const WK=walker(pw,W0-1,T(13)+1);
add(T(8),(t,k,u)=>{const w=WK(t),O=w.x;world({t,Of:t=>WK(t).x,vo:w.v,hide:Array.from({length:7},(_,i)=>[i+1,0,1.7]),sun:V(1,0,w.z-3),sr:12});walkPose(you,w,O);wind(t,.12+.05*w.v);const zc=w.z;look(V(-2.5,2.75,zc+4.4).add(sway(t)),V(.55,.75,zc-1.6),50);return{scene:S,post(){const n=t<c5-.05?0:t<c10-.05?1:t<c15-.05?2:3,a=[0,c5,c10,c15][n];if(n)kmh(n*5,pop(t,a-.05,.2),300,130,n)}}});
add(T(12),(t,k,u)=>{const w=WK(t),O=w.x;world({t,Of:t=>WK(t).x,vo:w.v,hide:Array.from({length:9},(_,i)=>[i+1,0,1.6]),sun:V(0,0,w.z),sr:6});walkPose(you,w,O,{});wind(t,.4);look(V(1.9,.62,w.z-1.75),V(0,.28,w.z-.15),46);const c=cue(12,'difference');return{scene:S,post(){for(let n=4;n<11;n++){const d=t-(c15+1.05+(n-3.3)*(7.95/8.2));if(d>-.1&&d<.75)pill('+5',540+(n%2?-150:150),470-60*out3(d/.7),pop(d,-.1,.15)*(d>.5?clamp((.75-d)/.25):1),{s:110,bg:hex(HUE(n))})}}}});
/* ================= 4. halfway ================= */
const SP=cue(14,'second')-.9;E.split=SP;
const straddle=(T0,o={})=>{const t=T0<SP+1?T0:SP+1+(T0-SP-1)*.05;const q=clamp(t-SP,0,1.0)+(t<SP?0:0),g=VS*q,h=g/2+.02,vm=5.5*VS*1.0;world({t,Of:t=>6.5*VS*t,vo:6.5*VS,hide:[1,2,3,4,5,6,7,8].map(n=>[n,0,2.4]),sun:V(0,0,-6),sr:7,...o});const wob=.05*sin(t*13)*clamp(q*2),hip=Math.sqrt(.845**2-Math.min(.8,h)**2)+.075+.02;man(you,{at:V(0,hip-.95+.0,-6),ry:PI,lean:.12+.25*q,side:wob,nod:.25,feet:[V(h+.0,.075,-6.24),V(-h,.075,-5.76)],arms:q>.1?[V(.55+.1*sin(t*11),1.35*hip/.95-.1,-6.15),V(-.55-.1*sin(t*9),1.3*hip/.95-.1,-6.1)]:null,hint:[V(.3,-1,.3),V(-.3,-1,.3)]});wind(t,.4);return g};
add(T(13),(t,k,u)=>{straddle(Math.min(t,SP-.01)+0);world.t=0;look(mix(V(-2.4,2.3,-2.4),V(-1.7,1.9,-2.9),ease(u)).add(sway(t)),V(0,.75,-6),42);return{scene:S}});
add(T(14),(t,k,u)=>{const g=straddle(t);look(mix(V(-.9,1.5,-1.9),V(0,1.25,-2.2),ease(u)).add(sway(t)),V(0,.18,-6),46);return{scene:S,post(){if(t>SP+.05){const[a,y]=proj(V(-g/2-.02,.03,-5.7)),[b]=proj(V(g/2+.02,.03,-5.7)),c=(a+b)/2;arrow(c,y+75,b,y+75,1,{w:20,h:54});arrow(c,y+75,a,y+75,1,{w:20,h:54});pill(`${g.toFixed(1)} m`,c,Math.min(y+190,1290),1,{s:120,bg:'#ffd23f',fg:'#17212b'})}}}});
/* ================= 5. belt twelve ================= */
add(T(15),(t,k,u)=>{ride(t,{clear:1,sun:V(0,0,-8),sr:16,hide:[[12,0,3.4],[11,0,2]]});man(you,{at:V(0,0,-11.5),ry:PI/2-.1,t,turn:-.45*sm(.3,1.2,k),k:3,lean:.05});wind(t,.9);const e=ease(u);look(mix(V(-1.7,2.0,-13.9),V(-2.6,2.2,-14.3),e).add(sway(t)),mix(V(.9,1.05,-9.6),V(1.6,1.0,-8),e),54);return{scene:S,post(){kmh(60,1-pop(t,end(16)-.2))}}});
const WX=t=>1.35-VS*(t-T(17));
add(T(17),(t,k,u)=>{ride(t,{clear:1,sun:V(0,0,-10),sr:8,hide:[[12,0,3.4],[11,WX(T(17)),1.6,WX(T(18))],[10,0,2.5]]});man(you,{at:V(0,0,-11.5),ry:PI/2-.1,t,turn:-.55*sm(.2,.8,k),k:3,lean:.05});wind(t,.9);man(wom,{at:V(WX(t),0,-10.5),ry:PI/2+.1,t,turn:.35,k:1});look(V(2.6-.5*u,1.75,-13.3).add(sway(t)),V(-.1-.3*u,1.15,-10.9),50);return{scene:S}});
const GS=cue(18,'so')-.05;E.glass=GS;
add(T(18),(t,k,u)=>{const q=(t-GS)/.75;ride(t,{clear:1,sun:V(0,0,-11),sr:6,hide:[[12,0,4.4]]});glass(0,.72,q);glass(1,-5.28,q);glass(2,6.72,q);const w=.95*(1-sm(.55,1.25,q));man(you,{at:V(0,0,-11.5),ry:PI/2,t,k:2,lean:.05+.13*w,nod:.12*w});wind(t,w);look(mix(V(1.35,1.62,-14.7),V(1.2,1.55,-14.3),ease(u)).add(sway(t,1+w)),V(.16,1.12,-11.5),46);return{scene:S}});
/* ================= 6. Paris ================= */
const P=paris();const pl=[{shirt:'#2b2a2c',pants:'#3b3a3d',hat:'#26221f'},{shirt:'#efe6d2',woman:true,skirt:'#7d6b57',hat:'#cbb489',hair:'#4a2c1a'},{shirt:'#e9e2d3',pants:'#4d4438',vest:'#54432f',hat:'#4b3d2c'},{shirt:'#a8b8c4',woman:true,skirt:'#39455a',hat:'#e8dcc0',hair:'#2a1c14'},{shirt:'#4a3b30',pants:'#2f2b29',hat:'#7a6a50',skin:'#e9b999'},{shirt:'#b98f8a',woman:true,skirt:'#4b2f38',hair:'#5a3a20'}];
const PC=crowd(66,{seed:5,looks:pl});P.s.add(PC);const pm=person({...pl[2],lod:0}),pw2=person({...pl[1],lod:0});P.s.add(pm,pw2);
const v1=4.2/3.6,v2=8.5/3.6,wr=(x,L)=>mod(x+L/2,L)-L/2;
function pset(t,O,o={}){P.p1.position.x=wr(v1*t-O,3.6);P.p2.position.x=wr(v2*t-O,3.6);P.q1.position.x=wr(v1*t-O,3.2);P.q2.position.x=wr(v2*t-O,3.2);PC.userData.put(d=>{const l=d.i%3,L=o.L||46;if(d.i>=(o.n??66))return null;const v=[0,v1,v2][l],x=wr(d.a*2+Math.floor(d.i/3)*L/22+l*.9+v*t-O,L);if(abs(x-(o.gap??99))<1.1&&l>0)return null;return{x,y:[0,.03,.06][l],z:l===0?.7+d.b*1.0:l===1?-.72-.1*d.b:-1.85-d.b*.9,ry:l===0?PI+(d.c-.5):PI/2+(d.c-.5)*.9,rz:sin(t*(1+d.d)+d.a*9)*.01}})}
add(T(19),(t,k,u)=>{const O=v2*t;pset(t,O,{gap:0});P.sun(V(0,0,-2),14);man(pm,{at:V(.35,.06,-2.0),ry:PI/2-.2,t,k:0,arms:[null,V(.0+wr(v2*t-O,3.2)-3.2+3.2,1.12,-1.3)]});man(pw2,{at:V(-.75,.06,-2.35),ry:PI/2-.1,t,k:2});NEAR=.2;const e=ease(u);look(mix(V(5.2,2.0,2.6),V(4.0,2.3,4.6),e).add(sway(t)),mix(V(.2,1.5,-2.2),V(-.6,2.3,-3.4),e),50);return{scene:P.s,post(){pill('PARIS, 1900',540,300,pop(t,cue(19,'paris')-.05,.2),{s:96,bg:'#f4ead2',fg:'#3a2a1a'})}}});
add(T(20),(t,k,u)=>{const O=v1*t*.5;pset(t,O);P.sun(V(0,0,-2),10);pm.visible=pw2.visible=false;look(mix(V(-3.6,3.6,3.6),V(-3.1,3.3,3.2),ease(u)),V(.6,.1,-1.6),46);return{scene:P.s,post(){const a=proj(V(1.4,.06,-.57)),b=proj(V(2.6,.09,-2.1));pill('4 km/h',a[0],a[1],pop(t,cue(20,'two')),{s:62,bg:hex(HUE(3))});pill('8 km/h',b[0],b[1],pop(t,cue(20,'moving')),{s:62,bg:hex(HUE(9))})}}});
add(T(21),(t,k,u)=>{pset(t,0,{L:30});P.sun(V(-4,0,-2),20);pm.visible=pw2.visible=false;const e=ease(u);look(mix(V(11,2.7,1.2),V(10,6.2,4.2),e),mix(V(-4,1.2,-1.8),V(-6,1.6,-3),e),44);return{scene:P.s}});
const Q=corridor();const QC=crowd(16,{seed:12});Q.s.add(QC);const f1=person({shirt:'#46586b',pants:'#2b2f38',hair:'#6b655f',lod:0}),SCS=suitcase();Q.s.add(f1,SCS);
const FL=cue(23,'fell')-.42;E.fell=FL;
add(T(22),(t,k,u)=>{const v=3.05,O=v*t;Q.bt.offset.y=0;Q.s.children.forEach(()=>{});const q=Math.max(0,t-FL),a=1.5*clamp(q/.62)**2.0,b=a>=1.5?.06*exp(-(q-.62)*7)*abs(sin((q-.62)*16)):0;
 QC.userData.put(d=>{if(d.i>13)return null;const z=-2.2-d.i*1.25-(d.i>1?.6:0);const jolt=clamp((t-FL-.35-d.i*.12)/.3);return{x:(d.i%2?.32:-.32),y:.05,z,ry:(d.c-.5)*.5,rx:-.16*jolt*exp(-Math.max(0,t-FL-.6)*1.2)}});
 man(f1,{at:V(.12,.06+.12*clamp(a/1.5),.1-.15*a),ry:.15,t,tilt:[a-b,0],lean:-.25*sm(0,.35,q)+.15*sm(.3,.6,q),k:0,legs:q>0?[[.35*clamp(q*3),.5*clamp(q*3)],[-.35*clamp(q*3)+.3*clamp(a),.25]]:null,arms:q>.12?[V(-.35,Math.max(.12,1.25*cos(a)+.1),.35+1.0*sin(a)),V(.6,Math.max(.12,1.2*cos(a)+.1),.35+1.05*sin(a))]:[null,V(.52,1.05,-.05)]});
 const cq=clamp((q-.05)/.6);SCS.position.set(.56+.0*cq,.05+.18*cq*0,-.1+.75*cq);SCS.rotation.set(1.5*cq**2,.5*cq,0);SCS.position.y=.05+.12*sm(.6,1,cq);
 // the walls slide past; the belt and its riders stay with the camera
 const off=mod(O,4);Q.s.userData.mv?.forEach(m=>m.position.z=-off);const e=ease(u);look(mix(V(-.55,2.0,6.2),V(-.4,1.65,5.0),e).add(sway(t)),mix(V(0,1.15,-1.5),V(.05,.75,-.4),e),44);return{scene:Q.s,post(){pill('PARIS, 2002',540,300,pop(t,cue(22,'two')-.05,.2),{s:96,bg:'#17212b'})}}});
Q.s.userData.mv=Q.s.children.filter(m=>m.isMesh&&m.geometry.parameters?.depth!==110).slice(0,5);
/* ================= 7. he falls ================= */
const V7=speed(7),FT=cue(26,'falls')+.10;E.fall=FT;
const fallen=(p,at,q,o={})=>{const s=KID,a=1.5*clamp(q/.55)**2,b=a>=1.5?.09*exp(-(q-.55)*8)*abs(sin((q-.55)*17)):0,h=.10*clamp(a/1.5);man(p,{at:at.clone().add(V(0,h,0)),ry:PI/2,tilt:[a-b,0],lean:.12*clamp(q*4)-.1*clamp(a),nod:-.35*clamp(a),t:o.t,legs:[[.25*clamp(q*4),.5*clamp(q*4)*(1-.4*clamp(a/1.5))],[-.3*clamp(q*4)*(1-clamp(a/1.5)),.12]],arms:q>.08?[at.clone().add(V(s*(.35+1.35*sin(a)),Math.max(.05,s*1.25*cos(a)),.17)),at.clone().add(V(s*(.35+1.4*sin(a)),Math.max(.05,s*1.2*cos(a)),-.2))]:null})};
// sitting on the belt, one knee held, face up towards his father
const sitting=(p,at,o={})=>man(p,{at,ry:o.ry??PI-.5,hip:.12,lean:.22,nod:-.15+(o.nod||0),turn:o.turn||0,t:o.t,legs:[[-PI/2+.08,.05],[-2.25,2.0]],wide:.12,arms:o.arms===undefined?[null,null]:o.arms,hint:o.hint,k:2});
add(T(24),(t,k,u)=>{ride(t,{sun:V(0,0,-9),sr:12,hide:[[12,0,3.6],[11,0,2.6]]});man(you,{at:V(0,0,-11.5),ry:PI/2+lerp(0,.75,sm(.1,.8,k)),t,turn:.6*sm(0,.5,k),k:3});wind(t,.06);const e=ease(u);look(mix(V(1.5,1.75,-9.1),V(1.0,1.7,-9.4),e).add(sway(t)),V(.05,1.3,-11.5),44);return{scene:S}});
// the son, with his father sliding ahead behind him
const FP=t=>(V12-V7)*(t-T(25))*.55-2.6;
add(T(25),(t,k,u)=>{world({t,Of:t=>V7*t,vo:V7,hide:[[7,0,2.4],[6,0,1.6],[5,0,1.6],[4,0,1.6],[8,0,3.5],[9,0,3],[10,0,3],[11,0,3],[12,0,99]],sun:V(0,0,-8),sr:9});man(son,{at:V(-.3,0,-6.5),ry:PI/2-.55,t,turn:-.1});const fx=FP(t);man(you,{at:V(fx,0,-11.5),ry:PI/2,turn:-1.0*clamp((fx+.5)/2),t,k:3});wind(t,.06);look(V(1.7-.1*u,1.12,-2.9).add(sway(t)),V(.1,.72,-6.4),42);return{scene:S,post(){youTag(you,fx<.55?pop(t,T(25)+.15):0,'YOU','#1287d8',2.08,-70,44);youTag(son,pop(t,cue(25,'son')-.05),'YOUR SON','#ffc21a',1.42)}}});
add(T(26),(t,k,u)=>{world({t,Of:t=>V7*t,vo:V7,hide:[[7,0,2.4],[6,0,1.4],[5,0,1.4],[4,0,1.4]],sun:V(0,0,-6),sr:7});const q=t-FT+.42;if(q>0)fallen(son,V(-.3,0,-6.5),q,{t});else man(son,{at:V(-.3,0,-6.5),ry:PI/2,t});const kk=t-FT;look(V(1.6-.25*u,.95,-2.9).add(sway(t)).add(kk>.1?V(0,-.05*exp(-(kk-.1)*6)*cos((kk-.1)*30),0):V(0,0,0)),V(.15+.28*sm(-.2,.4,kk),.42,-6.4),43);return{scene:S}});
/* ================= 8. the mistake: only his belt stops ================= */
const S1=cue(27,'stop'),STP=1.5;E.stop1=S1; // his belt brakes at once
const f7=t=>{const s=clamp((t-S1)/STP);return t<S1?0:V7*STP*(s-s*s/2)},v7=t=>t<S1?V7:V7*(1-clamp((t-S1)/STP));
const D1=t=>n=>n===7?V7*S1+f7(t)+Math.min(0,t-S1)*V7:speed(n)*t;const X7=V7*S1+V7*STP/2; // where he ends up, in the street's frame
add(T(27),(t,k,u)=>{world({t,Df:D1,Of:t=>D1(t)(7),v:n=>n===7?v7(t):speed(n),vo:v7(t),hot:t>S1?7:-1,hide:[[7,0,2.2],[6,0,1],[8,0,1]],sun:V(0,0,-6),sr:12});fallen(son,V(-.3,0,-6.5),9,{t});NEAR=.5;const e=ease(u);look(mix(V(-1.5,9.6,1.6),V(-.8,8.6,.9),e),V(.2,0,-6.5),46);return{scene:S,post(){pill(`${Math.round(v7(t)*3.6)}`,235,proj(V(0,0,-6.5))[1],pop(t,S1-.05),{s:100,bg:'#d8362a'})}}});
const still7=(t,o={})=>world({t,Df:D1,Of:()=>X7,v:n=>n===7?0:speed(n),vo:0,hide:[[7,0,9]],sun:V(0,0,-7),sr:9,...o});
E.pass=T(29);
add(T(29),(t,k,u)=>{still7(t,{hide:[[7,0,9],[6,-1,3.4],[5,-1,3],[4,-1,2]]});sitting(son,V(-.2,0,-6.42),{t,ry:PI-.25,turn:.2+.3*sin(t*1.7)});const e=ease(u);look(mix(V(-1.35,.98,-4.55),V(-1.05,.9,-4.75),e).add(sway(t)),V(.35,.78,-7.6),52);return{scene:S,post(){kmh(40,pop(t,cue(29,'still')-.05,.2),300,130,8)}}});
// on the next belt, one foot over the line
add(T(30),(t,k,u)=>{const V8=speed(8);world({t,Df:D1,Of:t=>V8*t,v:n=>n===7?0:speed(n),vo:V8,hide:[[8,0,2.4],[7,0,99],[6,0,99],[9,0,1.6]],sun:V(0,0,-7),sr:6});const g=.5+.5*sin(k*2.6-1.2),z=-7.62;man(stranger,{at:V(0,-.03,z),ry:.0,t,lean:.10,nod:.3,feet:[V(-.1,.075,z-.03),V(.09,.13+.05*g+.015*sin(t*19),z+.42+.16*g)],arms:[V(-.5,1.0,z+.1+.1*g),V(.5,1.05,z+.05)]});const e=ease(u);look(mix(V(1.75,.75,-5.9),V(1.35,.55,-6.1),e).add(sway(t)),mix(V(-.05,.42,-7.25),V(0,.2,-7.1),e),46);return{scene:S,post(){const p=pop(t,cue(30,'car')-.3);if(p>0){const y=Math.min(1290,proj(V(0,0,-6.6))[1]);arrow(800,y+30,280,y+30,p,{w:52,h:120,bg:'#ff5a3c'})}}}});
// left behind
add(T(31),(t,k,u)=>{const x=X7-V12*t+(V12*T(31)-X7)-1.5;ride(t,{Df:D1,v:n=>n===7?0:speed(n),hide:[[12,0,2.6],[7,-70,80],[8,-30,29],[9,-30,29],[10,-4,7],[11,-3,7]],sun:V(-3,0,-9),sr:16});man(you,{at:V(0,0,-11.5),ry:-PI/2+.42,t,lean:.12*sm(0,.5,k),turn:.12,k:0});wind(t,.05);sitting(son,V(x,0,-6.5),{t,ry:PI/2+.3});const e=ease(u);look(mix(V(1.75,2.05,-12.45),V(1.35,1.9,-12.15),e).add(sway(t)),mix(V(-3,.95,-9.6),V(-9,.8,-9.2),e),46);return{scene:S,post(){if(x>-75)youTag(son,1,'YOUR SON','#ffc21a',.95,-90,lerp(56,40,u))}}});
/* ================= 9. the rule ================= */
add(T(32),(t,k,u)=>{world({t,sun:V(0,0,-6),sr:18});NEAR=.5;const e=ease(u);look(mix(V(-9.5,3.3,3.0),V(-8.6,5.4,3.6),e),mix(V(4,.6,-6.6),V(4,.2,-6.4),e),52);return{scene:S,post(){pill('ONE RULE',540,300,pop(t,cue(32,'one')-.05,.2),{s:120,bg:'#ffd23f',fg:'#17212b'})}}});
// the real brake: all twelve, in proportion, 1 m/s2 on the fastest, 16.7 s
const BR=cue(34,'all'),TB=V12;E.brake=BR;E.rest=BR+TB;const fb=t=>{const s=t-BR;return s<0?s:s>TB?TB/2:s-s*s/(2*TB)},vb=t=>{const s=t-BR;return s<0?1:Math.max(0,1-s/TB)};
const DB=t=>n=>speed(n)*fb(t),VB=t=>n=>speed(n)*vb(t);const lean=t=>-.085*sm(BR,BR+.5,t)*(1-sm(BR+TB-.12,BR+TB+.35,t))+.05*sm(BR+TB,BR+TB+.2,t)*exp(-Math.max(0,t-BR-TB-.2)*3.2);
// in the crowd's own axes a lean along the belt is a tilt about its side
const tip=t=>(n,d)=>-lean(t)*n/12*1.0;
const secs=(t,p=1)=>{if(p>0)pill(`${clamp(Math.floor(t-BR+.35),0,17)} s`,540,470,p,{s:84,bg:'#17212b'})};
const live=(t,p)=>{for(let n=1;n<=12;n++){const y=proj(V(0,0,-(n-.5)))[1];pill(String(Math.round(5*n*vb(t))),118,y,p,{s:50,bg:hex(HUE(n))})}};
add(T(34),(t,k,u)=>{world({t,Df:DB,Of:t=>DB(t)(7),v:VB(t),vo:VB(t)(7),hide:[[7,0,2.2],[6,0,1],[8,0,1]],sun:V(0,0,-6),sr:16,tip:tip(t)});const q=t-cue(34,'falls')+.3;if(q>0)fallen(son,V(-.3,0,-6.5),q,{t});else man(son,{at:V(-.3,0,-6.5),ry:PI/2,t});NEAR=1;look(V(.0,18.2-.6*u,-1.4),V(0,0,-6.05),50);return{scene:S,post(){live(t,pop(t,BR-.25))}}});
// the step between two belts
add(T(35),(t,k,u)=>{world({t,Df:DB,Of:t=>DB(t)(7),v:VB(t),vo:VB(t)(7),hide:[[7,0,2.0],[8,0,.0],[6,0,2.4],[5,0,2.4],[4,0,2.4]],sun:V(0,0,-7),sr:7,tip:tip(t)});sitting(son,V(-.45,0,-6.42),{t,ry:PI-.35,turn:.25});const e=ease(u);look(mix(V(1.9,1.25,-3.9),V(1.5,1.1,-4.3),e).add(sway(t)),V(-.22,.5,-6.9),50);return{scene:S,post(){pill('STEP, km/h',540,285,pop(t,cue(35,'step')-.05,.2),{s:76,bg:'#17212b'});[36,37,38].forEach((n,i)=>pill('543'[i],[290,560,790][i],505,pop(t,tl[n].s-.05,.14),{s:[170,130,96][i],bg:['#cf3f31','#e0962f','#2fa58c'][i]}))}}});
add(T(39),(t,k,u)=>{world({t,Df:DB,Of:t=>DB(t)(12),v:VB(t),vo:VB(t)(12),hide:[[12,0,2.6]],clear:1,sun:V(-3,0,-9),sr:14,tip:tip(t)});glass(0,.95,1);glass(1,-5.05,1);man(you,{at:V(0,0,-11.5),ry:PI/2-.15,t,tilt:[lean(t)*1.3,0],turn:-.5,k:0,wide:.09,arms:[null,null]});wind(t,.05);const e=ease(u);look(mix(V(2.9,1.75,-14.1),V(3.5,2.1,-14.6),e).add(sway(t)),mix(V(-.6,1.15,-10.8),V(-1.2,1.0,-9.6),e),50);return{scene:S,post(){kmh(60*vb(t),1,300,130,12);secs(t,pop(t,T(39)+.3))}}});
// from the kerb, low: twelve speeds dying at once
add(end(40)+.25,(t,k,u)=>{world({t,Df:DB,Of:()=>DB(T(41))(4),v:VB(t),vo:0,sun:V(0,0,-4),sr:13,tip:tip(t)});const e=ease(u);look(mix(V(-3.4,.62,1.9),V(-2.7,.75,1.7),e).add(sway(t)),V(1.2,.95,-5),52);return{scene:S,post(){kmh(60*vb(t),1,300,130,12);secs(t)}}});
// the last metres, from above: the line of people that set off together has become a slope
const LS=Math.max(end(40)+1.8,E.rest-2.2);
add(LS,(t,k,u)=>{const D=DB(t),O=DB(E.rest)(7);world({t,Df:DB,Of:()=>O,v:VB(t),vo:0,sun:V(0,0,-6),sr:20,tip:tip(t),hide:[[7,D(7)-O,1.6]]});sitting(son,V(D(7)-O,0,-6.5),{t,ry:PI});NEAR=1;const e=ease(u);look(mix(V(-7,7.0,3.6),V(-8.5,8.2,4.2),e),mix(V(5,.1,-6.4),V(6,.2,-6.6),e),52);return{scene:S,post(){const v=vb(t);const p=1-pop(t,E.rest+.7,.3);if(p>0){kmh(60*v,p,300,130,12);secs(t,p)}}}});
/* ================= 10. still ================= */
const FZ=E.rest,OF=DB(FZ)(7),W1=T(42)-.1;const still=(t,o={})=>world({t,Df:()=>DB(FZ),Of:()=>OF,v:()=>0,vo:0,hide:[[7,0,1.7],[6,0,1.2],[8,.6,2.4],[9,1,3.6],[10,-.2,1.5],[11,-.2,1.5],[12,-.2,1.5],[5,0,1.2],...(o.more||[])],face:(x,n,d)=>{const a=Math.atan2(0-x,-6.5+(n-.5));return abs(x)<30?a+(d.c-.5)*.5:null},...o});
const back=walker(t=>11.4-1.12*(t-W1),W1-.2,W1+4.6,0),STOPD=7.35;
const TB2=W1+(11.4-STOPD)/1.12;E.steps=[...WK.on.filter(t=>t>W0&&t<T(14)),...back.on.filter(t=>t>W1&&t<TB2)];const bk=t=>{const tm=W1+(11.4-STOPD)/1.12;return back(Math.min(t,tm))};
add(T(42),(t,k,u)=>{still(t,{sun:V(0,0,-8),sr:12});const w=bk(t);walkPose(you,w,0,{bank:0,nod:.1});wind(t,0);sitting(son,V(.0,0,-6.35),{t,ry:PI});const e=ease(u);look(mix(V(-1.5,1.15,-3.6),V(-1.15,1.0,-4.1),e).add(sway(t)),mix(V(.15,.95,-9),V(.05,.75,-7.6),e),44);return{scene:S}});
// he kneels, a hand is taken; the camera leaves them among thousands who stand still
const DUR=end(44)+2.6;
add(T(44),(t,k,u,Dn)=>{still(t,{sun:V(0,0,-7),sr:lerp(8,24,sm(.2,1,u))});const hnd=V(.03,.62,-6.82),g=sm(.1,1.0,k);man(you,{at:V(.02,0,-7.32),ry:0,t,hip:.52,lean:.42,nod:.05,legs:[[-1.62,1.70],[-.10,1.62]],arms:[V(-.2,.62,-6.95),mix(V(.15,.6,-7.0),hnd,g)]});wind(t,0);sitting(son,V(.0,0,-6.3),{t,ry:PI,arms:[mix(V(.1,.3,-6.5),hnd.clone().add(V(-.02,.02,.03)),g),null],nod:-.1});const e=sm(.12,1,u);const p=mix(V(-2.3,1.15,-5.9),V(-9.5,10.5,2.6),e);look(p.add(sway(t)),mix(V(0,.62,-6.75),V(3.2,.2,-6.7),e),lerp(40,54,e));return{scene:S}});
shots.sort((a,b)=>a.t-b.t);run(shots,DUR);
