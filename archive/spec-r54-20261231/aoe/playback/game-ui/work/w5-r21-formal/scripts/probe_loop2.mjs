import http from 'node:http';
import { execFileSync } from 'node:child_process';
const body=Buffer.alloc(250000, 65);
const s=http.createServer((req,res)=>{ if(req.url==='/chunked'){res.writeHead(200,{'content-type':'application/json'}); let n=0; const iv=setInterval(()=>{res.write(Buffer.alloc(8192,66)); if(++n>=30){clearInterval(iv);res.end();}},0);} else if(req.url==='/half'){res.writeHead(200,{'content-type':'application/json'}); for(let i=0;i<30;i++)res.write(body.subarray(i*8192,(i+1)*8192)); res.end();} else {res.writeHead(200,{'content-type':'application/octet-stream','content-length':body.length}); res.end(body);} });
await new Promise(r=>s.listen(0,'127.0.0.1',r));
const port=s.address().port;
function get(p){ return new Promise((resolve,reject)=>{ const t0=performance.now(); let n=0, first=null; const r=http.get(`http://127.0.0.1:${port}${p}`,(res)=>{res.on('data',c=>{ if(first===null)first=performance.now()-t0; n+=c.length;}); res.on('end',()=>resolve({ms:Math.round(performance.now()-t0),first:first&&Math.round(first),bytes:n}));}); r.on('error',reject); }); }
for (const p of ['/plain','/plain','/chunked','/half']) console.log('http.get',p,JSON.stringify(await get(p)));
for (const p of ['/plain','/chunked','/half']) { const t0=performance.now(); const out=execFileSync('curl',['-s','-o','/dev/null','-w','%{size_download} %{time_total}',`http://127.0.0.1:${port}${p}`],{encoding:'utf8'}); console.log('curl',p,out,'wall',Math.round(performance.now()-t0)); }
s.close(); process.exit(0);
