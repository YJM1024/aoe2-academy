import http from 'node:http';
const body=Buffer.alloc(250000, 65);
const s=http.createServer((req,res)=>{ if(req.url==='/chunked'){res.writeHead(200,{'content-type':'application/json'}); let n=0; const iv=setInterval(()=>{res.write(Buffer.alloc(8192,66)); if(++n>=30){clearInterval(iv);res.end();}},0);} else {res.writeHead(200,{'content-type':'application/octet-stream','content-length':body.length}); res.end(body);} });
await new Promise(r=>s.listen(0,'127.0.0.1',r));
const port=s.address().port;
for (const mode of ['plain','chunked']) { for (let k=0;k<2;k++){ const t0=performance.now(); const r=await fetch(`http://127.0.0.1:${port}/${mode}`); const b=Buffer.from(await r.arrayBuffer()); console.log(mode,'ms',(performance.now()-t0).toFixed(0),'bytes',b.length); } }
s.close();
