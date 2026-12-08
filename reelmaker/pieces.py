"""Animated set-pieces: the "show, don't tell" moments of a reel.

Each function returns (layers_html: list[str], js: list[str]) for one shot.
`at(word, default)` gives the absolute time a narrated word starts.
"""
import html
import json


def iso_carve(sid, s0, d, at, sh):
    """Isometric hill. A gold x-ray of the planned temple appears inside it, then a
    carving plane sinks from the top: above the plane the finished temple stands
    in an emptied courtyard, below it there is still solid rock (top-down excavation)."""
    layers = [
        f'<div class="blueprint"></div>',
        f'<svg class="iso" id="{sid}iso" viewBox="0 0 1080 1920"><g id="{sid}isog"></g></svg>',
        f'<div class="isoarrow" id="{sid}arr"><i></i><b></b></div>',
        f'<div class="isostep" id="{sid}stepA">THE PLAN, INSIDE THE HILL</div>',
        f'<div class="isostep" id="{sid}stepB">CUT FROM THE TOP, DOWN</div>',
    ]
    t_cut = at("STARTING", s0 + d * 0.45) - 0.1
    t_end = max(t_cut + 1.6, s0 + d - 0.35)
    js = [f"""
(function(){{
  const K=66, CX=540, CY=620, H=4;
  const P=(x,y,z)=>[(CX+(x-y)*K*0.866).toFixed(1),(CY+(x+y)*K*0.5-z*K).toFixed(1)];
  const poly=(pts,f,extra)=>'<polygon points="'+pts.map(p=>P(...p).join(',')).join(' ')+'" fill="'+f+'" '+(extra||'stroke="#140f0c" stroke-width="1.6" stroke-linejoin="round"')+'/>';
  function box(b,z0,z1,c,extra){{
    if(z1-z0<0.005) return '';
    const [x0,y0,x1,y1]=b;
    return poly([[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]],c[1],extra)
         + poly([[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],[x1,y0,z1]],c[2],extra)
         + poly([[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],c[0],extra);
  }}
  const ROCK=['#7d6d5c','#463b33','#5b4e43'], TEMP=['#d9b783','#8f6f4b','#b08a5e'];
  // temple = plinth, hall, stepped tower, finial; two victory pillars in front
  const T=[[[3.5,3.4,6.5,8.2],0,1.3],[[3.9,5.4,6.1,7.9],1.3,2.3],[[4.0,5.6,6.0,7.7],2.3,2.45],
           [[3.85,3.6,6.15,5.3],1.3,2.5],[[4.15,3.85,5.85,5.05],2.5,3.1],[[4.4,4.05,5.6,4.85],3.1,3.55],
           [[4.65,4.2,5.35,4.7],3.55,3.85],[[4.85,4.3,5.15,4.6],3.85,4.0]];
  const PIL=[[[2.6,8.7,2.95,9.05],0,3.3],[[7.05,8.7,7.4,9.05],0,3.3]];
  const g=document.getElementById("{sid}isog");
  const st={{p:0,plan:0}};
  window.__iso_{sid}=st;
  function draw(){{
    const zc=H*(1-st.p);
    let s='';
    s+=box([0,0,10,1.6],0,H,ROCK);                 // back wall of the hill
    s+=box([0,1.6,2,10],0,H,ROCK);                 // left wall
    s+=box([2,1.6,8,10],0,zc,ROCK);                // uncut rock in the courtyard
    T.forEach(([b,z0,z1])=>{{ if(z1>zc) s+=box(b,Math.max(z0,zc),z1,TEMP); }});
    PIL.forEach(([b,z0,z1])=>{{ if(z1>zc) s+=box(b,Math.max(z0,zc),z1,TEMP); }});
    if(st.p>0.01&&st.p<0.995){{                    // glowing cut plane
      s+=poly([[2,1.6,zc],[8,1.6,zc],[8,10,zc],[2,10,zc]],'rgba(255,210,63,0.10)','stroke="#FFD23F" stroke-width="4" style="filter:drop-shadow(0 0 10px #FFB000)"');
    }}
    s+=box([8,1.6,10,10],0,H,ROCK);                // right wall (front-most)
    if(st.plan>0.01){{                             // x-ray of the plan, still inside the rock
      const w='fill="none" stroke="#FFD23F" stroke-width="2.4" stroke-dasharray="9 7" opacity="'+(st.plan*(1-st.p)).toFixed(3)+'"';
      T.concat(PIL).forEach(([b,z0,z1])=>{{ if(z0<zc) s+=box(b,z0,Math.min(z1,zc),['none','none','none'],w); }});
    }}
    g.innerHTML=s;
  }}
  draw();
  tl.fromTo("#{sid}iso",{{opacity:0,y:90,scale:0.92}},{{opacity:1,y:0,scale:1,duration:0.55,ease:"power3.out"}},{s0:.3f});
  tl.fromTo("#{sid}iso",{{scale:1}},{{scale:1.07,duration:{d:.3f},ease:"none",immediateRender:false}},{s0 + 0.55:.3f});
  tl.to(st,{{plan:1,duration:0.6,ease:"power2.out",onUpdate:draw}},{s0 + 0.45:.3f});
  tl.to(st,{{p:1,duration:{t_end - t_cut:.3f},ease:"power1.inOut",onUpdate:draw}},{t_cut:.3f});
}})();""",
        f'tl.fromTo("#{sid}stepA",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.3}},{s0 + 0.5:.3f});',
        f'tl.to("#{sid}stepA",{{opacity:0,duration:0.2}},{t_cut - 0.05:.3f});',
        f'tl.fromTo("#{sid}stepB",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.3}},{t_cut:.3f});',
        f'tl.fromTo("#{sid}arr",{{opacity:0,y:-60}},{{opacity:1,y:0,duration:0.3}},{t_cut:.3f});',
        f'tl.fromTo("#{sid}arr b",{{y:0}},{{y:300,duration:{t_end - t_cut:.3f},ease:"power1.inOut"}},{t_cut:.3f});',
        f'tl.to("#{sid}arr",{{opacity:0,duration:0.3}},{t_end:.3f});',
    ]
    return layers, js


def timeline(sid, s0, d, at, sh):
    """Year ruler. Start on Kailasa; the camera races ~400 years to Notre-Dame
    while a gold bar and a year counter run alongside."""
    c = sh["timeline"]
    y0, y1, PX = c["from"], c["to"], 7.0
    ticks = []
    for y in range(y0 - y0 % 20, y1 + 1, 20):
        major = y % 100 == 0
        ticks.append(f'<i class="tk{" mj" if major else ""}" style="left:{(y - y0) * PX:.0f}px">'
                     + (f'<em>{y}</em>' if major else '') + '</i>')
    marks = "".join(
        f'<div class="tmark" id="{sid}m{k}" style="left:{(yr - y0) * PX:.0f}px"><s></s>'
        f'<b>{html.escape(name)}</b><span>{html.escape(sub)}</span></div>'
        for k, (yr, name, sub) in enumerate(c["marks"]))
    first, last = c["marks"][0][0], c["marks"][-1][0]
    layers = [f'<div class="tline"><div class="ttrack" id="{sid}trk">'
              f'<div class="tbar" id="{sid}bar"></div>{"".join(ticks)}{marks}</div></div>',
              f'<div class="tcount" id="{sid}cnt">+0 YEARS</div>']
    t_go = at("FOUR", s0 + d * 0.4) - 0.15
    t_hit = at("STARTED", t_go + 1.6)
    js = [f"""
(function(){{
  const PX={PX}, Y0={y0}, F={first};
  const trk=document.getElementById("{sid}trk"), bar=document.getElementById("{sid}bar"), cnt=document.getElementById("{sid}cnt");
  const cam={{y:F+28}};
  function draw(){{
    trk.style.transform="translateX("+(540-(cam.y-Y0)*PX).toFixed(1)+"px)";
    const head=Math.max(F,cam.y+30);
    bar.style.left=((F-Y0)*PX)+"px"; bar.style.width=((head-F)*PX).toFixed(1)+"px";
    cnt.textContent="+"+Math.max(0,Math.round(head-F))+" YEARS";
  }}
  draw();
  tl.to(cam,{{y:{last - 30},duration:{max(0.8, t_hit - t_go):.3f},ease:"power2.inOut",onUpdate:draw}},{t_go:.3f});
  tl.call(()=>{{cnt.textContent={json.dumps(c["span"])};}},null,{t_hit + 0.05:.3f});
}})();""",
          f'tl.fromTo("#{sid}m0",{{opacity:0,scale:0.5}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},{s0 + 0.2:.3f});',
          f'tl.fromTo("#{sid}cnt",{{opacity:0}},{{opacity:1,duration:0.2}},{t_go:.3f});']
    for k in range(1, len(c["marks"])):
        js.append(f'tl.fromTo("#{sid}m{k}",{{opacity:0.25,scale:0.8}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},'
                  f'{t_go + (t_hit - t_go) * (0.55 if k < len(c["marks"]) - 1 else 0.95):.3f});')
    js.append(f'tl.fromTo("#{sid}cnt",{{scale:1}},{{scale:1.25,duration:0.14,yoyo:true,repeat:1}},{t_hit + 0.05:.3f});')
    return layers, js


WORKER = ('<symbol id="wkr" viewBox="0 0 40 52"><circle cx="20" cy="9" r="7"/>'
          '<path d="M9 50 L12 24 Q20 18 28 24 L31 50 Z"/>'
          '<path d="M28 26 L38 14" stroke-width="4" stroke-linecap="round"/></symbol>')


def workers(sid, s0, d, at, sh):
    """250 figures pop into a grid; then a year counter runs to 5.5."""
    c = sh["workers"]
    n, cols = c["count"], 18
    cw, ch, x0, y0 = 52, 60, 72, 470
    uses = "".join(f'<use href="#wkr" class="wk" x="{x0 + (k % cols) * cw}" y="{y0 + (k // cols) * ch}" width="34" height="46"/>'
                   for k in range(n))
    layers = [f'<div class="one" id="{sid}one"><svg viewBox="0 0 40 52"><use href="#wkr"/></svg><span>1 PERSON · ~4 CU FT OF ROCK A DAY</span></div>',
              f'<svg class="crowd" id="{sid}crowd" viewBox="0 0 1080 1920"><defs>{WORKER}</defs><g>{uses}</g></svg>',
              f'<div class="bigstat" id="{sid}n"><b id="{sid}nv">0</b><span>PEOPLE</span></div>',
              f'<div class="bigstat yrs" id="{sid}y"><b id="{sid}yv">0.0</b><span>YEARS</span></div>',
              f'<div class="chip low" id="{sid}note">{html.escape(c["note"])}</div>']
    t_pop = at("TWO", s0 + 1.4) - 0.05
    t_pop_end = at("PEOPLE", t_pop + 1.4)
    t_yr = at("FIVE", t_pop_end + 0.6)
    t_yr_end = at("YEARS", t_yr + 1.0) + 0.2
    js = [f'tl.fromTo("#{sid}one",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.4,ease:"back.out(2)"}},{s0 + 0.15:.3f});',
          f'tl.fromTo("#{sid}one svg",{{rotation:0}},{{rotation:-6,duration:0.18,yoyo:true,repeat:5,ease:"sine.inOut",transformOrigin:"50% 100%"}},{s0 + 0.6:.3f});',
          f'tl.to("#{sid}one",{{opacity:0,scale:0.15,duration:0.3,ease:"power3.in"}},{t_pop - 0.2:.3f});',
          f'tl.fromTo("#{sid}stage .wk",{{opacity:0,scale:0,transformOrigin:"50% 100%"}},{{opacity:1,scale:1,duration:0.25,ease:"back.out(3)",'
          f'stagger:{{amount:{max(0.6, t_pop_end - t_pop - 0.25):.3f},grid:[{(n + cols - 1) // cols},{cols}],from:"center"}}}},{t_pop:.3f});',
          f'tl.fromTo("#{sid}n",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.3,ease:"back.out(2)"}},{t_pop:.3f});',
          f'(function(){{const o={{v:0}},e=document.getElementById("{sid}nv");tl.to(o,{{v:{n},duration:{max(0.6, t_pop_end - t_pop):.3f},ease:"none",onUpdate:()=>e.textContent=Math.round(o.v)}},{t_pop:.3f});'
          f'const q={{v:0}},f=document.getElementById("{sid}yv");tl.to(q,{{v:{c["years"]},duration:{max(0.5, t_yr_end - t_yr):.3f},ease:"power2.out",onUpdate:()=>f.textContent=q.v.toFixed(1)}},{t_yr:.3f});}})();',
          # crowd shrinks up and dims; years take the stage
          f'tl.to("#{sid}crowd",{{opacity:0.28,scale:0.9,y:-60,duration:0.4,ease:"power2.inOut"}},{t_yr - 0.25:.3f});',
          f'tl.to("#{sid}n",{{y:-210,scale:0.72,duration:0.4,ease:"power2.inOut"}},{t_yr - 0.25:.3f});',
          f'tl.fromTo("#{sid}y",{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}},{t_yr - 0.1:.3f});',
          f'tl.fromTo("#{sid}y b",{{scale:1}},{{scale:1.14,duration:0.15,yoyo:true,repeat:1}},{t_yr_end:.3f});',
          f'tl.fromTo("#{sid}note",{{opacity:0}},{{opacity:1,duration:0.3}},{t_yr:.3f});',
          f'tl.to("#{sid}stage .wk",{{y:-4,duration:0.16,yoyo:true,repeat:5,stagger:{{each:0.002,from:"edges"}}}},{t_pop_end:.3f});']
    return layers, js


def balance(sid, s0, d, at, sh):
    """Effort scale: 'haul and stack blocks' sinks, 'carve in place' rises."""
    c = sh["balance"]
    blocks = "".join(f'<rect x="{-66 + (k % 3) * 44}" y="{-44 - (k // 3) * 34}" width="42" height="32" rx="3"/>' for k in range(8))
    layers = [f'<svg class="bal" id="{sid}bal" viewBox="0 0 1080 1920">'
              f'<path d="M540 560 L540 1180 M420 1180 L660 1180" class="post"/>'
              f'<g id="{sid}beam"><path d="M150 560 L930 560" class="beam"/><circle cx="540" cy="560" r="16" class="pivot"/></g>'
              f'<g id="{sid}panL"><path d="M-110 0 L110 0 M-110 0 L0 -230 L110 0" class="str"/><path d="M-130 0 Q0 60 130 0 Z" class="pan"/>'
              f'<g class="blk">{blocks}</g></g>'
              f'<g id="{sid}panR"><path d="M-110 0 L110 0 M-110 0 L0 -230 L110 0" class="str"/><path d="M-130 0 Q0 60 130 0 Z" class="pan"/>'
              f'<g class="chis"><path d="M-8 -6 L-8 -70 L8 -70 L8 -6 Z"/><path d="M-12 -70 L12 -70 L6 -110 L-6 -110 Z" class="tip"/></g></g>'
              f'</svg>',
              f'<div class="ballbl L" id="{sid}lL">{html.escape(c["left"])}<em>MORE WORK</em></div>',
              f'<div class="ballbl R" id="{sid}lR">{html.escape(c["right"])}<em>LESS WORK</em></div>',
              f'<div class="chip low" id="{sid}note">{html.escape(c["note"])}</div>']
    t_tip = at("LESS", s0 + d * 0.45) - 0.05
    js = [f"""
(function(){{
  const st={{a:0}}, L=document.getElementById("{sid}panL"), R=document.getElementById("{sid}panR"),
        B=document.getElementById("{sid}beam"), lL=document.getElementById("{sid}lL"), lR=document.getElementById("{sid}lR");
  function draw(){{
    const r=st.a*Math.PI/180, c=Math.cos(r), s=Math.sin(r);
    B.setAttribute("transform","rotate("+st.a.toFixed(2)+" 540 560)");
    const lx=540-360*c, ly=560-360*s, rx=540+360*c, ry=560+360*s;
    L.setAttribute("transform","translate("+lx.toFixed(1)+","+(ly+230).toFixed(1)+")");
    R.setAttribute("transform","translate("+rx.toFixed(1)+","+(ry+230).toFixed(1)+")");
    lL.style.transform="translate(0,"+(ly-560).toFixed(1)+"px)"; lR.style.transform="translate(0,"+(ry-560).toFixed(1)+"px)";
  }}
  draw();
  tl.to(st,{{a:4,duration:0.5,yoyo:true,repeat:1,ease:"sine.inOut",onUpdate:draw}},{s0 + 0.2:.3f});
  tl.to(st,{{a:-17,duration:1.1,ease:"elastic.out(1,0.45)",onUpdate:draw}},{t_tip:.3f});
}})();""",
          f'tl.fromTo("#{sid}bal",{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.4,ease:"power3.out"}},{s0:.3f});',
          f'tl.fromTo(["#{sid}lL","#{sid}lR"],{{opacity:0}},{{opacity:1,duration:0.3,stagger:0.15}},{s0 + 0.3:.3f});',
          f'tl.fromTo("#{sid}stage .ballbl em",{{opacity:0,y:10}},{{opacity:1,y:0,duration:0.25,stagger:0.2}},{t_tip + 0.2:.3f});',
          f'tl.fromTo("#{sid}note",{{opacity:0}},{{opacity:1,duration:0.3}},{t_tip:.3f});']
    return layers, js


def keycap(sid, s0, d, at, sh):
    """CTRL+Z drops in, gets pressed, and glitches: 'not invented yet'."""
    c = sh["keycap"]
    t = at(c["at"], s0 + d * 0.7)
    keys = '<span class="plus">+</span>'.join(f'<kbd>{html.escape(k)}</kbd>' for k in c["keys"])
    layers = [f'<div class="keycap" id="{sid}kc">{keys}</div>',
              f'<div class="kerr" id="{sid}ke">{html.escape(c["err"])}</div>',
              f'<svg class="crack" id="{sid}cr" viewBox="0 0 1080 1920"><path pathLength="1" d="M540 1130 L600 1010 L560 900 L660 760 L620 610 L700 430 M600 1010 L760 1000 L860 880 M560 900 L430 820 L380 650 L250 560 M540 1130 L470 1260 L330 1320"/></svg>']
    js = [f'tl.to("#{sid}stage .icard",{{opacity:0.25,duration:0.2}},{t - 0.3:.3f});',
          f'tl.fromTo("#{sid}kc",{{opacity:0,y:-260,scale:1.2}},{{opacity:1,y:0,scale:1,duration:0.28,ease:"power4.in"}},{t - 0.28:.3f});',
          f'tl.to("#{sid}kc kbd",{{y:14,boxShadow:"0 2px 0 #1b1b1b, 0 6px 14px rgba(0,0,0,.6)",duration:0.08,stagger:0.06}},{t + 0.12:.3f});',
          f'tl.fromTo("#{sid}cr path",{{strokeDashoffset:1}},{{strokeDashoffset:0,duration:0.35,ease:"power4.out"}},{t + 0.25:.3f});',
          f'tl.fromTo("#{sid}ke",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.18,ease:"power4.in"}},{t + 0.3:.3f});',
          f'tl.to("#{sid}ke",{{x:"+=10",duration:0.04,repeat:7,yoyo:true,ease:"none"}},{t + 0.48:.3f});',
          f'tl.to("#{sid}kc",{{x:"+=12",duration:0.04,repeat:5,yoyo:true,ease:"none"}},{t + 0.3:.3f});']
    return layers, js


PIECES = {"iso_carve": iso_carve, "timeline": timeline, "workers": workers, "balance": balance}
