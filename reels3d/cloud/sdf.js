// Grow a mesh from a distance field (from lib/body.js), with colour painted per point.
import * as THREE from 'three';
const {min,max,abs,sqrt,sin,cos,hypot,exp,PI}=Math;
const cl=(x,a=0,b=1)=>min(b,max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mixn=(a,b,t)=>a+(b-a)*t;
export const smin=(a,b,k)=>{const h=max(k-abs(a-b),0)/k;return min(a,b)-h*h*k*.25},smax=(a,b,k)=>-smin(-a,-b,k);
export const cone=(x,y,z,a,b,r1,r2)=>{const bx=b[0]-a[0],by=b[1]-a[1],bz=b[2]-a[2],px=x-a[0],py=y-a[1],pz=z-a[2];const h=cl((px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz));return hypot(px-bx*h,py-by*h,pz-bz*h)-mixn(r1,r2,h)};
export const ell=(x,y,z,c,r)=>{const a=(x-c[0])/r[0],b=(y-c[1])/r[1],d=(z-c[2])/r[2],k=sqrt(a*a+b*b+d*d);const g=hypot(a/r[0],b/r[1],d/r[2]);return g<1e-6?-min(...r):k*(k-1)/g};
export const add=(a,d,l)=>[a[0]+d[0]*l,a[1]+d[1]*l,a[2]+d[2]*l];
// surface nets
export function polygonise(f,lo,hi,h){const n=[0,1,2].map(i=>Math.ceil((hi[i]-lo[i])/h)+1),[nx,ny,nz]=n;const v=new Float32Array(nx*ny*nz),id=(i,j,k)=>i+nx*(j+ny*k);
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)v[id(i,j,k)]=f(lo[0]+i*h,lo[1]+j*h,lo[2]+k*h);
  const vi=new Int32Array(nx*ny*nz).fill(-1),P=[],I=[];const C=[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]],Ed=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const q=C.map(c=>v[id(i+c[0],j+c[1],k+c[2])]);let m=0;for(const a of q)if(a<0)m++;if(m===0||m===8)continue;let x=0,y=0,z=0,c=0;for(const[a,b]of Ed){if((q[a]<0)===(q[b]<0))continue;const t=q[a]/(q[a]-q[b]);x+=mixn(C[a][0],C[b][0],t);y+=mixn(C[a][1],C[b][1],t);z+=mixn(C[a][2],C[b][2],t);c++}
    vi[id(i,j,k)]=P.length/3;P.push(lo[0]+(i+x/c)*h,lo[1]+(j+y/c)*h,lo[2]+(k+z/c)*h)}
  const S=[1,nx,nx*ny];for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const o=id(i,j,k);for(let a=0;a<3;a++){const s0=v[o]<0,s1=v[o+S[a]]<0;if(s0===s1)continue;const b=S[(a+1)%3],c=S[(a+2)%3];const A=vi[o],B=vi[o-b],D=vi[o-c],E=vi[o-b-c];if(A<0||B<0||D<0||E<0)continue;if(s0)I.push(A,B,E,A,E,D);else I.push(A,E,B,A,D,E)}}
  const N=new Float32Array(P.length),AO=new Float32Array(P.length/3),e=h*.35;for(let i=0;i<P.length;i+=3){let gx,gy,gz;for(let it=0;it<2;it++){const x=P[i],y=P[i+1],z=P[i+2],d=f(x,y,z);gx=f(x+e,y,z)-f(x-e,y,z);gy=f(x,y+e,z)-f(x,y-e,z);gz=f(x,y,z+e)-f(x,y,z-e);const l=hypot(gx,gy,gz)||1,G=l/(2*e);gx/=l;gy/=l;gz/=l;const m=cl(-d/max(G,.4),-h*.5,h*.5);if(it===0){P[i]+=gx*m;P[i+1]+=gy*m;P[i+2]+=gz*m}}
    N[i]=gx;N[i+1]=gy;N[i+2]=gz;let o=0;for(const s of[.012,.03,.06])o+=max(0,s-f(P[i]+gx*s,P[i+1]+gy*s,P[i+2]+gz*s))/s;AO[i/3]=1-cl(o/3)*.75}
  return{P:new Float32Array(P),N,I,AO}}
export {cl,ss,mixn};
export function sculpt(f,lo,hi,h,tint,m={}){const{P,N,I,AO}=polygonise(f,lo,hi,h),n=P.length/3,C=new Float32Array(n*3);for(let i=0;i<n;i++){const c=tint(P[3*i],P[3*i+1],P[3*i+2],N[3*i],N[3*i+1],N[3*i+2]);for(let k=0;k<3;k++)C[3*i+k]=c[k]*mixn(.35,1,AO[i])}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));g.setIndex(I);
  const q=new THREE.Mesh(g,new THREE.MeshStandardMaterial({color:'#fff',vertexColors:true,roughness:.8,...m}));q.castShadow=q.receiveShadow=true;return q}
export const rgb=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]};
