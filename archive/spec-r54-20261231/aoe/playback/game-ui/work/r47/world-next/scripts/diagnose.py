#!/usr/bin/env python3
# R47-world-next: 诊断 当前默认(c377afee) 18 帧 world ROI 差距的主要来源。
# 只读：参考图 + R45 AB shots/cand（c377afee）。输出 results/diagnosis.json。
import json, os, sys
import numpy as np
from PIL import Image
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath('/Users/yangjunmin/dsh-workspaces/aoe')  # /Users/yangjunmin/dsh-workspaces/aoe
sys.path.insert(0, os.path.join(ROOT, 'verification/pixel-baseline'))
import measure_ssim as M
REF_DIR = os.path.join(ROOT, 'playback/reference/game')
CAND_DIR = os.path.join(ROOT, 'playback/game-ui/work/r45/ab/shots/cand')
refs = ['01-opening-hud-world072s.png','02-opening-hud-world074s.png','03-early-feudal-upgrade-world078s.png','04-early-base-world084s.png','05-early-base-world088s.png','06-early-army-training-world096s.png','07-early-research-world118s.png','08-early-queue-world120s.png','09-mid-castle-world368s.png','10-mid-castle-world370s.png','11-mid-world385s.png','12-mid-world388s.png','13-mid-world391s.png','14-mid-world396s.png','15-mid-world399s.png','16-mid-world403s.png','17-mid-under-attack-world404s.png','18-late-selected-barracks-world494s.png']
ROI = (340,100,1530,940)  # x0,y0,x1,y1  (R28/R45 world_roi)
out = {'roi': ROI, 'frames': []}
agg = {'slope': [], 'dark_frac': [], 'ref_luma': [], 'cand_luma': [], 'ssim': []}
for i in range(18):
    r = np.asarray(Image.open(os.path.join(REF_DIR, refs[i])).convert('RGB'), dtype=np.float64)
    c = np.asarray(Image.open(os.path.join(CAND_DIR, 'cand-hd-%02d.png' % (i+1))).convert('RGB'), dtype=np.float64)
    x0,y0,x1,y1 = ROI
    rr = r[y0:y1, x0:x1]; cc = c[y0:y1, x0:x1]
    # BT.709 luma like the official scorer
    lr = 0.2126*rr[...,0] + 0.7152*rr[...,1] + 0.0722*rr[...,2]
    lc = 0.2126*cc[...,0] + 0.7152*cc[...,1] + 0.0722*cc[...,2]
    # SSIM via official function on ROI luma
    s = float(M.mean_ssim_luma(lr, lc))
    # 逐像素：取候选为亮部(未压暗)的像素里，参考暗于候选的比例
    d = lc - lr
    dark = d > 20           # 参考明显更暗 → 候选缺少的压暗/雾
    bright = d < -20        # 参考明显更亮 → 候选过暗/缺亮部
    slope = float(np.polyfit(lr.ravel(), lc.ravel(), 1)[0])
    rec = {'frame': i+1, 'ssim': s if s is not None else None,
           'ref_luma_mean': float(lr.mean()), 'cand_luma_mean': float(lc.mean()),
           'ref_luma_p10': float(np.percentile(lr,10)), 'ref_luma_p50': float(np.percentile(lr,50)), 'ref_luma_p90': float(np.percentile(lr,90)),
           'cand_luma_p10': float(np.percentile(lc,10)), 'cand_luma_p50': float(np.percentile(lc,50)), 'cand_luma_p90': float(np.percentile(lc,90)),
           'frac_ref_darker20': float(dark.mean()), 'frac_ref_brighter20': float(bright.mean()),
           'bg_slope': slope,
           'rgb_ref_mean': [float(v) for v in rr.reshape(-1,3).mean(0)], 'rgb_cand_mean': [float(v) for v in cc.reshape(-1,3).mean(0)]}
    out['frames'].append(rec)
    for k, v in (('slope', slope), ('dark_frac', float(dark.mean())), ('ref_luma', float(lr.mean())), ('cand_luma', float(lc.mean()))):
        agg[k].append(v)
    if s is not None: agg['ssim'].append(s)
out['aggregate'] = {k: float(np.mean(v)) for k, v in agg.items() if v}
os.makedirs(os.path.join(W, 'results'), exist_ok=True)
json.dump(out, open(os.path.join(W, 'results/diagnosis.json'), 'w'), indent=1)
print(json.dumps(out['aggregate'], indent=1))
for f in out['frames'][:3]: print(f)
