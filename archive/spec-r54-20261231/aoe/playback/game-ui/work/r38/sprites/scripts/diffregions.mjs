// row/region distribution of diff pixels between two screenshots (uses PNG decode from diffpng logic inline)
import fs from 'node:fs'; import zlib from 'node:zlib';
function decode(file){const b=fs.readFileSync(file);let pos=8,w=0,h=0,ct=0,idat=[];while(pos<b.length){const len=b.readUInt32BE(pos),type=b.toString('ascii',pos+4,pos+8);const data=b.subarray(pos+8,pos+8+len);if(type==='IHDR'){w=data.readUInt32BE(0);h=data.readUInt32BE(4);ct=data[9];}else if(type==='IDAT')idat.push(data);pos+=12+len;}const ch=ct===6?4:ct===2?3:1;const raw=zlib.inflateSync(Buffer.concat(idat));const stride=w*ch,out=Buffer.alloc(w*h*ch);for(let y=0;y<h;y++){const f=raw[y*(stride+1)],o=y*stride,i=y*(stride+1)+1;for(let x=0;x<stride;x++){const a=x>=ch?out[o+x-ch]:0,bb=y>0?out[o+x-stride]:0,c=(x>=ch&&y>0)?out[o+x-stride-ch]:0;let v=raw[i+x];if(f===1)v+=a;else if(f===2)v+=bb;else if(f===3)v+=(a+bb)>>1;else if(f===4){const p=a+bb-c,pa=Math.abs(p-a),pb=Math.abs(p-bb),pc=Math.abs(p-c);v+=(pa<=pb&&pa<=pc)?a:(pb<=pc?bb:c);}out[o+x]=v&255;}}return{w,h,ch,data:out};}
const a=decode(process.argv[2]), b=decode(process.argv[3]);
const bands=[[0,30],[30,64],[64,180],[180,840],[840,900],[900,1080]];
for(const [y0,y1] of bands){let n=0;for(let y=y0;y<Math.min(y1,a.h);y++)for(let x=0;x<a.w;x++){const i=(y*a.w+x)*a.ch;if(a.data[i]!==b.data[i]||a.data[i+1]!==b.data[i+1]||a.data[i+2]!==b.data[i+2])n++;}console.log('band',y0,y1,n);}
// columns in band 900-1080
const cols=new Array(20).fill(0);for(let y=900;y<1080;y++)for(let x=0;x<a.w;x++){const i=(y*a.w+x)*a.ch;if(a.data[i]!==b.data[i]||a.data[i+1]!==b.data[i+1]||a.data[i+2]!==b.data[i+2])cols[Math.floor(x/96)]++;}
console.log('cols x96 in 900-1080:', cols.join(','));
