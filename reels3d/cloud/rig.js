// A small workshop for characters: smooth skins grown from distance fields on one eleven-bone skeleton of any proportions,
// and faces drawn like ink on a patch that follows the skin. cast.js builds the characters.
import * as THREE from 'three';
const {min,max,abs,sqrt,sin,cos,hypot,exp,PI}=Math;
export const cl=(x,a=0,b=1)=>min(b,max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mx=(a,b,t)=>a+(b-a)*t;
export const smin=(a,b,k)=>{const h=max(k-abs(a-b),0)/k;return min(a,b)-h*h*k*.25},smax=(a,b,k)=>-smin(-a,-b,k);
export const cone=(x,y,z,a,b,r1,r2)=>{const bx=b[0]-a[0],by=b[1]-a[1],bz=b[2]-a[2],px=x-a[0],py=y-a[1],pz=z-a[2];const h=cl((px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz));return hypot(px-bx*h,py-by*h,pz-bz*h)-mx(r1,r2,h)};
export const ell=(x,y,z,c,r)=>{const a=(x-c[0])/r[0],b=(y-c[1])/r[1],d=(z-c[2])/r[2],k=sqrt(a*a+b*b+d*d),g=hypot(a/r[0],b/r[1],d/r[2]);return g<1e-6?-min(...r):k*(k-1)/g};
export const ring=(x,y,z,Y,R,r,sq=1)=>hypot(hypot(x,z/sq)-R,y-Y)-r;
export const add=(a,d,l)=>[a[0]+d[0]*l,a[1]+d[1]*l,a[2]+d[2]*l];
// surface nets, with the surface pulled exactly onto the field and shading taken from the field itself
export function net(f,lo,hi,h){const n=[0,1,2].map(i=>Math.ceil((hi[i]-lo[i])/h)+1),[nx,ny,nz]=n,v=new Float32Array(nx*ny*nz),id=(i,j,k)=>i+nx*(j+ny*k);
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)v[id(i,j,k)]=f(lo[0]+i*h,lo[1]+j*h,lo[2]+k*h);
  const vi=new Int32Array(nx*ny*nz).fill(-1),P=[],I=[],C=[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]],Ed=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const q=C.map(c=>v[id(i+c[0],j+c[1],k+c[2])]);let m=0;for(const a of q)if(a<0)m++;if(m===0||m===8)continue;let x=0,y=0,z=0,c=0;for(const[a,b]of Ed){if((q[a]<0)===(q[b]<0))continue;const t=q[a]/(q[a]-q[b]);x+=mx(C[a][0],C[b][0],t);y+=mx(C[a][1],C[b][1],t);z+=mx(C[a][2],C[b][2],t);c++}vi[id(i,j,k)]=P.length/3;P.push(lo[0]+(i+x/c)*h,lo[1]+(j+y/c)*h,lo[2]+(k+z/c)*h)}
  const S=[1,nx,nx*ny];for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const o=id(i,j,k);for(let a=0;a<3;a++){const s0=v[o]<0,s1=v[o+S[a]]<0;if(s0===s1)continue;const b=S[(a+1)%3],c=S[(a+2)%3],A=vi[o],B=vi[o-b],D=vi[o-c],E=vi[o-b-c];if(A<0||B<0||D<0||E<0)continue;if(s0)I.push(A,B,E,A,E,D);else I.push(A,E,B,A,D,E)}}
  const N=new Float32Array(P.length),AO=new Float32Array(P.length/3),e=h*.35;for(let i=0;i<P.length;i+=3){let gx,gy,gz;for(let it=0;it<2;it++){const x=P[i],y=P[i+1],z=P[i+2],d=f(x,y,z);gx=f(x+e,y,z)-f(x-e,y,z);gy=f(x,y+e,z)-f(x,y-e,z);gz=f(x,y,z+e)-f(x,y,z-e);const l=hypot(gx,gy,gz)||1,G=l/(2*e);gx/=l;gy/=l;gz/=l;if(it===0){const m=cl(-d/max(G,.4),-h*.5,h*.5);P[i]+=gx*m;P[i+1]+=gy*m;P[i+2]+=gz*m}}N[i]=gx;N[i+1]=gy;N[i+2]=gz;let o=0;for(const s of[.015,.04])o+=max(0,s-f(P[i]+gx*s,P[i+1]+gy*s,P[i+2]+gz*s))/s;AO[i/3]=1-cl(o/2)*.5}
  return{P:new Float32Array(P),N,I,AO}}

const A0=56*PI/180;
export function bones(d){const o={sh:[],el:[],wr:[],d:[],hp:[],kn:[],an:[],A0,HY:d.HY};for(const s of[-1,1]){const q=[s*sin(A0),-cos(A0),0],S=[s*d.sx,d.HY+d.sy,0];o.d.push(q);o.sh.push(S);o.el.push(add(S,q,d.A1));o.wr.push(add(S,q,d.A1+d.A2));o.hp.push([s*d.hx,d.HY+d.hd,0]);o.kn.push([s*d.hx,d.HY+d.hd-d.T1,0]);o.an.push([s*d.hx,d.foot,0])}return o}
const wf=(kind,d,J)=>(x,y,z)=>{const HY=d.HY,i=x>0?1:0,W=new Float32Array(11);
  if(kind==='head'){const h=ss(-.055,.015,y-HY-d.neck);W[2]=h;W[1]=1-h;return W}if(kind==='skull'){W[2]=1;return W}
  const legs=(sp)=>{const k=ss(HY+.035,HY-.115,y+(z<0?.05*ss(0,-.1,z):0)),yk=J.kn[0][1],w=d.T1*.24,q=ss(yk+w,yk-w,y),s=sp?ss(-.09,.09,x):y>HY-.16?ss(-.03,.03,x):i;W[0]=1-k;W[7]=k*(1-q)*(1-s);W[8]=k*(1-q)*s;W[9]=k*q*(1-s);W[10]=k*q*s};
  if(kind==='legs'){legs(false);return W}
  const _S=J.sh[i],_D=J.d[i],_u=(x-_S[0])*_D[0]+(y-_S[1])*_D[1],_p=hypot(x-_S[0]-_u*_D[0],y-_S[1]-_u*_D[1],z),sleeve=_u>.06&&_p<.078;if(kind==='coat'&&y<HY-.02&&!sleeve){legs(true);/* a skirt follows the thighs only in part */const k=.62;W[7]=(W[7]+W[9])*k;W[8]=(W[8]+W[10])*k;W[9]=W[10]=0;W[0]=1-W[7]-W[8];return W}
  const S=J.sh[i],D=J.d[i],u=(x-S[0])*D[0]+(y-S[1])*D[1],p=hypot(x-S[0]-u*D[0],y-S[1]-u*D[1],z);if(kind==='hand'){W[5+i]=1;return W}
  const arm=kind==='trunk'?0:kind==='arm'?ss(-.05,.05,u):ss(-.045,.075,u)*ss(.115,.055,p),w=d.A1*.28,q=ss(d.A1-w,d.A1+w,u),hp=kind==='coat'?ss(HY+.09,HY-.02,y):ss(HY+.09,HY-.05,y);W[3+i]=arm*(1-q);W[5+i]=arm*q;W[1]=(1-arm)*(1-hp);W[0]=(1-arm)*hp;return W};
const cache=new Map();
function part(key,f,lo,hi,h,w,tint,oy=0){key+=h;if(cache.has(key))return cache.get(key);const{P,N,I,AO}=net(f,lo,hi,h),n=P.length/3,si=new Uint16Array(n*4),sw=new Float32Array(n*4),C=new Float32Array(n*3);
  for(let i=0;i<n;i++){P[3*i+1]+=oy;const x=P[3*i],y=P[3*i+1],z=P[3*i+2],W=w(x,y,z),o=[...W.keys()].sort((a,b)=>W[b]-W[a]).slice(0,4),T=o.reduce((a,b)=>a+W[b],0)||1;o.forEach((b,k)=>{si[4*i+k]=b;sw[4*i+k]=W[b]/T});const c=tint?tint(x,y-oy,z,N[3*i],N[3*i+1],N[3*i+2]):[1,1,1],a=mx(1,AO[i],.7);for(let k=0;k<3;k++)C[3*i+k]=c[k]*a}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4));g.setIndex(I);cache.set(key,g);return g}
export const rgb=c=>{const k=new THREE.Color(c);return[k.r,k.g,k.b]};export const mix3=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t);
/* parts: {name:{f,box:[lo,hi],h,w(weights),m(material),tint,head}} ; returns the group with userData like /lib/body.js */
export function build(id,d,parts){const J=bones(d),g=new THREE.Group(),G=()=>new THREE.Group(),hips=G();hips.position.y=d.HY;g.add(hips);const spine=G();hips.add(spine);const head=G();head.position.set(0,d.neck,0);spine.add(head);const arms=[],legs=[];
  for(const i of[0,1]){const s=i?1:-1,a=G();a.position.set(s*d.sx,d.sy,0);a.rotation.z=s*A0;spine.add(a);const f=G();f.position.y=-d.A1;a.add(f);arms.push({a,f,s})}
  for(const i of[0,1]){const a=G();a.position.set((i?1:-1)*d.hx,d.hd,0);hips.add(a);const f=G();f.position.y=-d.T1;a.add(f);legs.push({a,f})}
  g.updateMatrixWorld(true);const sk=new THREE.Skeleton([hips,spine,head,arms[0].a,arms[1].a,arms[0].f,arms[1].f,legs[0].a,legs[1].a,legs[0].f,legs[1].f]);
  for(const[n,p]of Object.entries(parts(J))){const m=new THREE.SkinnedMesh(part(id+n,p.f,...p.box,p.h,wf(p.w,d,J),p.tint,p.head?d.HY+d.neck:0),p.m);m.bind(sk,new THREE.Matrix4());m.castShadow=m.receiveShadow=true;m.frustumCulled=false;m.name=n;g.add(m)}
  g.userData={hips,spine,head,arms,legs,dim:d};for(const a of arms)a.a.rotation.z=a.s*.14;return g}
/* a drawing on the face: draw(ctx,e) paints a 1000x1000 square that covers w x h metres centred at (0,cy) and lies on the skin */
export function decal(head,F,{w,h,cy,off=.002,rough=.35,n=30,px=1024},draw){const c=document.createElement('canvas');c.width=c.height=px;const x=c.getContext('2d'),t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const front=(X,Y)=>{let a=0,b=.34;for(let i=0;i<20;i++){const m=(a+b)/2;if(F(X,Y,m)<0)a=m;else b=m}return a};
  const P=[],U=[],I=[];for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const X=(i/n-.5)*w,Y=cy+(j/n-.5)*h;P.push(X,Y,front(X,Y)+off);U.push(i/n,j/n)}for(let j=0;j<n;j++)for(let i=0;i<n;i++){const a=j*(n+1)+i;if(P[a*3+2]<.03+off)continue;I.push(a,a+1,a+n+1,a+1,a+n+2,a+n+1)}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(U,2));g.setIndex(I);g.computeVertexNormals();
  const m=new THREE.Mesh(g,new THREE.MeshStandardMaterial({map:t,transparent:true,roughness:rough,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}));m.renderOrder=3;m.receiveShadow=true;head.add(m);let last='';
  return e=>{const k=JSON.stringify(e,(_,v)=>typeof v==='number'?+v.toFixed(3):v);if(k===last)return;last=k;x.setTransform(px/1000,0,0,px/1000,0,0);x.clearRect(0,0,1000,1000);draw(x,e);t.needsUpdate=true}}
