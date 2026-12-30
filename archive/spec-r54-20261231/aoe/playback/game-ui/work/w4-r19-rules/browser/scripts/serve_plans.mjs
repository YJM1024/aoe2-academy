// W4-R19 isolated, read-only CORS static server for candidate A/B plan JSON.
// Serves ONLY the two candidate plan files from w4-r19-rules/candidate/ (never production :54420).
// Needed because R18-v2 engine ?plan= fetches an arbitrary URL from the page (127.0.0.1:54788) and
// the candidate data must stay OUTSIDE the R18 candidate copy (independent, default plan untouched).
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DIR = path.resolve(HERE, '..', '..', 'candidate');
const PORT = Number(process.env.PLAN_PORT || 54799);
const ALLOW = new Set(['audio-plan-v2-pure-data.json', 'audio-plan-v2b-present-only.json']);

const srv = http.createServer((req, res) => {
  const u = new URL(req.url, 'http://127.0.0.1');
  const name = decodeURIComponent(u.pathname.replace(/^\//, ''));
  const headers = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Methods': 'GET, HEAD, OPTIONS',
    'Cache-Control': 'no-store',
  };
  if (req.method === 'OPTIONS') { res.writeHead(204, headers); res.end(); return; }
  if (!ALLOW.has(name)) {
    console.log(new Date().toISOString(), 'DENY', req.method, u.pathname);
    res.writeHead(404, { ...headers, 'Content-Type': 'text/plain' }); res.end('not found\n'); return;
  }
  const f = path.join(DIR, name);
  const b = fs.readFileSync(f);
  console.log(new Date().toISOString(), '200', req.method, u.pathname, b.length);
  res.writeHead(200, { ...headers, 'Content-Type': 'application/json; charset=utf-8', 'Content-Length': String(b.length) });
  if (req.method === 'HEAD') res.end(); else res.end(b);
});
srv.listen(PORT, '127.0.0.1', () => console.log('[serve_plans] listening 127.0.0.1:' + PORT + ' dir=' + DIR));
