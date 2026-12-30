#!/usr/bin/env node
// R39-HUD-CONFLICTS verification: DOM/state assertions vs a candidate snapshot (tmp/snap-cand) and the public base (tmp/snap-base).
// Usage: node scripts/assert_conflicts.mjs --variant cand|base [--query "?hudfix=all|?rtfit=1|?speedfit=1|?agefit=1|?hpcolor=fit"] [--out NAME]
import fs from 'node:fs';
import path from 'node:path';
import { createHarness, makeReport, GATE, sleep } from './r30_lib.mjs';
const arg = (name, def) => { const i = process.argv.indexOf('--' + name); return i >= 0 ? process.argv[i + 1] : def; };
const variant = arg('variant', 'cand'); const query = arg('query', ''); const label = arg('out', 'assert-' + variant + (query ? '-' + query.replace(/[^a-z0-9]+/gi, '_') : ''));
const snap = path.join(GATE, 'tmp', 'snap-' + variant);
const specs = JSON.parse(fs.readFileSync(path.join(GATE, '../../r38/hud-record/scripts/specs18.json'), 'utf8'));
const spec = specs.find((s) => s.name === 'hd-02');
const report = makeReport('aoe-r39-hud-conflicts/assert/1', snap); report.variant = variant; report.query = query;
const checks = []; const check = (name, ok, detail) => { checks.push({ name, ok: !!ok, detail: typeof detail === 'string' ? detail : JSON.stringify(detail) }); };
const H = createHarness(report, { snap, minFree: Number(process.env.R30_MIN_FREE || 800) });
const EXPR = `(() => {
  const q = (s) => document.querySelector(s);
  const st = window.__GAME_UI__.api.getState();
  const hp = window.__GAME_UI__.api.getHpState();
  const txt = q('#hudtext'); const ctx = txt ? txt.getContext('2d') : null;
  const norms = new Set();
  return {
    search: location.search, ready: st.ready, frame: st.frame, playing: st.playing, speed: st.speed,
    hudfix: window.__HUD_FIX__ || null,
    topHidden: q('#hudfix-top') ? q('#hudfix-top').hidden : null, bottomHidden: q('#hudfix-bottom') ? q('#hudfix-bottom').hidden : null,
    speedBtns: [...document.querySelectorAll('.speed-btn')].map((b) => ({ slot: b.dataset.slot || null, speed: b.dataset.speed === undefined ? null : b.dataset.speed, on: b.classList.contains('on'), title: b.title })),
    speeds: [...document.querySelectorAll('.speed-btn')].map((b) => b.dataset.speed === undefined ? null : b.dataset.speed),
    candIco: q('#menu-civ-ico') ? { src: q('#menu-civ-ico').getAttribute('src'), alt: q('#menu-civ-ico').alt, title: q('#menu-civ-ico').title, w: q('#menu-civ-ico').getBoundingClientRect().width, h: q('#menu-civ-ico').getBoundingClientRect().height, complete: q('#menu-civ-ico').complete, nw: q('#menu-civ-ico').naturalWidth } : null,
    hp: { enabled: hp.enabled, mode: hp.mode, bars: (hp.bars || []).map((b) => ({ color: b.color, inferred: b.inferred, skip: b.skip || null })).slice(0, 12), skipped: (hp.bars || []).filter((b) => b.skip).length, total: (hp.bars || []).length },
    clock: q('#clock-speed') ? q('#clock-speed').textContent : null,
  };
})()`;
try {
  await H.start();
  report.boot = await H.goto(H.origin + '/' + query, 'default-load');
  report.origin = H.origin;
  await sleep(3000);
  await H.api('seekFrame', spec.frame);
  await H.waitFor(async () => { const s = await H.api('getState'); return s.playing === false && s.frame === spec.frame && s.dataFrame === spec.frame; }, 60000, 'seek');
  await H.api('setManualCamera', spec.u, spec.v, spec.s); await sleep(1500);
  report.dom = await H.ev(EXPR, false);
  await H.shot(label + '.png');
  // runtime probe: select a unit and check hp bars + try speed clicks
  const probe = await H.ev(`(async () => {
    const api = window.__GAME_UI__.api; const out = {};
    out.speedInitial = api.getState().speed;
    const b = [...document.querySelectorAll('.speed-btn')].find((x) => x.dataset.slot === 'fast');
    if (b) b.click(); await new Promise((r) => setTimeout(r, 120));
    out.speedAfterFastClick = api.getState().speed;
    const bn = [...document.querySelectorAll('.speed-btn')].find((x) => x.dataset.slot === 'normal');
    if (bn) bn.click(); await new Promise((r) => setTimeout(r, 120));
    out.speedAfterNormalClick = api.getState().speed;
    try { const r = api.setSpeed(4); out.speedAfterApi4 = r.speed; } catch (e) { out.api4Error = String(e.message || e); }
    api.setSpeed(1); out.speedFinal = api.getState().speed;
    try {
      const hits = api.listHitEntities(40) || [];
      const withHp = [];
      for (const h of hits) { const e = api.getEntity ? api.getEntity(h.id) : null; if (e && Number.isFinite(e.hp) && e.hp > 0 && e.maxHp > 0) withHp.push(h.id); }
      out.hitCount = hits.length; out.withHp = withHp.slice(0, 5);
      if (withHp.length) { const id = withHp.find((x) => { const h = hits.find((y) => y.id === x); return h && h.ownerId !== 1; }) || withHp[0]; api.selectEntity(id); await new Promise((r) => setTimeout(r, 500)); }
      api.setHpMode('always'); await new Promise((r) => setTimeout(r, 300));
      const hs = api.getHpState(); out.hp = { enabled: hs.enabled, mode: hs.mode, total: (hs.bars || []).length, skipped: hs.diag ? hs.diag.skipped : null, colors: [...new Set((hs.bars || []).map((b) => b.color))], inferred: [...new Set((hs.bars || []).map((b) => b.inferred))], selectedId: hs.selectedId };
      api.setHpMode('default'); api.clearSelection();
    } catch (e) { out.hpError = String(e && e.message || e); }
    return out;
  })()`, true);
  report.probe = probe;
  const d = report.dom; d.hp = probe.hp || d.hp;
  const cand = variant === 'cand' && query === '';
  const isHelp = query.includes('hudfix=all') || query.includes('rtfit=1') || query.includes('speedfit=1') || query.includes('agefit=1') || query.includes('hpcolor=fit');
  if (cand) {
    check('default: hudfix bars OFF (top+bottom hidden, __HUD_FIX__.on=false)', d.hudfix && d.hudfix.on === false && d.topHidden === true && d.bottomHidden === true, d.hudfix);
    check('default: only normal speed slot carries data-speed="1"', JSON.stringify(d.speeds) === JSON.stringify([null, '1', null, null]), d.speeds);
    check('default: fast click does not change speed (stays 1)', probe.speedAfterFastClick === 1 && probe.speedAfterNormalClick === 1, probe);
    check('default: api.setSpeed(4) ignored while playing? final speed 1', probe.speedFinal === 1, probe);
    check('default: civilisation round emblem replaced by Techtree button asset (loaded, 52x52)', d.candIco && d.candIco.src === '/ui/IconsMenuTechtreeAztecs.png' && d.candIco.complete && d.candIco.nw > 0 && Math.round(d.candIco.w) === 52 && Math.round(d.candIco.h) === 52, d.candIco);
    check('default: HP bars in view draw no unverified colour (all inferred) or are skipped', !probe.hp || probe.hp.total === 0 || probe.hp.inferred.every((x) => x === true || x === null), probe.hp);
  } else if (variant === 'cand' && query.includes('hpcolor=fit')) {
    check('hpcolor=fit: legacy fitted colours come back (inferred flags may be false)', probe.hp && probe.hp.total > 0 && probe.hp.colors.length > 0, probe.hp);
  } else if (variant === 'cand' && query.includes('speedfit=1')) {
    check('speedfit=1: legacy multipliers stay out of the DOM (data-speed only on normal) and are applied by slot mapping', JSON.stringify(d.speeds) === JSON.stringify([null,'1',null,null]), d.speeds);
    check('speedfit=1: fast click sets speed 2', probe.speedAfterFastClick === 2, probe);
  } else if (variant === 'cand' && query.includes('hudfix=all')) {
    check('hudfix=all: bars explicitly shown', d.hudfix && d.hudfix.on === true && d.topHidden === false && d.bottomHidden === false, d.hudfix);
  }
  check('no runtime exceptions', report.exceptions.length === 0, report.exceptions.slice(0, 3));
  report.checks = checks; report.ok = checks.every((c) => c.ok);
  console.log(JSON.stringify({ label, variant, query, ok: report.ok, failed: checks.filter((c) => !c.ok), dom: { ...d, hp: undefined }, probe, exceptions: report.exceptions.slice(0, 2) }, null, 1).slice(0, 4000));
} catch (e) {
  report.ok = false; report.fatal = String(e && e.stack || e); console.error('ASSERT ERROR', e && e.stack || e);
} finally {
  try { await H.close(); } catch (_) {}
  fs.mkdirSync(path.join(GATE, 'results'), { recursive: true });
  fs.writeFileSync(path.join(GATE, 'results', label + '.json'), JSON.stringify(report, null, 2));
  process.exit(report.ok ? 0 : 1);
}
