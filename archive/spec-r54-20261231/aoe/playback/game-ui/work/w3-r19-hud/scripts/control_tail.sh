#!/bin/bash
# W3-R19-HUD: capture pristine-default control frames hd-17,hd-18 under current environment (same-env baseline for 16-18).
set -u
cd "$(dirname "$0")/.."
cp results/pristine/app.js copy/public/app.js; cp results/pristine/app.css copy/public/app.css
restore() { cp results/app.js.r19c copy/public/app.js; cp results/app.css.r19c copy/public/app.css; echo "restored:"; sha256sum copy/public/app.js copy/public/app.css | cut -c1-90; }
trap restore EXIT
env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY -u NO_PROXY -u no_proxy W3FIX_ORIGIN=http://127.0.0.1:54519 node scripts/recapture_tail.mjs "${1:-hd-17,hd-18}" "${2:-pctrl}"
