import http from 'node:http';
const s=http.createServer((req,res)=>{ const u=new URL(req.url,'http://x'); const len=Number(u.searchParams.get('len')||'45000'); const cs=Number(u.searchParams.get('cs')||'8192'); const mode=u.searchParams.get('mode')||'imm'; const body=Buffer.alloc(len,65);
 res.writeHead(200,{'content-type':'application/octet-stream','content-length':body.length});
 if(mode==='single'){res.end(body);return;}
 let off=0; const step=()=>{ if(off>=body.length){res.end();return;} const end=Math.min(off+cs,body.length); res.write(body.subarray(off,end)); off=end; if(mode==='imm')setImmediate(step); else if(mode==='int')setInterval(step,0); else setTimeout(step,0); }; step(); });
await new Promise(r=>s.listen(0,'127.0.0.1',r)); const port=s.address().port;
for (const len of [45000,70000]) for (const mode of ['single','imm','int','to']) for (const cs of (mode==='single'?[9999]:[4096,8192])) { const t0=performance.now(); const r=await fetch(`http://127.0.0.1:${port}/?len=${len}&cs=${cs}&mode=${mode}`); const b=Buffer.from(await r.arrayBuffer()); console.log('len',len,'mode',mode,'cs',cs,'ms',Math.round(performance.now()-t0),'bytes',b.length); }
s.close();
