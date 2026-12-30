// R46-HUD-RESIDUAL: build the HUD-F-09-06 candidate copies from public/ (read-only on public).
// Usage: node make-cand.mjs   -> writes cand/speedmap/app.js and cand/speedmap/index.html, then syntax-checks.
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
const here = path.dirname(new URL(import.meta.url).pathname);
const W = path.resolve(here, '..');
const PUB = path.resolve(W, '../../../public');
const OUT = path.join(W, 'cand/speedmap');
fs.mkdirSync(OUT, { recursive: true });
let app = fs.readFileSync(path.join(PUB, 'app.js'), 'utf8');
const anchor = "const SPEEDFIT = new URLSearchParams(location.search).get('speedfit') === '1';";
if (!app.includes(anchor)) throw new Error('anchor SPEEDFIT missing');
const add = [
  "// R46-HUD-RESIDUAL HUD-F-09-06 candidate (default OFF, enable with ?speedmap=1): original ReplayButtons speed multipliers.",
  "// Engine speed-rate switch 0x1032bff5c: index 0->0.5, 1->1.0, 2->4.0, 3->8.0 (16.0 only when FASTREPLAY byte 0x105601de1 != 0; default 0).",
  "// Button writes to index +0x7c: Slow 0x1032fd8f0=0, Normal 0x1032fd8a0=1, Fast 0x1032fde1c=2, Faster 0x1032fe2a0=3. See cand/speed-map.js.",
  "const SPEEDMAP = new URLSearchParams(location.search).get('speedmap') === '1';",
  "const SPEED_SLOT_ENGINE = { slow: 0.5, normal: 1, fast: 4, faster: 8 };",
].join('\n') + '\n';
app = app.replace(anchor, anchor + '\n' + add);
const oldAllow = "function speedAllowed(v) { return SPEEDFIT ? [0.5, 1, 2, 4, 8].includes(v) : v === 1; }";
if (!app.includes(oldAllow)) throw new Error('anchor speedAllowed missing');
app = app.replace(oldAllow, "function speedAllowed(v) { if (SPEEDMAP) return [0.5, 1, 4, 8].includes(v); return SPEEDFIT ? [0.5, 1, 2, 4, 8].includes(v) : v === 1; }");
const oldBtn = "function btnSpeed(b) { return b.dataset.speed !== undefined ? Number(b.dataset.speed) : (SPEEDFIT ? SPEED_SLOT_FIT[b.dataset.slot] : undefined); }";
if (!app.includes(oldBtn)) throw new Error('anchor btnSpeed missing');
app = app.replace(oldBtn, "function btnSpeed(b) { if (SPEEDMAP && b.dataset.slot !== undefined) { const e = SPEED_SLOT_ENGINE[b.dataset.slot]; if (e !== undefined) return e; } return b.dataset.speed !== undefined ? Number(b.dataset.speed) : (SPEEDFIT ? SPEED_SLOT_FIT[b.dataset.slot] : undefined); }");
fs.writeFileSync(path.join(OUT, 'app.js'), app);
let html = fs.readFileSync(path.join(PUB, 'index.html'), 'utf8');
const oldBtnHtml = '<button class="rg-btn speed-btn on" type="button" data-slot="normal" data-speed="1" data-r30face="RecordedGameDefaultSpeed"';
if (!html.includes(oldBtnHtml)) throw new Error('anchor normal button missing');
// With ?speedmap=1 btnSpeed resolves the normal slot to 1 via SPEED_SLOT_ENGINE; keep data-speed=1 harmless (no HTML change needed).
fs.writeFileSync(path.join(OUT, 'index.html'), html);
execFileSync(process.execPath, ['--check', path.join(OUT, 'app.js')]);
console.log('cand/speedmap/app.js + index.html written; node --check OK');
