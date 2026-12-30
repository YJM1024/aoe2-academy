import fs from 'node:fs';
const src = fs.readFileSync(new URL('../cand/app.js', import.meta.url), 'utf8');
const start = src.indexOf('const R38_TEAM =');
const end = src.indexOf('function r38PlayerComposite');
const code = src.slice(start, end) + '\nexport { r38TeamPixel, r38TeamColour, R38_TEAM };';
const m = await import('data:text/javascript;base64,' + Buffer.from(code).toString('base64'));
const out = [];
let ok = 0, bad = 0;
const chk = (name, got, exp, tol = 1.5) => { const e = Math.abs(got - exp); const pass = e <= tol; pass ? ok++ : bad++; out.push({ name, got: +got.toFixed(2), exp, pass }); };
// README §3.4 worked example: P1 blue, a=1, gl=1, mode=1, M=1
for (const [L, e] of [[0.125, 64], [0.25, 128], [0.5, 255], [0.625, 64], [0.75, 128], [1, 255]]) {
  const g = [L / 0.299, 0, 0].map(v => Math.min(1, v)); // won't hit exactly; test via grey instead
}
// use grey inputs R=G=B=L for P1 (L computed by BT.709 weights sums to 1 on grey)
for (const [L, e] of [[0.125, 64], [0.25, 128], [0.5, 255]]) {
  const p = m.r38TeamPixel(L, L, L, 1, [0, 0, 1]);
  chk('P1 M=1 grey L=' + L + ' blue', p[2] * 255, e);
}
for (const [L, e] of [[0.625, 64], [0.75, 128], [1, 255]]) {
  const p = m.r38TeamPixel(L, L, L, 1, [0, 0, 1]);
  chk('P1 M=1 grey L=' + L + ' red', p[0] * 255, e); chk('P1 M=1 grey L=' + L + ' blue=255', p[2] * 255, 255);
}
// partial mask example M=0.5, mode=1, gl=1: t1=.75,t2=.25, L=.5 <t1: shaded=(.5/.75)*(0,0,1)=(0,0,.667); fac=2*.25=.5; out=.5*(0,0,.667)+.5*(.5,.5,.5)*.5=(.125,.125,.292) -> (32,32,74) close to README (38,38,72) whose L was for main (51,51,51)->L=.2
{
  const p = m.r38TeamPixel(0.2, 0.2, 0.2, 0.5, [0, 0, 1]);
  chk('M=.5 L=.2 r', p[0] * 255, 38, 1.0); chk('M=.5 L=.2 g', p[1] * 255, 38, 1.0); chk('M=.5 L=.2 b', p[2] * 255, 72, 1.0);
  const q = m.r38TeamPixel(0.2, 0.2, 0.2, 0, [0, 0, 1]);
  chk('M=0 returns darkened main (51)', q[0] * 255, 51, 0.5);
}
const res = { schema: 'r38-sprites/formula-test/1', ok, bad, cases: out };
fs.writeFileSync(new URL('../results/formula-test.json', import.meta.url), JSON.stringify(res, null, 1));
console.log('ok', ok, 'bad', bad);
