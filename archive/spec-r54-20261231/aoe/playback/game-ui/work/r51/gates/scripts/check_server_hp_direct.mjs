// Direct (no transport) check that the current public server.mjs serves /hp-window-drops.json = 200 and that the served bytes equal public/hp-window-drops.json.
import path from 'node:path'; import crypto from 'node:crypto';
import { spawn } from 'node:child_process';
const GUI = '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const srv = spawn(process.execPath, ['--max-old-space-size=320', path.join(GUI, 'server.mjs'), '--port', '0'], { cwd: GUI, stdio: ['ignore', 'pipe', 'pipe'] });
let log = '', port = 0;
srv.stdout.on('data', (d) => { log += d; const m = /http:\/\/127\.0\.0\.1:(\d+)\//.exec(log); if (m && !port) port = +m[1]; });
srv.stderr.on('data', (d) => { log += d; });
for (let i = 0; i < 100 && !port; i++) await sleep(100);
const out = { port, sha256_file: crypto.createHash('sha256').update(await import('node:fs').then((fs) => fs.readFileSync(path.join(GUI, 'public/hp-window-drops.json')))).digest('hex') };
for (const p of ['/hp-window-drops.json', '/app.js', '/index.html']) {
  const r = await fetch('http://127.0.0.1:' + port + p); const b = Buffer.from(await r.arrayBuffer());
  out[p] = { status: r.status, bytes: b.length, sha256: crypto.createHash('sha256').update(b).digest('hex') };
}
console.log(JSON.stringify(out, null, 1));
srv.kill('SIGKILL');
process.exit(0);
