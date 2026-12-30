#!/usr/bin/env python3
"""R51 E6: parse logs/e6-verify-hashes.log (node scripts/verify-hashes.mjs) into results/e6-verdict.json."""
import json, os, re, hashlib

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUI = os.path.abspath(os.path.join(W, '..', '..', '..'))  # playback/game-ui
LOG = os.path.join(W, 'logs', 'e6-verify-hashes.log')

def h(p):
    b = open(p, 'rb').read()
    return {'sha256': hashlib.sha256(b).hexdigest(), 'bytes': len(b)}

def main():
    text = open(LOG).read()
    m1 = re.search(r'evidence/SHA256SUMS: entries (\d+), bad (\d+), missing (\d+)', text)
    m2 = re.search(r'deliverables-sha256\.txt: checked total (\d+), bad total (\d+), missing total (\d+)', text)
    m3 = re.search(r'coverage: files=(\d+); evidence listed=(\d+); deliverables listed=(\d+); uncovered\(non-work\)=(\d+)', text)
    ok_line = 'OK: all hashes match and all deliverables/evidence are covered' in text
    def g(m, i):
        return int(m.group(i)) if m else None
    res = {
        'leaf': 'E6',
        'target': {'app_js_sha256': h(os.path.join(GUI, 'public/app.js'))['sha256'], 'app_js_bytes': h(os.path.join(GUI, 'public/app.js'))['bytes']},
        'command': 'cd playback/game-ui && node scripts/verify-hashes.mjs',
        'log': 'game-ui/work/r51/tour/logs/e6-verify-hashes.log',
        'threshold': '两套清单全部哈希一致（bad0/missing0），且uncovered(non-work)=0',
        'evidence': {'entries': g(m1, 1), 'bad': g(m1, 2), 'missing': g(m1, 3)},
        'deliverables': {'checked': g(m2, 1), 'bad': g(m2, 2), 'missing': g(m2, 3)},
        'coverage': {'files': g(m3, 1), 'evidenceListed': g(m3, 2), 'deliverablesListed': g(m3, 3), 'uncoveredNonWork': g(m3, 4)},
        'totalChecks': (g(m2, 1) or 0) + (g(m1, 1) or 0),
        'exit_ok_line': ok_line,
        'manifestHashes': {f: h(os.path.join(GUI, 'evidence', f)) for f in ('SHA256SUMS', 'deliverables-sha256.txt')},
    }
    passed = bool(ok_line and res['evidence']['bad'] == 0 and res['evidence']['missing'] == 0 and res['deliverables']['bad'] == 0 and res['deliverables']['missing'] == 0 and res['coverage']['uncoveredNonWork'] == 0)
    res['state'] = 'PASS' if passed else 'FAIL'
    res['ratio'] = 1.0 if passed else 0.0
    res['ratio_rule'] = '达线（evidence 全部一致 + deliverables 全部一致，0 mismatch / 0 missing / 0 uncovered）→ PASS 0.5；否则 FAIL 0'
    res['score_raw'] = 0.5 * res['ratio']
    res['boundary'] = '清单与当前字节一致，不证明视觉/音频保真通过；本轮只读复核，未改 evidence 清单。'
    json.dump(res, open(os.path.join(W, 'results', 'e6-verdict.json'), 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
