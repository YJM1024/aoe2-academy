// Minimal PNG reader (8-bit RGB/RGBA, non-interlaced) for measuring the AgeBar red fill extent.
import fs from 'node:fs'; import zlib from 'node:zlib';
export function readPNG(p){
  const b=fs.readFileSync(p); let o=8, W=0,H=0,ct=0,bd=0; const idat=[];
  while(o<b.length){ const len=b.readUInt32BE(o); const type=b.toString('ascii',o+4,o+8); const data=b.subarray(o+8,o+8+len);
    if(type==='IHDR'){ W=data.readUInt32BE(0); H=data.readUInt32BE(4); bd=data[8]; ct=data[9]; }
    else if(type==='IDAT') idat.push(data); else if(type==='IEND') break; o+=12+len; }
  const ch=ct===6?4:ct===2?3:ct===0?1:ct===4?2:0; if(!ch||bd!==8) throw new Error('unsupported png '+ct+' '+bd);
  const raw=zlib.inflateSync(Buffer.concat(idat)); const stride=W*ch; const out=Buffer.alloc(W*H*ch); let prev=Buffer.alloc(stride);
  for(let y=0;y<H;y++){ const ft=raw[y*(stride+1)]; const line=raw.subarray(y*(stride+1)+1,(y+1)*(stride+1)); const cur=Buffer.alloc(stride);
    for(let x=0;x<stride;x++){ const a=x>=ch?cur[x-ch]:0, bb=prev[x], c=x>=ch?prev[x-ch]:0; let v=line[x];
      if(ft===1)v=(v+a)&255; else if(ft===2)v=(v+bb)&255; else if(ft===3)v=(v+((a+bb)>>1))&255; else if(ft===4){ const pa=Math.abs(bb-c),pb=Math.abs(a-c),pc=Math.abs(a+bb-2*c); v=(v+(pa<=pb&&pa<=pc?a:pb<=pc?bb:c))&255; }
      cur[x]=v; }
    cur.copy(out,y*stride); prev=cur; }
  return { W,H,ch,px:(x,y)=>out.subarray((y*W+x)*ch,(y*W+x)*ch+ch)};
}
