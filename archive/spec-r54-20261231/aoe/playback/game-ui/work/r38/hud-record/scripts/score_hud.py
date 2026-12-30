#!/usr/bin/env python3
"""W5-R25 promotion gate scoring (adapted from w3-r24-hud-repair/scripts/r24_score.py): official verification/pixel-baseline/measure_ssim.py + R19 ROIs, restricted to the captured
subset. Compares base snapshot capture vs candidate snapshot capture (same environment, alternating per frame) and
both against the reference frames.
Usage: r24_score.py --base base --cand cand --ids hd-01,hd-04,... [--json results/score-r24.json]
"""
import json, sys, argparse
from pathlib import Path
import numpy as np

ROOT = Path('/Users/yangjunmin/dsh-workspaces/aoe')
WORK = Path(__file__).resolve().parent.parent  # r32/world-hud
sys.path.insert(0, str(ROOT / 'verification/pixel-baseline'))
import measure_ssim as ms

ROIS = [
    ('topbar', 0, 0, 1920, 48), ('top_resources', 0, 0, 690, 48), ('top_age_time', 690, 0, 1600, 48),
    ('top_buttons', 1600, 0, 1920, 48), ('topleft_idleicons', 0, 48, 360, 122), ('topleft_log', 0, 150, 336, 560),
    ('bottomleft_controls', 0, 884, 256, 1080), ('bottomcenter_panel', 256, 884, 900, 1080),
    ('bottom_bar', 900, 1034, 1500, 1080), ('playerlist_right', 1560, 684, 1916, 892),
    ('minimap', 1500, 894, 1920, 1080), ('world_roi', 340, 100, 1530, 940),
]
HUD_ROIS = [r[0] for r in ROIS if r[0] not in ('world_roi', 'top_resources', 'top_age_time', 'top_buttons')]

DIAG = [
    ('top_res_icons', 0, 0, 220, 48), ('top_res_text', 220, 0, 690, 48),
    ('top_clock', 820, 0, 1130, 48), ('top_age_zone', 1130, 0, 1600, 48),
    ('bl_watch_row', 22, 922, 194, 943), ('bl_check_warfog', 18, 956, 44, 981), ('bl_label3', 40, 975, 130, 995),
    ('bl_buttons', 0, 996, 256, 1080),
    ('bc_head', 256, 884, 900, 925), ('bc_rows', 256, 925, 900, 1040),
    ('bc_leftcol', 256, 925, 360, 1040), ('bc_numbers', 360, 925, 900, 1040),
    ('pl_rows', 1560, 720, 1916, 892), ('pl_head', 1560, 684, 1916, 720),
    ('idle_strip', 0, 48, 360, 122),
]
# R24: the two bottom-row slots that depend on playing state (slot x=98 = pause/play face, slot x=136 = 1x DefaultSpeed face)
SLOTS = [
    ('slot_x98_pause_icon', 98, 1019, 134, 1055),
    ('slot_x136_speed1_icon', 136, 1019, 172, 1055),
    ('slot_x60_play_icon', 60, 1019, 96, 1055),
    ('bl_row_996_1080', 0, 996, 256, 1080),
]


def rgb_ssim(a, b):
    return float(np.mean([ms.mean_ssim_luma(a[..., c].astype(np.float64), b[..., c].astype(np.float64)) for c in range(3)]))


def metrics(A, B, box):
    x0, y0, x1, y1 = box; a = A[y0:y1, x0:x1]; b = B[y0:y1, x0:x1]; ya = ms.rgb_to_luma(a); yb = ms.rgb_to_luma(b)
    return dict(luma_ssim=float(ms.mean_ssim_luma(ya, yb)), rgb_ssim=rgb_ssim(a, b), mae_luma=float(np.abs(ya - yb).mean()),
                mae_rgb=float(np.abs(a.astype(np.float64) - b.astype(np.float64)).mean()), area=int((x1 - x0) * (y1 - y0)))


def union(row):
    area = sum(row['rois'][n]['area'] for n in HUD_ROIS)
    return dict(luma_ssim=float(sum(row['rois'][n]['luma_ssim'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                rgb_ssim=float(sum(row['rois'][n]['rgb_ssim'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                mae_luma=float(sum(row['rois'][n]['mae_luma'] * row['rois'][n]['area'] for n in HUD_ROIS) / area),
                mae_rgb=float(sum(row['rois'][n]['mae_rgb'] * row['rois'][n]['area'] for n in HUD_ROIS) / area), area=area)


def diffinfo(A, B):
    d = np.abs(A.astype(np.int16) - B.astype(np.int16)).max(axis=2)
    ys, xs = np.nonzero(d > 0)
    if len(xs) == 0: return dict(changed_px=0, bbox=None, max_channel_diff=0, outside_hud_px=0, world_roi_changed_px=0, per_roi_changed_px={})
    per = {}
    for n, x0, y0, x1, y1 in ROIS + SLOTS:
        per[n] = int((d[y0:y1, x0:x1] > 0).sum())
    hud_mask = np.zeros(d.shape, bool)
    for n, x0, y0, x1, y1 in ROIS:
        if n in HUD_ROIS: hud_mask[y0:y1, x0:x1] = True
    outside = int(((d > 0) & ~hud_mask).sum())
    return dict(changed_px=int(len(xs)), bbox=[int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1],
                max_channel_diff=int(d.max()), mean_abs_rgb=float(np.abs(A.astype(np.float64) - B.astype(np.float64)).mean()),
                outside_hud_px=outside, world_roi_changed_px=int((d[100:940, 340:1530] > 0).sum()),
                per_roi_changed_px={k: v for k, v in per.items() if v})


def score_image(Aref, B, base_img):
    row = dict(rois={}, diag={}, slots={})
    for name, x0, y0, x1, y1 in ROIS: row['rois'][name] = metrics(Aref, B, (x0, y0, x1, y1))
    for name, x0, y0, x1, y1 in DIAG: row['diag'][name] = metrics(Aref, B, (x0, y0, x1, y1))
    for name, x0, y0, x1, y1 in SLOTS: row['slots'][name] = metrics(Aref, B, (x0, y0, x1, y1))
    row['full'] = metrics(Aref, B, (0, 0, 1920, 1080)); row['hud_union'] = union(row)
    if base_img is not None: row['diff_vs_base'] = diffinfo(base_img, B)
    return row


def summarize(rows):
    names = [n for n, *_ in ROIS] + ['full', 'hud_union']
    out = {}
    for n in names:
        vals = [f['rois'][n] if n in f['rois'] else f[n] for f in rows]
        s = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')}
        s['luma_min'] = float(min(v['luma_ssim'] for v in vals)); s['luma_max'] = float(max(v['luma_ssim'] for v in vals))
        out[n] = s
    diag = {}
    for n, *_ in DIAG:
        vals = [f['diag'][n] for f in rows]
        diag[n] = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')}
    slots = {}
    for n, *_ in SLOTS:
        vals = [f['slots'][n] for f in rows]
        slots[n] = {k: float(np.mean([v[k] for v in vals])) for k in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')}
    return out, diag, slots


def load_state_audit(cap):
    out = {}
    for rec in cap['records']:
        key = rec['variant'] + ':' + rec['id']
        sb = rec.get('stateBeforeShot') or {}
        da = rec.get('domAfterClick') or rec.get('domBeforeShot') or {}
        icon = da.get('playIcon') or {}
        speeds = {s['speed']: {'on': s['on'], 'src': (s.get('img') or {}).get('src'), 'naturalWidth': (s.get('img') or {}).get('naturalWidth'), 'title': s.get('title')} for s in da.get('speeds', [])}
        out[key] = dict(variant=rec['variant'], id=rec['id'], expect=rec['expect'], frame=rec.get('frame'), playing=sb.get('playing'), speed=sb.get('speed'), stateFrame=sb.get('frame'), dataFrame=sb.get('dataFrame'),
                        playIcon=icon.get('src'), playIconLoaded=icon.get('naturalWidth'), speeds=speeds, clockSpeed=rec.get('clockBeforeShot'), clockSpeedAfterClick=rec.get('clockAfterClick'),
                        beforeClickPlaying=(rec.get('stateSettled') or {}).get('playing'), afterClickPlaying=(rec.get('stateAfterClick') or {}).get('playing'),
                        clickPoint=rec.get('click'), hit=rec.get('click', {}).get('hit'), rafFlush=rec.get('rafFlush'), seekbarDisplay=(da.get('seekbar') or {}).get('display'))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--base', default='old'); ap.add_argument('--cand', default='new'); ap.add_argument('--ids', default=''); ap.add_argument('--json', default='results/r36-score.json'); ap.add_argument('--capture', default='results/r36-capture.json'); ap.add_argument('--prefix-base', default='b-'); ap.add_argument('--prefix-cand', default='c-'); a = ap.parse_args()
    refs_all = json.loads((ROOT / 'playback/engine-spec/camera/reference-cameras.json').read_text())['references'][:18]
    refs = [r for r in refs_all if not a.ids or ('hd-' + r['id'] if not r['id'].startswith('hd-') else r['id']) in a.ids.split(',')]
    cap = json.loads((WORK / a.capture).read_text())
    audit = load_state_audit(cap)
    frames = {}
    for r in refs:
        hid = r['id'] if r['id'].startswith('hd-') else 'hd-' + r['id']
        Aref = ms.load_rgb_1920x1080(str(ROOT / 'playback/reference' / r['path']))
        Bbase = ms.load_rgb_1920x1080(str(WORK / 'shots' / a.base / f'{a.prefix_base}{a.base}-{hid}.png'))
        Bcand = ms.load_rgb_1920x1080(str(WORK / 'shots' / a.cand / f'{a.prefix_cand}{a.cand}-{hid}.png'))
        frames[hid] = dict(id=r['id'], frame=[s['frame'] for s in json.loads((WORK / 'scripts/specs18.json').read_text()) if s['name'] == hid][0],
                           expect='playing' if hid <= 'hd-08' else 'paused',
                           base=score_image(Aref, Bbase, None), cand=score_image(Aref, Bcand, Bbase),
                           ref_vs_cand_slots=None)
    # aggregate
    res = {'schema': 'r32-world-hud/score/1', 'ids': [k for k in frames], 'base': a.base, 'cand': a.cand, 'variants': {}, 'stateAudit': audit}
    for tag in [a.base, a.cand]:
        rows = [frames[k]['cand' if tag == a.cand else tag] for k in frames]
        s, d, sl = summarize(rows)
        res['variants'][tag] = {'summary': s, 'diag_summary': d, 'slot_summary': sl}
    # delta cand - base (paired same-environment)
    delta = {}
    for n in [x[0] for x in ROIS] + ['full', 'hud_union']:
        bb = [frames[k]['base']['rois'][n] if n in frames[k]['base']['rois'] else frames[k]['base'][n] for k in frames]
        cc = [frames[k]['cand']['rois'][n] if n in frames[k]['cand']['rois'] else frames[k]['cand'][n] for k in frames]
        delta[n] = {kk: float(np.mean([x[kk] for x in cc]) - np.mean([x[kk] for x in bb])) for kk in ('luma_ssim', 'rgb_ssim', 'mae_luma', 'mae_rgb')}
    res['delta_cand_minus_base'] = delta
    res['diag_delta_cand_minus_base'] = {n: {kk: float(np.mean([frames[k]['cand']['diag'][n][kk] for k in frames]) - np.mean([frames[k]['base']['diag'][n][kk] for k in frames])) for kk in ('luma_ssim', 'rgb_ssim', 'mae_luma')} for n, *_ in DIAG}
    res['slot_delta_cand_minus_base'] = {n: {kk: float(np.mean([frames[k]['cand']['slots'][n][kk] for k in frames]) - np.mean([frames[k]['base']['slots'][n][kk] for k in frames])) for kk in ('luma_ssim', 'mae_luma', 'mae_rgb')} for n, *_ in SLOTS}
    # split by state group
    for grp in ['playing', 'paused']:
        ks = [k for k in frames if frames[k]['expect'] == grp]
        if not ks: continue
        g = {}
        for n in ['hud_union', 'full', 'world_roi', 'bottomleft_controls', 'bottom_bar', 'playerlist_right']:
            bb = [frames[k]['base']['rois'][n] if n in frames[k]['base']['rois'] else frames[k]['base'][n] for k in ks]
            cc = [frames[k]['cand']['rois'][n] if n in frames[k]['cand']['rois'] else frames[k]['cand'][n] for k in ks]
            g[n] = {'base_luma': float(np.mean([x['luma_ssim'] for x in bb])), 'cand_luma': float(np.mean([x['luma_ssim'] for x in cc])), 'delta_luma': float(np.mean([x['luma_ssim'] for x in cc]) - np.mean([x['luma_ssim'] for x in bb])),
                    'base_mae': float(np.mean([x['mae_luma'] for x in bb])), 'cand_mae': float(np.mean([x['mae_luma'] for x in cc]))}
        for n, *_ in SLOTS:
            bb = [frames[k]['base']['slots'][n] for k in ks]; cc = [frames[k]['cand']['slots'][n] for k in ks]
            g[n] = {'base_luma': float(np.mean([x['luma_ssim'] for x in bb])), 'cand_luma': float(np.mean([x['luma_ssim'] for x in cc])), 'delta_luma': float(np.mean([x['luma_ssim'] for x in cc]) - np.mean([x['luma_ssim'] for x in bb])),
                    'base_mae': float(np.mean([x['mae_luma'] for x in bb])), 'cand_mae': float(np.mean([x['mae_luma'] for x in cc]))}
        res['group_' + grp] = {'ids': ks, 'metrics': g}
    res['per_frame'] = {k: {'expect': v['expect'], 'frame': v['frame'],
                            'base': {'hud_union': v['base']['hud_union'], 'full': v['base']['full'], 'world_roi': v['base']['rois']['world_roi'], 'bl_buttons': v['base']['diag']['bl_buttons'], 'slots': v['base']['slots']},
                            'cand': {'hud_union': v['cand']['hud_union'], 'full': v['cand']['full'], 'world_roi': v['cand']['rois']['world_roi'], 'bl_buttons': v['cand']['diag']['bl_buttons'], 'slots': v['cand']['slots']},
                            'cand_vs_base_diff': v['cand'].get('diff_vs_base')} for k, v in frames.items()}
    out = Path(a.json if a.json.startswith('/') else WORK / a.json); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print('IDS', list(frames), 'base', a.base, 'cand', a.cand)
    for tag in [a.base, a.cand]:
        s = res['variants'][tag]['summary']
        print(f'[{tag}] hud_union luma={s["hud_union"]["luma_ssim"]:.5f} rgb={s["hud_union"]["rgb_ssim"]:.5f} maeL={s["hud_union"]["mae_luma"]:.3f} | full luma={s["full"]["luma_ssim"]:.5f} rgb={s["full"]["rgb_ssim"]:.5f} maeL={s["full"]["mae_luma"]:.3f} | world luma={s["world_roi"]["luma_ssim"]:.5f} | bl_buttons luma={res["variants"][tag]["diag_summary"]["bl_buttons"]["luma_ssim"]:.4f} mae={res["variants"][tag]["diag_summary"]["bl_buttons"]["mae_luma"]:.2f}')
    print('DELTA cand-base:', {k: round(v['luma_ssim'], 5) for k, v in delta.items()})
    print('group playing:', {k: round(v['delta_luma'], 5) for k, v in res.get('group_playing', {}).get('metrics', {}).items()})
    print('group paused:', {k: round(v['delta_luma'], 5) for k, v in res.get('group_paused', {}).get('metrics', {}).items()})
    for k in frames:
        pf = res['per_frame'][k]; d = pf['cand_vs_base_diff']
        print(k, pf['expect'], f"base hud={pf['base']['hud_union']['luma_ssim']:.5f} cand hud={pf['cand']['hud_union']['luma_ssim']:.5f} d={pf['cand']['hud_union']['luma_ssim']-pf['base']['hud_union']['luma_ssim']:+.5f} | full d={pf['cand']['full']['luma_ssim']-pf['base']['full']['luma_ssim']:+.5f} | base blbtn={pf['base']['bl_buttons']['mae_luma']:.2f} cand blbtn={pf['cand']['bl_buttons']['mae_luma']:.2f} | cand-base changed={d['changed_px']} world={d['world_roi_changed_px']} outsideHUD={d['outside_hud_px']} maxdiff={d['max_channel_diff']}")


if __name__ == '__main__':
    main()
