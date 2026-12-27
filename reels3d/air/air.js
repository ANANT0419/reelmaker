// "Let the air out": a cargo jet on fire over the sea. One idea: thin air holds the fire down, but the runway is where the air is.
// Every frame is a pure function of time. On screen: captions, one bar for the air, and three short labels.
import * as THREE from 'three';
import {V,clamp,ease,lerp,seg,rnd,M,tex,box,merged,mesh,cyl,rbox,reach} from '/lib/kit.js';
import {K,W,H,X,R,cam,look as look0,mix,cue,end,pill,proj,hot,run,tl} from '/lib/stage.js';
import {person} from '/lib/body.js';
import {airliner,paint,elev,engines,halo} from '/repo/reels3d/tow/planes.js';
import {S,world} from './world.js';
import {CK,crew,mask,SCR,engM,BACKW} from './cockpit.js';
import {RW} from './runway.js';
import {flames,sprites,flick} from './fx.js';
import {HS,TS,hold,door,panel,batt,hall,cham,warm,uld,EXT} from './sets.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos,exp=Math.exp;
hot('fire','two','hours',"can't",'nothing','one','move','mask','air','out','breathe','half','gone','down',"isn't",'waiting','land','runway','feeds','tested','back','stronger','2010','died','batteries','hard','stopped','burn','box',"won't",'650','degrees','hour','four','shut','wakes','holds','home');
const pop=(t,a,d=.16)=>clamp((t-a)/d),out3=x=>1-(1-clamp(x))**3;
const T=i=>tl[i].s-.05,shots=[],add=(t,draw)=>shots.push({t,draw});
let NEAR=.05;const look=(p,q,f,r=0)=>{look0(p,q,f,r);cam.near=NEAR;cam.far=90000;cam.updateProjectionMatrix()};
const sway=(t,a,s=1)=>V(sin(t*1.7*s)+.5*sin(t*3.1*s+1),sin(t*1.3*s+2)+.5*sin(t*2.7*s),cos(t*1.5*s)).multiplyScalar(a);
// weight: one hard drop, then a slow settle. No jitter.
const hit=(k,a=.05)=>k>0?V(.25*sin(k*19)*a,-cos(k*24)*a,.2*cos(k*17)*a).multiplyScalar(exp(-k*6.5)):V(0,0,0);
// a long low tremble for things under load
const load=(t,a)=>V(sin(t*31)+sin(t*47+1),sin(t*37+2)+sin(t*53),sin(t*29)).multiplyScalar(a*.5);
/* ---------- the one number of the story: how much air is left ---------- */
function gauge(v,p,o={}){if(p<=0)return;const x=540,y=300,w=620,h=60,hotc=o.hot||0;X.save();X.globalAlpha=clamp(p);X.translate(x*K,y*K);X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=22*K;X.fillStyle='rgba(9,13,19,.90)';X.beginPath();X.roundRect(-410*K,-72*K,820*K,144*K,34*K);X.fill();X.shadowColor='transparent';X.fillStyle='#fff';X.font=`800 ${64*K}px M`;X.textAlign='left';X.textBaseline='middle';X.fillText('AIR',-372*K,5*K);const x0=-214,bw=582;X.fillStyle='rgba(255,255,255,.14)';X.beginPath();X.roundRect(x0*K,-32*K,bw*K,64*K,16*K);X.fill();X.save();X.beginPath();X.roundRect(x0*K,-32*K,bw*K,64*K,16*K);X.clip();const c=new THREE.Color('#62d0ff').lerp(new THREE.Color('#ff5a24'),hotc);X.fillStyle='#'+c.getHexString();X.fillRect(x0*K,-32*K,bw*clamp(v)*K,64*K);X.restore();X.fillStyle='rgba(255,255,255,.75)';X.fillRect((x0+bw/2-3)*K,-32*K,6*K,64*K);X.restore();X.globalAlpha=1}
/* ---------- the cargo jet, and a second one with a glass roof ---------- */
const sec=(z0,y,dih)=>(z,x,c,t)=>({x,y:y+(z-z0)*dih,z,c,t});
const freighter=()=>{const s=sec(2.4,-1.5,.095);return airliner({L:58.8,cg:27,fus:[38],top:'#eef0f2',belly:'#8f9aa5',fin:'#1f3a63',tailc:'#1f3a63',win:false,cargo:true,doors:[5.6],dih:.095,w:[s(2.4,18.2,11.4,.13),s(9.4,22.6,7.7,.115),s(28.6,34.4,2.5,.10)],wl:true,eng:{x:20.4,y:-3.25,z:9.4,r:1.62},h:[{x:49.6,y:1.7,z:.6,c:6.0,t:.1},{x:55.8,y:2.6,z:9.7,c:2.3,t:.1}],v:[{x:45.6,y:2.0,z:0,c:9.2,t:.1},{x:47.2,y:3.4,z:0,c:8.0,t:.1},{x:53.7,y:11.2,z:0,c:3.4,t:.1}]})};
const ME=freighter(),GL=freighter();for(const p of[ME,GL]){p.rotation.order='YZX';S.add(p)}
const lt=[];for(const[c,x,y,z,s]of[['#ff3a2a',-8,1.5,-28.9,2.2],['#3aff8a',-8,1.5,28.9,2.2],['#ffffff',-31.8,2,0,1.8],['#ffd9a0',24.4,.95,0,2.6]]){const h=halo(c,s,.9);h.position.set(x,y,z);ME.add(h);lt.push(h)}const bea=halo('#ff2a1a',5,0);bea.position.set(2,3.3,0);ME.add(bea);
// the glass one: floor, boxes, fire and air
paint(GL,'body',null,0,1);
const IN=new THREE.Group();GL.add(IN);const bxM=M('#9aa4ad',{roughness:.6,metalness:.3,emissive:'#33404c',emissiveIntensity:.5});IN.add(mesh(box(44,.12,4.6,-1,-1.05,0),M('#4c555d',{emissive:'#1d242b',emissiveIntensity:.6}),0,0,0,false));{const b=[];for(let i=0;i<14;i++)for(const s of[-1,1]){if(i===3&&s===1)continue;b.push(rbox(2.35,2.0,1.85,.1).translate(16.5-i*2.62,0,s*1.12))}IN.add(merged(b,bxM,false))}
{const g=GL.userData.parts.body.children[0].geometry,m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`varying vec3 n,e;void main(){vec4 w=modelMatrix*vec4(position,1.);n=normalize(mat3(modelMatrix)*normal);e=normalize(cameraPosition-w.xyz);gl_Position=projectionMatrix*viewMatrix*w;}`,fragmentShader:`varying vec3 n,e;void main(){float f=pow(1.-abs(dot(normalize(n),normalize(e))),2.6);gl_FragColor=vec4(vec3(.50,.80,1.)*f*1.25,1.);}`});const q=new THREE.Mesh(g,m);q.renderOrder=3;GL.add(q)}
const FX=8.64,GF=flames([{x:FX-.5,y:-.9,z:1.1,w:2.8,h:4.6},{x:FX+.5,y:-.9,z:1.3,w:2.6,h:4.2},{x:FX,y:-.9,z:1.7,w:2.4,h:3.4}]);GF.renderOrder=9;IN.add(GF);const GH=halo('#ff7a22',11,0);GH.position.set(FX,.6,1.2);GH.renderOrder=8;IN.add(GH);
const AD=sprites(760,{dot:true,top:true,order:10,near:1,fade:1});IN.add(AD);const VALVE=V(-22.5,-1.0,.9);const ad=[];{const r=rnd(8);for(let i=0;i<430;i++){const a=r()*6.283,q=Math.sqrt(r())*2.25;ad.push({x:lerp(-20,19,r()),y:q*sin(a)*.92,z:q*cos(a),r:(i*.61803)%1,a:r(),b:r()})}}
// frac(t) = air left 1..0.5; when(r) = the moment the share of air passes r; dir -1 leaving, +1 coming back
function airDots(t,when,dir,pull){const U=AD.userData;U.begin();ad.forEach((d,i)=>{let x=d.x+.25*sin(t*.9+i),y=d.y+.12*sin(t*1.3+i*2),z=d.z+.12*cos(t*1.1+i*3),a=.95;if(pull>0){const w=pull*exp(-((x-FX)**2+(z-1.2)**2)/26);const q=((t*.9+d.a)%1);x=lerp(x,FX,w*q);z=lerp(z,1.2,w*q);y=lerp(y,.2,w*q);a*=1-w*q}
 if(d.r>.5){const k=(t-when(d.r))*dir;if(dir<0){const q=-k;if(q>0){if(q<.55){const e=ease(q/.55)**1.4;x=lerp(x,VALVE.x,e);y=lerp(y,VALVE.y,e);z=lerp(z,VALVE.z,e)}else{const s=q-.55;x=VALVE.x-34*s-26*s*s;y=VALVE.y-1.5*s+(d.a-.5)*7*s;z=VALVE.z+(d.b-.3)*11*s;a*=clamp(1-s/.75)}}}else{if(k<0)a=0;else if(k<.7){const e=ease(k/.7);x=lerp(27,x,e);y=lerp(-.4,y,e);z=lerp(.3,z,e);a*=clamp(k*6)}}}
 if(a>0)U.put(x,y,z,.62,.75,1.7,2.3,a)});U.end()}
/* ---------- smoke and fog outside ---------- */
const TR=sprites(170,{near:1.5,fade:5,order:6});S.add(TR);const sr=[];{const r=rnd(31);for(let i=0;i<200;i++)sr.push([r(),r(),r(),r(),r()])}
const trail=(t,p,k,o={})=>{TR.userData.begin();const n=o.n||80,L=o.L||150;for(let i=0;i<n;i++){const[a,b,c,d]=sr[i],q=((t*.55)+i/n+a*.004)%1;const v=V(-24-q*L,2.2+q*(o.up??6)+(b-.5)*6*q,(c-.5)*(1.5+9*q)).applyEuler(p.rotation).add(p.position);const g=o.g??1;TR.userData.put(v.x,v.y,v.z,2.6+17*q,.060*g+.30*(1-q)**14,.060*g+.10*(1-q)**14,.068*g,k*.5*clamp(q*22)*(1-q)**.9,d*6+q*2)}TR.userData.end()};
const VX=V(-15.6,-1.15,2.25);const vd=new THREE.Group();vd.position.copy(VX);vd.rotation.x=.45;vd.add(mesh(box(1.7,1.0,.06),M('#090b0d')),mesh(rbox(1.8,.09,.12,.02),M('#c7cdd2',{metalness:.6,roughness:.4}),0,.52,.02),mesh(rbox(1.8,.09,.12,.02),M('#c7cdd2',{metalness:.6,roughness:.4}),0,-.52,.02));const flap=new THREE.Group();flap.position.set(.85,0,.05);flap.add(mesh(rbox(1.68,.95,.05,.02),M('#aeb7bf',{metalness:.4,roughness:.45}),-.84,0,0));vd.add(flap);ME.add(vd);
const vent=(t,t0)=>{const b=t-t0;TR.userData.begin();if(b>0)for(let i=0;i<150;i++){const[a,c,d,e]=sr[i],per=.62,n=Math.floor((b-a*per)/per);if(b<a*per)continue;const q=((b-a*per)/per)%1,s=q*per;const v=V(VX.x-3*s-46*s*s*1.3,VX.y-1.2*s+(d-.5)*4.2*s,VX.z+17*s*(.55+.5*e)-9*s*s+(c-.5)*3*s).applyEuler(ME.rotation).add(ME.position);TR.userData.put(v.x,v.y,v.z,.55+6.5*q,.70,.78,.94,.62*clamp(q*5)*(1-q)**1.1*clamp(1.25-b*.12),e*6+q*2)}TR.userData.end()};
/* ---------- a known state ---------- */
const LA=new THREE.PointLight('#ffe0b8',0,9,1.4),LB=new THREE.PointLight('#ff7a30',0,9,1.4);S.add(LA,LB);
function reset(){for(const o of[ME,GL,CK,RW,WALK])o.visible=false;TR.visible=false;LA.intensity=LB.intensity=0;LA.color.set('#ffe0b8');ME.userData.parts.gear.visible=GL.userData.parts.gear.visible=false;NEAR=.05;warm();SCR.forEach(m=>m.emissiveIntensity=.8);HM.forEach(m=>m.visible=false);for(const h of lt)h.material.opacity=.9;flap.rotation.y=0}
const pose=(p,o={})=>{p.visible=true;p.position.copy(o.pos||V(0,0,0));p.rotation.set(o.roll||0,o.yaw||0,o.pitch||0);p.updateMatrixWorld(true)};
const me=(t,o={})=>{pose(ME,o);engines(ME,t,o.pw??.45,o.pw??.45,t*24,t*24+1);bea.material.opacity=Math.max(0,sin(t*5.2))**14};
const bob=(t,a=.25)=>V(0,sin(t*1.5)*a,cos(t*.9)*a*.7);
const RUN=t=>t*215;const out=(t,alt,o={})=>world(alt,RUN(t),t,{size:34,...o});
/* cockpit */
const HM=[mask(),mask()];{const pz=[[-.02,1.02,-.56],[-.02,1.02,.56]];HM.forEach((m,i)=>{m.position.set(-.06,1.0,(i?1:-1)*.56);m.rotation.set(0,PI/2,.0);m.rotation.order='YXZ';m.rotation.x=.35;m.scale.setScalar(1.1);CK.add(m)})}
const inCk=(t,o={})=>{pose(ME,o);ME.visible=false;CK.visible=true;CK.position.copy(ME.localToWorld(V(21.6,-.55,0)));CK.quaternion.copy(ME.quaternion);CK.updateMatrixWorld(true);LA.position.copy(CK.localToWorld(V(.45,1.72,o.lz??-.25)));LA.intensity=o.la??.75;LB.position.copy(CK.localToWorld(V(o.bx??.62,o.by??.98,0)));LB.intensity=o.lb??.35;LB.color.set(o.bc||'#ff4a2a');engM.emissiveIntensity=o.scr??(.55+.55*(sin(t*7)>-.2?1:0));const c=crew({mask:true,...o});return c};
const lookIn=(p,q,f,r=0)=>look(CK.localToWorld(p.clone()),CK.localToWorld(q.clone()),f,r);
const ckW=(t,alt,o={})=>world(alt,RUN(t),t,{at:CK.position.clone().add(V(0,1,0)),size:2.6,env:.7,hi:.34,ki:1.0,...o});
const face=(t,u,alt,o={},f=33,c={})=>{const m=inCk(t,o),h=m.userData.head;h.updateWorldMatrix(true,false);const q=CK.worldToLocal(h.localToWorld(V(0,.105,.05)));lookIn(q.clone().add(V((c.d??.98)-.07*u,c.y??.02,c.z??.30)).add(sway(t,.003)),q.clone().add(V(0,c.ty??-.03,.02)),f);ckW(t,alt,{hi:.42,...(o.w||{})})};
const back=(t,o={})=>lookIn(V(-.86,1.45,-.17).add(sway(t,o.sw??.004)).add(o.add||V(0,0,0)),V(1.2,o.y??1.19,-.24),o.f??60);
/* ================= 1. the door ================= */
const FI=cue(0,'fire')-.06;
add(0,(t,k,u)=>{reset();door(t,{k:1});const e=ease(clamp(k/FI))*.75+.25*clamp(k/FI);look(mix(V(42.35,1.42,.30),V(41.18,1.49,.10),e).add(sway(t,.004)),mix(V(40,1.18,0),V(40,1.47,0),e),46);return{scene:HS}});
add(FI,(t,k,u)=>{reset();hold(t+3,{ox:1,fire:1.1,heat:1,smoke:.9});look(V(lerp(3.9,3.5,u),1.25,.62).add(hit(k,.10)).add(sway(t,.006)),V(0,1.25,1.15),58);return{scene:HS}});
/* ================= 2. nobody is coming ================= */
add(T(1),(t,k,u)=>{reset();me(t,{pos:bob(t),pw:.5});TR.visible=true;trail(t,ME,.9);look(V(-92+4*u,40-1*u,74).add(sway(t,.25)),V(20,-12,-8),44);out(t,9800,{clouds:.8});return{scene:S}});
add(T(2),(t,k,u)=>{reset();face(t,u,9800,{mask:false,look:lerp(-.2,.55,ease(k/.55)),nod:.03,lb:1.5,bx:-.95,by:1.35,bc:'#ff7a2a',la:.45,fo:{look:-.3}},34);return{scene:S}});
const BK=T(3);
add(BK,(t,k,u)=>{reset();hold(t,{ox:1,fire:1,heat:1,smoke:.75,hemi:.34,cool:5});look(V(lerp(5.9,5.1,ease(u)),2.02,-.45).add(sway(t,.006)),V(-3,1.05,.35),60);return{scene:HS}});
/* ================= 3. one move ================= */
const HA=person({lod:0,shirt:'#f4f6f8',pants:'#1c2433',skin:'#e2ab87',hair:'#3a2a20'});HA.rotation.y=PI;HA.position.set(60.62,.02,.52);HS.add(HA);HA.visible=false;
const hand=(x,y,z)=>{HA.visible=true;reach(HA,1,V(60+x,y,z),V(1,.1,.5))};
const sw=(t,o)=>{panel(t,o);const g=clamp(o.guard||0);if(o.press!=null){const q=o.press;hand(lerp(.020,-.006,q),lerp(1.205,1.190,q),lerp(.185,.150,q))}else hand(lerp(.022,.020,g),lerp(1.115,1.235,g),lerp(.17,.215,g)+.03*sin(g*PI))};
const GD=cue(4,'one')-.05;
add(T(4),(t,k,u)=>{reset();sw(t,{guard:ease((t-GD)/.22)});look(V(59.86+.015*u,1.37,.74-.04*u).add(sway(t,.0012)),V(60.006,1.205,.02),34);return{scene:HS,post(){HA.visible=false}}});
add(T(5)-.03,(t,k,u)=>{reset();face(t,u,9800,{look:.02,nod:.03+.05*exp(-k*5)*cos(k*16),lb:.3,la:.95,worry:1},31,{z:.20,d:.92});return{scene:S}});
const VT=cue(6,'air')-.10,VS=cue(6,'let')-.02;
add(T(6),(t,k,u)=>{reset();sw(t,{guard:1,press:ease((t-VS)/.16),on:t>VS+.1?1:0,lamp:t>VS+.1?1.2:undefined});look(V(59.88,1.32,.56-.05*u).add(hit(t-VS-.1,.006)),V(60.006,1.205,.02),33);return{scene:HS,post(){HA.visible=false}}});
add(VT,(t,k,u)=>{reset();me(t,{pos:bob(t,.1)});flap.rotation.y=1.0*ease(k/.18);TR.visible=true;vent(t,VT+.05);look(V(-33+2*u,2.8,14.5).add(hit(k-.05,.30)).add(load(t,.03)),V(-19,-1.4,2.2),46);out(t,9800,{at:V(-15,0,0),size:20,ki:2.3});return{scene:S}});
/* ================= 4. fire has to breathe ================= */
const A8=T(8)+.05,A8e=end(8)+.55;const whenOut=r=>lerp(A8,A8e,(1-r)/.5);const airOut=t=>1-.5*clamp((t-A8)/(A8e-A8));
const glass=(t,alt,o={})=>{pose(GL,o);engines(GL,t,.4,.4,t*24,t*24+1);const f=o.fire??1,ox=o.ox??1;GF.userData.set(t,ox,f);GH.material.opacity=f*lerp(.16,.75,ox)*flick(t);NEAR=1};
const topCam=(t,u,o={})=>look(V(-6+(o.x||0),lerp(o.h0??54,o.h1??51,u),lerp(o.z0??50,o.z1??47,u)).add(sway(t,.12)),V(-2.2+(o.x||0),0,0),45,PI/2);
add(T(7),(t,k,u)=>{reset();glass(t,9800);airDots(t,()=>1e9,-1,1);topCam(t,u,{h0:29,h1:26,z0:27,z1:24,x:9});out(t,9800,{clouds:.35,size:36,ki:2.2});return{scene:S,post(){gauge(1,pop(k,.1,.2))}}});
add(T(8),(t,k,u)=>{reset();glass(t,9000,{ox:lerp(1,.35,ease((t-A8-.4)/(A8e-A8)))});airDots(t,whenOut,-1,0);topCam(t,u);out(t,9000,{clouds:.35,size:36,ki:2.2});return{scene:S,post(){gauge(airOut(t),1)}}});
const DN=cue(9,'flames')-.1,QT=T(10);
add(T(9),(t,k,u)=>{reset();const o=lerp(.8,.0,ease((t-DN)/(QT-DN-.35)));hold(t,{ox:o,fire:lerp(1,.34,ease((t-DN)/(QT-DN-.35))),heat:lerp(1,.6,ease(k/2)),smoke:.7,cool:2.2,sparks:o*.6});look(V(lerp(3.95,3.75,u),1.15,.55).add(sway(t,.004)),V(0,1.0,1.2),56);return{scene:HS,post(){gauge(.5,1-pop(t,QT-.5,.4))}}});
/* ================= 5. it isn't dead ================= */
add(QT,(t,k,u)=>{reset();hold(t,{ox:0,fire:.16*(1-ease(k/1.4)),heat:.62,smoke:.5,sparks:.02,cool:1.6,light:.03});look(V(lerp(2.9,2.25,ease(u)),1.12,.75).add(sway(t,.003)),V(0,.80,1.35),50);return{scene:HS}});
add(T(11)-.06,(t,k,u,D)=>{reset();hold(t,{ox:0,fire:0,heat:.6+.45*ease(clamp(k/1.6)),smoke:.18,sparks:.03,cool:.9,light:.02});look(V(lerp(1.55,1.38,u),1.02,1.02).add(sway(t,.0015)),V(.55,.72,1.42),38);return{scene:HS}});
/* ================= 6. the runway is where the air is ================= */
add(T(12),(t,k,u)=>{reset();face(t,u,7600,{look:lerp(.0,-.12,ease(k/.7)),nod:lerp(0,.16,ease(k/.7)),la:.65,lb:.6},30,{z:.26,d:.95});return{scene:S}});
const rl=[];for(let i=0;i<=26;i++)for(const s of[-1,1])rl.push([i/26,s]);for(let i=1;i<9;i++)rl.push([-.03*i,0]);const dd=[];{const r=rnd(19);for(let i=0;i<430;i++)dd.push([r(),r(),r(),r()])}
const runway2d=(alt,x0,L,w,z,p,b=1)=>{X.save();X.globalCompositeOperation='lighter';for(const[q,s]of rl){const v=V(x0+q*L,-alt,z+s*w),[x,y]=proj(v);if(x<-50||x>1130||y<-50||y>1970)continue;const r=(s?7:6)*b*K;const g=X.createRadialGradient(x*K,y*K,0,x*K,y*K,r*3);g.addColorStop(0,`rgba(255,250,225,${p})`);g.addColorStop(.25,`rgba(255,225,160,${.7*p})`);g.addColorStop(1,'rgba(255,190,90,0)');X.fillStyle=g;X.fillRect((x*K-r*3),(y*K-r*3),r*6,r*6)}X.restore()};
const RD=cue(13,'runway'),WA=cue(13,'where');
add(T(13),(t,k,u)=>{reset();me(t,{pos:bob(t)});TR.visible=true;trail(t,ME,.5,{L:60,n:40});const e=ease(u);look(V(-150,96,0).add(sway(t,.25)),V(-62,-4-9*e,0),50);world(7600,0,t,{size:34,land:1200,clouds:0,low:.35});return{scene:S,post(){runway2d(7600,4000,3000,85,0,pop(t,RD-.2,.4));const p=clamp((t-WA)/.7);if(p>0){const[ax,ay]=proj(V(-34,-6,0));X.save();X.fillStyle='#7fdcff';dd.forEach((d,i)=>{const v=d[0]**.55;if(v<1-p*1.05)return;const y=lerp(700,1920,v),x=1080*d[1]+14*sin(t*.8+i);X.globalAlpha=.85*(.35+.65*v)*clamp((v-(1-p*1.05))*8);X.beginPath();X.arc(x*K,y*K,(3+6*v*d[2]+2)*K,0,7);X.fill()});X.restore()}}}});
/* ================= 7. so you go down ================= */
const D0=T(14),D1=T(16);const airIn=t=>.5+.38*clamp((t-D0-.3)/(D1-D0-.3));
const HOLDW=u=>u;
add(D0,(t,k,u)=>{reset();const q=ease(k/.95),pi=lerp(-.02,-.17,q);inCk(t,{pitch:pi,pull:lerp(.3,-.55,q),nod:.04,fo:{nod:.05},la:.5,lb:.35});back(t,{y:1.16,f:60});ckW(t,7300,{land:16000});return{scene:S,post(){gauge(airIn(t),pop(k,.05,.2),{hot:.15})}}});
const FE=cue(15,'feeds')-.08;
add(T(15),(t,k,u)=>{reset();me(t,{pos:V(0,3-6*u,0),pitch:-.15,pw:.2});TR.visible=true;trail(t,ME,1,{up:14,L:130});look(V(92-4*u,-17,72).add(sway(t,.2)),V(2,1,0),46);out(t,5600,{clouds:1});return{scene:S,post(){gauge(airIn(t),1,{hot:.3})}}});
add(FE,(t,k,u,D)=>{reset();const o=out3((t-FE)/(D*.8));hold(t,{ox:lerp(.05,.85,o),fire:lerp(.35,1.05,o),heat:1,smoke:.8,sparks:o});look(V(lerp(3.5,3.95,ease(u)),1.15,.55).add(sway(t,.005)),V(0,1.12,1.2),57);return{scene:HS,post(){gauge(airIn(t),1,{hot:lerp(.35,.9,o)})}}});
/* ================= 8. the tests ================= */
const eng1={shirt:'#dfe4e8',pants:'#39404d',helmet:'#f2f4f5',hair:'#2f2118',skin:'#d9a27f',lod:0},E1=person(eng1),E2=person({...eng1,woman:true,shirt:'#3f6fa8',helmet:'#ffc81f',hair:'#1a1512',skin:'#b9805c'}),E3=person({...eng1,shirt:'#4c5a68',vest:'#ff6a1a',helmet:'#ffc81f',skin:'#e9b999'}),E2w=person({...eng1,woman:true,shirt:'#3f6fa8',helmet:'#ffc81f',hair:'#1a1512',skin:'#b9805c',worry:true,vest:'#ff6a1a'});for(const e of[E1,E2,E3,E2w])TS.add(e);
const crewT=(L)=>{for(const e of[E1,E2,E3,E2w])e.visible=false;for(const[e,x,z,ry,o={}]of L){e.visible=true;e.position.set(x,0,z);e.rotation.y=ry;const u=e.userData;u.head.rotation.set(o.nod??0,o.turn??0,0);u.spine.rotation.set(o.lean??0,0,0);for(const a of u.arms){a.a.quaternion.identity();a.a.rotation.set(0,0,a.s*.1);a.f.quaternion.identity();a.f.rotation.set(-.15,0,0)}e.updateMatrixWorld(true);if(o.arms)o.arms.forEach((p,i)=>p&&reach(e,i,p,V(i?.6:-.6,-1,-.2)))}};
add(T(16),(t,k,u)=>{reset();cham(t,{fire:.30,ox:.05,heat:.9,hemi:.5,smoke:.3,lamp:16});crewT([[E1,1.55,-.62,-PI/2,{turn:-.12}],[E3,1.75,.72,-PI/2,{turn:.12,nod:.05}]]);look(V(lerp(4.6,4.2,ease(u)),1.72,.12).add(sway(t,.004)),V(0,1.46,0),49);return{scene:TS,post(){pill('U.S. FIRE TESTS',540,300,pop(k,.1),{s:58,bg:'rgba(9,13,19,.9)'})}}});
const CB=cue(17,'came')-.25,STR=T(18);
add(T(17),(t,k,u)=>{reset();const o=ease((t-CB)/(STR-CB));cham(t,{fire:lerp(.22,.8,o),ox:lerp(0,.55,o),heat:lerp(.8,1.3,o),smoke:.4,hemi:.22});crewT([]);look(V(lerp(2.0,1.45,ease(u)),1.46,.0).add(sway(t,.003)),V(-1.6,lerp(1.25,1.30,u),0),50);return{scene:TS}});
add(STR,(t,k,u)=>{reset();const o=out3(k/.35);cham(t,{fire:lerp(.9,1.35,o),ox:1,heat:1.4,smoke:.5,hemi:.25});crewT([[E1,1.15,-.80,-PI/2+.25,{lean:-.10*o}],[E3,1.25,.84,-PI/2-.2,{lean:-.14*o,arms:[null,null]}]]);look(V(lerp(3.15,3.0,u),1.60,.04).add(hit(k,.12)).add(load(t,.008)),V(-.4,1.44,0),46);return{scene:TS}});
/* ================= 9. Dubai ================= */
add(T(19),(t,k,u)=>{reset();me(t,{pos:V(0,0,0),pitch:-.035,pw:.2});TR.visible=true;trail(t,ME,1.1,{L:330,up:20,n:120});look(V(-150+10*u,-9,-172).add(sway(t,.15)),V(-24+6*u,-7,0),46);world(1350,t*120,t,{size:36,land:-1e7,clouds:0,low:1,ki:.35,hi:.22,env:.8});return{scene:S,post(){pill('DUBAI, 2010',540,300,pop(k,.25),{s:58,bg:'rgba(9,13,19,.9)'})}}});
add(T(20)-.12,(t,k,u)=>{reset();inCk(0,{la:.55,lz:0,lb:0,scr:.0});SCR.forEach(m=>m.emissiveIntensity=.0);CK.traverse(o=>{if(o.isSkinnedMesh&&o.parent.visible)o.userData.h=1});const H=CK.children.filter(o=>o.userData.hips);H.forEach(o=>o.visible=false);HM.forEach(m=>m.visible=true);LA.position.copy(CK.localToWorld(V(1.0,1.75,0)));LA.color.set('#ffb98a');LA.intensity=7;lookIn(V(1.0+.04*u,1.42,-.95),V(-.2,.94,-.02),74);ckW(0,1400,{land:3000,hi:.75,ki:1.2,env:1.2});return{scene:S,post(){H.forEach(o=>o.visible=true);BACKW.visible=true}}});
const B0=cue(21,'batteries')-.12;
add(T(21),(t,k,u)=>{reset();batt(t,B0,{gap:.5});look(V(80+lerp(.44,.40,u),lerp(.47,.42,u),lerp(.40,.35,u)).add(sway(t,.0015)),V(80-.01,.135,0),36);return{scene:HS}});
/* ================= 10. the hard choice ================= */
add(T(22),(t,k,u)=>{reset();const y=.36+.004*sin(t*1.9);hall(t,{fire:1,ox:1,shut:0,heat:1,lamp:.16,hemi:.3,ext:V(2.55,y,.05),er:1.25,tilt:.012*sin(t*1.6)});crewT([[E2w,3.05,.34,-PI/2,{lean:.12,nod:.05,arms:[V(2.55,y+.60,.05),null]}]]);look(V(lerp(4.25,3.75,ease(u)),.86,lerp(-.80,-.66,ease(u))).add(sway(t,.003)),V(1.9,.80,.24),46);return{scene:TS}});
const TH=cue(23,'kill')-.06,KF=cue(23,'stopped');
add(T(23),(t,k,u)=>{reset();const d=TH-.26,q=clamp((t-d)/.26),y=.34*(1-q*q),b=Math.max(0,t-TH);const ex=V(2.55,y+.012*Math.abs(sin(b*26))*exp(-b*9),.05);hall(t,{fire:1,ox:1,shut:0,heat:1,lamp:.18,hemi:.3,ext:ex,er:1.25,tilt:.05*sin(b*22)*exp(-b*6)});crewT([[E2w,3.05,.34,-PI/2,{lean:lerp(.55,.12,ease(b/.7)),nod:.2,arms:[t<d?V(2.55,y+.60,.05):mix(V(2.55,.94,.05),V(2.92,.86,.08),ease((t-d)/.6)),null]}]]);look(V(4.05,.40,-.95).add(hit(b,.045)).add(sway(t,.002)),V(1.7,.58,.32),50);return{scene:TS}});
add(T(24),(t,k,u)=>{reset();hall(t,{fire:1.15,ox:1,shut:0,heat:1.2,lamp:.12,hemi:.25});crewT([[E1,4.0,-1.5,-PI/2],[E2w,4.1,-.2,-PI/2],[E3,4.0,1.2,-PI/2]]);look(V(lerp(6.9,6.5,u),1.5,.35).add(sway(t,.004)),V(0,1.45,0),42);return{scene:TS}});
const SL=cue(25,'box')+.10,IB=T(25);
add(IB,(t,k,u)=>{reset();const q=clamp((t-SL+.30)/.30),sh=q*q*q,b=t-SL;hall(t,{fire:1.15*(1-.0*q),ox:1,shut:Math.max(.02,sh),heat:1.2,seam:b>0?1.0:0,lamp:lerp(.12,.5,ease(b/.8)),hemi:.28,dust:b});crewT([]);look(V(lerp(4.6,4.35,u),1.05,-.75).add(hit(b,.13)).add(sway(t,.003)),V(.6,1.10,.0),50);return{scene:TS}});
/* ================= 11. four hours ================= */
const HR=[T(27),T(28),T(29)];
add(T(26),(t,k,u)=>{reset();hall(t,{fire:0,shut:1,seam:1.25,lamp:.35,hemi:.25,wisp:.3});crewT([]);look(V(lerp(3.7,3.3,ease(u)),1.25,1.15).add(sway(t,.002)).add(load(t,.0025)),V(1.0,1.05,.30),46);return{scene:TS,post(){pill('650°C',540,300,pop(k,.12,.12),{s:132,bg:'#ff5a1f'})}}});
const wide=(t,z,h,o={})=>{hall(t,{fire:0,shut:1,clock:h,lamp:.5,hemi:.3,...o});look(V(z,1.62,o.dz??.2),V(-1,1.95,0),44)};
[[27,1,8.4,1.15,.42],[28,2,7.5,1.0,.36],[29,4,6.6,.8,.30]].forEach(([i,h,z,s,l])=>add(HR[i-27],(t,k,u)=>{reset();crewT(i===27?[[E1,3.9,-1.45,-PI/2],[E2w,4.0,1.35,-PI/2]]:i===28?[[E1,3.4,-1.5,-PI/2,{nod:.1}],[E2w,3.2,1.5,-PI/2-.2]]:[[E2w,3.0,1.5,-PI/2-.15],[E3,3.1,-1.5,-PI/2+.1]]);wide(t,z-.12*u,h,{seam:s,lamp:l,wisp:.25});return{scene:TS}}));
add(T(30),(t,k,u)=>{reset();hall(t,{fire:0,shut:1,seam:lerp(.55,.10,ease(k/1.8)),lamp:.75,hemi:.35,clock:4,wisp:.12});crewT([[E2w,2.55,-.95,-PI/2+.55,{nod:.05}]]);look(V(lerp(7.3,6.5,ease(u)),1.5,.7).add(sway(t,.002)),V(-1,1.78,-.05),45);return{scene:TS}});
/* ================= 12. down again ================= */
const E0=T(31),EA=T(32),EE=T(33),EB=T(34);const airB=t=>.5+.5*clamp((t-EA)/(EE-EA+.25)),whenIn=r=>lerp(EA-.2,EE+.1,(r-.5)/.5);
add(E0,(t,k,u)=>{reset();const q=ease((k-.1)/1.1),pi=lerp(-.02,-.19,q);inCk(t,{pitch:pi,pull:lerp(.3,-.6,q),nod:.03,fo:{nod:.05},la:.5,lb:.35});back(t,{y:1.14,f:60});ckW(t,7300,{land:9000});return{scene:S,post(){gauge(.5,pop(k,.05,.2))}}});
add(EA,(t,k,u)=>{reset();glass(t,5200,{pitch:0,ox:lerp(.2,.8,ease(u)),fire:lerp(.4,.8,u)});airDots(t,whenIn,1,0);topCam(t,u,{h0:53,h1:50,z0:49,z1:46});out(t,5200,{clouds:.6,size:36,ki:2.2});return{scene:S,post(){gauge(airB(t),1,{hot:.5*u})}}});
add(EE,(t,k,u)=>{reset();const o=out3(k/.5);cham(t+7,{wall:false,fire:lerp(.5,1.4,o),ox:lerp(.2,1,o),heat:1.5,smoke:.5,hemi:.2});crewT([]);look(V(lerp(1.7,1.55,u),1.35,.0).add(hit(k-.05,.10)).add(load(t,.012)),V(-1.4,1.30,0),58);return{scene:TS,post(){gauge(airB(t),1,{hot:1})}}});
const HO=cue(34,'holds');
add(EB,(t,k,u,D)=>{reset();const f=1-ease((t-HO-.55)/1.3),push=f;hold(t,{box:'new',shut:1,fire:0,ox:0,light:.05+.13*f,heat:0,seam:lerp(.18,1.75,f),smoke:.12+.25*f,sparks:0,cool:5,hemi:.42});look(V(lerp(4.7,4.0,ease(u)),1.42,-.28).add(load(t,.011*push)),V(0,1.12,1.30),50);return{scene:HS,post(){gauge(1,1-pop(t,HO+.5,.4),{hot:1})}}});
/* ================= 13. home ================= */
const WALK=new THREE.Group();S.add(WALK);const mkP=(hair,skin)=>{const p=person({lod:0,shirt:'#f4f6f8',pants:'#1c2433',hair,skin,tie:'#1b2436'});const nv=M('#18202e'),go=M('#f2c14a',{metalness:.6,roughness:.3}),u=p.userData;for(const s of[-1,1]){const e=mesh(rbox(.1,.014,.05,.006),nv,s*.145,.475,0);e.rotation.z=-s*.32;u.spine.add(e);for(const k of[-.024,-.004,.016]){const q=mesh(box(.009,.004,.05),go,s*.145+k,.484,0);q.rotation.z=-s*.32;u.spine.add(q)}}WALK.add(p);return p};
const P1=mkP('#3a2a20','#e2ab87'),P2=mkP('#17120f','#a8714e');const carried=mask();carried.visible=true;carried.scale.setScalar(1.05);P1.userData.arms[1].f.add(carried);carried.position.set(.02,-.42,.02);carried.rotation.set(.3,.9,0);
const TB2=uld({fr:true});TB2.position.set(-3.4,0,-1.75);TB2.rotation.y=-.30;WALK.add(TB2);{const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d'),r=rnd(5);for(let i=0;i<150;i++){const e=i%4,q=r(),x=e<1?q*256:e<2?q*256:e<3?8+r()*22:226+r()*22,y=e<2?6+r()*46:q*256,s=14+r()*30,gr=g.createRadialGradient(x,y,0,x,y,s);gr.addColorStop(0,'rgba(20,14,10,.30)');gr.addColorStop(1,'rgba(20,14,10,0)');g.fillStyle=gr;g.fillRect(0,0,256,256)}const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;const m=mesh(new THREE.PlaneGeometry(1.95,2.1).rotateY(PI/2),new THREE.MeshStandardMaterial({map:t,transparent:true,roughness:.95,depthWrite:false}),1.045,1.08,0,false);TB2.add(m)}
const step=(p,t,x,z,ph,o={})=>{const u=p.userData,w=t*4.6+ph,s=sin(w);p.position.set(x,0,z);p.rotation.y=PI/2+(o.ry||0);u.legs.forEach((l,i)=>{const q=sin(w+i*PI);l.a.rotation.x=-.36*q;l.f.rotation.x=.12+.55*Math.max(0,cos(w+i*PI))});u.hips.position.y=.935+.018*cos(w*2);u.hips.rotation.z=.02*s;u.spine.rotation.set(.03,-.05*s,-.02*s);u.head.rotation.set(o.nod??.02,o.turn??0,0);u.arms.forEach((a,i)=>{a.a.quaternion.identity();a.f.quaternion.identity();a.a.rotation.set((o.still===i?.05:.30)*sin(w+i*PI),0,a.s*.1);a.f.rotation.set(-.22,0,0)})};
const END=end(35)+1.9;
add(T(35),(t,k,u,D)=>{reset();WALK.visible=true;RW.visible=true;RW.position.set(-600,0,0);me(t,{pos:V(-41,-ME.userData.gy,-7),pw:0});ME.userData.parts.gear.visible=true;for(const h of lt)h.material.opacity=.25;bea.material.opacity=0;const x=-1.6+.98*k;step(P1,t,x,.50,0,{turn:lerp(0,.38,ease((k-1.5)/.7)),still:1});step(P2,t,x-.12,1.28,2.2,{turn:-.25*ease((k-1.8)/.7)});look(V(lerp(5.5,6.5,u),1.38,1.0).add(sway(t,.004)),V(-3,1.62,.10),40);world(0.02,0,t,{warm:1,low:1,land:-1e7,clouds:.7,size:16,at:V(-2,0,0),hi:.75,env:.9});return{scene:S}});
run(shots,END);
