// Pictures for thumbnails, posed on purpose instead of cut from the film. A reel's poster.js runs inside the reel's own
// script (it is appended to it), so it can use every model, pose and light there. It fills window.POSTERS:
//   POSTERS.name=()=>({scene, front:[objects that stand in front of the words]})
// Each one gives <out>/<reel>-<name>.png and, when it has a front, <out>/<reel>-<name>-mask.png (white = front).
// down:.07 in the returned object slides the whole picture down by that share of the height, to leave room for the words.
// REEL=reels3d/cloud node reels3d/lib/poster.cjs <three dir> <outdir> [scale 1] [names,comma]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [three,out,k='1',names]=process.argv.slice(2),here=path.resolve(process.env.REEL),repo=path.resolve(here,'../..'),reel=path.basename(here);
const mime={'.js':'text/javascript','.html':'text/html','.json':'application/json','.ttf':'font/ttf','.jpg':'image/jpeg'};
const main=/src="([^"]+\.js)"><\/script>\s*$/.exec(fs.readFileSync(path.join(here,'index.html'),'utf8'))[1];
const extra=process.env.POSTER||path.join(here,'poster.js');
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/lib/')?path.join(__dirname,u.slice(5)):u.startsWith('/three/')?path.join(three,u.slice(7)):u.startsWith('/repo/')?path.join(repo,u.slice(6)):path.join(here,u);
 fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}if(u==='/'+main)b=Buffer.concat([Buffer.from("import {R as POSTER_R} from '/lib/stage.js';"),b,Buffer.from('\n'+fs.readFileSync(extra)+`
window.shootPoster=n=>{const r=POSTERS[n](),s=r.scene,c=POSTER_R.domElement;if(r.down)cam.setViewOffset(1080,1920,0,-1920*r.down,1080,1920);else cam.clearViewOffset();s.updateMatrixWorld(true);POSTER_R.render(s,cam);const full=c.toDataURL('image/png');if(!r.front)return[full];
 const inside=new Set();r.front.forEach(o=>o.traverse(m=>inside.add(m)));const keep=[],bg=s.background,fog=s.fog,tm=POSTER_R.toneMapping;s.background=new THREE.Color(0);s.fog=null;POSTER_R.toneMapping=THREE.NoToneMapping;
 s.traverse(m=>{if(!m.isMesh&&!m.isSprite&&!m.isPoints)return;const f=inside.has(m),mt=[].concat(m.material)[0];keep.push([m,m.material,m.visible]);if(mt.transparent||m.isSprite||mt.isShaderMaterial)m.visible=false;else m.material=new THREE.MeshBasicMaterial({color:f?'#fff':'#000',side:THREE.DoubleSide,fog:false})});
 POSTER_R.render(s,cam);const mask=c.toDataURL('image/png');keep.forEach(([m,a,v])=>{m.material=a;m.visible=v});s.background=bg;s.fog=fog;POSTER_R.toneMapping=tm;return[full,mask]};window.POSTER_READY=1`)]);
 r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(b)})}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage();p.on('pageerror',e=>{console.log('ERR',e.message,e.stack);process.exit(1)});p.on('console',m=>{if(m.type()==='error')console.log('page:',m.text())});
 await p.goto(`http://localhost:${srv.address().port}/index.html?k=${k}`,{timeout:600000});await p.waitForFunction('window.POSTER_READY',null,{timeout:600000});fs.mkdirSync(out,{recursive:true});
 for(const n of names?names.split(','):await p.evaluate('Object.keys(POSTERS)')){const r=await p.evaluate(n=>shootPoster(n),n);r.forEach((d,i)=>fs.writeFileSync(path.join(out,`${reel}-${n}${i?'-mask':''}.png`),Buffer.from(d.split(',')[1],'base64')));console.log(reel,n)}
 await b.close();srv.close()});
