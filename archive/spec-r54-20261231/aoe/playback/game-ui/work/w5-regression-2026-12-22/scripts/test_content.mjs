#!/usr/bin/env node
// Content audit after independent acceptance t74: chat placeholders must be resolved, logs/banners must not contain raw placeholders.
// Reads data/{chat,logs,hud-players}.json; writes evidence/placeholder-check.json; exits 1 on any residual.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const read = (n) => JSON.parse(fs.readFileSync(path.join(GUI, 'data', n), 'utf8'));
const chat = read('chat.json'), logs = read('logs.json'), players = read('hud-players.json');
const PH = /<player_id,(\d+),(-?\d+)>/g;
let chatResidual = 0, playerSegments = 0, badSegments = [], rawPlaceholderCount = 0;
const examples = [];
for (const c of chat.entries) {
  const raw = c.rawText || c.text; rawPlaceholderCount += [...raw.matchAll(PH)].length;
  if (/<player_id,/.test(c.text)) chatResidual++;
  for (const s of c.segments || []) {
    if (/<player_id,/.test(s.text)) chatResidual++;
    if (s.kind === 'player') {
      playerSegments++;
      const p = players.frames[c.frame]?.p?.find((x) => x.k === s.playerId);
      if (!p || s.text !== p.n || s.colorId !== p.c) badSegments.push({ frame: c.frame, seg: s, player: p && { n: p.n, c: p.c } });
      if (examples.length < 3) examples.push({ frame: c.frame, playerId: s.playerId, name: s.text, colorId: s.colorId, text: c.text });
    }
  }
  if (/(^|[^A-Za-z_])<player_id_/.test(c.text) || /%[sd]/.test(c.text)) chatResidual++;
}
let logResidual = 0, logTemplateTokenResidual = 0; const bad = [];
for (const e of logs.entries) { if (/<player_id,/.test(e.text)) { logResidual++; bad.push(e.text); } if (/%[sd]/.test(e.text)) logTemplateTokenResidual++; }
let bannerResidual = 0; for (const b of logs.banners) { if (/<player_id,|%[sd]/.test(b.text)) { bannerResidual++; bad.push(b.text); } }
const out = { schema: 'aoe-game-ui-placeholder-check/1', generatedAt: new Date().toISOString(), rule: 'chat <player_id,N,-1> → player display name (P1–P8) at that frame, carried as kind=player segment with colorId; logs/banners must contain neither raw placeholder nor %s/%d tokens', counts: { chatEntries: chat.entries.length, rawPlayerIdPlaceholdersInRawChat: rawPlaceholderCount, chatEntriesWithPlaceholderRaw: chat.placeholderAudit?.entries ?? null, replacedPlayerSegments: playerSegments, chatResidual, logEntries: logs.entries.length, logResidual, logTemplateTokenResidual, bannerEntries: logs.banners.length, bannerResidual, badSegments: badSegments.length }, badSegments, bad, examples, chatAuditFromPrepare: chat.placeholderAudit || null, logPlaceholderResidualFromPrepare: logs.stats?.placeholderResidual ?? null };
out.ok = chatResidual === 0 && logResidual === 0 && logTemplateTokenResidual === 0 && bannerResidual === 0 && badSegments.length === 0 && playerSegments === 21 && rawPlaceholderCount === 21 && chat.entries.length === 115 && logs.entries.length === 3968;
fs.writeFileSync('/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w5-regression-2026-12-22/results/placeholder-check.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify({ ok: out.ok, counts: out.counts, examples }, null, 1));
process.exit(out.ok ? 0 : 1);
