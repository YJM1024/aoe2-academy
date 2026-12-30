import http from 'node:http';
const body=Buffer.alloc(250000,65);
const s=http.createServer((req,res)=>{ const u=new URL(req.url,'http://x'); const cs=Number(u.searchParams.get('cs')||'8192'); res.writeHead(200,{'content-type':'application/octet-stream','content-length':body.length}); let off=0; const pump=()=>{ if(off>=body.length){res.end();return;} const end=Math.min(off+cs,body.length); const ok=res.write(body.subarray(off,end)); off=end; if(!ok)res.once('drain',pump); else setImmediate(pump); }; pump(); });
await new Promise(r=>s.listen(0,'127.0.0.1',r)); const port=s.address().port;
for (const cs of [4096,8192,16384,32768,65536,131072,250000,8192]) { const t0=performance.now(); const r=await fetch(`http://127.0.0.1:${port}/?cs=${cs}`); const b=Buffer.from(await r.arrayBuffer()); console.log('chunk',cs,'ms',Math.round(performance.now()-t0),'bytes',b.length); }
s.close();
