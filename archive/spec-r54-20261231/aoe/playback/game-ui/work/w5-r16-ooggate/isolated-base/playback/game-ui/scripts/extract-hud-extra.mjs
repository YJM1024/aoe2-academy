// Extract HUD extras that derive/view.bin does not forward, from the existing final-state dump of the same capture:
//   - team assignment + game speed from gameOptions (raw resolvedTeamId / gameSpeed / turboEnabled);
//   - the final-frame (9486) victoryPointMap statistics used by the military/economy/technology/society tabs;
//   - age-up world times from hud-players.json (first frame whose p.age reaches 1/2/3).
// Source mapping verified in playback/stats-research/README.md (22/24 columns match the reference 8/8; research % unresolved).
// Reads (read-only): replay-format/semantics/evidence/state-last.json (86,966,132 B, SHA-256 in replay-format/semantics/SHA256SUMS)
//                    playback/game-ui/data/hud-players.json (age-up lookup only)
// Writes only: playback/game-ui/data/hud-extra.json
// Run: node scripts/extract-hud-extra.mjs
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const GUI = path.resolve(HERE, '..');
const ROOT = path.resolve(GUI, '..', '..');
const OUT = path.join(GUI, 'data', 'hud-extra.json');
const sha256 = (p) => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const rel = (p) => path.relative(ROOT, p).replace(/\\/g, '/');

const statePath = path.join(ROOT, 'replay-format', 'semantics', 'evidence', 'state-last.json');
const hudPlayersPath = path.join(GUI, 'data', 'hud-players.json');
const st = JSON.parse(fs.readFileSync(statePath, 'utf8'));
const world = st.world, go = st.gameOptions;
if (!world || world.time !== 773272) throw new Error('state-last is not the 9486 final frame (world.time=' + (world && world.time) + ')');
if (!go || !Array.isArray(go.playerInfo)) throw new Error('gameOptions.playerInfo missing');

const playerInfo = go.playerInfo.map((pi) => ({
  name: pi.aiPlayerName || pi.name || '', worldIndex: pi.worldPlayerIndexIncludingGaia ?? null,
  chosenTeamId: pi.chosenTeamId ?? null, resolvedTeamId: pi.resolvedTeamId ?? null,
  team: pi.resolvedTeamId == null ? null : pi.resolvedTeamId - 1,
})).sort((a, b) => (a.worldIndex ?? 999) - (b.worldIndex ?? 999));
const teams = {}; for (const pi of playerInfo) if (pi.worldIndex != null) teams[pi.worldIndex] = pi.team;
if (Object.keys(teams).length !== 8) throw new Error('expected 8 playerInfo entries, got ' + Object.keys(teams).length);

// victoryPointMap indices (currAttributeAmount). Missing entry = 0 per the research report (verified against reference).
const VPM = { kill: 0, razed: 1, maxArmy: 3, maxVillagers: 5, explored: 7, converted: 10, relics: 13, researchCount: 17, survived: 22, relicGold: 27, trade: 28, tributeRecv: 32, castles: 34, wonders: 36, food: 37, wood: 38, stone: 39, gold: 40, lost: 41, buildingsLost: 42, tributeSent: 44 };

const hudPlayers = JSON.parse(fs.readFileSync(hudPlayersPath, 'utf8'));
const fmtHms = (ms) => { const s = Math.floor(ms / 1000); return [Math.floor(s / 3600), Math.floor((s % 3600) / 60), s % 60].map((x) => String(x).padStart(2, '0')).join(':'); };
// M0③ 研究百分比（H1；见 playback/engine-spec/research/research-percent/README.md）
// 6 个非科技树条目：Cartography（DE 自动获得，首帧 state=3）+ 5 个 Trade x% wood 内部标记。
const RESEARCH_EXCLUDED_TECH_IDS = new Set(['19', '1216', '1217', '1264', '1359', '1373']);
// W3 P1 AgeBar: fitted age-up durations (ms) for PLAYER 1 ONLY, from the supplementary-shot red-fill pixel fit
// (W3-WORKERS-IDLE-AGEBAR.md §2.3 / §4.1: 528 full-screen shots, three upgrades, linear fill). NOT a general engine
// constant: it is only written when this match's raw options are gameSpeed=2 && turboEnabled=true, and only for P1.
// startMs is derived as endMs - durationMs, where endMs is the [V] hud-players age transition; fit error ~±0.5 s.
const AGE_UP_FIT = { 1: [25000, 51860], 2: [328800, 52000], 3: [530900, 76240] };
const ageUpFitAllowed = !!go.turboEnabled && go.gameSpeed === 2;
function researchPct(p) {
  const rs = p.researchStates || {};
  let avail = 0;
  for (const [tid, st] of Object.entries(rs)) {
    const t = world.technologies && world.technologies[tid];
    if (!t) continue;
    const state = st && st.state !== undefined ? st.state : 0;   // gostate 省略 state=0
    if ((state === 1 || state === 2 || state === 3) &&
        t.buildObjId > 0 &&
        (t.civPrerequisite === -1 || t.civPrerequisite === p.civId) &&
        !RESEARCH_EXCLUDED_TECH_IDS.has(tid)) avail++;
  }
  const n = Number((p.victoryPointMap || {})['17'] && p.victoryPointMap['17'].currAttributeAmount
    ? p.victoryPointMap['17'].currAttributeAmount : (p.attributes || {}).technology) || 0;
  return avail > 0 ? Math.floor(100 * n / avail) : null;
}
const players = {};
for (let k = 1; k <= 8; k++) {
  const p = world.players[String(k)];
  if (!p || p.id !== k) throw new Error('state-last player ' + k + ' missing');
  const vpm = p.victoryPointMap || {};
  const v = (i) => { const e = vpm[String(i)]; return e ? Math.floor(Number(e.currAttributeAmount) || 0) : 0; };
  const age = [1, 2, 3].map((target) => {
    const idx = hudPlayers.frames.findIndex((x) => ((x.p.find((q) => q.k === k) || {}).age ?? 0) >= target);
    if (idx < 0) return null;
    return { frame: idx, ms: hudPlayers.frames[idx].t, text: fmtHms(hudPlayers.frames[idx].t) };
  });
  // ageUps: [V] completion facts reshaped from age[]; fit fields (startMs/durationMs/fit) only where evidence exists.
  const ageUps = age.map((a, i) => {
    if (!a) return null;
    const u = { from: i, to: i + 1, endFrame: a.frame, endMs: a.ms };
    if (k === 1 && ageUpFitAllowed && AGE_UP_FIT[u.to]) {
      const [fitStartMs, durationMs] = AGE_UP_FIT[u.to];
      u.durationMs = durationMs; u.fitStartMs = fitStartMs; u.startMs = a.ms - durationMs;
      u.fit = 'shots-pixel-fit';
      u.fitSource = 'W3-WORKERS-IDLE-AGEBAR §2.3 supplementary shots 20261218-235100..235459 red-fill linear fit; [C] P1/this replay only';
    }
    return u;
  }).filter(Boolean);
  players[k] = {
    team: teams[k], name: p.name || '',
    age,
    ageUps,
    mil: { kills: v(VPM.kill), lost: v(VPM.lost), razed: v(VPM.razed), buildingsLost: v(VPM.buildingsLost), converted: v(VPM.converted), maxArmy: v(VPM.maxArmy) },
    eco: { food: v(VPM.food), wood: v(VPM.wood), stone: v(VPM.stone), gold: v(VPM.gold), trade: v(VPM.trade), tributeSent: v(VPM.tributeSent), tributeRecv: v(VPM.tributeRecv) },
    tech: { age: age.map((x) => (x ? x.text : null)), explored: v(VPM.explored), researchCount: v(VPM.researchCount), researchPct: researchPct(p) },
    soc: { wonders: v(VPM.wonders), castles: v(VPM.castles), relicsTaken: v(VPM.relics), relicGold: v(VPM.relicGold), maxVillagers: v(VPM.maxVillagers), survived: v(VPM.survived) === 1 },
  };
}

const out = {
  schema: 'hud-extra/2.1',
  capturedFrom: {
    stateLast: { file: rel(statePath), sha256: sha256(statePath), bytes: fs.statSync(statePath).size, worldTime: world.time, gameEnded: !!world.gameEnded, generatedBy: 'gostate frame --capture capture-short/short-extra-fast --index 9486 --state-only --quiet' },
    hudPlayers: { file: rel(hudPlayersPath), sha256: sha256(hudPlayersPath) },
  },
  gameSpeed: go.gameSpeed ?? null, turboEnabled: !!go.turboEnabled, fogOfWarEnabled: !!go.fogOfWarEnabled, difficultyId: go.difficultyId ?? null,
  playerInfo, teams,
  vpmIndex: VPM,
  ageUpFit: { fittedPlayers: ageUpFitAllowed ? [1] : [], durationsMs: AGE_UP_FIT, fit: 'shots-pixel-fit', evidence: 'playback/engine-spec/W3-WORKERS-IDLE-AGEBAR.md §2.3/§4.1', uncertaintyMs: 500, note: 'Only P1 of this replay with gameSpeed=2 && turboEnabled=true has start/duration fit; other players carry ageUps completion facts only (no startMs) and must stay static.' },
  players,
  gaps: { researchPct: 'H1 data-verified 8/8, engine instruction-level proof pending (see playback/engine-spec/research/research-percent/README.md)' },
  notes: [
    'Statistics come from state-last.json world.players[k].victoryPointMap[n].currAttributeAmount (final frame 9486); mapping and 22/24 reference matches: playback/stats-research/README.md.',
    'Team = gameOptions.playerInfo[].resolvedTeamId - 1 (raw 2/2/2/2/3/3/3/3 -> shield 1/2); the minus-one mapping is only verified for this match values 2/3.',
    'wonders = VPM[36] is a structural candidate only (all players 0, no positive sample).',
    'researchPct = H1 floor(100 * VPM[17] / (B−6)), B from final researchStates (state 1/2/3, buildObjId>0, civPrerequisite match) minus six non-tech-tree ids; [inferred, data 8/8 verified].',
    'age-up times: first hud-players frame with derived p.age >= 1/2/3; all 24 values equal reference 07.',
    'ageUps (hud-extra/2.1, additive): from/to/endFrame/endMs are [V] facts copied from age[]; startMs/durationMs/fit exist ONLY for P1 when gameSpeed=2 && turboEnabled=true, fitted from supplementary-shot red-bar pixels ([C] this replay only, ±0.5 s). Consumers must ignore entries without startMs.',
  ],
};
fs.writeFileSync(OUT, JSON.stringify(out));
console.log('wrote', OUT, fs.statSync(OUT).size, 'bytes');
console.log('teams', JSON.stringify(teams));
for (let k = 1; k <= 8; k++) { const p = players[k]; console.log('P' + k, JSON.stringify(p.mil), JSON.stringify(p.eco), JSON.stringify(p.tech), JSON.stringify(p.soc)); }
