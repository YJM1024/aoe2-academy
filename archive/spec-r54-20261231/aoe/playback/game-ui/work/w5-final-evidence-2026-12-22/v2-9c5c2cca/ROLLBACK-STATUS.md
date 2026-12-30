# ROLLBACK STATUS — 9c5c2cca default-fog experiment (historical, not current production)

**This directory is a preserved experiment record, not the current final app evidence.**

- Experiment app: `public/app.js` = `9c5c2cca5d767a61584397068f89647ffb61c344729ae64dfc54fcc9481894be` (236,746 B), default `?fog=live` union, 2026-12-22 05:29–05:49 CST.
- Rollback decision: 2026-12-22 05:49 CST by lead. `public/app.js` restored byte-identically to `8907e56cba944b193fcf3df304deb909850b8a8801c45ba7b0e157726e0907a2` (235,189 B) = `work/w1-visibility/app.before-default-live.js`; live 54420 `/app.js` verified same; `server.mjs` unchanged `8f03040b…`.
- **Reason**: default fog made headless N=5 true JS draw **56.56 ms** (gate ≤16.7 ms → FAIL), 6s draws **65**, rAF p50/p90 **100/116.6 ms**, activePaintRate **91.8%** vs production 8907's 10.58 ms / 72 draws / 83.4/100 ms / 100%. `?fog=off` control on 9c5c2cca returned to 10.46 ms, 71 draws, 83.4/100 ms, 100% and old screenshot `a7107063…` → fog cost ≈ +46.10 ms/draw.
- **Current production final app is `8907e56c…` only.** The current final evidence report is `playback/engine-spec/W5-FINAL-APP-EVIDENCE-2026-12-22.md`: sections 0–6 (8907) are current; Appendix E (9c5c2cca) is retained only as performance regression evidence / opt-in research.
- Raw files in this directory (snapshot 9c5c2cca, shots, perf JSON, smoke, stats, logs) are kept unchanged; `results/summary-final-9c5c2cca.json` carries `status: ROLLED_BACK_EXPERIMENT_ONLY_NOT_CURRENT_PRODUCTION` and a `rollback` note. Do not cite 9c5c2cca as current final production hash.
