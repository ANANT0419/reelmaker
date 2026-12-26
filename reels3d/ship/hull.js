// The ship's shape and its physics, with no drawing in it: a C11-size container ship (262 x 40 x 24.45 m, draught 12.34 m)
// whose ends are wide on top and narrow underneath. x runs to the bow, y is up from the keel, metres.
// Everything the film shows about "wide / skinny" and the growing roll is calculated here from this shape.
const {min,max,abs,sin,cos,sqrt,PI}=Math;const cl=(x,a=0,b=1)=>min(b,max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mx=(a,b,t)=>a+(b-a)*t;
export const L=262,B=40,D=24.45,DR=12.34,XB=131,XS=-131,ROLL=25.7;
export const stem=y=>XB+(y<DR?-1.5*(1-ss(0,DR,y)*1)+0:9*((y-DR)/(D-DR))**1.3); // the bow leans forward above the water
// half the hull's width at x, y
export function half(x,y){y=cl(y,0,D+4);const bil=y<3?sqrt(max(0,1-((3-y)/3)**2))*3-3:0;let w=20+bil;const xe=stem(y);
  if(x>18){const a=cl((x-18)/(xe-18)),up=cl((y-DR)/(D-DR)),lo=cl(y/DR);const p=y<DR?mx(1.25,1.75,lo):mx(1.75,4.6,up**1.15);w=(20+bil*(1-a))*(1-a**p)}
  else if(x<-30){const a=cl((-30-x)/101),rise=11.6*a**1.55,full=20*(1-.13*a**3),sk=max(.7,(20+bil)*(1-a**.75)**1.15);w=mx(sk,full+bil*(1-a),ss(rise-2.5-5*a,rise+1.5+1.5*a,y))}
  return max(0,w)}
/* ---------- a long wave under the ship: height at x, for phase ph (0 = crest under the middle) ---------- */
export const LAM=300,HW=14,kw=2*PI/LAM;
export const eta=(x,ph,H=HW)=>H/2*cos(kw*x+ph); // as ph grows the crest moves from the bow to the stern
const NX=66,DX=(L+6)/NX,xs=[...Array(NX)].map((_,i)=>XS+(i+.5)*DX);
// area and width tables, so a waterline can be looked up quickly
const NY=116,dy=.25;const TA=xs.map(x=>{const a=[0];for(let j=0;j<NY;j++)a.push(a[j]+2*half(x,(j+.5)*dy)*dy);return a});
const area=(i,y)=>{y=cl(y/dy,0,NY-.001);const j=y|0;return mx(TA[i][j],TA[i][j+1],y-j)};
const vol=(h,p,ph,H)=>{let v=0,m=0;for(let i=0;i<NX;i++){const x=xs[i],a=area(i,DR-h-p*x+eta(x,ph,H));v+=a*DX;m+=a*x*DX}return[v,m]};
const [V0,M0]=vol(0,0,0,0);export const VOL=V0;
// where the ship floats (heave h, bow-up pitch p) with its weight balanced on this wave; and how firmly it stands
export function float(ph,H=HW){let h=0,p=0;for(let n=0;n<14;n++){const[v,m]=vol(h,p,ph,H),[v1,m1]=vol(h+.05,p,ph,H),[v2,m2]=vol(h,p+.0004,ph,H);const a=(v1-v)/.05,b=(v2-v)/.0004,c=(m1-m)/.05,d=(m2-m)/.0004,e=V0-v,f=M0-m,q=a*d-b*c;h+=(e*d-b*f)/q;p+=(a*f-c*e)/q}
  let I=0,kb=0;for(let i=0;i<NX;i++){const x=xs[i],y=DR-h-p*x+eta(x,ph,H),w=half(x,y);if(y>0)I+=2/3*w**3*DX;for(let j=0;j*dy<y;j++)kb+=2*half(x,(j+.5)*dy)*dy*(j+.5)*dy*DX}
  return{h,p,bm:I/V0,kb:kb/V0}}
const st=float(0,0),GM0=2;export const KG=st.kb+st.bm-GM0;
const NP=48;export const FL=[...Array(NP)].map((_,i)=>{const f=float(i/NP*2*PI);return{...f,gm:f.kb+f.bm-KG}});
export const at=(ph,k)=>{let q=(ph/(2*PI)%1+1)%1*NP;const i=q|0;return mx(FL[i][k],FL[(i+1)%NP][k],q-i)};
export const GMAX=max(...FL.map(f=>f.gm)),GMIN=min(...FL.map(f=>f.gm)),GAVG=FL.reduce((a,f)=>a+f.gm,0)/NP;
// 0 = as wobbly as this wave makes it, 1 = as steady
export const firm=ph=>cl((at(ph,'gm')-GMIN)/(GMAX-GMIN));
/* ---------- the roll: u'' + damping + GM(t) u, time counted in rolls ---------- */
// waves: how many waves meet the ship in one natural roll (2 = the dangerous beat). Returns roll (radians) and wave phase at time r (rolls).
export function roll({waves=2,start=3,ph0=0,n=8,z=.05,off=99,wavesAfter=waves}={}){const N=600,R=[],P=[];let u=start*PI/180,v=0,ph=ph0;const w=2*PI,g=q=>1+(at(q,'gm')-GAVG)/GM0,h=1/N;const acc=(u,v,q)=>-2*z*w*v*(1+1.1*abs(u)*3)-w*w*(g(q)*u+1.1*u*u*u);
  for(let i=0;i<=n*N;i++){R.push(u);P.push(ph);const dp=2*PI*(i*h>off?wavesAfter:waves)*h;const v1=v+acc(u,v,ph)*h/2,u1=u+v*h/2;const a=acc(u1,v1,ph+dp/2);u+=v1*h;v+=a*h;ph+=dp}
  const f=(A,r)=>{r=cl(r*N,0,A.length-1.001);const i=r|0;return mx(A[i],A[i+1],r-i)};return{roll:r=>f(R,r),ph:r=>f(P,r),R}}
