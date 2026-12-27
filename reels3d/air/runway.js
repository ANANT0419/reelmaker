// The runway, from the tow reel: tarmac, markings and lamps.
import * as THREE from 'three';
import {rnd,M,tex,box,merged,mesh} from '/lib/kit.js';
import {S} from './world.js';
const PI=Math.PI,G=()=>new THREE.Group();
/* ---------- the runway by the sea ---------- */
export const RW=G();S.add(RW);{const t=tex(2048,512,(c,w,h)=>{c.fillStyle='#55585b';c.fillRect(0,0,w,h);const r=rnd(8);for(let i=0;i<900;i++){const v=r()>.5?255:0;c.fillStyle=`rgba(${v},${v},${v},.03)`;c.fillRect(r()*w,r()*h,30+r()*180,2+r()*8)}for(let i=0;i<20;i++){c.fillStyle='rgba(12,12,12,.12)';c.fillRect(r()*w,h*(.36+.28*r()),200+r()*500,3+r()*5)}c.fillStyle='#f2f2ee';for(let i=0;i<4;i++)c.fillRect(i*512+90,h/2-6,290,12);c.fillRect(0,20,w,9);c.fillRect(0,h-29,w,9)},14,1);
 const a=mesh(new THREE.PlaneGeometry(2800,50).rotateX(-PI/2),new THREE.MeshStandardMaterial({map:t,roughness:.95}),1400,0,0,false);RW.add(a);const wt=[],W=new THREE.MeshStandardMaterial({color:'#f6f6f2',roughness:.9});for(let i=0;i<12;i++)wt.push(box(32,.04,1.9,30,.03,(i-5.5)*3.7+(i>5?1:-1)));for(const s of[-1,1]){wt.push(box(48,.04,7,330,.03,s*10));for(const q of[180,480])for(let k=0;k<3;k++)wt.push(box(24,.04,2,q,.03,s*(7+k*3.4)))}RW.add(merged(wt,W,false));
 const l=[];for(let x=-0;x<2800;x+=55)for(const z of[-27,27])l.push(new THREE.SphereGeometry(.4,8,6).translate(x,.5,z));for(let i=1;i<9;i++)for(let k=-3;k<=3;k++)l.push(new THREE.SphereGeometry(.45,8,6).translate(-i*30,.6,k*2.2));RW.add(new THREE.Mesh(merged(l,W).geometry,new THREE.MeshBasicMaterial({color:'#fff6d8'})));
}
