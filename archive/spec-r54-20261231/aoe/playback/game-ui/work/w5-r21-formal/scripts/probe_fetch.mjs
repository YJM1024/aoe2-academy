import { spawn } from 'node:child_process';
import path from 'node:path';
import zlib from 'node:zlib';
const GUI='/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const srv=spawn(process.execPath,['--max-old-space-size=320',path.join(GUI,'server.mjs'),'--port','0'],{cwd:GUI,stdio:['ignore','pipe','pipe'],env:{...process.env}});
let buf=''; const port=await new Promise((res,rej)=>{const t=setTimeout(()=>rej(new Error('timeout '+buf)),20000);srv.stdout.on('data',d=>{buf+=d; const m=/http:\/\/127\.0\.0\.1:(\d+)\//.exec(buf); if(m){clearTimeout(t); res(+m[1]);}}); srv.stderr.on('data',d=>{buf+=d;});});
console.log('port',port);
try{
 for (const f of [1,2,3,4,100,1200]) {
  const t0=performance.now(); const r=await fetch(`http://127.0.0.1:${port}/api/frame?i=${f}`); const b=Buffer.from(await r.arrayBuffer()); const t1=performance.now();
  const gz=zlib.gzipSync(b,{level:5}); console.log('frame',f,'ms',(t1-t0).toFixed(0),'raw',b.length,'gz',gz.length);
 }
 for (const p of ['/','/app.js','/data/meta.json']) { const t0=performance.now(); const r=await fetch(`http://127.0.0.1:${port}${p}`); const b=Buffer.from(await r.arrayBuffer()); console.log(p,'ms',(performance.now()-t0).toFixed(0),'bytes',b.length); }
} finally { srv.kill('SIGKILL'); }
