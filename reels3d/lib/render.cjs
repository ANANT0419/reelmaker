// REEL=reels3d/sea node reels3d/lib/render.cjs <three dir> <outdir> <k> <fps> <from> <to> <step> [times,comma]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
const [three,out,k,fps,from,to,step,times]=process.argv.slice(2);const here=process.env.REEL?path.resolve(process.env.REEL):__dirname,repo=path.resolve(here,'../..');
const mime={'.js':'text/javascript','.html':'text/html','.json':'application/json','.ttf':'font/ttf','.jpg':'image/jpeg'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]);const f=u.startsWith('/lib/')?path.join(__dirname,u.slice(5)):u.startsWith('/three/')?path.join(three,u.slice(7)):u.startsWith('/repo/')?path.join(repo,u.slice(6)):path.join(here,u);fs.readFile(f,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(b)})}).listen(0,async()=>{
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage();p.on('console',m=>{if(m.type()==='error')console.log('page:',m.text())});p.on('pageerror',e=>{console.log('ERR',e.message,e.stack);process.exit(1)});
 await p.goto(`http://localhost:${srv.address().port}/index.html?k=${k}`,{timeout:600000});await p.waitForFunction('window.READY',null,{timeout:600000});fs.mkdirSync(out,{recursive:true});fs.writeFileSync(path.join(out,'cuts.json'),JSON.stringify(await p.evaluate('({cuts:CUT,dur:DUR,ev:window.EV})')));
 const save=async(t,n)=>{const d=await p.evaluate(t=>frame(t),t);fs.writeFileSync(path.join(out,n),Buffer.from(d.split(',')[1],'base64'))};const T=Date.now();let c=0;
 if(times)for(const t of times.split(',')){await save(+t,`t${String(c++).padStart(3,'0')}.jpg`)}
 else for(let i=+from;i<+to;i+=+step){const f=path.join(out,`${String(i).padStart(5,'0')}.jpg`);if(!fs.existsSync(f)){await save(i/+fps,`${String(i).padStart(5,'0')}.jpg`);c++}}
 console.log(c,'frames',((Date.now()-T)/1000/Math.max(1,c)).toFixed(2),'s/frame');await b.close();srv.close()});
