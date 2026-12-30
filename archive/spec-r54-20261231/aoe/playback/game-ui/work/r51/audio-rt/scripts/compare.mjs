// r51-audio-rt: compare the new-default (2ec6dd0a) run against the R49 baseline (same probe, 18 checks).
// Copied from work/r49/audio-rt/scripts/compare.mjs; only baseline path + output names changed.
import fs from 'node:fs';
import crypto from 'node:crypto';
const NEW = process.argv[2] || 'results/r51rt-runtime.json';
const OLD = '../../r49/audio-rt/results/r49rt-runtime.json';
const n = JSON.parse(fs.readFileSync(NEW, 'utf8'));
const o = JSON.parse(fs.readFileSync(OLD, 'utf8'));
const sha = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const out = { at: new Date().toISOString(), newFile: NEW, newSha256: sha(NEW), newBytes: fs.statSync(NEW).size, baselineFile: OLD, baselineSha256: sha(OLD), baselineBytes: fs.statSync(OLD).size };
out.schema = { new: n.schema, baseline: o.schema };
out.ok = { new: n.ok, baseline: o.ok };
out.elapsedMs = { new: n.elapsedMs, baseline: o.elapsedMs };
out.hashes = {};
const sameNames = Object.keys(o.hashes || {});
for (const f of sameNames) {
  const a = o.hashes[f], b = n.hashes?.[f];
  out.hashes[f] = { baselineSha256: a?.sha256, newSha256: b?.sha256, baselineBytes: a?.bytes, newBytes: b?.bytes, same: !!b && a.sha256 === b.sha256 && a.bytes === b.bytes };
}
out.servedApp = { new: n.servedApp && { status: n.servedApp.status, bytes: n.servedApp.bytes, sha256: n.servedApp.sha256, equal: n.servedApp.equal }, baseline: o.servedApp && { bytes: o.servedApp.bytes, sha256: o.servedApp.sha256, equal: o.servedApp.equal } };
out.checkDiff = [];
const nChecks = new Map((n.checks || []).map((c) => [c.name, c]));
const oChecks = new Map((o.checks || []).map((c) => [c.name, c]));
for (const [name, c] of nChecks) { const oc = oChecks.get(name); out.checkDiff.push({ name, newStatus: c.status, newOk: c.ok, baselineStatus: oc ? oc.status : null, baselineOk: oc ? oc.ok : null, same: !!oc && oc.ok === c.ok }); }
out.checkCount = { new: { total: (n.checks || []).length, pass: (n.checks || []).filter(c => c.ok).length, fail: (n.checks || []).filter(c => !c.ok).length }, baseline: { total: (o.checks || []).length, pass: (o.checks || []).filter(c => c.ok).length, fail: (o.checks || []).filter(c => !c.ok).length } };
out.checksMissingInNew = [...oChecks.keys()].filter(k => !nChecks.has(k));
const pick = (d) => ({
  clockPreGesture: d.clockPreGesture && { beforeMusicCtx: d.clockPreGesture.before?.musicCtx, afterMusicCtx: d.clockPreGesture.after?.musicCtx, deltaS: d.clockPreGesture.after?.musicCtx && d.clockPreGesture.before?.musicCtx ? +(d.clockPreGesture.after.musicCtx.currentTime - d.clockPreGesture.before.musicCtx.currentTime).toFixed(4) : null, musicPlaying: d.clockPreGesture.music?.playing, musicElapsedS: d.clockPreGesture.music?.elapsedS },
  music: d.music && { playing: d.music.state?.playing, ctxState: d.music.state?.ctxState, elapsedS: d.music.state?.elapsedS, loop: d.music.state?.loop, loopStartS: d.music.state?.loopStartS, loopEndS: d.music.state?.loopEndS, bufferDurationS: d.music.state?.bufferDurationS, sampleRate: d.music.state?.sampleRate, channels: d.music.state?.channels, mixTotalDb: d.music.state?.mix?.totalDb, tap: d.music.tap && { chunks: d.music.tap.chunks, signalChunks: d.music.tap.signalChunks, rmsDb: d.music.tap.rmsDb && +d.music.tap.rmsDb.toFixed(2), peakDb: d.music.tap.peakDb && +d.music.tap.peakDb.toFixed(2), firstAt: d.music.tap.firstAt, lastAt: d.music.tap.lastAt }, tapsCount: d.music.tapsCount },
  uiClick: d.uiClick && { newTaps: (d.uiClick.newTaps || []).map(t => ({ id: t.id, signalChunks: t.signalChunks, rmsDb: t.rmsDb && +t.rmsDb.toFixed(2), peakDb: t.peakDb && +t.peakDb.toFixed(2), from: t.from })), log: (d.uiClick.voiceLog || []).map(l => ({ status: l.status, ref: l.ref, key: l.key, eventId: l.eventId, name: l.name, channel: l.channel, durationS: l.durationS, contextState: l.contextState })) },
  playback: d.playback,
  volumeCheck: d.volumeCheck && d.volumeCheck.map(v => ({ label: v.label, expectedDb: v.expectedDb, liveGraphTotalDb: v.liveGraphTotalDb, diff: v.diff, ok: v.ok })),
  volumeAnalysis: d.volumeAnalysis && d.volumeAnalysis.map(v => ({ label: v.label, rtpc: v.rtpc, measuredRmsDb: v.measuredRmsDb && +v.measuredRmsDb.toFixed(2), mixTotalDb: v.mixTotalDb, graphTotalDb: v.graphTotalDb, graphMatchesMix: v.graphMatchesMix })),
  eventInfo: d.eventInfo,
  eventPicks: d.eventPicks,
  eventSummary: d.eventSummary,
  eventKeyCoverage: d.eventKeyCoverage,
  eventRunsDetail: d.eventRunsDetail,
  networkSummary: d.networkSummary,
});
out.new = pick(n);
out.baseline = pick(o);
out.diffs = {};
for (const k of Object.keys(out.new)) {
  const a = JSON.stringify(out.new[k]), b = JSON.stringify(out.baseline[k]);
  out.diffs[k] = a === b ? 'identical' : 'changed';
}
out.errors = { new: { exceptions: (n.exceptions || []).length, consoleErrors: (n.consoleErrors || []).length, logErrors: (n.logErrors || []).length, httpErrors: (n.httpErrors || []).length, failures: (n.network?.failures || []).length }, baseline: { exceptions: (o.exceptions || []).length, consoleErrors: (o.consoleErrors || []).length, logErrors: (o.logErrors || []).length, httpErrors: (o.httpErrors || []).length, failures: (o.network?.failures || []).length } };
out.preflight = { new: n.preflight && { memBeforeChrome: n.preflight.memBeforeChrome?.vm?.availableMB, profileDeleted: n.preflight.profileDeleted, profileDirRel: n.preflight.profileDirRel, chromeArgsNote: 'same as baseline' }, baseline: o.preflight && { memBeforeChrome: o.preflight.memBeforeChrome?.vm?.availableMB, profileDeleted: o.preflight.profileDeleted } };
out.chromeArgsSameAsBaseline = JSON.stringify(n.chromeArgs) === JSON.stringify(o.chromeArgs);
out.lockLog = n.lockLog;
out.preflight.new2 = { memGateDecision: n.memGateDecision, liveOrigin: n.liveOrigin, snapshotEqualsPublic: n.snapshotEqualsPublic, hpDropsRoute: n.hpDropsRoute, serverMjs: n.serverMjs };
// check baseline chrome flags vs new (new run added --disable-audio-output? kept same as R49)
fs.writeFileSync('results/r51rt-compare.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify({ ok: out.ok, checkCount: out.checkCount, checksMissingInNew: out.checksMissingInNew, diffs: out.diffs, changedHashes: Object.entries(out.hashes).filter(([,v]) => !v.same).map(([k]) => k), errors: out.errors, chromeArgsSameAsBaseline: out.chromeArgsSameAsBaseline }, null, 1));
