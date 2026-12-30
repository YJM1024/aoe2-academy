#!/usr/bin/env node
// r30_live.mjs — post-promotion check: load the REAL running server (no snapshot proxy, no private server)
// in one headless Chrome, run smoke-level checks (boot, first frame drawn, resources 200, click play advances,
// pause freezes), and compare the served /app.js hash with the public file on disk.
// Usage: node r30_live.mjs [--origin http://127.0.0.1:54420/] [--out postpromotion]
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { makeReport, makeCheck, makeNa, createHarness, finish, sleep, GATE, sha, shaBuf, GUI } from './r30_lib.mjs';

const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const origin = (arg('origin', 'http://127.0.0.1:54420')).replace(/\/$/, '');
const label = arg('out', 'postpromotion');
const publicDir = path.join(GUI, 'public');
const minFree = Number(process.env.R30_MIN_FREE || 1200);
const report = makeReport('aoe-r30-live/1', publicDir);
report.minFree = minFree; report.liveOrigin = origin; report.note = 'live server, no snapshot proxy, no private server';
const check = makeCheck(report); const na = makeNa(report);
const H = createHarness(report, { snap: publicDir, minFree, liveOrigin: origin });

const state = () => H.api('getState');
const dom = () => H.ev(`(() => { const b = document.querySelector('#btn-play'); const r = b && b.getBoundingClientRect();
  return { play: r ? { x: r.x, y: r.y, w: r.width, h: r.height } : null, playing: b ? b.closest('#controls')?.dataset?.playing ?? null : null,
    canvas: ['map','hudtext','minimap'].map((id) => { const c = document.getElementById(id); if (!c) return null; const g = c.getContext('2d'); let nonBlack = 0; try { const d = g.getImageData(0, 0, c.width, c.height).data; const st = Math.max(1, Math.floor(c.width * c.height / 40000)); let n = 0; for (let i = 0; i < d.length; i += 4 * st) { n++; if (d[i] + d[i+1] + d[i+2] > 12) nonBlack++; } nonBlack = [n, nonBlack]; } catch (e) { nonBlack = String(e.message); } return { id, w: c.width, h: c.height, nonBlack }; }),
    inner: { w: window.innerWidth, h: window.innerHeight }, title: document.title }; })()`);

async function main() {
  if (minFree > 0) { try { await H.start(); } catch (e) {
    if (e.code === 'MEM_GATE') { report.preflight.refused = true; console.log('REFUSED ' + e.message); na('harness launch', 'free memory below gate', e.message); finish(report, label, check); try { await H.close(); } catch (_) {} process.exit(2); }
    throw e;
  } } else { try { await H.start(); } catch (e) { report.fatal = String(e); console.error('FATAL', report.fatal); finish(report, label, check); try { await H.close(); } catch (_) {} process.exit(1); } }

  // ---- served bytes vs public file on disk (fetched inside the same script, with timing) ----
  const t0 = Date.now();
  const r = await fetch(origin + '/app.js', { cache: 'no-store' });
  const buf = Buffer.from(await r.arrayBuffer());
  const appMs = Date.now() - t0;
  const diskHash = sha(path.join(publicDir, 'app.js'));
  const servedHash = shaBuf(buf);
  report.measurements.appJs = { status: r.status, bytes: buf.length, ms: appMs, sha256: servedHash, diskSha256: diskHash };
  report.hashes = report.hashes || {}; report.hashes['served:/app.js'] = { sha256: servedHash, bytes: buf.length }; report.hashes['public/app.js'] = { sha256: diskHash, bytes: fs.statSync(path.join(publicDir, 'app.js')).size };
  check('live /app.js: HTTP 200 and bytes identical to public/app.js on disk', r.status === 200 && servedHash === diskHash && buf.length === fs.statSync(path.join(publicDir, 'app.js')).size, JSON.stringify(report.measurements.appJs));

  // ---- boot from the live server ----
  const tb = Date.now();
  const boot = await H.goto(origin + '/', 'live-load');
  const bootMs = Date.now() - tb;
  report.measurements.boot = { ms: bootMs, fontWaitMs: boot.fontWaitMs, fonts: boot.fonts };
  const s0 = await state(); const d0 = await dom();
  report.measurements.initial = { frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows, renders: s0.renders, lastRenderMs: s0.lastRenderMs, renderMsTotal: s0.renderTotalMs, loadMs: s0.loadMs, lastFetchMs: s0.lastFetchMs, spritesLoaded: s0.spritesLoaded, spritesFailed: s0.spritesFailed, missingUi: s0.missingUi, ap: { loadedImgs: s0.ap && s0.ap.loadedImgs, failedImgs: s0.ap && s0.ap.failedImgs, loadedMeta: s0.ap && s0.ap.loadedMeta, failedMeta: s0.ap && s0.ap.failedMeta, inflight: s0.ap && s0.ap.inflight } };
  check('live load: ready, frame=0, frameCount=9487, rows>0, errors empty', s0.ready === true && s0.frame === 0 && s0.frameCount === 9487 && s0.rows > 0 && !s0.errors, JSON.stringify({ ready: s0.ready, frame: s0.frame, frameCount: s0.frameCount, rows: s0.rows }));
  check('live load: first frame actually rendered (renders>0, sprites loaded)', s0.renders > 0 && s0.spritesLoaded > 0 && s0.rows > 0, JSON.stringify({ renders: s0.renders, spritesLoaded: s0.spritesLoaded, lastRenderMs: s0.lastRenderMs }));
  check('live load: no rendering failures recorded (spritesFailed=0, missingUi empty, ap failedImgs=0)', (s0.spritesFailed || 0) === 0 && (!s0.missingUi || s0.missingUi.length === 0) && ((s0.ap && s0.ap.failedImgs) || 0) === 0, JSON.stringify({ spritesFailed: s0.spritesFailed, missingUi: s0.missingUi, failedImgs: s0.ap && s0.ap.failedImgs }));
  check('live load: fonts loaded (UIFonts 6/6 pages)', !!(boot.fonts && boot.fonts.l && boot.fonts.s && boot.fonts.s.pages === 6), JSON.stringify(boot.fonts || null).slice(0, 200));
  check('live load: window is 1920x1080', d0.inner.w === 1920 && d0.inner.h === 1080, JSON.stringify(d0.inner));
  const sh0 = await H.shot('r30-live-first-frame.png');
  report.shot = sh0;

  // ---- click play (real mouse), verify frames advance, then pause and verify freeze ----
  if (!d0.play) { check('live click play button found', false, 'no #btn-play rect'); }
  else {
    const cx = d0.play.x + d0.play.w / 2, cy = d0.play.y + d0.play.h / 2;
    await H.mouseClick(cx, cy);
    await sleep(1500);
    const s1 = await state();
    const t0p = s1.timeMs, tt0 = Date.now();
    await sleep(1000);
    const s2 = await state();
    const wall = Date.now() - tt0;
    report.measurements.play = { playing: s1.playing, frameAfterClick: s1.frame, framesAdvanced: s2.frame - s1.frame, speed: s2.speed, eff: wall > 0 ? Math.round(((s2.timeMs - t0p) / wall / s2.speed) * 1000) / 1000 : null, renders: s2.renders };
    check('live click #btn-play: playing=true and frames advance at ~1x', s1.playing === true && s2.frame > s1.frame && s2.speed === 1, JSON.stringify(report.measurements.play));
    await H.api('pause'); await sleep(300);
    const p1 = await state(); await sleep(700); const p2 = await state();
    check('live pause: playing=false and frame frozen', p1.playing === false && p2.playing === false && p2.frame === p1.frame, JSON.stringify({ f1: p1.frame, f2: p2.frame, playing: p2.playing }));
    await H.shot('r30-live-after-pause.png');
  }

  // ---- network / exceptions over the whole live run ----
  const resp = report.network.responses || [];
  const bad = resp.filter((x) => x.status >= 400);
  const fails = report.network.failures || [];
  report.measurements.network = { responses: resp.length, non200: bad.length, failures: fails.length, canceled: fails.filter((f) => f.canceled).length };
  const slow = [...resp].filter((x) => x.status === 200);
  check('live run: no page exceptions, no console.error, no Log errors', report.exceptions.length === 0 && report.consoleErrors.length === 0 && report.logErrors.length === 0, JSON.stringify({ ex: report.exceptions.slice(0, 2), ce: report.consoleErrors.slice(0, 2), le: report.logErrors.slice(0, 2) }));
  check('live run: no HTTP >= 400 responses (no 404)', bad.length === 0, JSON.stringify(bad.slice(0, 3)));
  check('live run: no non-canceled network failures', fails.filter((f) => !f.canceled).length === 0, JSON.stringify(fails.filter((f) => !f.canceled).slice(0, 3)));
  // colorpresets.json is fetched only when ?colorpipe=1 is explicit (default is inert), so it is verified by a direct GET instead.
  const cp = await fetch(origin + '/colorpresets.json', { cache: 'no-store' });
  report.measurements.colorpresets = { status: cp.status, bytes: (await cp.arrayBuffer()).byteLength };
  check('live run: default-loaded modules served 200 (/colorpipe.js, /audio-music.js, /audio-sfx.js, /audio-voice.js, /audio-music-data.js)', ['/colorpipe.js', '/audio-music.js', '/audio-sfx.js', '/audio-voice.js', '/audio-music-data.js'].every((p) => resp.some((x) => x.url === p && x.status === 200)), JSON.stringify(resp.filter((x) => /colorpipe|audio-(music|sfx|voice)/.test(x.url)).map((x) => [x.url, x.status])));
  check('live run: /colorpresets.json reachable (200; loaded only on explicit ?colorpipe=1)', cp.status === 200 && report.measurements.colorpresets.bytes > 0, JSON.stringify(report.measurements.colorpresets));
  report.measurements.responseCount = resp.length;

  finish(report, label, check);
  try { await H.close(); } catch (_) {}
  process.exit(report.ok ? 0 : 1);
}
main().catch(async (e) => { report.fatal = String(e && e.stack || e).slice(0, 2000); console.error('FATAL', report.fatal); finish(report, label, check); try { await H.close(); } catch (_) {} process.exit(1); });
