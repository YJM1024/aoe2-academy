# R49 gates partial notes (in progress)

- Default under test: public/app.js sha256 0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e, 424551 B.
- Snapshots: tmp/snap-cand = copy of public (cp -Rc) with app.js 0710984e; tmp/snap = same; snapshot-cand = same (for run29).
- tmp/snap-public = public css/index/ui-fonts + app.js from r48/speed-merge/backup/app.c377afee.pre-r48.js (c377afee, 419757 B) = previous default baseline.
- Scripts copied from work/r48/speed-merge/scripts (C2, already adapted for new default); C1 from work/r44/run29/scripts/run29_mac.mjs (verbatim); C3 from work/r44/c3/scripts (probe-r29.mjs verbatim, run-r29.mjs with R49_LOCK_HELD bypass).
- run-r29.mjs patched: acquireLock() returns no-op when R49_LOCK_HELD=1 (wrapper holds work/r49/.chrome-lock); LOCK path still work/r44/.chrome-lock when not held.
- r44_order_control.mjs patched: LOCKDIR work/r49/.chrome-lock; R49_LOCK_HELD bypass; env R44_C3_TAG=0710984e, R44_ORDER_VERSION=0710984e.
- Wrapper: scripts/run_r49_gates.sh (lock holder of work/r49/.chrome-lock, 4 s retry up to 30 min, stale-owner clearing only when recorded pid dead, MIN_FREE 200).
