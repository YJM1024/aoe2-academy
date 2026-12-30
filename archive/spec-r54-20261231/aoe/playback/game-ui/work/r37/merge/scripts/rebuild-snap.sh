#!/bin/sh
# r37-merge: reproduce snap/ from public/ + three candidate diffs (all based on public app.js 9350b540…).
# Usage: sh scripts/rebuild-snap.sh [DEST]   (run from work/r37/merge; DEST defaults to a fresh tmp/rebuild-<pid> dir)
# Never deletes anything: writes into a new directory, then compares it with the delivered snap/.
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)
GUI=$(cd "$HERE/../../.." && pwd)
PUB="$GUI/public"
NEW=${1:-"$HERE/tmp/rebuild-$$"}
mkdir -p "$NEW"
rsync -a "$PUB/" "$NEW/"
# menus candidate: four files come from its full snapshot copy (based on the same public)
cp "$GUI/work/r36/menus/snap/index.html" "$NEW/index.html"
cp "$GUI/work/r36/menus/snap/mainmenu/options/options.js" "$NEW/mainmenu/options/options.js"
cp "$GUI/work/r36/menus/snap/mainmenu/options/hotkeys-data.js" "$NEW/mainmenu/options/hotkeys-data.js"
# app.js: start from public, apply the three diffs hunk by hunk (patch -p2: a/ = public, b/ = candidate)
cp "$PUB/app.js" "$NEW/app.js"
patch -p2 -s -d "$NEW" < "$GUI/work/r36/menus/diff/app.js.diff"
patch -p2 -s -d "$NEW" < "$GUI/work/r36/world/deliverables/app-world-uv-native.diff"
patch -p2 -s -d "$NEW" < "$GUI/work/r37/world/candidate/layers-default-on.diff"
# patch leaves an .orig backup only when it creates one; deliverable snap keeps public's app.js.orig unchanged.
[ -f "$NEW/app.js.orig" ] && cp "$PUB/app.js.orig" "$NEW/app.js.orig"
# verify
echo "expected app.js sha: 17f48a1e848324e0085e10d371246f469a862bdae11746f93ef02c2b1bceaf0d"
sha256sum "$NEW/app.js"
diff -rq "$HERE/snap" "$NEW" && echo "SNAP_MATCHES_DELIVERED"
