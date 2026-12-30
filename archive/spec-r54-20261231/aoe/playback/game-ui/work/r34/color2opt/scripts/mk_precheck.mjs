import fs from 'node:fs';
const old = fs.readFileSync(new URL('./colorlight.orig.js', import.meta.url), 'utf8');
const b64 = Buffer.from(old, 'utf8').toString('base64');
const code = `(function(){
  var bin = atob('${b64}'); var ov = new Uint8Array(bin.length); for (var i=0;i<bin.length;i++) ov[i]=bin.charCodeAt(i);
  var osrc = new TextDecoder().decode(ov);
  window.__REF__ = (function(){ var w = {}; new Function('window', osrc)(w); return w.R33_LIGHT; })();
  var ST_ = window.__CMP__ = { calls: 0, samples: [] };
  function cmpPix(a, b, label) {
    var n = a.length, mx = 0, sum = 0, cnt = 0, hist = {}, worst = [];
    for (var i = 0; i < n; i += 4) { var pd = 0; var ath = 0; for (var k = 0; k < 4; k++) { var df = Math.abs(a[i+k]-b[i+k]); if (df) { if (k==3) ath=(ath||0)+1; else cnt++; hist[df]=(hist[df]||0)+1; if (df>mx) mx=df; sum+=df; if (df>pd) pd=df; } } if (pd >= 8 && worst.length < 10) worst.push([(i/4)%1920, Math.floor(i/4/1920), a[i],a[i+1],a[i+2], b[i],b[i+1],b[i+2]]); }
    return { alphaDiff: (typeof ath !== 'undefined' ? ath : 0), label: label, max: mx, mean: +(sum/(n/4*3)).toFixed(5), diffSamples: cnt, samples: n/4*3, hist: hist, worst: worst };
  }
  var A = window.R33_LIGHT, R = window.__REF__;
  var origApply = A.apply, origPost = A.applyPost;
  A.apply = function(ctx, o) {
    var c1 = document.createElement('canvas'); c1.width = ctx.canvas.width; c1.height = ctx.canvas.height; c1.getContext('2d').drawImage(ctx.canvas, 0, 0);
    var r = origApply.call(A, ctx, o);
    var c2 = document.createElement('canvas'); c2.width = ctx.canvas.width; c2.height = ctx.canvas.height; c2.getContext('2d').drawImage(ctx.canvas, 0, 0);
    try { R.apply(c1.getContext('2d'), o); } catch (e) { ST_.err = String(e); }
    var g = ctx.canvas.getContext('2d').getImageData(0,0,ctx.canvas.width,ctx.canvas.height).data;
    var ref = c1.getContext('2d').getImageData(0,0,c1.width,c1.height).data;
    ST_.apply = cmpPix(g, ref, 'apply GL vs 2Dref @frame'); ST_.applyPath = r && r.path; ST_.calls++;
    window.__AFTER_APPLY__ = c2;
    return r;
  };
  A.applyPost = function(ctx, o) {
    var tc = document.createElement('canvas'); tc.width = ctx.canvas.width; tc.height = ctx.canvas.height; tc.getContext('2d').drawImage(ctx.canvas, 0, 0);
    var r = origPost.call(A, ctx, o);
    try {
      R.applyPost(tc.getContext('2d'), o);
      var g = ctx.canvas.getContext('2d').getImageData(0,0,ctx.canvas.width,ctx.canvas.height).data;
      var ref = tc.getContext('2d').getImageData(0,0,tc.width,tc.height).data;
      ST_.post = cmpPix(g, ref, 'applyPost GL vs 2Dref'); ST_.postPath = r && r.path;
    } catch (e) { ST_.errPost = String(e && e.message || e); }
    return r;
  };
  window.__setForce2D__ = function(f) { A._force2D = !!f; };
  return true;
})()`;
fs.writeFileSync(new URL('../tmp/precheck.js', import.meta.url), code);
console.log('precheck bytes', code.length);
