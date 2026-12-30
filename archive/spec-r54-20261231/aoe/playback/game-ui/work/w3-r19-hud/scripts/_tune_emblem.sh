#!/bin/bash
cd /Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/w3-r19-hud
for spec in "$@"; do
  name="${spec%%=*}"; val="${spec#*=}"
  /Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python3 - "$val" <<'PY'
import re,sys
p='copy/public/app.css'; s=open(p).read()
s2=re.sub(r'html\.r19-rt \.rt-row \.rt-civ \{[^}]*\}', 'html.r19-rt .rt-row .rt-civ { '+sys.argv[1]+' }', s, count=1)
assert s2!=s; open(p,'w').write(s2)
PY
  env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY -u all_proxy -u ALL_PROXY W3FIX_ORIGIN=http://127.0.0.1:54519 node scripts/capture_ui.mjs "$name" "" "shots/$name" hd-01 >/dev/null 2>&1
  /Users/yangjunmin/dsh-workspaces/aoe/.venv-mac/bin/python3 - "$name" "$val" <<'PY'
import numpy as np,sys
from PIL import Image
ref=np.asarray(Image.open('/Users/yangjunmin/dsh-workspaces/aoe/playback/reference/game/01-opening-hud-world072s.png').convert('RGB'),dtype=np.float32)
im=np.asarray(Image.open(f'shots/{sys.argv[1]}/{sys.argv[1]}-hd-01.png').convert('RGB'),dtype=np.float32)
print(sys.argv[1],'|',sys.argv[2],'| emblem box MAE %.2f | wider 279..307 MAE %.2f'%(np.abs(ref[931:949,289:306]-im[931:949,289:306]).mean(), np.abs(ref[930:950,279:307]-im[930:950,279:307]).mean()))
PY
done
