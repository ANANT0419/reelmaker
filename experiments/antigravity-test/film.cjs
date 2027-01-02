// node film.cjs check | preview | film [scene file]. Draws scene.js and writes to out/. Do not change this file.
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const mode=process.argv[2]||'check',file=process.argv[3]||'scene.js',SEC=10,FPS=60,out=path.join(__dirname,'out');
let ff='ffmpeg';try{ff=require('ffmpeg-static')||ff}catch{}
const mime={'.js':'text/javascript','.html':'text/html','.jpg':'image/jpeg','.png':'image/png'};
const srv=http.createServer((q,r)=>{let u=decodeURIComponent(q.url.split('?')[0]);if(u==='/')u='/index.html';const f=path.join(__dirname,path.normalize(u));fs.readFile(f,(e,d)=>{if(e||!f.startsWith(__dirname)){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});r.end(d)})});
const jpg=s=>Buffer.from(s.split(',')[1],'base64');
(async()=>{const bad=[];const src=fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\/\/.*$/gm,'');
 for(const w of ['Math.random','Date.now','performance.now','requestAnimationFrame','setTimeout','THREE.Clock','new Clock'])if(src.includes(w))bad.push(`${file} uses ${w}; every frame must depend on t alone`);
 if(/https?:\/\//.test(src))bad.push(`${file} loads something from the internet`);
 await new Promise(r=>srv.listen(0,'127.0.0.1',r));fs.mkdirSync(out,{recursive:true});
 const mac=process.platform==='darwin',b=await chromium.launch(mac?{channel:'chromium',args:['--use-angle=metal']}:{args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 try{const p=await b.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 const k=mode==='film'?1:mode==='preview'?.5:.25;await p.goto(`http://127.0.0.1:${srv.address().port}/?k=${k}&s=${file}`);
 await p.waitForFunction('window.READY',null,{timeout:60000}).catch(()=>{throw Error('the scene did not start: '+(errs.join(' | ')||'no error shown'))});
 const at=t=>p.evaluate(t=>frame(t),t);
 if(mode==='check'){const A=[];for(let i=0;i<10;i++)A.push(await at(i+.5));const again=await at(.5);
  if(again!==A[0])bad.push('the same moment drew two different pictures; update(t) keeps something from an earlier frame');
  for(let i=1;i<10;i++)if(A[i]===A[i-1])bad.push(`nothing moves between ${i-.5} s and ${i+.5} s`);
  console.log('scene size',JSON.stringify(await p.evaluate(()=>INFO())))}
 else if(mode==='preview'){for(let i=0;i<10;i++)fs.writeFileSync(path.join(out,`p${i}.jpg`),jpg(await at(i+.5)));
  execFileSync(ff,['-v','error','-y','-start_number','0','-i',path.join(out,'p%d.jpg'),'-vf','scale=360:-1,tile=5x2','-frames:v','1','-update','1',path.join(out,'preview.jpg')]);console.log('wrote out/preview.jpg (0.5 s to 9.5 s, left to right)')}
 else{const dir=path.join(out,'frames');const [pi,pn]=(process.env.PART||'0/1').split('/').map(Number);if(pn===1)fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir,{recursive:true});const T=Date.now(),N=SEC*FPS;
  for(let i=pi;i<N;i+=pn){fs.writeFileSync(path.join(dir,String(i).padStart(5,'0')+'.jpg'),jpg(await at(i/FPS)));if(pn===1&&i%60===59)console.log(`${(i+1)/60} of ${SEC} s drawn, ${((Date.now()-T)/1000).toFixed(0)} s so far`)}
  if(pn===1)execFileSync(ff,['-v','error','-y','-framerate',String(FPS),'-i',path.join(dir,'%05d.jpg'),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',path.join(out,'film.mp4')]);console.log(pn===1?'wrote out/film.mp4':'part '+pi+' drawn')}
 bad.push(...errs)}catch(e){bad.push(e.message)}finally{await b.close();srv.close()}
 if(bad.length){console.log('FAILED\n- '+[...new Set(bad)].join('\n- '));process.exitCode=1}else console.log('PASSED')})();
