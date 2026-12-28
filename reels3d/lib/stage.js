// Shared stage for a 3D reel: renderer, camera helpers, captions, labels, cues taken from the voice, water and rock looks.
import * as THREE from 'three';
import {V,clamp,ease,lerp,rnd,tex} from './kit.js';
const Q=new URLSearchParams(location.search);export const K=+(Q.get('k')||1),W=1080*K,H=1920*K;
export const tl=await(await fetch('timeline.json')).json();
export const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true,logarithmicDepthBuffer:!!window.LOGDEPTH});R.setPixelRatio(1);R.setSize(W,H);R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;R.toneMapping=THREE.NeutralToneMapping;R.toneMappingExposure=1.02;R.localClippingEnabled=true;
const out=document.createElement('canvas');out.width=W;out.height=H;export const X=out.getContext('2d');document.body.append(out);await document.fonts.load('800 40px M');
export const cam=new THREE.PerspectiveCamera(40,W/H,.05,1500);
export function look(p,q,f,roll=0){cam.position.copy(p);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.fov=f;cam.lookAt(q);cam.userData.d=p.distanceTo(q);cam.updateProjectionMatrix();cam.updateMatrixWorld(true)}
export const mix=(a,b,u)=>a.clone().lerp(b,u);
// cue(sentence, 'word') = when that word starts; end(sentence)
export const cue=(i,w)=>w?tl[i].words.find(q=>q[0].toLowerCase().replace(/[^a-z0-9]/g,'').startsWith(w))[1]:tl[i].s;export const end=i=>tl[i].e;
function rr(x,y,w,h,r){X.beginPath();X.roundRect(x,y,w,h,r)}
export function pill(txt,x,y,p,o={}){if(p<=0)return;const s=(o.s||62)*K,sc=p<1?(.6+.4*ease(p)+.12*Math.sin(p*Math.PI)):1;X.save();X.translate(x*K,y*K);X.scale(sc,sc);X.globalAlpha=clamp(p*2);X.font=`800 ${s}px M`;const w=X.measureText(txt).width+s*.9,h=s*1.55;{const m=w/2+45*K,cx=clamp(x*K,m,W-m);X.translate((cx-x*K)/sc,0)}X.shadowColor='rgba(0,0,0,.35)';X.shadowBlur=18*K;X.shadowOffsetY=6*K;X.fillStyle=o.bg||'#17212b';rr(-w/2,-h/2,w,h,h*.24);X.fill();X.shadowColor='transparent';X.fillStyle=o.fg||'#fff';X.textAlign='center';X.textBaseline='middle';X.fillText(txt,0,s*.05);X.restore();X.globalAlpha=1}
export function proj(v){const p=v.clone().project(cam);return[(p.x*.5+.5)*1080,(-p.y*.5+.5)*1920]}
export function tag(txt,v,dy,p,o){if(p<=0)return;const[x,y]=proj(v);X.strokeStyle=o?.bg||'#17212b';X.lineWidth=5*K;X.globalAlpha=clamp(p*2);X.beginPath();X.moveTo(x*K,y*K);X.lineTo(x*K,(y+dy)*K);X.stroke();X.beginPath();X.arc(x*K,y*K,9*K,0,7);X.fillStyle=o?.bg||'#17212b';X.fill();X.globalAlpha=1;pill(txt,x,y+dy,p,o)}
// spoken numbers shown as digits in the captions
const SW={'nineteen seventy-six':'1976','nineteen eighty-eight':'1988','three hundred and forty':'340','twenty-five':'25','two thousand and eight':'2008',...window.SAY};const SWN=Object.keys(SW).map(k=>k.split(' '));const low=w=>w.toLowerCase().replace(/[.,?]/g,'');
const chunks=[];for(const s of tl){const ws=[];for(let i=0;i<s.words.length;i++){const k=SWN.find(k=>k.every((q,j)=>s.words[i+j]&&low(s.words[i+j][0])===q));if(k){const b=s.words[i+k.length-1];ws.push([SW[k.join(' ')]+(/[.,?]$/.exec(b[0])||[''])[0],s.words[i][1],b[2]]);i+=k.length-1}else ws.push(s.words[i])}
  let c=[];const flush=()=>{if(c.length){chunks.push({t:c.map(w=>w[0]).join(' ').replace(/[.,:]+$/,''),s:c[0][1],e:c.at(-1)[2]});c=[]}};for(const w of ws){c.push(w);if(c.length===3||/[.,?]$/.test(w[0])||c.map(q=>q[0]).join(' ').length>14)flush()}flush()}
for(let i=0;i<chunks.length-1;i++)if(chunks[i+1].s-chunks[i].e<.35)chunks[i].e=chunks[i+1].s;
// a page can set window.CAPMIN (seconds) so that a very short word stays up long enough to read
if(window.CAPMIN)chunks.forEach((c,i)=>{c.e=Math.max(c.e,Math.min(c.s+window.CAPMIN,chunks[i+1]?chunks[i+1].s:1e9))});
// captions fade in after a silence and out before one; between two that touch they swap at once
// captions: big, with the words that carry the story in yellow (window.HOT, lower case)
const HOT=new Set();export const hot=(...w)=>w.forEach(x=>HOT.add(x));const bare=w=>w.toLowerCase().replace(/[^a-z0-9']/g,'');
export function caption(t){const c=chunks.find(c=>t>=c.s-.03&&t<c.e-.03);if(!c)return;const s=(window.CAPSIZE||84)*K,p=clamp((t-c.s+.03)/.09),I=chunks.indexOf(c),far=(i,j)=>!chunks[i]||!chunks[j]||chunks[j].s-chunks[i].e>.05;X.save();if(SM.join){if(far(I-1,I))X.globalAlpha=clamp((t-c.s+.045)/.08);if(far(I,I+1))X.globalAlpha=Math.min(X.globalAlpha,clamp((c.e-.03-t)/.08))}X.translate(W/2,H*.765);X.font=`800 ${s}px M`;X.textAlign='left';X.textBaseline='middle';X.lineJoin='round';const ws=c.t.split(' '),sp=s*.27,L=ws.map(w=>X.measureText(w).width),tot=L.reduce((a,b)=>a+b,0)+sp*(ws.length-1),q=Math.min(1,W*.9/tot)*(SM.join?.96+.04*ease(p):.9+.1*p);X.scale(q,q);let x=-tot/2;ws.forEach((w,i)=>{X.strokeStyle='rgba(12,16,22,.94)';X.lineWidth=s*.2;X.strokeText(w,x,0);x+=L[i]+sp});x=-tot/2;ws.forEach((w,i)=>{X.fillStyle=HOT.has(bare(w))?'#ffd23f':'#fff';X.fillText(w,x,0);x+=L[i]+sp});X.restore()}
// a fat arrow between two screen points (1080x1920 units), growing with p
export function arrow(x1,y1,x2,y2,p,o={}){if(p<=0)return;const q=ease(p),L=Math.hypot(x2-x1,y2-y1)*q,w=(o.w||44)*K,h=(o.h||100)*K;X.save();X.translate(x1*K,y1*K);X.rotate(Math.atan2(y2-y1,x2-x1));const l=L*K,b=Math.max(0,l-h*.9);X.beginPath();X.moveTo(0,-w/2);X.lineTo(b,-w/2);X.lineTo(b,-h*.62);X.lineTo(l,0);X.lineTo(b,h*.62);X.lineTo(b,w/2);X.lineTo(0,w/2);X.closePath();X.lineJoin='round';X.strokeStyle='rgba(12,16,22,.9)';X.lineWidth=16*K;X.stroke();X.fillStyle=o.bg||'#ffd23f';X.fill();X.restore()}
// a rubber stamp for wins and losses
export function stamp(txt,x,y,p,o={}){if(p<=0)return;const s=(o.s||150)*K,q=clamp(p),z=1+1.1*(1-ease(q));X.save();X.translate(x*K,y*K);X.rotate(o.rot??-.09);X.scale(z,z);X.globalAlpha=clamp(q*1.6);X.font=`800 ${s}px M`;const w=X.measureText(txt).width+s*.6,h=s*1.42;X.shadowColor='rgba(0,0,0,.45)';X.shadowBlur=24*K;X.shadowOffsetY=8*K;X.fillStyle=o.bg||'#d8362a';rr(-w/2,-h/2,w,h,h*.14);X.fill();X.shadowColor='transparent';X.strokeStyle=o.fg||'#fff';X.lineWidth=8*K;rr(-w/2+13*K,-h/2+13*K,w-26*K,h-26*K,h*.1);X.stroke();X.fillStyle=o.fg||'#fff';X.textAlign='center';X.textBaseline='middle';X.fillText(txt,0,s*.05);X.restore();X.globalAlpha=1}
// how far along: a bar from the start (top) to the goal (bottom)
export function gauge(v,p,a,b,col='#39b9f5'){if(p<=0)return;const x=78,y0=560,y1=1230,yy=lerp(y0,y1,clamp(v));X.save();X.globalAlpha=clamp(p);X.lineCap='round';const ln=(c,w,ya,yb)=>{X.strokeStyle=c;X.lineWidth=w*K;X.beginPath();X.moveTo(x*K,ya*K);X.lineTo(x*K,yb*K);X.stroke()};ln('rgba(12,16,22,.85)',46,y0,y1);ln('rgba(255,255,255,.28)',26,y0,y1);ln(col,26,y0,yy);X.beginPath();X.arc(x*K,yy*K,30*K,0,7);X.fillStyle=col;X.fill();X.strokeStyle='#fff';X.lineWidth=8*K;X.stroke();X.restore();pill(a,x,y0-78,p,{s:40});pill(b,x,y1+78,p,{s:40,bg:'#ffd23f',fg:'#17212b'})}
/* One camera that travels: fly([[t,[x,y,z],[x,y,z] looked at,fov,roll],...]) gives t => sets the camera. It passes every key without stopping,
   and speeds up and slows down softly. follow(t) => Vector3 is added, for a camera that goes along with somebody. */
export function fly(keys,o={}){const K0=keys.map(([t,p,q,f=42,r=0])=>[t,[...p,...q,f,r]]),n=K0.length,m=K0.map(([t,v],i)=>v.map((x,j)=>{if(!i||i===n-1)return 0;const a=(x-K0[i-1][1][j])/(t-K0[i-1][0]),b=(K0[i+1][1][j]-x)/(K0[i+1][0]-t);return a*b<=0?0:2*a*b/(a+b)}));
  const at=t=>{t=clamp(t,K0[0][0],K0[n-1][0]);let i=0;while(i<n-2&&t>K0[i+1][0])i++;const[a,x]=K0[i],[b,y]=K0[i+1],h=b-a,u=(t-a)/h,u2=u*u,u3=u2*u;return x.map((_,j)=>(2*u3-3*u2+1)*x[j]+(u3-2*u2+u)*h*m[i][j]+(3*u2-2*u3)*y[j]+(u3-u2)*h*m[i+1][j])};
  const s=o.soft??.14;return t=>{let w=0;const v=new Array(8).fill(0);for(let i=-4;i<=4;i++){const g=Math.exp(-i*i/5);w+=g;at(t+i*s/4).forEach((x,j)=>v[j]+=g*x)}for(let j=0;j<8;j++)v[j]/=w;const F=o.follow?o.follow(t):V(0,0,0);if(o.near)cam.near=o.near;look(V(v[0],v[1],v[2]).add(F).add(o.shake?o.shake(t):V(0,0,0)),V(v[3],v[4],v[5]).add(F),v[6],v[7])}}
/* shots: [{t, draw(t,k,u)->{scene,post,flash,hard,blur,nocap}, hard}] in time order.
   Smooth by default, for every reel (window.SMOOTH={...} changes a number, window.SMOOTH=false is the old look):
   sweep  seconds over which the lens rushes into a cut and settles after it, so one move carries across. 0 on a shot (sweep:0) leaves its start alone.
   join   seconds in which one shot melts into the next, for a shot that says melt:1 (white into white, dark into dark).
          A shot that opens on a flash, or says hard:1, cuts dead: no sweep, no melt.
   blur   how long the shutter stays open, in frames, when the camera moves fast. A shot adds blur:N for N exposures when its things move fast.
   drift  how far a resting camera wanders, in 1080-wide pixels, so no picture ever freezes.
   shade  shadows start at the lit side of a thing, which closes the bright cracks between it and its shadow. */
const SM={sweep:.24,join:.15,blur:.8,drift:3,shade:1,...(window.SMOOTH===false?{sweep:0,join:0,blur:0,drift:0,shade:0}:window.SMOOTH||{})};
const DV=window.DRAWN={last:0};
const canvas=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;return c};
const shaded=new WeakSet();const shade=sc=>sc.traverse(o=>{if(!o.isMesh||!o.castShadow)return;for(const m of[].concat(o.material))if(!shaded.has(m)){shaded.add(m);if(m.shadowSide===null&&m.side===THREE.FrontSide&&!m.transparent)m.shadowSide=THREE.DoubleSide}});
// two slow waves that never meet: the hand of somebody holding still
const wander=t=>{if(!SM.drift)return;const a=SM.drift/1080*2*Math.tan(cam.fov*Math.PI/360)*W/H;cam.rotateY(a*(.6*Math.sin(t*.83)+.4*Math.sin(t*1.47+1)));cam.rotateX(a*(.6*Math.sin(t*.71+2)+.4*Math.sin(t*1.31)));cam.updateMatrixWorld(true)};
// the lens rushes in before a cut (speeding up) and is still arriving after it (slowing down)
const rush=(left,k)=>{if(!SM.sweep)return;const o=clamp(1-left/SM.sweep),i=clamp(1-k/(SM.sweep*1.5));const z=(1+.75*o**3)/(1+.45*i**3);if(z===1)return;cam.fov=2*Math.atan(Math.tan(cam.fov*Math.PI/360)/z)*180/Math.PI;cam.updateProjectionMatrix()};
// how many 1080-wide pixels the picture shifts between two cameras, measured at what the camera looks at
const shift=(a,b)=>{let m=0;for(const[x,y]of[[0,0],[.7,.7],[-.7,-.7]]){const v=V(x,y,.5).unproject(a.c).sub(a.p).normalize().multiplyScalar(a.d).add(a.p),n=v.project(b.c);m=Math.max(m,Math.hypot((n.x-x)*540,(n.y-y)*960))}return m};
const snap=()=>({c:cam.clone(),p:cam.position.clone(),d:cam.userData.d||5});
export function run(shots,DUR){window.DUR=DUR;window.CUT=shots.map(s=>s.t);const B=canvas(),BX=B.getContext('2d'),FR=1/60;
  const set=(n,t)=>{const a=shots[n].t,b=shots[n+1]?.t??DUR,k=t-a;X.globalAlpha=1;cam.near=.05;const r=shots[n].draw(t,k,clamp(k/(b-a)),b-a);wander(t);rush(n<shots.length-1&&joins(n+1)?b-t:9,n&&joins(n)?k:9);return r};
  const joins=n=>{const s=shots[n];return s.sweep!==0&&!s.melt&&s.hard===false};
  const shoot=r=>{if(SM.shade)shade(r.scene);r.scene.updateMatrixWorld(true);R.render(r.scene,cam)};
  const paint=(n,t)=>{let r,N=1;const a=shots[n].t,h=SM.blur*FR;
    if(h){const t0=Math.max(a,t-h/2),t1=t0+h;set(n,t0);const p=snap();r=set(n,t1);N=r.blur||clamp(Math.ceil(shift(p,snap())/9),1,10);
      if(N>1){for(let i=0;i<N;i++){r=set(n,lerp(t0,t1,(i+.5)/N));shoot(r);X.globalAlpha=1/(i+1);X.drawImage(R.domElement,0,0,W,H)}X.globalAlpha=1}}
    DV.last=N;if(N>1||h)r=set(n,t);if(N>1){r.scene.updateMatrixWorld(true)}else{shoot(r);X.drawImage(R.domElement,0,0,W,H)}
    if(r.under)r.under();const g=X.createRadialGradient(W/2,H*.46,H*.3,W/2,H*.5,H*.66);g.addColorStop(0,'rgba(4,10,20,0)');g.addColorStop(1,'rgba(4,10,20,.42)');X.fillStyle=g;X.fillRect(0,0,W,H);
    const f=r.flash||0;if(f>0){X.fillStyle=`rgba(255,255,255,${f})`;X.fillRect(0,0,W,H)}r.post?.();X.globalAlpha=1;return r};
  const dead=n=>{const s=shots[n];if(s.hard===undefined){const r=set(n,s.t+.001);s.hard=!!(r.hard||r.flash>.15)}return s.hard};
  shots.forEach((s,n)=>dead(n));window.draw=t=>{let n=shots.length-1;while(n>0&&t<shots[n].t)n--;const k=t-shots[n].t;
    const melt=shots[n].melt&&n>0&&k<SM.join&&!dead(n);const r=paint(n,t);
    if(melt){BX.globalAlpha=1;BX.drawImage(out,0,0);paint(n-1,t);X.globalAlpha=ease((k+FR)/(SM.join+FR));X.drawImage(B,0,0);X.globalAlpha=1}
    if(!Q.get('nocap')&&!r.nocap)caption(t)};
  window.frame=(t,q=.93)=>{draw(t);return out.toDataURL('image/jpeg',q)};window.READY=1}
/* ---------- looks ---------- */
export const NOISE=`float gh(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float gn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(gh(i),gh(i+vec3(1,0,0)),f.x),mix(gh(i+vec3(0,1,0)),gh(i+vec3(1,1,0)),f.x),f.y),mix(mix(gh(i+vec3(0,0,1)),gh(i+vec3(1,0,1)),f.x),mix(gh(i+vec3(0,1,1)),gh(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return gn(p)*.55+gn(p*2.1+3.)*.28+gn(p*4.3+7.)*.17;}`;
export const T={value:0};
export function waterM(o={}){const u={t:T,deep:{value:new THREE.Color(o.deep||'#0b5fa8')},hi:{value:new THREE.Color(o.hi||'#4cc7ee')},sc:{value:o.sc??1},fl:{value:o.flow||V(0,0,0)},op:{value:o.op??.86},foam:{value:o.foam??0},amp:{value:o.amp??.55},fogC:{value:new THREE.Color(o.fogC||'#000')},fogN:{value:o.fogN??1e5},fogF:{value:o.fogF??2e5},glow:{value:o.glow??.12}};
  const m=new THREE.ShaderMaterial({uniforms:u,transparent:o.op!==1,side:o.side??THREE.FrontSide,depthWrite:o.dw??true,vertexShader:`attribute float af;varying float vF;varying vec3 vN,vW;void main(){vF=af;vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`,
  fragmentShader:`uniform float t,sc,op,foam,amp,fogN,fogF,glow;uniform vec3 deep,hi,fl,fogC;varying float vF;varying vec3 vN,vW;${NOISE}
void main(){vec3 p=vW*sc-fl*t*sc;float e=.12;float a=fb(p+vec3(0,0,t*.6)),bx=fb(p+vec3(e,0,t*.6)),by=fb(p+vec3(0,e,t*.6)),bz=fb(p+vec3(0,0,e+t*.6));vec3 g=vec3(bx-a,by-a,bz-a)/e;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;N=normalize(N-g*amp);vec3 E=normalize(cameraPosition-vW);vec3 L=normalize(vec3(.4,.8,.5));
float d=max(dot(N,L),0.),f=pow(1.-max(dot(N,E),0.),2.6),s=pow(max(dot(N,normalize(L+E)),0.),70.);float c=1.-abs(2.*gn(p*1.7+vec3(t*.5))-1.);c=pow(c,7.);
vec3 col=mix(deep,hi,.22+.45*d)+hi*c*.32+vec3(.75,.92,1.)*f*.42+vec3(1.)*s*.75+deep*glow;float fo=smoothstep(.52,.78,fb(p*2.4+4.)+(foam+vF)-.38);col=mix(col,vec3(.93,.98,1.)*(.62+.42*d+.1),clamp(fo,0.,1.)*step(.001,foam+vF));
float D=length(cameraPosition-vW);col=mix(col,fogC,smoothstep(fogN,fogF,D));gl_FragColor=vec4(col,mix(op,1.,clamp(f+fo*step(.001,foam+vF),0.,1.)));
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`});return m}
// layered rock: warped strata, speckle and hairline cracks, in the object's own space
export function rockM(o={}){const m=new THREE.MeshStandardMaterial({color:'#fff',roughness:.92,side:o.side??THREE.FrontSide,...(o.m||{})});const c=(o.c||['#6f6252','#8b7a62','#5b5148','#a08d70']).map(x=>new THREE.Color(x));const sc=(o.sc??1).toFixed(3),bd=(o.band??1).toFixed(3),bump=(o.bump??.5).toFixed(3);
  m.onBeforeCompile=s=>{c.forEach((x,i)=>s.uniforms['rc'+i]={value:x});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vGp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvGp=position;');
   s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vGp;uniform vec3 rc0,rc1,rc2,rc3;${NOISE}`).replace('#include <color_fragment>',`#include <color_fragment>
{vec3 q=vGp*${sc};float w=fb(q*.35)*3.2+q.x*.12;float y=q.y*${bd}+w;float b=fract(y*.31),k=floor(y*.31);float r=gh(vec3(k,3.,7.));vec3 a=mix(rc0,rc1,r);a=mix(a,rc2,step(.72,gh(vec3(k,9.,1.))));a=mix(a,rc3,step(.8,gh(vec3(k,2.,5.)))*.8);a*=.62+.52*smoothstep(0.,.14,b)*(1.-.3*b);float n=fb(q*2.6);a*=.72+.56*n;float cr=1.-smoothstep(0.,.045,abs(gn(q*.9+2.)-.5));a*=1.-.38*cr*step(.5,gn(q*.4));a+=vec3(.09)*smoothstep(.78,.92,gn(q*9.));diffuseColor.rgb*=a;}`)
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
{vec3 q=vGp*${sc}*2.2;float e=.15,a=fb(q);vec3 g=vec3(fb(q+vec3(e,0,0))-a,fb(q+vec3(0,e,0))-a,fb(q+vec3(0,0,e))-a)/e;normal=normalize(normal-(mat3(viewMatrix)*g)*${bump});}`)};m.customProgramCacheKey=()=>'rock'+sc+bd+bump;return m}
// a tube whose thickness changes along a path (fingers of water, cement)
export function vtube(curve,u0,u1,rf,n=70,m=14){const P=[],N=[],F=[],I=[];const fr=curve._fr||(curve._fr=curve.computeFrenetFrames(300,false));for(let i=0;i<=n;i++){const u=lerp(u0,u1,i/n),c=curve.getPointAt(clamp(u)),j=Math.round(clamp(u)*300),a=fr.normals[j],b=fr.binormals[j],r=Math.max(.0005,rf(u,i/n));for(let k=0;k<=m;k++){const q=k/m*Math.PI*2,x=Math.cos(q),y=Math.sin(q),d=a.clone().multiplyScalar(x).addScaledVector(b,y);P.push(c.x+d.x*r,c.y+d.y*r,c.z+d.z*r);N.push(d.x,d.y,d.z);F.push(0)}}for(let i=0;i<n;i++)for(let k=0;k<m;k++){const a=i*(m+1)+k,b=a+m+1;I.push(a,a+1,b,b,a+1,b+1)}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('normal',new THREE.Float32BufferAttribute(N,3));g.setAttribute('af',new THREE.Float32BufferAttribute(F,1));g.setIndex(I);g.computeVertexNormals();return g}
export const swap=(m,g)=>{m.geometry.dispose();m.geometry=g};
export function af(g,v=0){g.setAttribute('af',new THREE.Float32BufferAttribute(new Float32Array(g.attributes.position.count).fill(v),1));return g}
