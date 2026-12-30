import fs from 'node:fs';
const dir = new URL('.', import.meta.url);
const r25 = fs.readFileSync(new URL('./r25_smoke.mjs', dir), 'utf8').split('\n');
const body = fs.readFileSync(new URL('./r28_body.txt', dir), 'utf8');
const head = r25.slice(0, 136).join('\n') + '\n';
const tailIdx = r25.findIndex((l) => l.includes('final tallies'));
const tail = r25.slice(tailIdx - 1).join('\n');
let h = head;
h = h.replace("schema: 'w5-r25-promotion-gate/smoke/1'", "schema: 'w5-r28-hud-gate/smoke/1'");
h = h.replace("variant: 'prod-r26-promoted'", "variant: 'r28-c6-hud-clean-candidate'");
h = h.replace("let server = null, serverLog = '', upPort = 0, transport = null, origin = '';", "let server = null, serverLog = '', upPort = 0, transport = null, transportBase = null, origin = '';");
h = h.replace(/check\('transport serves promoted app\.js identical to snapshot-new\/app\.js \(sha 20d152b9…, R26 minimap fog Path2D cache promotion\)', report\.hashes\['served:\/app\.js'\]\.sha256 === report\.hashes\['snapshot-new\/app\.js'\]\.sha256 && report\.hashes\['snapshot-new\/app\.js'\]\.sha256\.startsWith\('20d152b9'\), report\.hashes\['served:\/app\.js'\]\);/,
  "check('transport serves candidate app.js identical to snapshot-new/app.js (sha e7daf94b…, R28-C6 HUD-CLEAN candidate)', report.hashes['served:/app.js'].sha256 === report.hashes['snapshot-new/app.js'].sha256 && report.hashes['snapshot-new/app.js'].sha256.startsWith('e7daf94b'), report.hashes['served:/app.js']);");
if (!h.includes('e7daf94b')) throw new Error('hash message substitution failed');
const dig = `
  // ---- canvas region digests (page-side, deterministic FNV over RGBA) ----
  const _digestJs = (sel, x, y, w, h) => \`(() => { const cv = document.querySelector(\${JSON.stringify(sel)}); if (!cv) return { digest: null, nonEmptyPx: 0, error: 'no canvas ' + \${JSON.stringify(sel)} }; const ctx = cv.getContext('2d'); const X = Math.max(0, Math.min(cv.width - 1, \${x})), Y = Math.max(0, Math.min(cv.height - 1, \${y})); const W = Math.min(cv.width - X, \${w}), H = Math.min(cv.height - Y, \${h}); let d; try { d = ctx.getImageData(X, Y, W, H).data; } catch (e) { return { digest: null, nonEmptyPx: 0, error: String(e) }; } let h1 = 0x811c9dc5, h2 = 0x01000193, ne = 0; for (let i = 0; i < d.length; i += 4) { const a = d[i + 3]; if (a !== 0) ne++; const v = (d[i] + d[i + 1] * 3 + d[i + 2] * 7 + a * 11) | 0; h1 = Math.imul(h1 ^ v, 16777619) >>> 0; h2 = Math.imul(h2 ^ (v + i), 16777619) >>> 0; } return { digest: ('00000000' + h1.toString(16)).slice(-8) + ('00000000' + h2.toString(16)).slice(-8), nonEmptyPx: ne, w: W, h: H, canvas: cv.id, cw: cv.width, ch: cv.height, ox: X, oy: Y }; })()\`;
  const RT_DIGEST_JS = _digestJs('#hudtext', 258, 873, 684, 206);
  const RIGHT_DIGEST_JS = _digestJs('#hudtext', 1560, 680, 370, 230);
  const SEL_DIGEST_JS = _digestJs('#hudtext', 265, 905, 680, 172);
  const STATS_DIGEST_JS = _digestJs('#statscanvas', 0, 0, 1920, 1080);
`;
// r28-hud-gate: avoid Chrome throttling rAF in the long run (observed late-phase rAF starvation: renderPending stuck true, draw() never ran).
h = h.replace("'--headless=new', '--no-proxy-server',", "'--headless=new', '--no-proxy-server', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', '--disable-background-timer-throttling',");
h = h.replace("await cdp('Page.navigate', { url });\n    await waitFor", "await cdp('Page.navigate', { url });\n    try { await cdp('Page.bringToFront'); } catch (_) {}\n    await waitFor");
if (!h.includes('disable-renderer-backgrounding')) throw new Error('chrome flags patch failed');
const marker = "  const eff = (r) => r && r.dtMs > 0 ? Math.round((r.advanceMs / r.dtMs / r.speed1) * 1000) / 1000 : null;";
// KEYS map extension (s, End, Home) for candidate keyboard tests
const oldKeys = "r: ['KeyR', 82, 15] };";
if (!h.includes(oldKeys)) throw new Error('KEYS anchor missing');
h = h.replace(oldKeys, "r: ['KeyR', 82, 15], s: ['KeyS', 83, 1], End: ['End', 35, 119], Home: ['Home', 36, 115] };");
h = h.replace("const charKey = k === '[' || k === ']' || k === ' ' || k === 'r';", "const charKey = k === '[' || k === ']' || k === ' ' || k === 'r' || k === 's';");

if (!h.includes(marker)) throw new Error('marker not found');
h = h.replace(marker, marker + dig);
let t = tail;
t = t.replace(/r25-smoke\.json/g, 'r28-smoke.json').replace(/r25-smoke-server\.log/g, 'r28-smoke-server.log');
const out = [h, body, t].join('\n');
fs.writeFileSync(new URL('./r28_smoke.mjs', dir), out);
console.log('written', out.length, 'bytes; lines', out.split('\n').length);
