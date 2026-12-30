# R45 private server adaptation (from production server.mjs)

- Source: `playback/game-ui/server.mjs` sha256 a3062f4e0c98d88ce8d9720f06d82abe373c5a8e1c09b1538a171c6830b2f81f
- Copy: `work/r45/stats/private-server-r45-stats.mjs` sha256 3a2026a3321f6b799fb7de8eee769420177fbc6add8c3528db6385be5b20f380
- Changes (only three constants + header comment; verified by `diff`):
  - HERE stays `work/r45/stats`; ROOT = HERE/../../../../.. ; PUBLIC = HERE/snapshot ; DATA = ROOT/playback/game-ui/data
- Every static route whitelist entry (including colorcompose.js, colorlight.js, audio-*.js, /ui-player/, /audio/, /mainmenu/) is identical to production; a diff against production shows only the 4 comment lines and 3 path lines above.
- `server/scene-reader.mjs` byte-identical to `playback/game-ui/server/scene-reader.mjs` (993135b7a42c837266ed9b17cb0c25346436a87ad1ec32f60ce170faa7804a5d).
