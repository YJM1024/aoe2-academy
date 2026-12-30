# W4-R19 isolated headless acceptance (R18-v2 engine × candidates A/B)

All evidence here was produced with **headless Chrome only** (`--headless=new`, CDP :9347), an
**independent copy** of the R18-v2 candidate server (`r18v2-copy/`), and a tiny static server for
the two R19 pure-data plans (`scripts/serve_plans.mjs`, :54799). The production server (:54420),
the original R18 candidate directory, manifests, metrics and timelines were **not** touched.

See report §8 in `../../../../engine-spec/W4-R19-EVENT-RULES-2026-12-22.md` and the aggregate
`../../data/headless-acceptance.json`.

## Layout

- `r18v2-copy/` — copy of `work/w4-r18-realtime/candidate/` (public/, server.mjs, audio-data/,
  candidate/data symlink → `playback/game-ui/data`). `public/realtime-audio.js` is byte-identical
  to the R18 original (sha256 `3f72d5cdae71c6fed7a10c95362910eda82023f31706bfc5be123addc5335745`).
- `scripts/probe-plans.mjs` — CDP probe (4 acts: R18 default, B present-only, A full-HIRC,
  A full-HIRC `&voices=48`). 8 ms in-page sampling of Analyser RMS/peak + engine state + voice pool.
- `scripts/analyze_acceptance.py` — reads `evidence/probe-plans-*.json`, validates every pooled
  voice against the plan it loaded (eventHex/mediaId/frame/duration), computes multi-voice groups,
  sequence-pair ctx deltas and RMS stats; writes `data/headless-acceptance.json`.
- `scripts/serve_plans.mjs` — CORS static server limited to the two candidate plan files.
- `scripts/cdp-lib.mjs` — copied from the R18 realtime work dir.
- `evidence/` — raw per-act probe output + summary + console/exception capture.
- `logs/` — server logs, Chrome log, pid files of the run that produced the evidence.
- `tmp/chrome-profile-r19/` — throw-away headless Chrome profile (not a deliverable).

## Reproduce

```bash
cd playback/game-ui/work/w4-r19-rules/browser
node scripts/serve_plans.mjs > logs/plans-server.log 2>&1 & echo $! > logs/plans-server.pid
( cd r18v2-copy && exec node candidate/server.mjs --port 54788 > ../logs/r18v2-copy-server.log 2>&1 ) & echo $! > logs/r18v2-copy-server.pid
'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' --headless=new --remote-debugging-port=9347 \
  --user-data-dir="$PWD/tmp/chrome-profile-r19" --no-first-run --no-default-browser-check \
  --disable-background-timer-throttling --disable-backgrounding-occluded-windows --disable-renderer-backgrounding \
  --no-proxy-server --window-size=1440,900 about:blank > logs/chrome-headless.log 2>&1 &
echo $! > logs/chrome-headless.pid
sleep 3
env -u NODE_USE_ENV_PROXY -u HTTP_PROXY -u HTTPS_PROXY -u ALL_PROXY -u http_proxy -u https_proxy -u all_proxy \
  NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost \
  W4R19_CDP_PORT=9347 W4R19_BASE=http://127.0.0.1:54788 W4R19_PLANS=http://127.0.0.1:54799 \
  node scripts/probe-plans.mjs
python3 scripts/analyze_acceptance.py
# cleanup (only the pids started above)
kill "$(cat logs/chrome-headless.pid)" "$(cat logs/r18v2-copy-server.pid)" "$(cat logs/plans-server.pid)"
```

Probe timing: 4 acts × (page ready + 222-WAV decode ≈2 s + seek 900 ms + 8 s play + 0.65 s) ≈ 60 s.

## Result summary (see §8.3–8.5 for tables)

| act | rows processed | kept (scheduled) | throttled | droppedVoiceCap | ended | peak active |
|---|---|---|---|---|---|---|
| R18_default_plan | 521 | 112 | 409 | 0 | 91 | 23 |
| B_present_only | 138 | 133 | 0 | 5 | 113 | 24 |
| A_pure_data (`maxVoices=24`) | 197 | 152 | 0 | 45 | 131 | 24 |
| A_pure_data_voices48 | 197 | 197 | 0 | 0 | 168 | 37 |

All four: `loadState=ready`, engine `errors=[]`, 0 exceptions, 0 console, no AudioContext error.
The only failed requests are the pre-existing `ui-afri/civ/incas.png` 404 and navigation-aborted
images (also present in the R18 default act).

Key caveat: candidate A at the engine's default `maxVoices=24` loses 45/197 rows (22.8 %) to the
voice cap in this 8 s window (drops hit whole events and sequence first steps). The same engine with
`?voices=48` (URL/config override only, no code change) schedules all 197 rows, 0 drops, peak 38.
Candidate B loses 5/138 rows (3.6 %).

Limits: single fixed window frame 8635→~8686 (8 s), one run per arm, no reference waveform, no
subjective/audible comparison, Analyser is post-mix (contains BGM 0.35), no 3D attenuation applied
or tested. Not merged into production; `?audio=1` opt-in unchanged.
