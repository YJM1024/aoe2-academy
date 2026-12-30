# Terrain HD trial — rejected (2026-12-21)

Question: can the current 512px terrain thumbnails (`data/terrain/<pict>.png`) simply be swapped for native-resolution 2x sources, with a 96px source window stretched over each 96×48 tile, alpha 1.0 and no seam stroke?

Method: copied 8 native `g_*.png` sources (2048²/1024²) to `data/terrain/hd/`, added opt-in `?terr=hd` in app.js, rendered all 20 reference cameras via `ref-camera-probe.mjs`. Scores in `terrain-hd-baseline.json` (18 refs only means below). The HF source copies were removed and app.js reverted to the pre-trial backup (`/tmp/app.before-terr.js`, equivalent to current tree) after the result; no default behavior changed.

Result (world ROI, official luma SSIM; n=18):
- baseline (legacy terrain, 512px thumbnails, alpha .93, seam stroke): mean world **0.452535**, full **0.444598**.
- HD trial: mean world **0.418981**, full **0.420193** — worse by ~0.0336 world.
- by camera world: early 0.474361 (baseline 0.522501), mid 0.372668 (baseline 0.395583), late(ref18) 0.392747 (baseline 0.405365).

Conclusion: just increasing texture resolution and removing the seam stroke does not improve pixel similarity under this mapping. The native terrain sampler is not "a 96px random crop per tile stretched to 96×48"; current per-tile pseudo-random offsets, alpha .93 and stroke remain. A real fix needs the native terrain mapping/blending/lighting (see handoff/gap-notes/render-world.md and W1 tasks). Trial is a dead end, not a deliverable.

Note: `w1-baseline.json` was generated before frames 19/20 were filled in the camera JSON; its 18 rows are the valid baseline (refs 19/20 are pause/stats, not world views). The trial JSON contains extra rows 19/20 which must be excluded from any comparison (their world is the stats menu).
