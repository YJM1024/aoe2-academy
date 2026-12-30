#!/bin/sh
# W3-HUD-FIX-R11 standalone opt-in HUD patch for game-ui d5d68549 (public/{app.js,app.css,index.html}).
# Usage: apply_hudfix_r11.sh [game-ui-dir]            apply
#        apply_hudfix_r11.sh [game-ui-dir] --rollback reverse
# Default game-ui-dir is the repo's playback/game-ui. PATCH is beside this script (../patch/hudfix-r11.patch).
# Safety: only applies when app.js is d5d68549; does not start servers or touch live 54420. Restart your own server after apply/rollback.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
TARGET=${1:-"$HERE/../../../public/.."}
PATCH_FILE="$HERE/../patch/hudfix-r11.patch"
EXPECT_APP=d5d68549ca59580c19d974b9986a59fb3c87234bb69a9edf014422e2ea9c4783
EXPECT_CSS=43e0fcdb7b8b5322a427bbb9d7098ba98f059378bc6e28b5462793bccef31521
EXPECT_HTML=569febf67a6c4c8b1a8143788e15dffbb537a2dc5ee73c06345585020a5f129e
sha() { shasum -a 256 "$1" | awk '{print $1}'; }
[ -f "$PATCH_FILE" ] || { echo "missing patch $PATCH_FILE" >&2; exit 2; }
if [ "${2:-}" = "--rollback" ]; then
  patch -R -p1 -d "$TARGET" < "$PATCH_FILE"
  [ "$(sha "$TARGET/public/app.js")" = "$EXPECT_APP" ] && [ "$(sha "$TARGET/public/app.css")" = "$EXPECT_CSS" ] && [ "$(sha "$TARGET/public/index.html")" = "$EXPECT_HTML" ] || { echo "rollback hash mismatch" >&2; exit 1; }
  echo "ROLLBACK OK: d5 hashes restored"
  exit 0
fi
[ "$(sha "$TARGET/public/app.js")" = "$EXPECT_APP" ] || { echo "refusing: $TARGET/public/app.js is not d5d68549" >&2; exit 1; }
[ "$(sha "$TARGET/public/app.css")" = "$EXPECT_CSS" ] || { echo "refusing: app.css not pristine d5" >&2; exit 1; }
[ "$(sha "$TARGET/public/index.html")" = "$EXPECT_HTML" ] || { echo "refusing: index.html not pristine d5" >&2; exit 1; }
patch -p1 -d "$TARGET" < "$PATCH_FILE"
echo "APPLIED OK. Opt in via ?hudfix=all (or bottom,top,score); default unchanged. Restart your game-ui server."
