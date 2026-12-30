# R39b isolation of the residual pixel differences (v2 whole-page cache)

| variant | player draw | shadow draw | 18-frame diff vs base (?r38=1) |
|---|---|---|---|
| v2 | direct `ctx.drawImage(pcv, gx,gy,gw,gh, dx,dy,dw,dh)` | direct from shadow page | 3940 px; hd-18 = 3349 (max 22), hd-01..17 = 591 (max 1) |
| dbg4 | crop copied 1:1 into (gw+1)x(gh+1) staging canvas, then scaled draw | direct from shadow page | 611 px; hd-01..17 = 591 (max 1), hd-18 = 20 (max 1) |
| dbg5 | direct from player page | crop copied 1:1 into gw x gh `ST.r38ShadowC`-style canvas, then multiply draw | 3329 px; only hd-18 = 3329 (max 22), hd-01..17 = 0 |
| dbg3 | padded staging (gw+1)x(gh+1) | gw x gh staging | **0 px all 18**, max 0 |
| dbg2 | exact gw x gh staging | direct | roof diff 41 px (max1) + HP-bar diff (run-order artefact: capture subset order changes hpDamage window state), not a cache effect |

Conclusion: two independent causes.
1. scaled `drawImage` directly from a large page canvas with a source sub-rect resamples differently from base's draw
   from the small per-crop scratch — visible on the hd-18 roof (max 22). Staging the exact crop into a small canvas
   first restores base's resampling (all values then within 1).
2. shadow direct from page gives ±1 pixels across backgrounds (591 px in 18 frames); staging the crop into the same
   gw x gh shadow canvas base uses (then multiply draw from it) removes them (dbg5 hd-01..17 = 0).
With both staged (dbg3), 18/18 frames are byte-identical to base.

Repeatability: repeated base capture diff 0; repeated dbg4/dbg5 captures diff 0 (deterministic).
files: results/capture-dbg4/5-iso3-18.json, shots/dbg3/, shots/dbg4/, shots/dbg5/.
