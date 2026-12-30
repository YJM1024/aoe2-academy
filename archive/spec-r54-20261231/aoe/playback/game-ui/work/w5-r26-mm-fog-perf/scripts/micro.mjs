#!/usr/bin/env node
// Microbenchmark: cost of building/filling the minimap fog mask in different ways.
// Launches a private headless Chrome (ephemeral profile) and evaluates a benchmark expression.
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const TMP = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'tmp', 'micro'); fs.mkdirSync(TMP, { recursive: true });
const prof = path.join(TMP, 'prof-' + Date.now()); fs.mkdirSync(prof, { recursive: true });
const args = ['--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check', '--mute-audio', '--remote-debugging-port=0', `--user-data-dir=${prof}`, '--window-size=1920,1080', 'about:blank'];
const env = { ...process.env }; for (const k of Object.keys(env)) if (/proxy/i.test(k)) delete env[k];
const chrome = spawn(CHROME, args, { stdio: ['ignore', 'ignore', 'ignore'], env });
const devFile = path.join(prof, 'DevToolsActivePort');
let dev = null; for (let i = 0; i < 100 && !dev; i++) { await sleep(200); if (fs.existsSync(devFile)) { const l = fs.readFileSync(devFile, 'utf8').trim().split(/\r?\n/); if (l.length >= 2) dev = { port: +l[0], path: l[1] }; } }
if (!dev) { chrome.kill(); throw new Error('no devtools'); }
const ws = new WebSocket(`ws://127.0.0.1:${dev.port}${dev.path}`);
await new Promise((res, rej) => { ws.addEventListener('open', res, { once: true }); ws.addEventListener('error', rej, { once: true }); });
let nid = 0; const pending = new Map();
ws.addEventListener('message', (ev) => { const m = JSON.parse(typeof ev.data === 'string' ? ev.data : Buffer.from(ev.data).toString()); if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } });
const cdp = (method, params = {}, sessionId) => new Promise((res, rej) => { const id = ++nid; pending.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) })); });
const { targetId } = await cdp('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await cdp('Target.attachToTarget', { targetId, flatten: true });
await cdp('Runtime.enable', {}, sessionId);
const src = fs.readFileSync(process.argv[2], 'utf8');
const r = await cdp('Runtime.evaluate', { expression: src, returnByValue: true, awaitPromise: true }, sessionId);
if (r.exceptionDetails) console.error('EXC', JSON.stringify(r.exceptionDetails).slice(0, 800));
console.log(typeof r.result?.value === 'string' ? r.result.value : JSON.stringify(r.result?.value, null, 1));
try { await Promise.race([cdp('Browser.close'), sleep(1500)]); } catch (_) {}
ws.close(); try { chrome.kill(); } catch (_) {}
process.exit(0);
