// Fire, smoke, sparks, fog and air. Everything is a pure function of time, so any frame can be drawn on its own.
import * as THREE from 'three';
import {V,clamp,lerp,ease,rnd,tex,M} from '/lib/kit.js';
import {NOISE} from '/lib/stage.js';
const PI=Math.PI,sin=Math.sin,cos=Math.cos;
/* ---------- flames: noise on sheets that turn to the camera ---------- */
// L: [{x,y,z,w,h}] one sheet each. set(t, o, k): o = oxygen 0..1 (tall and bright, or low and dull red), k = overall strength
export function flames(L){const g=new THREE.InstancedBufferGeometry(),b=new THREE.PlaneGeometry(1,1);b.translate(0,.5,0);g.index=b.index;g.attributes.position=b.attributes.position;g.attributes.uv=b.attributes.uv;const P=new Float32Array(L.length*4),Q=new Float32Array(L.length*2);L.forEach((l,i)=>{P.set([l.x,l.y,l.z,l.w],i*4);Q.set([l.h,i*7.31+2],i*2)});g.setAttribute('ip',new THREE.InstancedBufferAttribute(P,4));g.setAttribute('iq',new THREE.InstancedBufferAttribute(Q,2));g.instanceCount=L.length;
 const u={t:{value:0},o:{value:1},k:{value:1}};const m=new THREE.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor,
 vertexShader:`attribute vec4 ip;attribute vec2 iq;uniform float o;varying vec2 u;varying float s,asp;void main(){u=vec2(uv.x*2.-1.,uv.y);s=iq.y;float h=iq.x*mix(.42,1.,o);asp=h/ip.w;vec4 w=modelMatrix*vec4(ip.xyz,1.);vec3 d=cameraPosition-w.xyz;d.y=0.;d=normalize(d);vec3 r=vec3(d.z,0.,-d.x);w.xyz+=r*position.x*ip.w+vec3(0.,1.,0.)*position.y*h;gl_Position=projectionMatrix*viewMatrix*w;vec4 q=projectionMatrix*viewMatrix*(w+vec4(normalize(cameraPosition-w.xyz)*.32,0.));gl_Position.z=q.z/q.w*gl_Position.w;}`, // sorted a little nearer, so a flame never shows a hard cut where it meets a carton
 fragmentShader:`uniform float t,o,k;varying vec2 u;varying float s,asp;${NOISE}
void main(){float sp=mix(.9,2.5,o),v=u.y,y=v*asp;float wx=(gn(vec3(u.x*1.1+s,y*1.3-t*sp*.8,t*.35+s))-.5)*1.15*v+(gn(vec3(u.x*2.6,y*3.-t*sp*1.5,s*2.+t*.6))-.5)*.42*v;float x=u.x+wx;
float f=gn(vec3(x*1.7+s,y*2.1-t*sp*1.25,s+t*.3))*.55+gn(vec3(x*4.2,y*4.4-t*sp*2.1,s*3.+t*.7))*.30+gn(vec3(x*9.,y*9.-t*sp*3.2,s))*.15;
float body=(1.-smoothstep(.15,1.,abs(x)*(1.+.55*v)))*(1.-pow(v,1.15))*1.25;float a=body+(f-.5)*1.75-.20-.30*v;a*=smoothstep(0.,.10,v+.06*f)*(1.-smoothstep(.72,1.,abs(u.x)))*(1.-smoothstep(.45,.97,v));
float q=clamp(a,0.,1.);if(q<.004)discard;q*=mix(.62,1.,o);
vec3 c=mix(vec3(.30,.015,.0),vec3(1.5,.24,.015),smoothstep(.02,.32,q));c=mix(c,vec3(2.9,1.05,.10),smoothstep(.28,.60,q));c=mix(c,vec3(3.6,2.5,.95),smoothstep(.58,.95,q));c*=mix(.42,1.,o)*k;
float al=smoothstep(.0,.35,q)*.82*min(k,1.);gl_FragColor=vec4(c*al,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
gl_FragColor=vec4(gl_FragColor.rgb*smoothstep(.0,.10,q),al*.75);}`});
 const o=new THREE.Mesh(g,m);o.frustumCulled=false;o.renderOrder=4;o.userData={u,fx:1,set(t,ox,k=1){u.t.value=t;u.o.value=ox;u.k.value=k;o.visible=k>.01}};return o}
export const flick=t=>.86+.14*(.5*sin(t*11.3)+.3*sin(t*23.7+1)+.2*sin(t*37.1+2));
/* ---------- soft sprites: smoke, fog, sparks, dust, foam ---------- */
const PT=tex(256,256,g=>{const r=rnd(4);for(let i=0;i<90;i++){const a=r()*6.283,d=r()*r()*74,x=128+cos(a)*d*1.1,y=130+sin(a)*d*.85,s=18+r()*30,l=205+r()*50-Math.max(0,y-128)*.7,q=g.createRadialGradient(x,y,0,x,y,s);q.addColorStop(0,`rgba(${l},${l},${l},.34)`);q.addColorStop(1,`rgba(${l},${l},${l},0)`);g.fillStyle=q;g.fillRect(0,0,256,256)}});
const DT=tex(64,64,g=>{const q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'#fff');q.addColorStop(.35,'rgba(255,255,255,.8)');q.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=q;g.fillRect(0,0,64,64)});
// put(x,y,z,size,r,g,b,alpha,rot) after begin(); call end() last
export function sprites(n,o={}){const g=new THREE.InstancedBufferGeometry(),b=new THREE.PlaneGeometry(1,1);g.index=b.index;g.attributes.position=b.attributes.position;g.attributes.uv=b.attributes.uv;const A=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4),B=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4),C=new THREE.InstancedBufferAttribute(new Float32Array(n),1);g.setAttribute('ip',A);g.setAttribute('ic',B);g.setAttribute('ir',C);
 const m=new THREE.Mesh(g,new THREE.ShaderMaterial({transparent:true,depthWrite:false,depthTest:!o.top,blending:o.add?THREE.AdditiveBlending:THREE.NormalBlending,uniforms:{map:{value:o.dot?DT:PT}},vertexShader:`attribute vec4 ip,ic;attribute float ir;varying vec2 u;varying vec4 c;void main(){u=uv;c=ic;vec4 p=modelViewMatrix*vec4(ip.xyz,1.);float a=cos(ir),b=sin(ir);p.xy+=mat2(a,b,-b,a)*position.xy*ip.w;c.a*=clamp((-p.z-${(o.near??.2).toFixed(2)})/${(o.fade??.6).toFixed(2)},0.,1.);gl_Position=projectionMatrix*p;}`,fragmentShader:`uniform sampler2D map;varying vec2 u;varying vec4 c;void main(){vec4 q=texture2D(map,u);gl_FragColor=vec4(c.rgb*q.rgb,c.a*q.a);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}`}));m.frustumCulled=false;m.renderOrder=o.order??5;let k=0;m.userData={fx:1,begin(){k=0},put(x,y,z,s,r,gg,b,a,rot=0){if(k>=n||a<=.003)return;A.setXYZW(k,x,y,z,s);B.setXYZW(k,r,gg,b,a);C.setX(k,rot);k++},end(){g.instanceCount=k;m.visible=k>0;A.needsUpdate=B.needsUpdate=C.needsUpdate=true}};return m}
/* ---------- charred cargo whose cracks glow; heat.value 0..1 ---------- */
export function charM(o={}){const u={heat:{value:.5},t:{value:0}};const m=new THREE.MeshStandardMaterial({color:o.c||'#241d19',roughness:.95});m.userData.u=u;m.onBeforeCompile=s=>{s.uniforms.heat=u.heat;s.uniforms.ht=u.t;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vGp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvGp=(modelMatrix*vec4(position,1.)).xyz;');s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vGp;uniform float heat,ht;${NOISE}`).replace('#include <color_fragment>',`#include <color_fragment>
{float n=fb(vGp*7.),as=smoothstep(.5,.75,fb(vGp*13.+4.));diffuseColor.rgb=diffuseColor.rgb*(.45+1.1*n)+vec3(.10,.09,.085)*as;}`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
{vec3 q=vGp*${(o.sc??5).toFixed(1)};float wv=fb(q*.9+2.),fi=fb(q*3.1+wv*3.);float rg=smoothstep(.44,.72,gn(vGp*2.3+vec3(ht*.04,-ht*.05,ht*.07)));float e=wv*.55+fi*.60;float br=.62+.38*sin(ht*1.5+7.*gn(vGp*1.6));float h=heat*br*(pow(smoothstep(.53,.84,e),1.8)*(.22+1.35*rg)+rg*rg*.03);totalEmissiveRadiance+=mix(vec3(.80,.045,.0),vec3(2.3,.52,.04),clamp(h*1.2,0.,1.))*h*2.1;}`)};m.customProgramCacheKey=()=>'char'+(o.sc??5);return m}
