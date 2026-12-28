{const P=window.POSTERS={};
const puffy=(R,o={})=>{for(const c of FLR){if(c.d>R)continue;const e=c.d/R;C.push({x:c.x,y:-.12-c.s*.3-.35*e*e*R*.4,z:c.z,s:c.s*(1.05-.25*e),v:c.v,a:1,l:clamp(c.l+.12),r:c.r})}
 const r=rnd(4);for(let i=0;i<60;i++){const a=r()*6.283,d=R*Math.sqrt(r())*.85;C.push({x:sin(a)*d,y:-.9-r()*1.1*(1-d/R*.6),z:cos(a)*d,s:1.5+r()*1.1,v:i%8,a:1,l:.25+.35*r(),r:r()})}};
const begin=t=>{NOW=t;clear()},fin=()=>{th.end();rope.end();W.near.set(C)};
const scared=()=>mood(you,'wow',1,'happy',{smile:-1.5,open:1.35,wide:1.15,big:1.3,up:.9,tilt:1.5,lid:-.05});
P.a=()=>{begin(1);puffy(1.9);pose(you,V(0,0,0),{F:[[.20,.0],[-.16,0]],w:.20,h:.93,A:[.45,1.55,.45],B:[.45,1.50,.45],nd:-.62,ry:-.2,tl:.06});scared();view(V(-.50,3.0,1.45),V(.0,.98,-.06),66,{t:1,alt:900,size:4,clouds:.6});fin();return{scene:S,front:[you],down:.065}};
P.b=()=>{begin(1);puffy(1.75);pose(you,V(0,0,0),{F:[[.24,.0],[-.16,0]],w:.24,h:.92,A:[.45,1.80,.5],B:[.45,1.60,.5],nd:-.50,ry:-.28,tl:.10,sd:.06});scared();view(V(-.60,2.75,2.05),V(.0,1.30,-.12),64,{t:1,alt:900,size:4,clouds:.6});fin();return{scene:S,front:[you],down:.065}};
P.c=()=>{begin(1);puffy(1.7);pose(you,V(0,0,0),{F:[[.26,.0],[-.16,0]],w:.2,h:.93,A:[.45,1.75,.45],B:[.45,1.70,.45],nd:-.62,ry:-.1,tl:.08});scared();view(V(-.25,2.9,1.0),V(.0,1.12,.0),78,{t:1,alt:700,size:4,clouds:.6});fin();return{scene:S,front:[you],down:.065}};
}
