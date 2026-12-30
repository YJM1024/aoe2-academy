#!/usr/bin/env python3
"""R25 stats fresh verification (R24 default): hashes, byte/pixel equality vs R15/R10 old images,
official measure_ssim.py summary, tab4 technology research% probe, tab6 timeline empty state.

Writes results/verify-results.json and results/summary.md.
"""
from __future__ import annotations
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
GUI = ROOT / 'playback/game-ui'
WORK = GUI / 'work/w3-r25-stats-fresh'
RES = WORK / 'results'
SHOTS = WORK / 'shots'
SNAP = WORK / 'snapshot'
OUT = RES / 'verify-results.json'

REFS = {
    1: 'playback/reference/supplement/game/04-final-stats-score.png',
    2: 'playback/reference/supplement/game/05-final-stats-military.png',
    3: 'playback/reference/supplement/game/06-final-stats-economy.png',
    4: 'playback/reference/supplement/game/07-final-stats-technology.png',
    5: 'playback/reference/supplement/game/09-final-stats-timeline.png',
}
TAB_NAME = {1: 'score', 2: 'military', 3: 'economy', 4: 'technology', 5: 'society'}
OLD = {
    1: {
        'r15_stats1': 'work/w3-r15-stats-fresh/shots/fresh-stats1-tab1.png',
        'r14_attempt3': 'playback/game-ui/work/w5-r14-hudnext/shots/run29/run29-stats-score-1920x1080.png',
        'r12_run29': 'playback/game-ui/work/w5-r12-extra/shots/run29/run29-stats-score-1920x1080.png',
        'r10_final': 'playback/game-ui/work/w5-r10-finalregression/shots/final-tab1.png',
    },
    2: {
        'r15_stats1': 'work/w3-r15-stats-fresh/shots/fresh-stats1-tab2.png',
        'r14_attempt3': 'playback/game-ui/work/w5-r14-hudnext/shots/run29/run29-stats-tab2-military-1920x1080.png',
        'r12_run29': 'playback/game-ui/work/w5-r12-extra/shots/run29/run29-stats-tab2-military-1920x1080.png',
        'r10_final': 'playback/game-ui/work/w5-r10-finalregression/shots/final-tab2.png',
    },
    3: {
        'r15_stats1': 'work/w3-r15-stats-fresh/shots/fresh-stats1-tab3.png',
        'r14_attempt3': 'playback/game-ui/work/w5-r14-hudnext/shots/run29/run29-stats-tab3-economy-1920x1080.png',
        'r12_run29': 'playback/game-ui/work/w5-r12-extra/shots/run29/run29-stats-tab3-economy-1920x1080.png',
        'r10_final': 'playback/game-ui/work/w5-r10-finalregression/shots/final-tab3.png',
    },
    4: {
        'r15_stats1': 'work/w3-r15-stats-fresh/shots/fresh-stats1-tab4.png',
        'r14_attempt3': 'playback/game-ui/work/w5-r14-hudnext/shots/run29/run29-stats-tab4-technology-1920x1080.png',
        'r12_run29': 'playback/game-ui/work/w5-r12-extra/shots/run29/run29-stats-tab4-technology-1920x1080.png',
        'r10_final': 'playback/game-ui/work/w5-r10-finalregression/shots/final-tab4.png',
    },
    5: {
        'r15_stats1': 'work/w3-r15-stats-fresh/shots/fresh-stats1-tab5.png',
        'r14_attempt3': 'playback/game-ui/work/w5-r14-hudnext/shots/run29/run29-stats-tab5-society-1920x1080.png',
        'r12_run29': 'playback/game-ui/work/w5-r12-extra/shots/run29/run29-stats-tab5-society-1920x1080.png',
        'r10_final': 'playback/game-ui/work/w5-r10-finalregression/shots/final-tab5.png',
    },
}
R15_RECORDED = {
    1: {'ssim': 0.983562, 'mae_rgb': 1.373506},
    2: {'ssim': 0.983291, 'mae_rgb': 1.383676},
    3: {'ssim': 0.981697, 'mae_rgb': 1.501210},
    4: {'ssim': 0.981826, 'mae_rgb': 1.473084},
    5: {'ssim': 0.983708, 'mae_rgb': 1.349724},
}
R24 = {
    'app.js': 'ccf4f90cfce0b5d1f0200262f719821d60e10cae269668219d314c3bdbcbd273',
    'app.css': 'abc0d7c3d9680fb8d7d9484caa908e23bf6a70bb665265fab29cd4d4146d42ce',
    'index.html': 'a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd',
    'ui-fonts.js': '10f6f4ed3a24eed1c3977e101ae305bb2d841464002f1587bb6a781646f13d2b',
}
R15 = {
    'app.js': 'c6b3250278ccae2afc9d4492c81f04f8142cb67ab3bf2a48915c4985aeac723b',
    'app.css': '0bf0da725a79a3fe6283ad93ff19b1d8997b80a1cf7bb826cd9b99045a9ed835',
    'index.html': 'a89aaf07c6815d57bba07a6dd41b1a42b5445072c98507e8c18040f0569ec2dd',
}


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''):
            h.update(c)
    return h.hexdigest()


def img_pixels(p: Path):
    im = Image.open(p).convert('RGB')
    return np.asarray(im, dtype=np.int16)


def main():
    out = {
        'schema': 'aoe-w3-r25-stats-fresh-verify/1',
        'generated_at_utc': datetime.now(timezone.utc).isoformat(),
        'r24_default': R24,
        'r15_default': R15,
    }
    caps = {m: json.loads((RES / f'capture-{m}.json').read_text(encoding='utf-8')) for m in ('stats1', 'noquery')}
    # ---- served / snapshot / public / recorded checks ----
    checks = {}
    for f, want in R24.items():
        snap = sha(SNAP / f)
        pub = sha(GUI / 'public' / f)
        served = {}
        for m, cap in caps.items():
            h = cap['runs'][m]['served'].get('/' + f, {})
            served[m] = {'sha256': h.get('sha256'), 'bytes': h.get('bytes'), 'status': h.get('status')}
        checks[f] = {
            'recorded_r24_sha256': want,
            'snapshot_sha256': snap, 'public_now_sha256': pub,
            'snapshot_equals_recorded': snap == want,
            'public_now_equals_recorded': pub == want,
            'public_now_equals_snapshot': pub == snap,
            'served': served,
            'served_equals_snapshot_stats1': served['stats1']['sha256'] == snap,
            'served_equals_snapshot_noquery': served['noquery']['sha256'] == snap,
        }
    out['asset_checks'] = checks
    out['all_assets_served_match_r24'] = all(
        v['snapshot_equals_recorded'] and v['public_now_equals_recorded'] and v['served_equals_snapshot_stats1'] and v['served_equals_snapshot_noquery']
        for v in checks.values())

    # ---- per tab: SSIM summary, old-image comparison ----
    tabs = {}
    for t in range(1, 6):
        cand = SHOTS / f'fresh-r24-stats1-tab{t}.png'
        cand_nq = SHOTS / f'fresh-r24-noquery-tab{t}.png'
        ref = ROOT / REFS[t]
        sjson = RES / 'ssim' / f'r25-r24-fresh-stats1-tab{t}.json'
        sj = json.loads(sjson.read_text(encoding='utf-8'))
        pair = sj['pairs'][0]
        full = pair['full']
        old = {}
        old_paths = OLD[t]
        a = None
        for name, rel in old_paths.items():
            p = ROOT / rel
            if not p.exists() and not rel.startswith('/'):
                p = ROOT / rel
            b = p.read_bytes() if p.exists() else None
            cb = cand.read_bytes()
            entry = {'path': rel, 'exists': p.exists()}
            if b is not None:
                entry['sha256'] = sha(p)
                entry['bytes'] = len(b)
                entry['same_bytes'] = b == cb
                if a is None:
                    a = img_pixels(cand)
                o = img_pixels(p)
                if o.shape == a.shape:
                    d = np.abs(a - o)
                    entry['diff_pixels'] = int((d.max(axis=2) > 0).sum())
                    entry['max_abs_channel_diff'] = int(d.max())
                else:
                    entry['shape_mismatch'] = [list(a.shape), list(o.shape)]
            old[name] = entry
        a_nq = img_pixels(cand_nq)
        a_st = img_pixels(cand)
        d = np.abs(a_st - a_nq)
        tabs[t] = {
            'name': TAB_NAME[t],
            'reference': {'path': REFS[t], 'sha256': sha(ref)},
            'candidate': {'path': str(cand.relative_to(ROOT)), 'bytes': cand.stat().st_size, 'png_wh': [int(cand.read_bytes()[16:20].hex(), 16) if False else Image.open(cand).width, Image.open(cand).height], 'sha256': sha(cand)},
            'candidate_noquery_sha256': sha(cand_nq),
            'candidate_stats1_equals_noquery_bytes': cand.read_bytes() == cand_nq.read_bytes(),
            'stats1_vs_noquery_diff_pixels': int((d.max(axis=2) > 0).sum()),
            'ssim': full['ssim'], 'mae_rgb': full['mae_rgb'], 'mae_luma': full['mae_luma'],
            'ssim_ge_0_98': full['ssim'] >= 0.98,
            'key_hud_summary': pair['key_hud_summary'],
            'metric_pass': pair['metric_pass'],
            'anchor': pair['anchor'],
            'ssim_json': str(sjson.relative_to(ROOT)), 'ssim_json_sha256': sha(sjson),
            'r15_recorded': R15_RECORDED[t],
            'delta_vs_r15_ssim': round(full['ssim'] - R15_RECORDED[t]['ssim'], 9),
            'delta_vs_r15_mae_rgb': round(full['mae_rgb'] - R15_RECORDED[t]['mae_rgb'], 9),
            'old_images': old,
        }
    out['tabs'] = tabs
    out['totals'] = {
        'ssim_ge_0_98': sum(1 for v in tabs.values() if v['ssim_ge_0_98']),
        'ssim_mean': round(sum(v['ssim'] for v in tabs.values()) / 5, 7),
        'ssim_min': min(v['ssim'] for v in tabs.values()),
        'ssim_max': max(v['ssim'] for v in tabs.values()),
        'all_stats1_eq_noquery_bytes': all(v['candidate_stats1_equals_noquery_bytes'] for v in tabs.values()),
        'all_new_eq_r15_bytes': all(all(e.get('same_bytes') for n, e in v['old_images'].items() if n == 'r15_stats1') for v in tabs.values()),
        'all_new_eq_r14_attempt3_bytes': all(all(e.get('same_bytes') for n, e in v['old_images'].items() if n == 'r14_attempt3') for v in tabs.values()),
        'all_new_eq_r10_final_bytes': all(all(e.get('same_bytes') for n, e in v['old_images'].items() if n == 'r10_final') for v in tabs.values()),
        'all_match_r15_recorded': all(abs(v['delta_vs_r15_ssim']) < 1e-9 for v in tabs.values()),
        'consoleErrors_total': sum(len(caps[mm]['runs'][mm]['consoleErrors']) for mm in ('stats1', 'noquery')),
        'exceptions_total': sum(len(caps[mm]['runs'][mm]['exceptions']) for mm in ('stats1', 'noquery')),
        'http_4xx_urls': sorted({e['url'].split('/', 3)[-1] for mm in ('stats1', 'noquery') for e in caps[mm]['runs'][mm]['httpErrors']}),
    }

    # ---- tab4 technology research% probe (read from live getStatsState) ----
    s1 = caps['stats1']['runs']['stats1']
    t4 = [x for x in s1['tabs'] if x['tab'] == 4][0]['detail']
    ref4 = json.loads((ROOT / 'playback/engine-spec/research/research-percent/evidence/reference-07-values.json').read_text(encoding='utf-8'))
    out['tab4_research'] = {
        'headers': t4['headers'],
        'rows': [{'k': r['k'], 'researchCount': r['cells'][4], 'researchPct': r['cells'][5], 'stars': r['stars']} for r in t4['rows']],
        'reference': ref4,
        'source': 'live getStatsState after real click on tab 4; also visible in shot fresh-r24-stats1-tab4.png',
    }
    # ---- tab6 timeline empty state ----
    t6 = s1.get('tab6', {})
    out['tab6_timeline'] = {
        'click': t6.get('click'),
        'stats': t6.get('stats'),
        'shot': t6.get('shot'),
        'note': 'no reference image and no data contract for timeline; app draws explicit empty state',
    }
    # ---- capture run summary (clean) ----
    out['runs'] = {}
    for m, cap in caps.items():
        r = cap['runs'][m]
        out['runs'][m] = {
            'origin': cap['origin'], 'private_server': cap.get('private_server'), 'cleanup': cap.get('cleanup'),
            'consoleErrors': r['consoleErrors'], 'exceptions': r['exceptions'], 'consoleWarnings': r['consoleWarnings'],
            'httpErrors': r['httpErrors'], 'networkFailed': r['networkFailed'], 'logEntries': r['logEntries'],
            'chrome': {k: v for k, v in r['chrome'].items() if k != 'profileDir'},
            'uiFontsStats': r['state_after'].get('uiFontsStats'), 'uiFontsLoaded': r['state_after'].get('uiFontsLoaded'),
            'drawMs': {str(t['tab']): t['stats'].get('drawMs') for t in r['tabs']},
        }
    out['disk_png'] = {p.name: {'sha256': sha(p), 'bytes': p.stat().st_size} for p in sorted(SHOTS.glob('fresh-r24-*.png'))}
    out['scripts_sha256'] = {p.name: sha(p) for p in sorted((WORK / 'scripts').glob('*'))}
    out['snapshot_sha256'] = {p.name: sha(p) for p in sorted(SNAP.glob('*')) if p.is_file()}
    out['private_server_sha256'] = sha(WORK / 'private-server.mjs')
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(out['totals'], ensure_ascii=False, indent=1))
    print('assets served match R24:', out['all_assets_served_match_r24'])
    for t, v in tabs.items():
        print(t, v['name'], v['ssim'], 'mae', v['mae_rgb'], '>=.98', v['ssim_ge_0_98'], 'eq_r15', v['old_images']['r15_stats1'].get('same_bytes'), 'eq_nq', v['candidate_stats1_equals_noquery_bytes'])
    print('tab4 research pct:', [r['researchPct'] for r in out['tab4_research']['rows']])


if __name__ == '__main__':
    main()
