// R33 terrain-mesh self-test: executes the patched function body from snap/app.js on the real map data.
import fs from 'node:fs';
const map = JSON.parse(fs.readFileSync('playback/game-ui/data/map.json', 'utf8'));
const src = fs.readFileSync('playback/game-ui/work/r33/terrain-mesh/snap/app.js', 'utf8');
const a = src.indexOf('  // R33-TER-MESH: solid terrain mesh');
const b = src.indexOf('  // R30-COL COL-07/08/09: experiment only');
if (a < 0 || b < 0) throw new Error('R33 block markers not found');
const body = src.slice(a, b);
const W = map.width, H = map.height;
const cam = { u: (W + H) / 2, v: 0, s: 1 }; // centre of map so all quads are inside the 1920x1080 cull window
function makeCtx(W) {
  const paths = []; const S = { W, H };
  return {
    paths,
    beginPath() { this.cur = []; },
    moveTo(x, y) { this.cur = [[x, y]]; },
    lineTo(x, y) { this.cur.push([x, y]); },
    closePath() { this.paths.push(this.cur); },
    stroke() {}, save() {}, clip() {}, restore() {}, drawImage() {}, fill() {}, fillStyle: null, strokeStyle: null, lineWidth: 0, globalAlpha: 1,
  };
}
const ctx = makeCtx(W);
let terrainScreenX = null, terrainScreenY = null;
const ST = { map, terrainMap: {} };
const TERRAIN_UV_MODE = false, CAM_PX_PER_CELL = 48, CAM_Z_LIFT = 48 * Math.sqrt(1.5), COLORPIPE = false;
const viewCx = () => 960, viewCy = () => 540;
const terrain = map.initial.terrainType, TPAL = {}, TERRAIN_TEX = {}, terrPatterns = null, s = 1;
const fn = new Function('ST','cam','ctx','W','H','terrain','TPAL','TERRAIN_TEX','TERRAIN_UV_MODE','CAM_PX_PER_CELL','CAM_Z_LIFT','COLORPIPE','viewCx','viewCy','terrPatterns','s','terrainScreenX','terrainScreenY', body.replace(/const (elev|shapes|VW|VH_|vH|pK|pCx|pCy|pCs) /g,'let $1 '));
// run twice to also exercise cache reuse
fn(ST, cam, ctx, W, H, terrain, TPAL, TERRAIN_TEX, TERRAIN_UV_MODE, CAM_PX_PER_CELL, CAM_Z_LIFT, COLORPIPE, viewCx, viewCy, terrPatterns, s, terrainScreenX, terrainScreenY);
let sx, sy, paths;
{ // capture state
  const holder = {};
  const fn2 = new Function('ST','cam','ctx','W','H','terrain','TPAL','TERRAIN_TEX','TERRAIN_UV_MODE','CAM_PX_PER_CELL','CAM_Z_LIFT','COLORPIPE','viewCx','viewCy','terrPatterns','s','out', 'let terrainScreenX=null,terrainScreenY=null;' + body + '; out.x=terrainScreenX; out.y=terrainScreenY;');
  fn2(ST, cam, ctx, W, H, terrain, TPAL, TERRAIN_TEX, TERRAIN_UV_MODE, CAM_PX_PER_CELL, CAM_Z_LIFT, COLORPIPE, viewCx, viewCy, terrPatterns, s, holder);
  sx = holder.x; sy = holder.y;
}
const VW = W + 1, VH_ = H + 1;
let fail = 0;
function check(name, cond, info='') { console.log((cond ? 'PASS' : 'FAIL') + ' ' + name + (info ? ' ' + info : '')); if (!cond) fail++; }
check('screen grid size', sx.length === VW * VH_, `${sx.length}`);
check('no NaN coords', [...sx, ...sy].every(Number.isFinite));
// every emitted quad must be exactly the four screen corners of one cell (shared vertex coordinates)
const key2i = new Map();
for (let i = 0; i < VW * VH_; i++) { const k = sx[i] + ',' + sy[i]; if (key2i.has(k) && key2i.get(k) !== i) { console.log('duplicate screen key!', k, key2i.get(k), i); } key2i.set(k, i); }
let qok = 0, qbad = 0;
for (const q of ctx.paths) {
  if (q.length !== 4) { qbad++; continue; }
  const idx = q.map(([x, y]) => key2i.get(x + ',' + y));
  if (idx.some((v) => v === undefined)) { qbad++; continue; }
  const [a, b, c, d] = idx;
  if (b !== a + 1 || c !== b + VW || d !== a + VW) { qbad++; continue; }
  qok++;
}
check('all quads are exact shared-vertex cell quads', qbad === 0 && qok > 0, `ok=${qok} bad=${qbad} total=${ctx.paths.length}`);
check('every vertex used by one or more quads has exactly one coordinate', key2i.size === VW * VH_);
// independent re-derivation of vertex height
function K(sk, X, Y) { return [() => 0, (X,Y)=>Math.min(X,1-Y), (X,Y)=>Math.min(Y,1-X), (X,Y)=>1-Math.max(X,Y), (X,Y)=>Math.min(X,Y), (X,Y)=>1-Y, (X,Y)=>1-X, (X,Y)=>X, (X,Y)=>Y, (X,Y)=>Math.max(0,X-Y), (X,Y)=>Math.max(0,Y-X), (X,Y)=>Math.max(0,1-X-Y), (X,Y)=>Math.max(0,X+Y-1), (X,Y)=>Math.max(X,1-Y), (X,Y)=>Math.max(Y,1-X), (X,Y)=>Math.max(X,Y), (X,Y)=>1-Math.min(X,Y)][sk](X,Y); }
let maxErr = 0;
for (let vy = 0; vy < VH_; vy++) for (let vx = 0; vx < VW; vx++) {
  const i = vy * VW + vx;
  const cx = Math.min(vx, W - 1), cy = Math.min(vy, H - 1);
  const z = (map.initial.elevLevel[cy * W + cx] + K(map.initial.shape[cy * W + cx], 0, 0)) * 0.4082483;
  const ex = 960 + (vx + vy - cam.u) * 48, ey = 540 + ((vy - vx) / 2) * 48 - CAM_Z_LIFT * z;
  maxErr = Math.max(maxErr, Math.abs(sx[i] - ex), Math.abs(sy[i] - ey));
}
check('screen coords match independent formula', maxErr < 1e-9, `maxErr=${maxErr}`);
// old R31 formula vs new: count noise-free change summary
console.log(fail ? 'SELFTEST FAILED' : 'SELFTEST PASSED');
process.exit(fail ? 1 : 0);
