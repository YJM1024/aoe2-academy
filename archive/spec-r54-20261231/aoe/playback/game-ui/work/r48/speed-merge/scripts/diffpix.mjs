// print bounding boxes / rows of differing pixels between two PNG screenshots
import { decodePng } from './compare_png.mjs';
const [a,b] = process.argv.slice(2);
const A=decodePng(a), B=decodePng(b);
let rows=new Map(), cols=new Map(), n=0, minx=1e9,maxx=-1,miny=1e9,maxy=-1;
for(let y=0;y<A.h;y++)for(let x=0;x<A.w;x++){const i=(y*A.w+x)*4; if(A.data[i]!==B.data[i]||A.data[i+1]!==B.data[i+1]||A.data[i+2]!==B.data[i+2]){n++; rows.set(y,(rows.get(y)||0)+1); cols.set(x,(cols.get(x)||0)+1); if(x<minx)minx=x;if(x>maxx)maxx=x;if(y<miny)miny=y;if(y>maxy)maxy=y;}}
console.log('diff',n,'bbox',minx,miny,maxx,maxy);
const r=[...rows.entries()].sort((p,q)=>q[1]-p[1]).slice(0,8); console.log('top rows',JSON.stringify(r));
const c=[...cols.entries()].sort((p,q)=>q[1]-p[1]).slice(0,8); console.log('top cols',JSON.stringify(c));
