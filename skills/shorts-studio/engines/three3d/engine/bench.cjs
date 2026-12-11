// node bench.cjs "<extra query>" [w] [h]  -> ms per frame at several times
const http=require('http'),fs=require('fs'),path=require('path');const puppeteer=require('puppeteer-core');
const ROOT=__dirname,[, ,XQ='',w='540',h='960']=process.argv;const TY={'.html':'text/html','.js':'text/javascript','.json':'application/json'};
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(ROOT,decodeURIComponent(q.url.split('?')[0]));if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end();}r.writeHead(200,{'Content-Type':TY[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(r);}).listen(0);
const b=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl']});
const p=await b.newPage();await p.goto(`http://127.0.0.1:${srv.address().port}/index.html?w=${w}&h=${h}&look=c&style=ph${XQ}`);await p.waitForFunction('window.ready',{timeout:150000});
const ts=[0.5,2,3.5,5,6.5,8,9];const t0=Date.now();for(const t of ts){const a=Date.now();await p.evaluate(t=>window.frame(t),t);process.stdout.write(`t=${t}:${Date.now()-a}ms `);}
console.log(`\nAVG ${Math.round((Date.now()-t0)/ts.length)} ms/frame @${w}x${h} ${XQ}`);await b.close();srv.close();})();
