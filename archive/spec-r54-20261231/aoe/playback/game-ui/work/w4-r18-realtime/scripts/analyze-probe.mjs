// Analyze evidence/probe-*.json samples: clock flow, RMS, onsets, BGM segments, SFX timing.
// Purely offline; reads only evidence written by scripts/probe-realtime.mjs.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const EV = path.join(WORK, 'evidence');
const db = (x) => 20 * Math.log10(Math.max(x || 0, 1e-9));
const COLS = ['wallMs', 'ctxMs', 'worldMs', 'rms', 'peak', 'active', 'bgm', 'nextIdx', 'scheduled', 'playing', 'speed', 'ctxState', 'throttled', 'kept', 'droppedCap', 'droppedLate', 'stopped', 'ended', 'bgmOffsetS', 'bgmPlayRate', 'bgmStartedAtCtxMs', 'outCtxMs', 'outPerfMs', 'cursorMs', 'sinceAnchorMs'];
const I = Object.fromEntries(COLS.map((c, i) => [c, i]));

function linreg(xs, ys) {
  const n = xs.length; let sx = 0, sy = 0, sxx = 0, sxy = 0;
  for (let i = 0; i < n; i++) { sx += xs[i]; sy += ys[i]; sxx += xs[i] * xs[i]; sxy += xs[i] * ys[i]; }
  const b = (n * sxy - sx * sy) / (n * sxx - sx * sx); const a = (sy - b * sx) / n;
  let maxRes = 0; for (let i = 0; i < n; i++) { const r = Math.abs(ys[i] - (a + b * xs[i])); if (r > maxRes) maxRes = r; }
  return { slope: b, intercept: a, maxResidual: maxRes, n };
}

function analyze(file) {
  const raw = JSON.parse(fs.readFileSync(file, 'utf8'));
  const S = raw.samples || [];
  const n = S.length;
  const out = { name: raw.meta.name, url: raw.meta.url, err: raw.meta.err || null, n, wallSpanS: n ? +((S[n - 1][I.wallMs] - S[0][I.wallMs]) / 1000).toFixed(3) : 0 };
  if (!n) return out;
  // ---- ctx state transitions
  const trans = []; for (let i = 0; i < n; i++) { const st = S[i][I.ctxState]; if (!trans.length || trans[trans.length - 1].state !== st) trans.push({ state: st, wallMs: S[i][I.wallMs], ctxMs: S[i][I.ctxMs] }); }
  out.ctxStates = trans.map(t => t.state);
  out.stateTransitions = trans.map(t => ({ ...t, wallMs: Math.round(t.wallMs), ctxMs: t.ctxMs == null ? null : Math.round(t.ctxMs) }));
  // ---- clock regression (running samples only; ctxMs non-null)
  const run = S.filter(s => s[I.ctxState] === 'running' && s[I.ctxMs] != null);
  if (run.length >= 10) {
    const r = linreg(run.map(s => s[I.wallMs]), run.map(s => s[I.ctxMs]));
    const wspan = run[run.length - 1][I.wallMs] - run[0][I.wallMs], cspan = run[run.length - 1][I.ctxMs] - run[0][I.ctxMs];
    out.clock = { samples: run.length, slopeCtxPerWall: +r.slope.toFixed(6), driftMs: +(cspan - wspan).toFixed(1), driftPct: +(((cspan - wspan) / wspan) * 100).toFixed(3), maxResidualMs: +r.maxResidual.toFixed(1), ctxSpanMs: +cspan.toFixed(0), wallSpanMs: +wspan.toFixed(0) };
  }
  // ---- RMS
  let ss = 0, maxDb = -180, maxRms = 0, sounding = 0, sAct = 0, sActSq = 0, soundingMaxDb = -180;
  const dbs = [];
  for (const s of S) { const r = s[I.rms] || 0; ss += r * r; const d = db(r); dbs.push(d); if (d > maxDb) { maxDb = d; maxRms = r; } if (d > -60) { sounding++; sActSq += r * r; sAct++; if (d > soundingMaxDb) soundingMaxDb = d; } }
  dbs.sort((a, b) => a - b);
  const q = (p) => dbs[Math.min(n - 1, Math.floor(p * n))];
  out.rms = { overallDbfs: +db(Math.sqrt(ss / n)).toFixed(2), maxSampleDbfs: +maxDb.toFixed(2), soundingFrac: +(sounding / n).toFixed(3), soundingMeanRmsDbfs: sAct ? +db(Math.sqrt(sActSq / sAct)).toFixed(2) : null, p50: +q(0.5).toFixed(1), p95: +q(0.95).toFixed(1), p99: +q(0.99).toFixed(1), activeSampleCount: sounding };
  // ---- active voices / stats deltas
  const first = S[0], last = S[n - 1];
  let activeMax = 0, activeSum = 0; for (const s of S) { if (s[I.active] > activeMax) activeMax = s[I.active]; activeSum += s[I.active]; }
  out.voices = { max: activeMax, mean: +(activeSum / n).toFixed(2) };
  out.statDelta = { scheduled: last[I.scheduled] - first[I.scheduled], kept: last[I.kept] - first[I.kept], throttled: last[I.throttled] - first[I.throttled], droppedCap: last[I.droppedCap] - first[I.droppedCap], droppedLate: last[I.droppedLate] - first[I.droppedLate], stopped: last[I.stopped] - first[I.stopped], ended: last[I.ended] - first[I.ended] };
  out.totalsAtEnd = { scheduled: last[I.scheduled], kept: last[I.kept], throttled: last[I.throttled], activeVoices: last[I.active] };
  // ---- playing segments
  const ps = []; { let cur = null; for (let i = 0; i < n; i++) { const p = S[i][I.playing] === 1; if (p && !cur) cur = { i0: i }; if (!p && cur) { cur.i1 = i - 1; ps.push(cur); cur = null; } } if (cur) { cur.i1 = n - 1; ps.push(cur); } }
  out.playingSegs = ps.map(s => ({ wall0: Math.round(S[s.i0][I.wallMs]), wall1: Math.round(S[s.i1][I.wallMs]), world0: S[s.i0][I.worldMs], world1: S[s.i1][I.worldMs], durS: +((S[s.i1][I.wallMs] - S[s.i0][I.wallMs]) / 1000).toFixed(2), speed: S[s.i0][I.speed], worldPerWall: +((S[s.i1][I.worldMs] - S[s.i0][I.worldMs]) / Math.max(1, S[s.i1][I.wallMs] - S[s.i0][I.wallMs])).toFixed(4) }));
  // ---- BGM segments (consecutive same track id, same startedAtCtxMs, same playRate, non-empty; a speed change / restart starts a new segment)
  const TRACK_START = { A: 13702.7, B: 62884.5, C: 385658.1, D: 640622.1 };
  const bs = []; { let cur = null; for (let i = 0; i < n; i++) { const b = S[i][I.bgm]; const sig = b ? (b + '|' + S[i][I.bgmStartedAtCtxMs] + '|' + S[i][I.bgmPlayRate]) : null; if (b && (!cur || cur.sig !== sig)) { if (cur) { cur.i1 = i - 1; bs.push(cur); } cur = { id: b, sig, i0: i }; } else if (!b && cur) { cur.i1 = i - 1; bs.push(cur); cur = null; } } if (cur) { cur.i1 = n - 1; bs.push(cur); } }
  out.bgmSegments = bs.map(s => {
    const a = S[s.i0], z = S[s.i1];
    // startedAtCtxMs is constant over the segment (recorded in bgm rec)
    let sc = null; for (let i = s.i0; i <= s.i1; i++) { if (S[i][I.bgmStartedAtCtxMs] != null) { sc = S[i][I.bgmStartedAtCtxMs]; break; } }
    const off0 = S[s.i0][I.bgmOffsetS], rate = S[s.i0][I.bgmPlayRate];
    const expOffAt = (i) => off0 + ((S[i][I.ctxMs] - sc) / 1000) * rate;
    let maxOffErrMs = 0; for (let i = s.i0; i <= s.i1; i++) { const got = S[i][I.bgmOffsetS] ?? 0; const e = Math.abs(((expOffAt(i) - got) / rate) * 1000); if (e > maxOffErrMs) maxOffErrMs = e; }
    const worldAtStart = TRACK_START[s.id] != null && rate ? +(TRACK_START[s.id] + off0 / (rate / (a[I.speed] || 1)) * 1000).toFixed(1) : null; // off0 is the START file offset; BGM plays at base track rate * speed
    return { track: s.id, wallStartMs: Math.round(a[I.wallMs]), wallEndMs: Math.round(z[I.wallMs]), ctxFirstMs: a[I.ctxMs], ctxLastMs: z[I.ctxMs], worldFirst: a[I.worldMs], worldLast: z[I.worldMs], startedAtCtxMs: sc, startLagInActMs: sc == null ? null : +(a[I.ctxMs] - sc).toFixed(1), playRate: rate, speed: a[I.speed], fileOffsetSAtFirstSample: off0, worldAtStartMs: worldAtStart, worldAtStartErrVsTrackStartMs: worldAtStart == null ? null : +(worldAtStart - TRACK_START[s.id]).toFixed(1), expectedOffsetNowAtEndS: expOffAt(s.i1), fileTimeAdvanceS: +((S[s.i1][I.ctxMs] - a[I.ctxMs]) / 1000 * rate).toFixed(2), };
  });
  // ---- onsets (analyser RMS crossing -55 dBFS after >=120ms below -68 dBFS)
  const onsets = []; { let quietMs = 1000, quietStart = -1; for (let i = 0; i < n; i++) { const d = db(S[i][I.rms] || 0); const w = S[i][I.wallMs]; if (d > -55) { if (quietMs >= 120) { onsets.push({ i, wallMs: w, ctxMs: S[i][I.ctxMs], worldMs: S[i][I.worldMs], db: +d.toFixed(1), active: S[i][I.active], bgm: S[i][I.bgm] || null }); } quietMs = 0; } else if (d < -68) { quietMs += (i ? S[i][I.wallMs] - S[i - 1][I.wallMs] : 0); } } }
  out.onsets = onsets.slice(0, 80);
  out.onsetCount = onsets.length;
  // ---- output timestamp lag
  const ots = S.filter(s => s[I.outCtxMs] != null && s[I.outCtxMs] > 0 && s[I.ctxMs] != null && s[I.ctxState] === 'running');
  if (ots.length) { let sum = 0, mx = 0, mn = 1e9; for (const s of ots) { const lag = s[I.ctxMs] - s[I.outCtxMs]; sum += lag; if (lag > mx) mx = lag; if (lag < mn) mn = lag; } out.outputTsLagMs = { n: ots.length, mean: +(sum / ots.length).toFixed(1), min: +mn.toFixed(1), max: +mx.toFixed(1) }; }
  return out;
}

const files = fs.readdirSync(EV).filter(f => /^probe-(A|B|C|H)\d/.test(f)).sort((a, b) => a.localeCompare(b, 'en', { numeric: true }));
const all = {};
for (const f of files) {
  try {
    const a = analyze(path.join(EV, f)); all[a.name || f] = a;
    console.log('== ' + (a.name || f));
    console.log(JSON.stringify({ n: a.n, wallSpanS: a.wallSpanS, states: a.ctxStates, clock: a.clock, rms: a.rms, voices: a.voices, statDelta: a.statDelta, totalsAtEnd: a.totalsAtEnd, onsetCount: a.onsetCount, outputTsLag: a.outputTsLagMs }));
    for (const o of (a.onsets || []).slice(0, 10)) console.log('   onset', JSON.stringify({ wallMs: Math.round(o.wallMs), ctxMs: o.ctxMs, worldMs: o.worldMs, db: o.db, active: o.active, bgm: o.bgm }));
    if (a.onsetCount > 10) console.log('   ... onsets total ' + a.onsetCount);
    for (const g of (a.bgmSegments || [])) console.log('   bgmSeg', JSON.stringify(g));
    for (const g of (a.playingSegs || [])) console.log('   playSeg', JSON.stringify(g));
  } catch (e) { console.log('ERR ' + f + ' ' + e.message); }
}
fs.writeFileSync(path.join(EV, 'probe-analysis.json'), JSON.stringify(all, null, 1) + '\n');
console.log('written evidence/probe-analysis.json');
