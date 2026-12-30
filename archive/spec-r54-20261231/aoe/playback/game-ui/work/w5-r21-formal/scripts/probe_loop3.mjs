import http from 'node:http';
const body=Buffer.alloc(250000, 65);
const s=http.createServer((req,res)=>{ if(req.url==='/chunked'){res.writeHead(200,{'content-type':'application/json'}); let n=0; const iv=setInterval(()=>{res.write(Buffer.alloc(8192,66)); if(++n>=30){clearInterval(iv);res.end();}},0);} else if(req.url==='/half'){res.writeHead(200,{'content-type':'application/json'}); for(let i=0;i<30;i++)res.write(body.subarray(i*8192,(i+1)*8192)); res.end();} else {res.writeHead(200,{'content-type':'application/octet-stream','content-length':body.length}); res.end(body);} });
await new Promise(r=>s.listen(0,'127.0.0.1',r));
const port=s.address().port;
function get(p, trace){ return new Promise((resolve,reject)=>{ const t0=performance.now(); let n=0; const ev=[]; const r=http.get(`http://127.0.0.1:${port}${p}`,(res)=>{res.on('data',c=>{ n+=c.length; if(trace) ev.push([Math.round(performance.now()-t0), c.length]);}); res.on('end',()=>resolve({ms:Math.round(performance.now()-t0),bytes:n,ev}));}); r.on('error',reject); }); }
console.log('shape plain', JSON.stringify(await get('/plain', true)));
const t0=performance.now(); const rs=await Promise.all(Array.from({length:8},()=>get('/plain'))); console.log('8 parallel plain total',Math.round(performance.now()-t0), rs.map(r=>r.ms).join(','));
const t1=performance.now(); const rs2=await Promise.all(Array.from({length:8},()=>get('/chunked'))); console.log('8 parallel chunked total',Math.round(performance.now()-t1), rs2.map(r=>r.ms).join(','));
s.close(); process.exit(0);
