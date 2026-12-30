#!/usr/bin/env python3
"""R45 static extraction of STUIF_KIND keys from snapshot/app.js (same extraction as w3-r27 / r29)."""
import hashlib, json, re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
GUI = ROOT / 'playback/game-ui'
WORK = GUI / 'work/r51/visual'
SRC = WORK / 'snapshot/app.js'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def block(p):
    s = p.read_text(encoding='utf-8')
    i = s.index('const STUIF_KIND = {')
    j = s.index('\n};', i) + 3
    return s[i:j]

def main():
    src = SRC.read_text(encoding='utf-8')
    b = block(SRC)
    nb = re.sub(r'/\*.*?\*/', '', b, flags=re.S)
    nb = re.sub(r'//[^\n]*', '', nb)
    body = nb[nb.index('{') + 1: nb.rindex('}')]
    # top-level keys only: walk braces, collect key: { at depth 1
    keys = []; depth = 0; i = 0
    while i < len(body):
        c = body[i]
        if c == '{': depth += 1
        elif c == '}': depth -= 1
        elif depth == 0:
            m = re.match(r'\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*:\s*\{', body[i:])
            if m and (i == 0 or body[i - 1] in ', \n\t'):
                keys.append(m.group(1)); i += m.end() - 1
                # skip balanced braces of this value
                d = 0
                while i < len(body):
                    if body[i] == '{': d += 1
                    elif body[i] == '}':
                        d -= 1
                        if d == 0: i += 1; break
                    i += 1
                continue
        i += 1
    offkeys = [k for k in keys if re.search(r'^\s*' + re.escape(k) + r'\s*:\s*\{[^}]*off\s*:\s*true', b, flags=re.M)]
    rb = block(GUI / 'work/r29/stats/snapshot/app.js')
    r27p = GUI / 'work/w3-r27-stats-fresh/snapshot-promoted/app.js'
    r27b = block(r27p) if r27p.exists() else None
    st_calls = len(re.findall(r'\bstText\(', src))
    st_kinded = len(re.findall(r'\bstText\([^\n]*?k:\s*[\'"]', src))
    out = {
        'schema': 'aoe-r45-stuif-kinds/1',
        'generated_at_utc': datetime.now(timezone.utc).isoformat(),
        'source': str(SRC.relative_to(ROOT)) + ' (sha256 ' + sha(SRC) + ')',
        'count': len(keys), 'keys': keys, 'offKeys': offkeys,
        'stuif_kind_block_sha256': hashlib.sha256(b.encode()).hexdigest(),
        'stuif_kind_block_byte_identical_to_r29': b == rb,
        'stuif_kind_block_byte_identical_to_r27': (b == r27b) if r27b is not None else None,
        'r29_keys': re.findall(r'^\s*([A-Za-z_][A-Za-z0-9_]*)\s*:\s*\{', rb, flags=re.M),
        'stText_total_calls': st_calls,
        'stText_kind_labelled_calls': st_kinded,
        'note': ('STUIF_KIND static keys from served app.js snapshot (R45 capture snapshot, byte-identical to public at start). '
                 'Extraction identical in shape to work/r29/stats/results/stuif-kinds.json and work/w3-r27-stats-fresh/results-promoted/stuif-kinds.json. '
                 'stText() without k -> stTextUif gets k="_" -> stuifCfg returns {off:true} -> null -> pre-baked bitmap path.'),
    }
    outp = WORK / 'results/stuif-kinds.json'
    outp.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print('count', len(keys), 'offKeys', offkeys, 'same_r29', b == rb, 'same_r27', b == r27b)
    print('r29 only:', sorted(set(out['r29_keys']) - set(keys)), 'r45 only:', sorted(set(keys) - set(out['r29_keys'])))
    print('calls', st_calls, st_kinded)
    print('wrote', outp)

if __name__ == '__main__':
    main()
