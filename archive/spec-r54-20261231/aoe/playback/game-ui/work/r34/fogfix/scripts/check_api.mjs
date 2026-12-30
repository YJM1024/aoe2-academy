#!/usr/bin/env node
// r34-fogfix: start a PRIVATE server.mjs (port 0) -> GET /api/visibility for three policies at selected frames,
// decode the 2-bit class grid and emit evidence/api_visibility.json; server is killed afterwards.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const OUT = path.join(GUI, 'work/r34/fogfix/evidence/api_visibility.json');
const frames = [1441, 6316, 7419];
const policies = ['p1', 'union', 'team1'];
const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
let log = ''; srv.stdout.on('data', (d) => { log += d; }); srv.stderr.on('data', (d) => { log += d; });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let res = { schema: 'r34-fogfix/api-visibility/1', frames: {} };
try {
  const t = Date.now(); let port = 0;
  while (Date.now() - t < 20000 && !port) { const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(log); if (m) port = Number(m[1]); else await sleep(150); }
  if (!port) throw new Error('server not up: ' + log.slice(0, 400));
  for (const f of frames) {
    res.frames[f] = {};
    for (const p of policies) {
      const r = await fetch(`http://127.0.0.1:${port}/api/visibility?frame=${f}&policy=${p}`);
      const buf = Buffer.from(await r.arrayBuffer());
      const cls = [0, 0, 0];
      // decode: 2-bit class per tile, row-major, low 2 bits first
      for (let i = 0; i < 14400; i++) cls[(buf[i >> 2] >> ((i & 3) * 2)) & 3]++;
      res.frames[f][p] = { status: r.status, bytes: buf.length, cls, ctype: r.headers.get('content-type') };
      // also confirm first row bits: count tile 0
    }
  }
  res.ok = true;
} catch (e) { res.error = String(e && e.message || e); process.exitCode = 1; }
try { srv.kill('SIGKILL'); } catch (_) {}
fs.writeFileSync(OUT, JSON.stringify(res, null, 1));
console.log(JSON.stringify(res));
