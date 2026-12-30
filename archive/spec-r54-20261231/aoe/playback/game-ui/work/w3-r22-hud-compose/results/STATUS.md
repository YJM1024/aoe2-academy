# W3-R22-HUD-COMPOSE status — PAUSED 2026-12-23 10:03 +08

Per lead relay of user's "先暂停": stopped all new tests/browsers; killed my server on 54522 (pid 18803); proxy pid 29266 already dead; no Chrome/tmp-chrome processes left; no listeners on 54522/54523; temp Chrome profiles removed. Production untouched (hashes in report §1).

Report: playback/engine-spec/W3-R22-HUD-COMPOSE-2026-12-23.md

Done:
- independent offline pixel diffs over R19's captures (results/indep_diff.txt): base vs r19off byte-identical 18/18; r19c vs base 01-14 changed 18,926-18,935 px, all inside HUD mask, outside 0; 15: 25,515 (outside 6,589 = world drift); same-env controls 15-18 reproduced R19 changed-px table exactly.
- independent asset-fit over 18 reference frames (results/button_states_18refs.txt, results/fit_buttons_ref01.txt): 7/8 slots clearly confirm R19 asset mapping; BUT ref 01-08 show {PauseNormal, DefaultSpeedActive} while ref 09-18 show {PauseActive, DefaultSpeedNormal}; r19c paused screenshots = the 09-18 pattern -> bot1/bot3 wrong state for 8/18 refs (MAE 25.10/23.43 vs 16.73/11.61 if in playing state).
- static code audit: toggle/step/setSpeed logic unchanged; 0.5x bottom-row button converted to #btn-play-go and #seekbar hidden in native preset -> 0.5x has no mouse entry anymore (the one material behaviour change); prev/next now Disabled-looking but still step; restart icon PreviousChapterNormal but still restarts.
- isolated headless boot smoke, 7 ?r19 values: all booted 4.62-5.84 s, 0 exceptions, 0 console errors, seekFrame(1425)/seekFrame(0) returned; then my script's JSON.parse bug aborted the DOM snapshot (probe bug fixed in scripts/probe_parts.mjs).

Not done (do not count as passed): DOM-level four-part assertions (__R19__, classes, img.src/naturalWidth), fresh ?r19=none vs pristine recapture, real-input interaction regression, independent SSIM recount, per-part rt fit rerun. See report §6 for resume steps.
