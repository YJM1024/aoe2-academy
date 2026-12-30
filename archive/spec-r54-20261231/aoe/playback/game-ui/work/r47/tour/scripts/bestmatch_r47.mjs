#!/usr/bin/env node
// For each play-XXXX anchor shot, compute full-frame pixel diff against several seek-NNNN candidates
// and print the best match; tells whether the capture reflects a later frame (capture latency) or a real diff.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
const DIR = process.argv[2] || 'results/shots';
const sets = { 'play-0100': [103], 'play-0500': [500, 502, 504], 'play-1000': [1002, 1004, 1005], 'play-2000': [2001, 2002, 2004], 'play-4000': [4003, 4004, 4006], 'play-6000': [6001, 6002, 6004], 'play-8000': [8001, 8003, 8005, 8010], 'play-9486-end': [9486] };
function dec(buf){let off=8,w=0,h=0,ct=0,idat=[];while(off<buf.length){const len=buf.readUInt32BE(off);const t=buf.toString('ascii',off+4,off+8);const d=buf.subarray(off+8,off+8+len);if(t==='IHDR'){w=d.readUInt32BE(0);h=d.readUInt32BE(4);ct=d[9];}else if(t==='IDAT')idat.push(d);else if(t==='IEND')break;off+=12+len;}
const bpp=ct===2?3:4;const stride=w*bpp;const raw=zlib.inflateSync(Buffer.concat(idat));const out=Buffer.alloc(w*bpp*h);let p=0;for(let y=0;y<h;y++){const ft=raw[p++];const row=raw.subarray(p,p+stride);p+=stride;const o=y*stride,prev=o-stride;for(let x=0;x<stride;x++){const a=x>=bpp?out[o+x-bpp]:0;const b=y>0?out[prev+x]:0;const c=x>=bpp&&y>0?out[prev+x-bpp]:0;let v=row[x];if(ft===1)v+=a;else if(ft===2)v+=b;else if(ft===3)v+=(a+b)>>1;else if(ft===4){const pp=a+b-c;const pa=Math.abs(pp-a),pb=Math.abs(pp-b),pc=Math.abs(pp-c);v+=pa<=pb&&pa<=pc?a:pb<=pc?b:c;}out[o+x]=v&255;}}return{w,h,bpp,px:out};}
const diff=(A,B)=>{let n=0,s=0;const W=A.w,H=A.h;for(let i=0;i<W*H;i++){let dm=0;for(let c=0;c<3;c++){const d=Math.abs(A.px[i*A.bpp+c]-B.px[i*B.bpp+c]);if(d>dm)dm=d;s+=d;}if(dm>0)n++;}return{n,pct:Math.round(1000000*n/(W*H))/10000,mean:Math.round(10000*s/(3*W*H))/10000};};
for (const [p, cands] of Object.entries(sets)) {
  const fp = path.join(DIR, p + '.png'); if (!fs.existsSync(fp)) continue;
  const A = dec(fs.readFileSync(fp)); const res = [];
  for (const c of cands) { const fc = path.join(DIR, 'seek-' + String(c).padStart(4, '0') + '.png'); if (!fs.existsSync(fc)) continue; res.push({ c, ...diff(A, dec(fs.readFileSync(fc))) }); }
  console.log(p, res.map(r => `seek-${r.c}: ${r.pct}% (mean ${r.mean})`).join(' | '));
}
