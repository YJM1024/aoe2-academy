# R39 sprites-opt working notes (internal)

## Objective
Optimize the R38 exact sprite path (?r38=1) so 1080p 1x playback >=58fps (target 60) over 60s, with pixel equivalence to the
current CPU path; default path unchanged. Candidate only under work/r39/sprites-opt/. Report at REPORT.md.

## Facts gathered
- R38 CPU path: r38PlayerComposite (readback main + mask -> JS loop r38TeamPixel -> putImageData) and r38ShadowDraw
  (readback L shadow -> factor = round(255*(1-min(s/255,0.375)*2)) -> multiply). 21.7 calls/frame, 0.95 Mpx/frame, 66.8 ms/draw.
- R38 exact path is entered only when ST.r38Exact and want.player.full (apLayerImagesFor returns full:true raw pages when ST.r38Exact).
- Canvas main map is a 2D context drawn every frame (terrain via 2D calls, sprites via drawImage).
- Asset pages: main RGBA all pixels alpha 0/255 (binary); mask L; shadow L. 1103 pages with player; 248 base pages with player; page areas
  p50 108288, p90 319488, p99 1297920, max 1297920; many pages huge (1440x832 etc).
- Frames crop rects: mostly sub-rects of big pages (10741 of 10992 frames), 117 of 368 pages shared by >1 frame.
- Headless harness: GPU enabled in bench (no --disable-gpu), ANGLE Metal M1 Pro in prior bench; r30_lib smoke uses --disable-gpu (software).
- No WebGL used anywhere in app.js yet. No r38 counters in getState; counters read from window.__GAME_UI__.state.

## Plan
- Implement WebGL2 (with WebGL1 fallback?) offscreen compositor: for each player sprite call, bind main+mask textures (cached per page),
  draw one quad into a per-call FBO? No — better: render directly into the destination? We need the result to go into the 2D canvas.
  Option A: composite in a WebGL canvas then drawImage(webglCanvas crop) onto 2D main canvas. Readback gone.
  Option B: replace whole main canvas with WebGL — too invasive.
- Key perf trap: drawImage(webgl canvas) into 2D canvas is a GPU-to-GPU copy (fast) if same process; but headless ANGLE maybe fine.
- Texture upload: texImage2D with HTMLImageElement once per page, cache in Map keyed by URL; need eviction aligned with AP LRU (release texture when apRelease called). PNG pages are big; texture memory = 4B/px RGBA (main) + maybe R8 for mask (LUMINANCE / R8). For 248 base pages total 46.5M px -> 186MB main + 46MB mask; budget 48MB decoded only allows few pages at a time; evict textures with AP.
- Could convert L mask to R8 via texImage2D with gl.RED + gl.UNSIGNED_BYTE using UNPACK_FLIP? WebGL2 supports R8 and LUMINANCE in WebGL1. HTMLImageElement L PNG uploads as RGBA by spec unless we ask; WebGL2 allows internalformat R8 from RGBA source (takes red channel). Fine.
- Shader: exact float32 replication of JS double math? pixel results must be identical after Math.round(v*255). Need to check float32 rounding differences. Could do shader in highp (float32) and compare against JS reference for every texel of every used page; count mismatches. If mismatches exist, fix by emulating in float32? The CPU path uses JS doubles and Math.round. Risk: ties/boundaries. Alternative: compute in shader with float32 but reproduce exact double-rounded result by adding correction? Hmm. Let's measure first: run GPU shader over all pages used by the 18 frames and compare pixel-exact to CPU reference. If a tiny number of pixels differ by 1 LSB, that violates "逐像素等价". Could aim to emulate double precision in GLSL using double emulation (float-float) — WebGL2 has no fp64. But maybe differences are zero after 8-bit rounding.
- Shadow: exact integer arithmetic: factor = Math.round(255*(1-w)) where w=(min(s/255,0.375))*2 = s/255*2 for s<=95.625; for s>=96, w=0.75. factor = round(255*(1-2*s/255)) = round(255 - 2s) = 255-2s for s<=95; for s>=96 → round(63.75)=64. So factor = 255-2s (s<=95) else 64. In shader: exact integer, no rounding issue! Then multiply: ctx multiply blend with factor f/255 in 8-bit fixed point: result = round(a*b/255)? Canvas multiply is likely (src*dst)/255 with rounding in premultiplied form. Need match CPU path exactly: CPU path does 2D multiply on the scene. In GPU we can do shadow by drawing a quad with blend DST_COLOR? Hmm, but the destination is the 2D main canvas, not the GL canvas. We cannot blend onto 2D canvas with a custom factor unless we use ctx.globalCompositeOperation='multiply' with an RGBA canvas whose RGB is factor gray (the existing CPU end does exactly that, ctx multiply). So GPU shadow: render factor image in GL canvas using formula, then ctx multiply drawImage — no readback. That preserves exact 2D multiply math.
- Player: render composited RGBA image in GL canvas, then drawImage with source rect onto 2D ctx with globalAlpha r34c. GPU output premultiplied issues: the GL canvas composites to 2D canvas via premultiplied alpha. CPU path putImageData with alpha 255 where visible, 0 where cut -> hard alpha. GL: output alpha 1 with rgb as computed (not premultiplied since clamp), alpha 0 where cut. Set premultipliedAlpha:false on GL context; when drawImage reads GL canvas, the canvas backing is premultiplied and un-premultiplication may occur (rounding!) when drawn into 2D canvas with alpha... Risk of rounding: premultiply then unpremultiply loses precision. With premultipliedAlpha:false, the browser still stores premultiplied internally; drawImage into 2D canvas -> destination alpha blend at globalAlpha r34c. CPU path: putImageData to scratch 2D canvas (premultiplied storage as well), then drawImage of scratch onto map with globalAlpha. Hmm — does 2D canvas backing store premultiply? Yes likely Skia premul. putImageData with alpha 255 → premul exact (x*255/255). Then drawImage with globalAlpha r34c -> the composite result... same for both. But GPU->2D drawImage with color conversion: with alpha=1 no loss; with alpha=0 zero. Since our output alpha is exactly 0 or 1 (255), no un-premultiply rounding. Good.
- Shadow factor output: alpha 255 gray, RGB exact f/255? We need multiply to produce exact same as CPU path where factor is p[j]=f (rounded integer) in 8-bit. If GL yields RGBA( f/255, f/255, f/255, 1 ) and 2D canvas stores 8-bit premultiplied f, then multiply same. Need ensure GL render target is RGBA8 and blend off, no dithering. WebGL defaults no dithering? DITHER is enabled by default in WebGL? GL_DITHER default is enabled in OpenGL ES; for RGBA8 output dithering may alter values! Usually ANGLE sets dithering only when lower bits... Set gl.disable(gl.DITHER).
- Textures: sampling with NEAREST, texel center alignment (u = (x+0.5)/w). Each call crops [gx,gy,gw,gh] from page => pass uv offset/scale. Use UNPACK_PREMULTIPLY_ALPHA_WEBGL false. Texture orientation: images uploaded with top row at v=0? texImage2D with HTMLImageElement: by default first row goes to texture coordinate t=0 (bottom). Use UNPACK_FLIP_Y_WEBGL false and map quad so v0 = gy/h; easier use gl convention arbitrarily.
- Main texture sampled RGBA gives normalized 8-bit values r/255 exactly representable in fp32? 1/255 is not exact in binary but round-trip r/255*255 may give r±... In shader sampling returns normalized value that is correctly rounded fp32 of r/255. Then computations in fp32 vs JS double using d[j]/255 double. Differences ~1e-7 relative, could flip Math.round at .5 boundaries. Need measure; possibility of ties. Could emulate by computing in shader using integer/float32 carefully: Actually JS Math.round(v*255) where v from doubles. We can attempt fp32 emulation and compare. Another idea: emulate exact double via "double-single" (two-float) arithmetic in shader — doable but costly; only 0.95 Mpx/frame with ~20 ops → OK on GPU. But first measure plain fp32 mismatches.
- Alpha hard cut: d[j+3] < 128 → alpha 0 (discard → alpha 0, rgb 0). CPU path leaves rgb d[j..j+2] but alpha 0; premultiplied zero. So output alpha 0 works.
- M <= 0: keep original rgb untouched, alpha 255.
- Need texImage2D for images when loaded. Insertion point: apStart onload sets ent.img; we can lazily create GL texture for (img, role) on first draw. Need free textures on apRelease. Hook: in apRelease, delete texture cache entry for url. Add ST.r39Tex Map url→{tex, units...}. Also on apReset all released. Also when canvas context lost handle.
- Headless Chrome with SwiftShader (smoke uses --disable-gpu) must still work: WebGL2 via SwiftShader should exist. Test that.
- Important: 2D canvas drawImage of a WebGL canvas – in headless software (SwiftShader) path could be slow but smoke doesn't benchmark.
- Also canvas readback may occur via `ctx.getImageData` elsewhere (grade? drawStats?) not in default path.
- total per-frame: 21.7 calls; each call: bind textures, set uniforms, draw quad to GL canvas, then ctx.drawImage(glCanvas, 0,0,gw,gh, dx,dy,dw,dh). Need GL canvas sized at least gw×gh (grow-only, e.g. 5400x68? max gw could be up to page width). Hmm cropping from huge pages: gw may be large e.g. 1560 wide. We can draw into GL canvas at crop size (viewport gw×gh) by mapping quad to whole canvas: shrink viewport to gw×gh and draw quad covering full → then drawImage of glCanvas full (0,0,gw,gh) → dest. But GL canvas larger than viewport: drawImage(glCanvas, 0,0,gw,gh...) draws from top-left. Viewport origin is bottom-left; map quad: vUv to produce output upright in canvas top-left. Fine.
- GL canvas resize: setting width/height reallocates; grow-only like scratch. But drawImage of glCanvas with natural dims… we pass source rect (0,0,gw,gh).
- Clearing: viewport only cleared region; we draw quad covering full viewport with alpha=1 or 0 (discard → we write vec4(0)). No need clear if every output pixel is written by quad (full-screen quad). Good. But when viewport smaller than canvas, pixels outside leftover; source rect only reads within gw×gh.
- drawImage(webglCanvas, sx,sy,sw,sh, dx,dy,dw,dh) — scaling down to dw,dh (screen scaling s maybe <1) filtering by 2D canvas default imageSmoothingEnabled? CPU path does same drawImage from 2D scratch with same args → identical smoothing behavior if source pixels identical. Yes.
- r34 globalAlpha path: set before drawImage, same as CPU.
- Player draw: CPU path's scratch is 2D canvas premul; GL canvas backing premul too. Output alpha 1/0 → identical bytes.
- What about r34c < 0.99995 branch: globalAlpha set; unchanged.

### Performance estimate
Per call: setting uniforms + draw call + drawImage from GL canvas to 2D canvas. In headless with ANGLE Metal, a drawImage from a WebGL canvas to 2D canvas may involve a GPU readback/copy each time?? Chromium's 2D canvas is GPU-accelerated (SkiaRenderer) so texture copy should be cheap. Under headless new, GPU enabled (bench passes no --disable-gpu). Prior bench webgl says ANGLE Metal M1 Pro. Need measure.
- Risk: 2D canvas may be software-rasterized in headless (if GPU disabled by default in headless? prior bench shows webgl ok). Check bench results webgl ok: true (ANGLE Metal). Then 2D canvas GPU likely.
- Another approach avoiding GL->2D copy per call: draw GL canvas onto 2D once per frame? Many calls have different crops & sizes; would need accumulate. drawImage per call is fine.

### Shadow handling detail
CPU r38ShadowDraw: draws shadowImg crop [gx,gy,gw,gh] to scratch c (2D) → getImageData → for each pixel p[j] (gray from L image → RGBA where r=g=b=s, a=255) computes f; sets r=g=b=f, a=255; putImageData; ctx.save(); ctx.globalCompositeOperation='multiply'; ctx.globalAlpha=1; ctx.drawImage(c, 0,0,gw,gh, dx,dy,dw,dh); ctx.restore().
GPU version: shader reads shadow texture at crop → s = tex.r*255 (rounded from GL); f = (s<=95)?255-2s:64. Let's check: w=(s/255<0.375? s/255:0.375)*2; f=round(255*(1-w)). For s/255<0.375: w=2s/255 → 255*(1-w)=255-2s → integer. For s≥0.375*255=95.625 i.e. s≥96: w=0.75 → 63.75 → round 64. Yes exact.
GL output RGBA8 gray f → drawImage via ctx multiply. But CPU puts into 2D canvas c (premul → f/255 stored as f) then multiply scaled draw to dx..dw. GPU: draw GL canvas at same source→dest. Should equal.
However: Multiply in 2D canvas with globalAlpha 1 and source alpha 1: result = dst*src (per channel) in premul sRGB. Should be identical.
- Note CPU path c is created with willReadFrequently:true → software canvas; GPU path is a GL canvas — no readback. Fine.

### Texture lifecycle
ST.r39Tex = Map url→{tex, role, w, h, imgRef}; create lazily in draw; release in apRelease (delete + gl.deleteTexture). apRelease called on evict / plan apply / reset. Also if ent.img replaced? apStart new ent. Fine.
Texture memory not accounted in apPixels budget (decoded bytes budget unchanged) — real memory higher; note in report. Could note extra GPU VRAM ~same as decoded pages; AP budget 48MB decoded → ~48MB VRAM main + 12MB mask/shadow.
- Use gl.pixelStorei(gl.UNPACK_ALIGNMENT...) default 4; R8 from image; fine.
- WebGL2 R8 internal format: internalformat RED, format RED, type UNSIGNED_BYTE with source HTMLImageElement still RGBA→ takes red. OK.
- For shadow & mask textures: sample .r.

### Fallback
If WebGL2 unavailable → keep CPU path (ST.r39GPU=false). Also query switch? Keep ?r38=1 leads to GPU path by default; maybe add ?r38=0 cpu / ?r38cpu=1 for A/B pixel diff (must retain CPU reference for verification). Add switch ?sprgpu=0 forces CPU path; default GPU when available. Or ?r38c=1? We'll call ?r38cpu=1.

Let's implement. First quick WebGL determinism test in headless Chrome: sample pages, compute reference in JS double and shader float, count mismatches.

We'll need a test page: easier to do via bench harness eval? Simpler: a standalone node script using the harness's CDP to evaluate JS in page. Let me write probe using r30_lib createHarness (live origin of private server? snapshot mode starts its own server). In ev we can create canvases and test.

Let me check the assetpack paths served: '/assetpack/sprites/10/atlas-main.png' — yes pg.main = 'sprites/10/atlas-main.png' prefixed '/assetpack/'.

Let's write the shader experiment script now. Test pages: 10, 102, 10220, 1249 (1560x832), 12973, 11385, 11374, 171, 1949, 12861, 1288... Also test all pages in used frames later.

Important test: compare full-page composite GL output vs JS reference for each page & each team colour; count mismatches.

Implementation details of shader for experiment: no need crop; test full page.

Let me write 'scripts/shader_test.mjs' using r30_lib harness. Check r30_lib API: H.ev(expr), H.api... and snapshot path: we pass report snapshot path = cand/snap (has app.js/index.html/app.css/ui-fonts.js) but other assets from upstream (server.mjs own upstream serving public data). Need index.html etc. Present. createHarness(report,{snap,minFree,liveOrigin}) — with liveOrigin unset, it starts own server.mjs --port 0 + snapshot proxy. Let me check r30_lib start implementation quickly to confirm harness snapshot path handling and minFree gate. Let me view r30_lib. m00264 partial earlier: line 108 args include --disable-gpu. ok. Let me read r30_lib lines 60-140. 
