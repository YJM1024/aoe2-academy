#!/usr/bin/env node
// R47 E1b independent re-analysis of results/samples.jsonl + results/transitions.json + results/renders.json
// (recomputes the core observations from raw files; does not trust phaseA summary alone).
// Usage: node analyze_r47.mjs [--dir results]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(SCRIPT_DIR, '..');
const argv = process.argv.slice(2);
const arg = (n, d) => { const i = argv.indexOf('--' + n); return i >= 0 ? argv[i + 1] : d; };
const DIR = path.join(WORK, arg('dir', 'results'));
const TIMELINE = JSON.parse(fs.readFileSync('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/data/timeline.json', 'utf8'));
const TIMES = TIMELINE.frameTimes;
const LAST = TIMES.length - 1;
const samples = fs.readFileSync(path.join(DIR, 'samples.jsonl'), 'utf8').trim().split('\n').filter(Boolean).map((l) => JSON.parse(l));
const tr = JSON.parse(fs.readFileSync(path.join(DIR, 'transitions.json'), 'utf8'));
const renders = JSON.parse(fs.readFileSync(path.join(DIR, 'renders.json'), 'utf8'));
const A = JSON.parse(fs.readFileSync(path.join(DIR, 'phaseA-natural.json'), 'utf8'));
const q = (arr, p) => { if (!arr.length) return null; const s = arr.slice().sort((a, b) => a - b); return s[Math.min(s.length - 1, Math.max(0, Math.floor(p * (s.length - 1))))]; };
const ps = samples.filter((s) => s.playing === true);
const firstPlay = samples.find((s) => s.playing === true);
const out = { generatedAt: new Date().toISOString(), samples: samples.length, playingSamples: ps.length, frameSamples: samples.length, firstPlayingFrame: firstPlay ? firstPlay.frame : null };

// 1) wall-clock progression from samples (independent of page-internal transitions)
const gaps = []; let prev = null; for (const s of ps) { if (prev) gaps.push({ df: s.frame - prev.frame, dt: s.perf - prev.perf, wallMs: s.wall - prev.wall, nodeMs: Date.parse(s.tNode) - Date.parse(prev.tNode) }); prev = s; }
out.sampleGaps = { n: gaps.length, dfMax: Math.max(...gaps.map((g) => g.df)), dfMin: Math.min(...gaps.map((g) => g.df)), dtMax: Math.max(...gaps.map((g) => g.dt)), nonPositiveProgress: gaps.filter((g) => g.df <= 0).length };
// 2) page performance.now() elapsed vs wall clock (Date.now) - throttling detection: perf vs wall drift
const t0 = ps[0];
out.perfVsWall = { elapsedPerfMs: Math.round(t0.perf ? samples[samples.length - 1].perf - t0.perf : 0), elapsedWallMs: samples[samples.length - 1].wall - t0.wall };
// 3) completed frames monotonic from transitions
let nonMono = 0; for (let i = 1; i < tr.length; i++) if (tr[i].f < tr[i - 1].f) nonMono++;
const seen = new Set(tr.map((x) => x.f));
const missing = []; for (let i = 0; i <= LAST; i++) if (!seen.has(i)) missing.push(i);
const countByF = new Map(); for (const x of tr) countByF.set(x.f, (countByF.get(x.f) || 0) + 1);
const repeated = [...countByF.entries()].filter(([, n]) => n > 1).slice(0, 20);
out.transitions = { n: tr.length, distinctFrames: seen.size, missing: missing.length, missingFirst20: missing.slice(0, 20), nonMono, minFrame: tr[0]?.f, maxFrame: tr[tr.length - 1]?.f, lastEntry: tr[tr.length - 1], repeatedCount: repeated.length };
// 4) skipped-frame histogram
const skipHist = {}; for (let i = 1; i < tr.length; i++) { const d = tr[i].f - tr[i - 1].f; skipHist[d] = (skipHist[d] || 0) + 1; }
out.skipHistogram = skipHist;
// 5) time base: timeline frame duration of shown frames vs wall
const durations = tr.map((x) => TIMES[x.f]); out.timelineMsFirstLast = [TIMES[0], TIMES[LAST]];
// 6) lag from transitions: expected frame using page performance.now at which the transition happened
const playStartPerf = A.playingStarted.perf;
const frameAtTime = (t) => { if (t <= TIMES[0]) return 0; if (t >= TIMES[LAST]) return LAST; let lo = 0, hi = LAST; while (lo < hi) { const mid = (lo + hi + 1) >> 1; if (TIMES[mid] <= t) lo = mid; else hi = mid - 1; } return lo; };
const lags = []; for (const x of tr) { if (x.f === LAST) continue; const exp = frameAtTime(TIMES[0] + (x.t - playStartPerf)); lags.push({ f: x.f, exp, lag: exp - x.f, lagMs: Math.round(TIMES[Math.min(exp, LAST)] - TIMES[x.f]), t: x.t }); }
const lagF = lags.map((l) => l.lag), lagMs = lags.map((l) => l.lagMs);
out.lagAtTransition = { n: lags.length, p50: q(lagF, 0.5), p90: q(lagF, 0.9), p95: q(lagF, 0.95), p99: q(lagF, 0.99), max: Math.max(...lagF), min: Math.min(...lagF), p50Ms: q(lagMs, 0.5), p90Ms: q(lagMs, 0.9), p95Ms: q(lagMs, 0.95), p99Ms: q(lagMs, 0.99), maxMs: Math.max(...lagMs), hist: lagF.reduce((m, v) => (m[v] = (m[v] || 0) + 1, m), {}), worst10: lags.slice().sort((a, b) => b.lag - a.lag).slice(0, 10) };
// 7) inter-tick time and renders
const dts = []; for (let i = 1; i < tr.length; i++) dts.push(tr[i].t - tr[i - 1].t);
out.transitionIntervalMs = { n: dts.length, p50: q(dts, 0.5), p90: q(dts, 0.9), p95: q(dts, 0.95), p99: q(dts, 0.99), max: Math.max(...dts) };
const rdt = []; for (let i = 1; i < renders.length; i++) if (renders[i].t >= playStartPerf) rdt.push(renders[i].t - renders[i - 1].t);
out.renderIntervalMs = { n: rdt.length, p50: q(rdt, 0.5), p90: q(rdt, 0.9), p95: q(rdt, 0.95), p99: q(rdt, 0.99), max: Math.max(...rdt), min: Math.min(...rdt) };
// 8) rAF cadence from samples: raf deltas per perf delta
const rafDeltas = []; for (let i = 1; i < samples.length; i++) { const dr = samples[i].raf - samples[i - 1].raf, dp = samples[i].perf - samples[i - 1].perf; if (dr > 0 && dp > 0) rafDeltas.push({ dr, dp, rate: dr / dp * 1000 }); }
out.rafCadence = { samples: rafDeltas.length, ratePerSecMedian: q(rafDeltas.map((x) => x.rate), 0.5), total: samples[samples.length - 1].raf - samples[0].raf, elapsedS: Math.round((samples[samples.length - 1].perf - samples[0].perf) / 1000) };
// 9) memory
const heap = samples.map((s) => s.heapMB).filter((v) => v != null), rss = samples.map((s) => s.rssMB).filter((v) => v != null), free = samples.map((s) => s.freeMB).filter((v) => v != null);
out.memory = { heapMin: Math.min(...heap), heapP50: q(heap, 0.5), heapMax: Math.max(...heap), heapFirst: heap[0], heapLast: heap[heap.length - 1], rssMin: Math.min(...rss), rssP50: q(rss, 0.5), rssMax: Math.max(...rss), rssFirst: rss[0], rssLast: rss[rss.length - 1], freeMin: Math.min(...free), freeMax: Math.max(...free), procsMax: Math.max(...samples.map((s) => s.procs || 0)) };
// heap at anchors
out.heapAtDeciles = samples.filter((s, i) => i % Math.max(1, Math.floor(samples.length / 10)) === 0).map((s) => ({ frame: s.frame, heapMB: s.heapMB, rssMB: s.rssMB, playing: s.playing }));
// 10) end condition from samples
const afterEnd = samples.filter((s) => s.frame === LAST);
out.endSamples = { n: afterEnd.length, first: afterEnd[0], last: afterEnd[afterEnd.length - 1] };
// 11) compare phaseA summary with recomputation
out.consistency = { phaseA_framesShown: A.framesShown, recomputed_distinct: seen.size, phaseA_transitions: A.transitions, recomputed_transitions: tr.length, phaseA_lagP50: A.lagVsWallClock?.p50Frames, recomputed_lagP50_samples: null };
// 12) anchors
out.anchors = (A.anchors || []).map((a) => ({ requested: a.requested, actualFrame: a.actualFrame, timeMs: a.actualTimeMs, interpT: a.interpT, playing: a.playing }));
fs.writeFileSync(path.join(DIR, 'analysis.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify({ transitions: out.transitions, skipHistogram: out.skipHistogram, lagAtTransition: { ...out.lagAtTransition, hist: undefined, worst10: undefined }, transitionIntervalMs: out.transitionIntervalMs, renderIntervalMs: out.renderIntervalMs, rafCadence: out.rafCadence, memory: out.memory, sampleGaps: out.sampleGaps, perfVsWall: out.perfVsWall, anchors: out.anchors, endSamples: { n: out.endSamples.n } }, null, 1));
