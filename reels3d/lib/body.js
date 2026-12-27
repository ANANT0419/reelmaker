// People as smooth, skinned clay: each garment is one surface grown from a distance field, then bent by a skeleton,
// so shoulders, elbows, hips and knees have no visible ball joints. Same pose API as before (hips, spine, head, arms, legs).
import * as THREE from 'three';
const {min,max,abs,sqrt,sin,cos,hypot,exp,PI}=Math;
const cl=(x,a=0,b=1)=>min(b,max(a,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},mixn=(a,b,t)=>a+(b-a)*t;
const smin=(a,b,k)=>{const h=max(k-abs(a-b),0)/k;return min(a,b)-h*h*k*.25},smax=(a,b,k)=>-smin(-a,-b,k);
const cone=(x,y,z,a,b,r1,r2)=>{const bx=b[0]-a[0],by=b[1]-a[1],bz=b[2]-a[2],px=x-a[0],py=y-a[1],pz=z-a[2];const h=cl((px*bx+py*by+pz*bz)/(bx*bx+by*by+bz*bz));return hypot(px-bx*h,py-by*h,pz-bz*h)-mixn(r1,r2,h)};
const ell=(x,y,z,c,r)=>{const a=(x-c[0])/r[0],b=(y-c[1])/r[1],d=(z-c[2])/r[2],k=sqrt(a*a+b*b+d*d);const g=hypot(a/r[0],b/r[1],d/r[2]);return g<1e-6?-min(...r):k*(k-1)/g};
const add=(a,d,l)=>[a[0]+d[0]*l,a[1]+d[1]*l,a[2]+d[2]*l];
// surface nets
function polygonise(f,lo,hi,h){const n=[0,1,2].map(i=>Math.ceil((hi[i]-lo[i])/h)+1),[nx,ny,nz]=n;const v=new Float32Array(nx*ny*nz),id=(i,j,k)=>i+nx*(j+ny*k);
  for(let k=0;k<nz;k++)for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)v[id(i,j,k)]=f(lo[0]+i*h,lo[1]+j*h,lo[2]+k*h);
  const vi=new Int32Array(nx*ny*nz).fill(-1),P=[],I=[];const C=[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]],Ed=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  for(let k=0;k<nz-1;k++)for(let j=0;j<ny-1;j++)for(let i=0;i<nx-1;i++){const q=C.map(c=>v[id(i+c[0],j+c[1],k+c[2])]);let m=0;for(const a of q)if(a<0)m++;if(m===0||m===8)continue;let x=0,y=0,z=0,c=0;for(const[a,b]of Ed){if((q[a]<0)===(q[b]<0))continue;const t=q[a]/(q[a]-q[b]);x+=mixn(C[a][0],C[b][0],t);y+=mixn(C[a][1],C[b][1],t);z+=mixn(C[a][2],C[b][2],t);c++}
    vi[id(i,j,k)]=P.length/3;P.push(lo[0]+(i+x/c)*h,lo[1]+(j+y/c)*h,lo[2]+(k+z/c)*h)}
  const S=[1,nx,nx*ny];for(let k=1;k<nz-1;k++)for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++){const o=id(i,j,k);for(let a=0;a<3;a++){const s0=v[o]<0,s1=v[o+S[a]]<0;if(s0===s1)continue;const b=S[(a+1)%3],c=S[(a+2)%3];const A=vi[o],B=vi[o-b],D=vi[o-c],E=vi[o-b-c];if(A<0||B<0||D<0||E<0)continue;if(s0)I.push(A,B,E,A,E,D);else I.push(A,E,B,A,D,E)}}
  const N=new Float32Array(P.length),AO=new Float32Array(P.length/3),e=h*.35;for(let i=0;i<P.length;i+=3){let gx,gy,gz;for(let it=0;it<2;it++){const x=P[i],y=P[i+1],z=P[i+2],d=f(x,y,z);gx=f(x+e,y,z)-f(x-e,y,z);gy=f(x,y+e,z)-f(x,y-e,z);gz=f(x,y,z+e)-f(x,y,z-e);const l=hypot(gx,gy,gz)||1,G=l/(2*e);gx/=l;gy/=l;gz/=l;const m=cl(-d/max(G,.4),-h*.5,h*.5);if(it===0){P[i]+=gx*m;P[i+1]+=gy*m;P[i+2]+=gz*m}}
    N[i]=gx;N[i+1]=gy;N[i+2]=gz;let o=0;for(const s of[.012,.03,.06])o+=max(0,s-f(P[i]+gx*s,P[i+1]+gy*s,P[i+2]+gz*s))/s;AO[i/3]=1-cl(o/3)*.75}
  return{P:new Float32Array(P),N,I,AO}}
/* ---- skeleton in bind pose: arms 38 degrees out ---- */
const HY=.95,A0=27*PI/180;
const J=w=>{const o={sh:[],el:[],wr:[],d:[],hp:[],kn:[],an:[]};for(const s of[-1,1]){const d=[s*sin(A0),-cos(A0),0],S=[s*(w?.165:.192),HY+.435,0];o.d.push(d);o.sh.push(S);o.el.push(add(S,d,.28));o.wr.push(add(S,d,.535));o.hp.push([s*.09,HY-.02,0]);o.kn.push([s*.09,HY-.45,0]);o.an.push([s*.09,HY-.86,-.005])}return o};
const spl=(T,y)=>{let i=0;while(i<T.length-2&&y>T[i+1][0])i++;const a=T[max(0,i-1)],b=T[i],c=T[i+1],d=T[min(T.length-1,i+2)],t=cl((y-b[0])/(c[0]-b[0])),r=[];for(let k=1;k<4;k++){const m0=(c[k]-a[k])/((c[0]-a[0])||1)*(c[0]-b[0]),m1=(d[k]-b[k])/((d[0]-b[0])||1)*(c[0]-b[0]),t2=t*t,t3=t2*t;r.push((2*t3-3*t2+1)*b[k]+(t3-2*t2+t)*m0+(-2*t3+3*t2)*c[k]+(t3-t2)*m1)}return r};
// height over hips, half width, half depth, forward shift
const TM=[[-.12,.16,.115,0],[.0,.158,.112,0],[.1,.152,.108,.006],[.2,.162,.114,.008],[.32,.185,.124,.008],[.42,.185,.112,0],[.49,.13,.085,-.008],[.545,.075,.066,-.008],[.6,.06,.058,-.006]];
const TW=[[-.12,.17,.12,0],[.0,.16,.112,0],[.1,.126,.092,.004],[.2,.134,.096,.004],[.31,.152,.112,.012],[.41,.155,.1,.004],[.48,.11,.075,-.006],[.535,.062,.056,-.008],[.6,.05,.05,-.006]];
const torso=(w,x,y,z)=>{const[a,b,c]=spl(w?TW:TM,y-HY);const q=sqrt((x/a)**2+((z-c)/b)**2);return(q-1)*min(a,b)};
const fold=(x,y,z,k)=>k*(sin(y*48+x*31+sin(z*26+y*17)*2.2)+.7*sin(y*71-x*57+z*63));
function shirt(w,rolled,j){return(x,y,z)=>{let d=torso(w,x,y,z);if(w)for(const s of[-1,1])d=smin(d,ell(x,y,z,[s*.062,HY+.3,.068],[.062,.062,.052]),.06);
  d=smax(d,-(y-(HY-.05)),.02);const i=x>0?1:0,S=j.sh[i],E=j.el[i],W=j.wr[i];
  let a=cone(x,y,z,S,E,w?.049:.06,w?.044:.052);if(rolled){a=smin(a,cone(x,y,z,add(E,j.d[i],.0),add(E,j.d[i],.035),.056,.057),.012)}else{a=smin(a,cone(x,y,z,E,W,w?.045:.051,w?.036:.042),.03);a=min(a,cone(x,y,z,add(W,j.d[i],-.03),add(W,j.d[i],-.002),w?.036:.043,w?.036:.043))}
  const u=((x-S[0])*j.d[i][0]+(y-S[1])*j.d[i][1]);const near=exp(-(((u-.28)/.07)**2)),wa=exp(-(((y-HY-.03)/.07)**2));
  a+=fold(x*.6,u*1.3,z,.0005+.0024*near);d+=fold(x,y*.8,z,.0003+.002*wa);
  d=smin(d,a,.055);const nk=hypot(x,(z+.004)*1.05)-(w?.058:.064);return smax(d,-smax(nk-(y-HY-.53)*.5,-(y-HY-.505),.01),.012)}}
const region={ // cloth worn over the shirt: the torso, slightly bigger, cut to shape
  vest:(x,y,z)=>max(y-(HY+.475),-(y-(HY-.045))-(z>0?max(0,.05-abs(x))*.9:0),z>0?(.012+max(0,(y-HY-.2))*.34)-abs(x):-1,abs(x)-mixn(.2,.125,ss(HY+.2,HY+.42,y))),
  braces:(x,y,z)=>max(abs(abs(x)-(z>0?.085:.085*ss(HY+.02,HY+.36,y)+.004))-.0135,-(y-HY+.02)),
  belt:(x,y,z)=>abs(y-HY-.005)-.019,
  collar:(x,y,z)=>max(-(y-HY-.468-.05*ss(.0,-.09,z)-(z>0?.35*abs(abs(x)-.045):.03)),z>0?.006-abs(x)+max(0,y-HY-.53)*-.2:-1,y-HY-.545)};
const over=(w,j,name,off,th)=>{const T=shirt(w,true,j),r=region[name];return(x,y,z)=>{const s=name==='collar'?torso(w,x,y,z)-.004:T(x,y,z);let d=smax(s-off,r(x,y,z),.005);return name==='collar'?smax(d,-(hypot(x,z+.004)-.04),.004):d}};
const pants=(w,j)=>(x,y,z)=>{let d=smax(torso(w,x,y,z)-.004,y-HY-.02,.01);d=smax(d,-(y-HY+.13),.05);for(const s of[-1,1])d=smin(d,ell(x,y,z,[s*.07,HY-.075,-.05],[.088,.095,.085]),.05);
  const i=x>0?1:0,H=j.hp[i],N=j.kn[i],A=j.an[i];let l=smin(cone(x,y,z,H,N,.092,.068),cone(x,y,z,N,[A[0],.075,A[2]],.068,.066),.02);
  l=smax(l,-(y-.062),.006);l+=fold(x,y,z,.0007+.003*exp(-(((y-.5)/.09)**2))+.0034*exp(-(((y-.13)/.06)**2)));l=max(l,-(abs(x)-.004));d=smin(d,l,.045);d-=.0022*exp(-(((x-j.kn[i][0])/.004)**2))*(z>0?1:0)*ss(.1,.3,y)*ss(.8,.7,y);return d};
const skirtF=(j)=>(x,y,z)=>{const t=cl((HY+.02-y)/.6),a=mixn(.137,.2,ss(0,.35,t)+.1*t),b=mixn(.1,.15,ss(0,.35,t)+.15*t);const th=Math.atan2(x,z);const q=sqrt((x/a)**2+(z/b)**2);let d=(q-1)*min(a,b)-.008*sin(th*13)*ss(.15,1,t);d=smin(d,ell(x,y,z,[0,HY-.08,-.045],[.15,.1,.1]),.05);return smax(smax(d,y-HY-.025,.01),-(y-HY+.56),.01)};
const shoe=(w)=>(x,y,z)=>{const s=x>0?1:-1,X=x-s*.09;let d=smin(ell(X,y,z,[0,.058,-.03],[.041,.05,.06]),ell(X,y,z,[s*.004,.043,.085],[w?.038:.047,w?.034:.04,.088]),.05);if(!w)d=smin(d,cone(x,y,z,[s*.09,.05,-.02],[s*.09,.12,-.012],.043,.046),.03);d=smax(d,-(y-.017),.006);let so=ell(X,y,z,[s*.003,.02,.045],[w?.042:.052,.06,.14]);so=max(so,abs(y-.012)-.011);if(z<-.005&&true)so=min(so,max(ell(X,y,z,[0,.012,-.045],[.04,.06,.042]),abs(y-.012)-.012));return min(d,so)};
function hand(j,i,grip){const s=i?1:-1,W=j.wr[i],d=j.d[i],n=[-s*cos(A0),-sin(A0),0],f=[0,0,1];const at=(l,p,q)=>[W[0]+d[0]*l+n[0]*p+f[0]*q,W[1]+d[1]*l+n[1]*p+f[1]*q,W[2]+q];const seg=[];
  for(let k=0;k<4;k++){const q=(1.5-k)*.0185,L=[.034,.039,.037,.029][k],c=grip?1.05:.38;let p=at(.082-abs(k-1.2)*.003,0,q),an=c*.6;const r=[.0098,.0102,.0098,.0088][k];for(let g=0;g<3;g++){const l=L*[1,.72,.6][g],p2=[0,1,2].map(m=>p[m]+(d[m]*cos(an)+n[m]*sin(an))*l);seg.push([p,p2,r*(1-g*.07),r*(.95-g*.07)]);p=p2;an+=c}}
  const t0=at(.02,.008,.028),t1=at(.055,.02,.05),t2=at(grip?.075:.085,grip?.045:.028,.046);const a=at(.0,0,0),b=at(.05,.0,.0);
  return(x,y,z)=>{const px=x-W[0],py=y-W[1],pz=z-W[2],l=px*d[0]+py*d[1],p=px*n[0]+py*n[1];if(hypot(px,py,pz)>.24)return .1;let e=ell(l,p,pz,[.05,0,0],[.047,.0175,.042]);e=smin(e,cone(l,p,pz,[-.05,0,0],[.02,0,0],.026,.024),.03);let fg=1;for(const q of seg)fg=min(fg,cone(x,y,z,...q));e=smin(e,fg,.012);let th=min(cone(x,y,z,t0,t1,.0155,.0125),cone(x,y,z,t1,t2,.0122,.0105));return smin(e,th,.02)}}
const forearm=(j,w)=>(x,y,z)=>{const i=x>0?1:0;return smin(cone(x,y,z,j.el[i],add(j.el[i],j.d[i],.1),.041,.043),cone(x,y,z,add(j.el[i],j.d[i],.1),j.wr[i],.043,.026),.03)};
const shin=(j)=>(x,y,z)=>{const i=x>0?1:0,N=j.kn[i],A=j.an[i];let d=smin(cone(x,y,z,add(N,[0,1,0],.12),N,.07,.052),cone(x,y,z,N,add(A,[0,1,0],.02),.05,.031),.03);d=smin(d,ell(x,y,z,[N[0],N[1]-.13,-.022],[.044,.1,.042]),.03);return d};
/* ---- head, in its own space (origin = top of neck). Slightly large, friendly, 1930s ---- */
const EY=.118,EX=.0365,EZ=.077,ER=.0215;
function face(w,v){return(x,y,z)=>{const X=abs(x);let d=ell(x,y,z,[0,.142,-.012],[.088,.1,.104]);d=smin(d,ell(x,y,z,[0,.075,.022],[w?.066:.073,.078,.076]),.05);d=smin(d,ell(x,y,z,[0,.012,.055],[w?.026:.036,.024,.028]),.05);
  d=smin(d,ell(X,y,z,[.05,.078,.058],[.028,.025,.026]),.035);d=smin(d,ell(X,y,z,[.03,.15,.077],[.036,.012,.015]),.025);
  d=smax(d,-ell(X,y,z,[EX,EY-.002,.108],[.024,.017,.022]),.02);
  let no=cone(x,y,z,[0,.128,.09],[0,.084,.112],.0078,.0112);no=smin(no,ell(X,y,z,[.0125,.076,.104],[.0095,.008,.012]),.01);d=smin(d,no,.016);d=smax(d,-ell(X,y,z,[.0068,.0685,.1125],[.0036,.004,.007]),.003);
  const my=.041+X*X*8;d=smin(d,ell(x,y,z,[0,.043,.084],[.034,.019,.016]),.02);d=smax(d,-(hypot((y-my),(z-.104)*.5)-.0022+max(0,X-.029)*.6),.004);
  let e=ell(X,y,z,[.093,.107,-.006],[.0125,.03,.02]);e=smax(e,-ell(X,y,z,[.106,.109,-.001],[.01,.019,.012]),.006);d=smin(d,e,.012);
  d=smin(d,cone(x,y,z,[0,.05,-.018],[0,-.13,-.006],w?.043:.054,w?.05:.062),.035);
  let lid=hypot(X-EX,y-EY,z-EZ)-(ER+.0035);const op=max((y-EY)-(.0078-(X-EX)**2*13),-(y-EY)-(.0076-(X-EX)**2*9));lid=smax(lid,-smax(op,EZ-z+.004,.002),.0025);return smin(d,lid,.006)}}
// lips and brows are thin layers on the face itself, so they follow it from every angle
const seg2=(x,y,a,b,r1,r2)=>cone(x,y,0,[a[0],a[1],0],[b[0],b[1],0],r1,r2);
const lips=(w,worry)=>{const F=face(w,0);return(x,y,z)=>{const X=abs(x),my=worry?.046-X*X*6:.041+X*X*8,r=(w?.0075:.0048)*sqrt(max(0,1-(X/.031)**2));const d=max(abs(y-my+(y<my?-.0008:.0006)*0)-r,X-.031,.07-z);return smax(F(x,y,z)-.0016,d,.002)}};
const brow=(w,worry)=>{const F=face(w,0),a=worry?[.016,.163]:[.017,.1525],m=[.036,.1575],e=worry?[.06,.1455]:[.06,.151];return(x,y,z)=>{const X=abs(x);const d=min(seg2(X,y,a,m,w?.0022:.0038,w?.0028:.0044),seg2(X,y,m,e,w?.0028:.0044,.0014));return smax(F(x,y,z)-.0024,max(d,.03-z),.002)}};
function hairF(w,st){return(x,y,z)=>{const X=abs(x),th=Math.atan2(x,z);if(w){ // finger-waved bob, side parting
    let d=ell(x,y,z,[0,.142,-.016],[.103,.113,.116]);for(const s of[-1,1])d=smin(d,ell(x,y,z,[s*.083,.075,-.018],[.03,.055,.052]),.045);d=smin(d,ell(x,y,z,[0,.07,-.075],[.083,.055,.045]),.05);
    d+=.0045*sin(y*118+4*sin(th*1.5)+x*22)+.0011*sin(th*24+y*30);d+=.007*exp(-(((x-.03)/.006)**2))*ss(.19,.24,y);
    const front=z-(.028+max(0,(y-.172))*1.55-X*.0);const facecut=max(front,-(.2-y)*0-.0);const side=smax(z-(-.0+max(0,y-.1)*.55+(X>.085?.012:0)),0-1,.01);return smax(d,y>.172?front:side-.02+0*facecut,.014)}
  let d=ell(x,y,z,[0,.146,-.014],[.0935,.1055,.1105]);d+=.0016*sin(th*46+y*40)+.0014*sin(x*130+z*40);d=smin(d,ell(x,y,z,[-.012,.232,.03],[.062,.02,.055]),.03);const hl=z-(.052+(y-.175)*.75);const side=max(z-(.028-max(0,.1-y)*1.8),-(y-(z<-.03?.03:.075)));return smax(d,y>.178?hl:mixn(side,hl,ss(.15,.178,y)),.01)}}
const capF=(x,y,z)=>{ // flat cap
  let d=ell(x,y,z,[0,.187,-.012],[.115,.05,.128]);d=smin(d,ell(x,y,z,[0,.2,-.02],[.126,.03,.13]),.03);d=smax(d,-(y-.168-z*.08),.008);d+=.0022*sin(Math.atan2(x,z)*8)*ss(.06,.12,hypot(x,z));let b=ell(x,y,z,[0,.168,.092],[.082,.06,.062]);b=max(b,abs(y-(.176-(z-.08)*.42-x*x*1.6))-.0045);return min(smin(d,cone(x,y,z,[0,.232,-.02],[0,.234,-.02],.009,.008),.004),b)};
const helmF=(x,y,z)=>{let d=ell(x,y,z,[0,.17,-.012],[.123,.112,.138]);d=smax(d,-(y-.168),.004);d=min(d,max(ell(x,y,z,[0,.17,.012],[.142,.08,.172]),abs(y-.17-max(0,z)*-.06)-.004));d=smin(d,cone(x,y,z,[0,.278,-.09],[0,.283,.07],.012,.012),.012);return d}; // hard hat
/* ---- skinning ---- */
// bones: 0 hips 1 spine 2 head 3/4 upper arm 5/6 forearm 7/8 thigh 9/10 shin
function weights(kind,w,j){return(x,y,z)=>{const i=x>0?1:0,W=new Float32Array(11);if(kind==='head'){const h=ss(-.075,.01,y);W[2]=h;W[1]=1-h;return W}
  const legs=(sp)=>{const k=ss(HY+.03,HY-.13,y+(z<0?.05*ss(0,-.1,z):0)),q=ss(HY-.45+.055,HY-.45-.055,y),s=sp?ss(-.07,.07,x):i;W[0]=1-k;W[7]=k*(1-q)*(1-s);W[8]=k*(1-q)*s;W[9]=k*q*(1-s);W[10]=k*q*s};
  if(kind==='legs'){legs(false);if(abs(x)<.03&&y>HY-.2){const s=ss(-.03,.03,x),T=W[7]+W[8];W[7]=T*(1-s);W[8]=T*s}return W}if(kind==='skirt'){legs(true);return W}
  const S=j.sh[i],d=j.d[i],u=(x-S[0])*d[0]+(y-S[1])*d[1],p=hypot(x-S[0]-u*d[0],y-S[1]-u*d[1],z);if(kind==='arm'||kind==='hand'){const q=kind==='hand'?1:ss(.235,.325,u);W[3+i]=1-q;W[5+i]=q;return W}
  const arm=ss(-.05,.12,u)*ss(.17,.06,p)*(kind==='over'?.35:1),q=ss(.235,.325,u),hp=ss(HY+.07,HY-.06,y);W[3+i]=arm*(1-q);W[5+i]=arm*q;W[1]=(1-arm)*(1-hp);W[0]=(1-arm)*hp;return W}}
const cache=new Map();
function part(key,f,lo,hi,h,wf,tint){if(cache.has(key))return cache.get(key);const{P,N,I,AO}=polygonise(f,lo,hi,h),n=P.length/3,si=new Uint16Array(n*4),sw=new Float32Array(n*4),C=new Float32Array(n*3);
  for(let i=0;i<n;i++){const x=P[3*i],y=P[3*i+1],z=P[3*i+2],W=wf(x,y,z);const o=[...W.keys()].sort((a,b)=>W[b]-W[a]).slice(0,4),T=o.reduce((a,b)=>a+W[b],0)||1;o.forEach((b,k)=>{si[4*i+k]=b;sw[4*i+k]=W[b]/T});const c=tint?tint(x,y,z):[1,1,1];for(let k=0;k<3;k++)C[3*i+k]=c[k]*(key.includes('shirt')?mixn(1,AO[i],.4):AO[i])}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(P,3));g.setAttribute('normal',new THREE.BufferAttribute(N,3));g.setAttribute('color',new THREE.BufferAttribute(C,3));g.setAttribute('skinIndex',new THREE.BufferAttribute(si,4));g.setAttribute('skinWeight',new THREE.BufferAttribute(sw,4));g.setIndex(I);cache.set(key,g);return g}
const mats=new Map(),Mt=(c,r,e=0)=>{const k=c+r+e;if(!mats.has(k))mats.set(k,new THREE.MeshStandardMaterial({color:c,roughness:r,vertexColors:true,emissive:c,emissiveIntensity:e}));return mats.get(k)};
const eyeT=new Map();function eyeMap(c){if(eyeT.has(c))return eyeT.get(c);const k=document.createElement('canvas');k.width=k.height=256;const g=k.getContext('2d');g.fillStyle='#f6f1ea';g.fillRect(0,0,256,256);const q=g.createRadialGradient(128,128,12,128,128,72);q.addColorStop(0,c);q.addColorStop(.7,c);q.addColorStop(1,'#1b130d');g.fillStyle=q;g.beginPath();g.arc(128,128,70,0,7);g.fill();g.fillStyle='#0c0908';g.beginPath();g.arc(128,128,33,0,7);g.fill();g.fillStyle='#fff';g.beginPath();g.arc(146,108,11,0,7);g.fill();const t=new THREE.CanvasTexture(k);t.colorSpace=THREE.SRGBColorSpace;eyeT.set(c,t);return t}
function eyeGeo(){const key='eye';if(cache.has(key))return cache.get(key);const g=new THREE.SphereGeometry(ER,28,22);const p=g.attributes.position,u=g.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,.5+p.getX(i)/ER*.62,p.getZ(i)>0?.5+p.getY(i)/ER*.62:.01);cache.set(key,g);return g}
/* o: shirt pants skirt vest braces hat hair skin tie apron-less; lod 0 close, 1 far */
export function person(o={}){const{shirt:cs='#f3efe6',pants:cp='#3b4252',hair:ch='#3a2618',skin='#e9b999',hat=null,vest=null,woman:w=false,skirt=null,tie=null,rolled=false,lod=1,helmet=null,grip=false,braces=null,worry=false,glove=null,kid=false,bob=w}=o; // kid: a child's face on the slim body; bob: the short bob hair
  const j=J(w),g=new THREE.Group(),G=()=>new THREE.Group();const hips=G();hips.position.y=HY;g.add(hips);const spine=G();hips.add(spine);const head=G();head.position.set(0,.6,0);spine.add(head);const hs=1.1;
  const arms=[],legs=[];for(const i of[0,1]){const s=i?1:-1,a=G();a.position.set(j.sh[i][0],.435,0);a.rotation.z=s*A0;spine.add(a);const f=G();f.position.y=-.28;a.add(f);arms.push({a,f,s})}
  for(const i of[0,1]){const a=G();a.position.set(j.hp[i][0],-.02,0);hips.add(a);const f=G();f.position.y=-.43;a.add(f);legs.push({a,f})}
  g.updateMatrixWorld(true);const sk=new THREE.Skeleton([hips,spine,head,arms[0].a,arms[1].a,arms[0].f,arms[1].f,legs[0].a,legs[1].a,legs[0].f,legs[1].f]);
  const b=lod?.02:.0095,hh=lod?.0115:.0048,W=k=>weights(k,w,j),K=(w?'w':'m')+lod;const put=(geo,mat)=>{const m=new THREE.SkinnedMesh(geo,mat);m.bind(sk,new THREE.Matrix4());m.boundingSphere=new THREE.Sphere(new THREE.Vector3(0,.9,0),1.3);m.castShadow=m.receiveShadow=true;g.add(m);return m};
  put(part(K+'shirt'+rolled,shirt(w,rolled,j),[-.62,.86,-.17],[.62,1.55,.19],b,W('body')),Mt(cs,.85));
  const lay=(n,c,off,th,r=.8)=>put(part(K+n,over(w,j,n,off,th),[-.24,.86,-.17],[.24,1.52,.2],lod?.014:.0062,W('over')),Mt(c,r));
  if(vest)lay('vest',vest,.009,.012,.9);if(braces)lay('braces',braces,.0065,.007,.6);if(!w)lay('belt','#2e2018',.007,.012,.5);lay('collar',w?'#f4efe4':cs,.009,.007,.8);
  if(skirt){put(part(K+'skirt',skirtF(j),[-.25,.36,-.21],[.25,1.0,.21],b,W('skirt')),Mt(skirt,.88));put(part(K+'shin',shin(j),[-.18,.07,-.09],[.18,.64,.09],b,W('legs')),Mt(skin,.5,.04))}else put(part(K+'pants',pants(w,j),[-.22,.04,-.17],[.22,1.0,.15],b,W('legs')),Mt(cp,.9));
  put(part(K+'shoe',shoe(w),[-.16,-.01,-.11],[.16,.18,.2],lod?.013:.0065,W('legs')),Mt(w?'#2a1a16':'#2b2019',.38));
  for(const i of[0,1]){const c=add(j.wr[i],j.d[i],.05);put(part(K+'hand'+i+grip,hand(j,i,grip),c.map(v=>v-.125),c.map(v=>v+.125),lod?.0125:.0046,W('hand')),glove?Mt(glove,.75):Mt(skin,.5,.04))}
  if(rolled)put(part(K+'fore',forearm(j,w),[-.62,.9,-.07],[.62,1.3,.07],lod?.014:.0075,W('arm')),Mt(skin,.5,.04));
  // head parts live in head space, shifted to bind position
  const fw=w||kid;
  const oy=HY+.6,hd=(n,f,lo,hi,h,m,tint)=>{const wf=W('head');const key=(n.startsWith('hair')?(bob?'w':'m')+lod:n.startsWith('hel')||n==='cap'?K:(fw?'w':'m')+lod)+n;let q=cache.get(key);if(!q){q=part(key,f,lo,hi,h,wf,tint);q.translate(0,oy,0)}return put(q,m)};
  const blush=(x,y,z)=>{const X=abs(x);let r=exp(-(((X-.05)/.022)**2+((y-.077)/.02)**2))*(z>0?1:0)*.9+exp(-((X/.013)**2+((y-.08)/.014)**2))*(z>.1?1:0)*.7+exp(-(((X-.1)/.012)**2))*(z<.03?1:0)*.5;const st=fw?0:ss(.075,.045,y)*ss(-.02,.03,y)*ss(.0,.05,z)*.2;return[1.03-st,1-.16*r-st*.9,1-.2*r-st*.75]};
  hd('face',face(fw,0),[-.125,-.13,-.135],[.125,.26,.145],hh,Mt(skin,.48,.05),blush);hd('hair'+(hat||helmet?'h':''),hat||helmet?(x,y,z)=>smax(hairF(bob)(x,y,z)+.004,y-.19,.01):hairF(bob),[-.135,-.01,-.15],[.135,.28,.125],hh,Mt(ch,.62));
  if(!lod||1){hd('brow'+(worry?'w':''),brow(fw,worry),[-.075,.135,.03],[.075,.175,.125],lod?.007:.0022,Mt(ch,.7));if(!lod)hd('lips'+(worry?'w':''),lips(fw,worry),[-.042,.02,.05],[.042,.07,.125],.0022,Mt(kid?'#c27a68':w?'#b8424a':'#b06a58',.4))}
  const em=new THREE.MeshStandardMaterial({map:eyeMap(['#5b3a20','#3f6a86','#4a6b45','#4b2f1a'][(ch.length+cs.charCodeAt(2)+cs.charCodeAt(4))%4]),roughness:.12});for(const s of[-1,1]){const e=new THREE.Mesh(eyeGeo(),em);e.position.set(s*EX,EY,EZ);head.add(e)}
  if(helmet&&helmet!=='own')hd('helm',helmF,[-.16,.12,-.2],[.16,.31,.21],lod?.011:.0052,Mt(helmet,.35));if(hat)hd('cap',capF,[-.14,.12,-.155],[.14,.26,.165],lod?.011:.0052,Mt(hat,.95));
  if(tie){const t=new THREE.Mesh(new THREE.CapsuleGeometry(.018,.17,4,10),Mt2(tie));t.position.set(0,.36,.118);t.scale.z=.35;t.rotation.x=-.05;spine.add(t)}
  head.scale.setScalar(hs);g.userData={hips,spine,head,arms,legs};for(const a of arms)a.a.rotation.z=a.s*.1;return g}
const Mt2=c=>new THREE.MeshStandardMaterial({color:c,roughness:.6});
