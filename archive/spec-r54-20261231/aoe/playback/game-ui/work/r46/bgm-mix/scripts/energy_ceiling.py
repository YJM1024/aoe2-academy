# Diagnostic (read-only): decomposition of the reference energy in non-overlapping 5 s windows.
# Model: r(t) = g * x(t) + o(t) with o uncorrelated with the aligned music file x.
#   g_ls = <r,x>/<x,x>  (what the single-scalar B5b fit estimates)
#   NCC  = g * sqrt(M/(M+O))
#   => g_true = NCC^2 / g_ls is the music gain if the residual were additive uncorrelated sound.
#   upper bound of "gain-only" explanation: sum_w g_ls^2 * <x,x> / sum_w <r,r> (free gain per window).
# Also scans for duck-like states: sustained g_true drop far below the segment median with NCC kept high.
# Output: results/r46-energy-ceiling.json
import numpy as np, wave, json
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
D = ROOT + '/playback/game-ui/work/r46/bgm-mix/'
def load(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32).reshape(-1, ch) / 32768.0; w.close(); return x, sr
sr = 48000
fit = json.load(open(ROOT + '/playback/game-ui/work/r45/audio-b/results/r45-bgm-bed-fit.json'))
ref, _ = load(ROOT + '/playback/reference/audio-supplement/wav/reference-normal-20261219-1106-full.wav'); ref = ref.mean(axis=1)
out = {'schema': 'r46-bgm-energy-ceiling/1', 'method': 'non-overlapping 5 s windows; r,x temporal alignment as r45 fit; g_ls=<r,x>/<x,x>; NCC; g_true=NCC^2/g_ls (additive-uncorrelated-noise model)', 'segments': []}
tot_exp = 0.0; tot_ref = 0.0; tot_ls_exp = 0.0
for s in fit['segments']:
    m, _ = load(ROOT + '/playback/audio/round2/web/' + s['file']); m = m.mean(axis=1)
    a = s['ref_start_sample']; b = s['ref_end_sample']; pos0 = s['aligned_music_start_sample']
    L = b - a; x0 = a - pos0
    R = ref[a:b]; W = 5 * sr
    rows = []
    for st in range(0, L - W + 1, W):
        r = R[st:st + W].astype(np.float64); x = m[x0 + st:x0 + st + W].astype(np.float64)
        if len(x) != W: continue
        den = float(np.dot(x, x)); rr = float(np.dot(r, r))
        if den <= 0 or rr <= 0: continue
        g = float(np.dot(r, x)) / den
        n = g * np.sqrt(den / rr)
        gt = (n * n / g) if g > 0 else float('nan')
        lsdb = 10 * np.log10(max(g * g, 1e-30)); gtdb = 10 * np.log10(max(gt * gt, 1e-30)) if gt == gt and gt > 0 else None
        rows.append({'t': round(6.0 + st / sr, 1), 'g_ls_db': round(lsdb, 2), 'ncc': round(n, 3),
                     'g_true_db': None if gtdb is None else round(gtdb, 2), 'mus_db': round(10 * np.log10(den / W), 2),
                     'ref_db': round(10 * np.log10(rr / W), 2), 'exp': round(n * n, 3)})
    E_ref = sum(10 ** (w['ref_db'] / 10) for w in rows); E_exp = sum(10 ** (w['ref_db'] / 10) * w['exp'] for w in rows)
    E_ls = sum(10 ** (w['ref_db'] / 10) * w['exp'] for w in rows)  # same thing: <r,x>^2/(<x,x><r,r>) * <r,r> = g^2 <x,x>
    tot_exp += E_exp; tot_ref += E_ref
    gts = np.array([w['g_true_db'] for w in rows if w['g_true_db'] is not None])
    ncs = np.array([w['ncc'] for w in rows]); gls = np.array([w['g_ls_db'] for w in rows])
    med_gt = float(np.median(gts)) if len(gts) else None
    drops = [w for w in rows if w['g_true_db'] is not None and w['g_true_db'] < med_gt - 10 and w['ncc'] > 0.45]
    print(f"{s['key']}: windows {len(rows)}  E_exp/E_ref {E_exp/E_ref*100:.2f}%  ncc q10/50/90 {np.percentile(ncs,[10,50,90]).round(3)}  g_true(q10/50/90) {np.percentile(gts,[10,50,90]).round(2)}  gls med {np.median(gls):.2f}  duck-like drops(>10dB below med, ncc>.45): {len(drops)}")
    if drops: print('   e.g.', drops[:5])
    out['segments'].append({'key': s['key'], 'windows': rows, 'expl': round(E_exp / E_ref, 4),
                            'g_true_q10_50_90': [round(float(v), 2) for v in np.percentile(gts, [10, 50, 90])]})
print(f"ALL: 5s-window energy explained {tot_exp/tot_ref*100:.2f}%")
out['all_expl'] = round(tot_exp / tot_ref, 4)
json.dump(out, open(D + 'results/r46-energy-ceiling.json', 'w'))
