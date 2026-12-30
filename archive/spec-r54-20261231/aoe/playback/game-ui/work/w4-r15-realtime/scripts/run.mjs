// Launch one isolated Chrome run for the W4-R15 audio probes.
// Usage: node scripts/run.mjs --label clock-baseline --page clock --mode headless|headed|open --timeout 20000 [--open-args ...]
// Extra Chrome flags after `--`.
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WORK = path.resolve(HERE, '..');
const EVIDENCE = path.join(WORK, 'evidence');
const LOGS = path.join(WORK, 'logs');
const PROFILES = path.join(WORK, 'profiles');
for (const d of [EVIDENCE, LOGS, PROFILES]) fs.mkdirSync(d, { recursive: true });

const argv = process.argv.slice(2);
const sep = argv.indexOf('--');
const extra = sep >= 0 ? argv.slice(sep + 1) : [];
const opt = {};
for (let i = 0; i < (sep >= 0 ? sep : argv.length); i++) {
  const a = argv[i];
  if (!a.startsWith('--')) continue;
  if (a.includes('=')) { const j = a.indexOf('='); opt[a.slice(2, j)] = a.slice(j + 1); continue; }
  const k = a.slice(2); const v = (i + 1 < (sep >= 0 ? sep : argv.length) && !argv[i + 1].startsWith('--')) ? argv[++i] : 'true'; opt[k] = v;
}
const label = opt.label || 'run';
const page = opt.page || 'clock';
const mode = opt.mode || 'headless';
const timeout = Number(opt.timeout || 25000);
const port = Number(opt.port || 8787);
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const profile = path.join(PROFILES, label);
fs.rmSync(profile, { recursive: true, force: true });
const resultPath = path.join(EVIDENCE, label + '.json');
fs.rmSync(resultPath, { force: true });

const qs = new URLSearchParams({ label });
for (const k of ['media', 'bgm', 'windowMs', 'gain', 'sink', 'sinkLabel']) if (opt[k] !== undefined) qs.set(k, opt[k]);
const url = `http://127.0.0.1:${port}/probe/${page}.html?${qs}`;
const base = [
  `--user-data-dir=${profile}`,
  '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-component-update',
  '--autoplay-policy=no-user-gesture-required',
  '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows',
  ...extra,
];
let args;
if (mode === 'headless') args = ['--headless=new', ...base, url];
else if (mode === 'headed') args = [...base, '--window-size=900,700', `--app=${url}`];
else if (mode === 'open') args = null;
else throw new Error('mode ' + mode);

const logPath = path.join(LOGS, label + '.chrome.log');
const logFd = fs.openSync(logPath, 'w');
const t0 = Date.now();
let child = null;
if (mode === 'open') {
  child = spawn('open', ['-na', 'Google Chrome', '--args', ...base, url], { stdio: ['ignore', logFd, logFd] });
} else {
  child = spawn(CHROME, args, { stdio: ['ignore', logFd, logFd], detached: true });
}
const runInfo = { label, page, mode, extra, url, args, startedAt: new Date().toISOString(), chromeVersion: 'Google Chrome 159.0.8154.108' };

function waitForFile(p, ms) {
  return new Promise((resolve) => {
    const start = Date.now();
    const iv = setInterval(() => {
      if (fs.existsSync(p)) { clearInterval(iv); resolve(true); }
      else if (Date.now() - start > ms) { clearInterval(iv); resolve(false); }
    }, 150);
  });
}

const ok = await waitForFile(resultPath, timeout);
const waitedMs = Date.now() - t0;
runInfo.waitedMs = waitedMs;
runInfo.resultReceived = ok;
runInfo.endedAt = new Date().toISOString();
// Kill only the Chrome instance(s) tied to this run's throwaway profile.
spawnSync('pkill', ['-f', `--user-data-dir=${profile}`], { stdio: 'ignore' });
await new Promise((r) => setTimeout(r, 700));
try { if (child && child.pid && mode !== 'open') process.kill(-child.pid, 'SIGKILL'); } catch (e) {}
fs.closeSync(logFd);
fs.writeFileSync(path.join(EVIDENCE, label + '.run.json'), JSON.stringify(runInfo, null, 1) + '\n');
process.stdout.write(JSON.stringify({ label, ok, waitedMs, resultPath }) + '\n');
process.exit(ok ? 0 : 2);
