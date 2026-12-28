{const P=window.POSTERS={};
const base=(o)=>{world({tk:'strong',D:4,line:1,sr:26,sun:V(2,0,-6),...o});for(const m of st.userData.sl){m.visible=true;m.position.y=0}st.userData.rs.forEach(r=>{r.visible=true;r.position.z=0});st.userData.far.children.forEach(c=>c.visible=true);tr.visible=true;tr.userData.lamps.forEach(h=>h.scale.setScalar(3.4))};
P.b=()=>{base();tr.userData.put(-.6,z=>[4,SLABY]);look(V(.9,4.3,7.6),V(2.35,2.55,-3),74,-.05);return{scene:S,front:[tr],down:.065}};
P.d=()=>{base();tr.userData.put(-1.2,z=>[4,SLABY]);look(V(1.0,5.6,7.6),V(2.3,1.7,-2.5),72,-.05);return{scene:S,front:[tr],down:.065}};
}
