// R29-C3 page-side probe helpers, extracted verbatim from w5-r28-hud-gate/c3/probe-r28-cand.mjs (C3 old probe).

// These are pure read-only page snippets (DOM/canvas/state sampling); all assertions live in probe-r29.mjs.

export const SNAP_AGE = `(()=>{const U=window.__GAME_UI__, S=U.state, gs=U.api.getState();
 const p1=(S.players.frames[S.frame]?.p||[]).find(p=>p.k===1);
 const bar=document.querySelector('#age-bar'), fill=document.querySelector('#age-bar-fill'), age=document.querySelector('#hud-age'), sh=document.querySelector('#age-shield');
 const cs=bar?getComputedStyle(bar):null, fs=fill?getComputedStyle(fill):null, fr=fill?fill.getBoundingClientRect():null;
 const extraP1=S.extra&&S.extra.players&&S.extra.players['1'];
 return {frame:S.frame, playing:S.playing, timeMs:gs.timeMs, p1Age:p1?p1.age:null, p1Pop:p1?{pop:p1.pop,cap:p1.cap}:null,
  hudAge:age?age.textContent:null, barHidden:bar?bar.hidden:null, barDisplay:cs?cs.display:null, barVisibility:cs?cs.visibility:null,
  fillW:fr?Math.round(fr.width*100)/100:null, fillCssWidth:fill?fill.style.width:null, fillBgImage:fs?fs.backgroundImage:null, fillBgSize:fs?fs.backgroundSize:null,
  shieldSrc:sh?sh.getAttribute('src'):null, vis:gs.hudVisibility.ageBar,
  ageUps:extraP1&&extraP1.ageUps||null, extraSpeed:S.extra&&S.extra.gameSpeed, extraTurbo:S.extra&&S.extra.turboEnabled,
  hudTextDigest:null}; })()`;

export const CARD_JS = `(()=>{const cv=document.querySelector('#hudtext'); const ctx=cv.getContext('2d'); const W=cv.width, H=cv.height;
 const get=(x,y)=>{const d=ctx.getImageData(x,y,1,1).data; return [d[0],d[1],d[2],d[3]];};
 const region=(x,y,w,h)=>{const d=ctx.getImageData(x,y,w,h).data; let hsh=2166136261>>>0, alpha=0; for(let i=0;i<d.length;i+=4){for(let k=0;k<4;k++){hsh=Math.imul(hsh^d[i+k],16777619)>>>0;} if(d[i+3]>0) alpha++;} return {digest:('00000000'+hsh.toString(16)).slice(-8), nonEmptyPx:alpha, totalPx:w*h};};
 const eq=(a,b)=>a[0]===b[0]&&a[1]===b[1]&&a[2]===b[2];
 const countNot=(x,y,w,h,bg,tol=10)=>{const d=ctx.getImageData(x,y,w,h).data; let n=0, opaque=0; for(let i=0;i<d.length;i+=4){ if(d[i+3]>0) opaque++; const diff=Math.max(Math.abs(d[i]-bg[0]),Math.abs(d[i+1]-bg[1]),Math.abs(d[i+2]-bg[2])); if(d[i+3]>0 && diff>tol) n++;} return {notBg:n, opaque};};
 const countOpaque=(x,y,w,h)=>{const d=ctx.getImageData(x,y,w,h).data; let n=0; for(let i=0;i<d.length;i+=4) if(d[i+3]>10) n++; return n;};
 // red production fill on row y=980: contiguous run of #ff0000 from x=463
 const row=ctx.getImageData(463,980,140,1).data; let red=0, redRun=0, run=true, dark=0, other=0;
 for(let i=0;i<140;i++){const r=row[i*4],g=row[i*4+1],b=row[i*4+2],a=row[i*4+3]; const isRed=a>200&&r>=200&&g<=40&&b<=40; if(isRed){red++; if(run) redRun++;} else run=false; if(a>200&&Math.abs(r-57)<=6&&Math.abs(g-28)<=6&&Math.abs(b-27)<=6) dark++; if(a>200&&!isRed&&!(Math.abs(r-57)<=6&&Math.abs(g-28)<=6&&Math.abs(b-27)<=6)) other++;}
 const track={dark, other, red, redRun, firstTrackEq:eq([row[redRun*4],row[redRun*4+1],row[redRun*4+2]],[57,28,27])};
 // stats rows: icon 20x20 at x=362,rowY ; text ink region x=389..525, rowY..rowY+24
 const rows=[[362,938],[362,962],[362,987],[362,1012],[362,1038]].map(([x,y])=>({icon:countOpaque(x,y,20,20), text:countOpaque(389,y-4,140,28)}));
 // production block portrait frame + icon
 const portrait={frameTL:get(463,938), frameBL:get(463,971), frameTR:get(496,938), frameBR:get(496,971), inner:countNot(464,939,32,32,[20,17,14],12), innerOpaque:countOpaque(464,939,32,32)};
 // 5x3 queue: cell frame corners + inner non-bg pixel count (icon 20x20 at cx+3,cy+2 over bg 6,5,4)
 const cells=[]; for(let i=0;i<15;i++){const cx=723+(i%5)*26, cy=958+Math.floor(i/5)*26; cells.push({i,cx,cy, edge:get(cx,cy), inner:get(cx+1,cy+1), iconPx:countNot(cx+3,cy+2,20,20,[6,5,4],14).notBg});}
 // hashes of whole card region (x270..890,y915..1050) and production sub-regions
 return {canvas:{w:W,h:H}, cardRegion:region(270,915,620,135), hudAllDigest:region(0,0,W,H),
  titleInk:countOpaque(288,915,220,24), hpInk:countOpaque(292,1004,180,30),
  rows, portrait, cells, track, redPctMeasured: Math.round(redRun/140*100), redPx:redRun,
  sel:window.__GAME_UI__.state.selectedId}; })()`;

export const MINI_JS = `(()=>{const U=window.__GAME_UI__, S=U.state, cs=U.api.getCameraState(); const cv=document.querySelector('#minimap'); const ctx=cv.getContext('2d'); const r=cv.getBoundingClientRect(); const st=getComputedStyle(cv);
 const d=ctx.getImageData(0,0,cv.width,cv.height).data; const W=cv.width,H=cv.height;
 const A=(x,y)=>d[(y*W+x)*4+3]; const px=(x,y)=>[d[(y*W+x)*4],d[(y*W+x)*4+1],d[(y*W+x)*4+2],d[(y*W+x)*4+3]];
 let transparent=0, opaque=0, brightCount=0, minX=1e9,maxX=-1,minY=1e9,maxY=-1, pure=0, legacyLight=0, warmCount=0, wMinX=1e9,wMaxX=-1,wMinY=1e9,wMaxY=-1;
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4; const a=d[i+3]; if(a===0) transparent++; else opaque++;
   const R=d[i],G=d[i+1],B=d[i+2];
   // viewport light stroke #fff3d8 (255,243,216) over dark outline / terrain; exclude pure white #ffffff dots and #e0e0e0 dots
   if(a>=200 && Math.abs(R-255)<=10 && Math.abs(G-243)<=12 && Math.abs(B-216)<=22){brightCount++; if(x<minX)minX=x; if(x>maxX)maxX=x; if(y<minY)minY=y; if(y>maxY)maxY=y;}
   if(a>=120 && R>=225 && G>=185 && B>=125 && B<=240){warmCount++; if(x<wMinX)wMinX=x; if(x>wMaxX)wMaxX=x; if(y<wMinY)wMinY=y; if(y>wMaxY)wMaxY=y;}
   if(a===255 && R===255 && G===243 && B===216) pure++;
   if(a===255 && R>=215 && G>=195 && B>=140) legacyLight++;
 }
 // diamond polygon from app constants (MM_HOLE_ASSET / MM_HOLE_SCALE) in canvas coords
 const HX=(ax)=>(ax-132)/2, HY=(ay)=>(ay-33)/2, HS=0.985;
 const pts=[[480,34.06],[826.7,221.53],[480,408.94],[133.2,221.5]].map(p=>[HX(480+(p[0]-480)*HS), HY(221.5+(p[1]-221.5)*HS)]);
 const inPoly=(x,y)=>{let c=false; for(let i=0,j=pts.length-1;i<pts.length;j=i++){const xi=pts[i][0],yi=pts[i][1],xj=pts[j][0],yj=pts[j][1]; if(((yi>y)!==(yj>y)) && (x < (xj-xi)*(y-yi)/(yj-yi)+xi)) c=!c;} return c;};
 let opaqueOutside=0, outsideBeyond15=0, maxOutsideDist=0, fringeHist={};
 const segDist=(px,py,ax,ay,bx,by)=>{const dx=bx-ax, dy=by-ay; let t=((px-ax)*dx+(py-ay)*dy)/(dx*dx+dy*dy); t=Math.max(0,Math.min(1,t)); return Math.hypot(px-(ax+t*dx),py-(ay+t*dy));};
 const polyDist=(x,y)=>{let m=1e9; for(let i=0;i<pts.length;i++){const a=pts[i],b=pts[(i+1)%pts.length]; const dd=segDist(x,y,a[0],a[1],b[0],b[1]); if(dd<m)m=dd;} return m;};
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){ if(d[(y*W+x)*4+3]>0 && !inPoly(x+0.5,y+0.5) && !inPoly(x-0.5,y+0.5) && !inPoly(x+0.5,y-0.5) && !inPoly(x-0.5,y-0.5)) { opaqueOutside++; const dist=polyDist(x+0.5,y+0.5); if(dist>maxOutsideDist) maxOutsideDist=dist; if(dist>1.5) outsideBeyond15++; const bucket=Math.ceil(dist*4)/4; fringeHist[bucket]=(fringeHist[bucket]||0)+1; } }
 const z=cs.cam.s||1, bw=63/z, bh=38/z; const SX=170.5/120, SY=0.75;
 const ex=1729.5+(cs.cam.u-120)*SX-1555.5+2.5, ey=978+2*cs.cam.v*SY-889.5+6.4;
 const expCorners=[[ex-bw/2,ey-bh/2],[ex+bw/2,ey-bh/2],[ex-bw/2,ey+bh/2],[ex+bw/2,ey+bh/2],[ex-bw/2,ey],[ex+bw/2,ey],[ex,ey-bh/2],[ex,ey+bh/2]]; const expectedInsideDiamond=expCorners.every(p=>inPoly(p[0],p[1]));
 return {frame:S.frame, playing:S.playing, cam:cs.cam, camState:cs, minimapMode:{query:location.search, native:cv.dataset.mmNative||null}, canvas:{w:W,h:H}, css:{rect:{x:r.x,y:r.y,w:r.width,h:r.height}, border:st.border, background:st.backgroundColor, left:cv.style.left, top:cv.style.top, width:cv.style.width, height:cv.style.height},
  pixel:{transparent, opaque, legacyLight, corners:{tl:px(0,0), tr:px(W-1,0), bl:px(0,H-1), br:px(W-1,H-1)}, cornerAlpha:[A(0,0),A(W-1,0),A(0,H-1),A(W-1,H-1)], center:px(Math.floor(W/2),Math.floor(H/2)), edgeOutPoints:[[10,10],[W-10,10],[10,H-10],[W-10,H-10]].map(([x,y])=>A(x,y))},
  viewport:{brightCount, warmCount, strictBbox:{minX,maxX,minY:minY,maxY,w:maxX-minX+1,h:maxY-minY+1}, bbox:{minX:wMinX,maxX:wMaxX,minY:wMinY,maxY:wMaxY,w:wMaxX-wMinX+1,h:wMaxY-wMinY+1}, expected:{left:Math.round((ex-bw/2)*100)/100, top:Math.round((ey-bh/2)*100)/100, right:Math.round((ex+bw/2)*100)/100, bottom:Math.round((ey+bh/2)*100)/100, w:Math.round(bw*100)/100, h:Math.round(bh*100)/100}},
  diamond:{pts:pts.map(p=>[Math.round(p[0]*100)/100,Math.round(p[1]*100)/100]), opaqueOutside, outsideBeyond15, maxOutsideDist:Math.round(maxOutsideDist*100)/100, fringeHist}, expectedInsideDiamond}; })()`;
