#!/usr/bin/env python3
import re,sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read()
for m in re.finditer(rb'[\x20-\x7e]{5,}', d):
    s=m.group(0)
    if re.search(rb'fog|Fog|FOG|visibility|Visibility|colorpreset|class.*color', s):
        print(hex(m.start()), s[:160].decode('latin1'))
