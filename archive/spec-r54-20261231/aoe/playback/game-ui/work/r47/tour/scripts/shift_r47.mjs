#!/usr/bin/env node
// Estimate the dominant screen-space displacement (camera offset) between two 1920x1080 screenshots by
// coarse-to-fine block matching on a world-only band (y 120..900), dependency-free PNG decode.
// Usage: node shift_r47.mjs a.png b.png
import fs from 'node:fs';
import zlib from 'node:zlib';
function dec(buf){let off=8,w,h,ct=0,idat=[];while(off<buf.length){const len=buf.readUInt32BE(off);const t=buf.toString('ascii',off+4,off+8);const d=buf.subarray(off+8,off+8+len);if(t==='IHDR'){w=d.readUInt32BE(0);h=d.readUInt32BE(4);ct=d[9];}else if(t==='IDAT')idat.push(d);else if(t==='IEND')break;off+=12+len;}
const bpp=ct===2?3:4;const stride=w*bpp;const raw=zlib.inflateSync(Buffer.concat(idat));const out=Buffer.alloc(w*bpp*h);let p=0;for(let y=0;y<h;y++){const ft=raw[p++];const row=raw.subarray(p,p+stride);p+=stride;const o=y*stride,prev=o-stride;for(let x=0;x<stride;x++){const a=x>=bpp?out[o+x-bpp]:0;const b=y>0?out[prev+x]:0;const c=x>=bpp&&y>0?out[prev+x-bpp]:0;let v=row[x];if(ft===1)v+=a;else if(ft===2)v+=b;else if(ft===3)v+=(a+b)>>1;else if(ft===4){const pp=a+b-c;const pa=Math.abs(pp-a),pb=Math.abs(pp-b),pc=Math.abs(pp-c);v+=pa<=pb&&pa<=pc?a:pb<=pc?b:c;}out[o+x]=v&255;}}return{w,h,bpp,px:out};}
const A=dec(fs.readFileSync(process.argv[2])),B=dec(fs.readFileSync(process.argv[3]));
const W=A.w,H=A.h;
// grayscale downsample 4x
const s=4, sw=Math.floor(W/s), sh=Math.floor(H/s);
const gA=new Float32Array(sw*sh),gB=new Float32Array(sw*sh);
for(let y=0;y<sh;y++)for(let x=0;x<sw;x++){let a=0,b=0;for(let dy=0;dy<s;dy++)for(let dx=0;dx<s;dx++){const i=((y*s+dy)*W+(x*s+dx));a+=A.px[i*A.bpp]+A.px[i*A.bpp+1]*2+A.px[i*A.bpp+2];b+=B.px[i*B.bpp]+B.px[i*B.bpp+1]*2+B.px[i*B.bpp+2];}gA[y*sw+x]=a/(s*s*4);gB[y*sw+x]=b/(s*s*4);}
// search over world band in downsampled coords 4x: x from 20..sw-20, y from 30..200 (world area)
let best={score:Infinity};
const y0=30,y1=220,x0=25,x1=sw-25;
for(let dy=-20;dy<=20;dy++)for(let dx=-20;dx<=20;dx++){
  let sum=0,n=0;
  for(let y=y0;y<y1;y+=2)for(let x=x0;x<x1;x+=2){const yy=y+dy,xx=x+dx;if(yy<0||yy>=sh||xx<0||xx>=sw)continue;const d=gA[y*sw+x]-gB[yy*sw+xx];sum+=d*d;n++;}
  const rmse=Math.sqrt(sum/n);if(rmse<best.score)best={score:rmse,dx,dy};
}
console.log(JSON.stringify({a:process.argv[2],b:process.argv[3],coarseShiftPx:[best.dx*s,best.dy*s],rmse:Math.round(best.score*100)/100,note:'positive dx/dy = world content in A sits at (x+dx,y+dy) in B'}));
