# Diagnostic (read-only): is the reference music gain stationary, and is there any evidence of the
# engine's narrator->music duck rule (init bank bus 930427193: -15 dB, 500 ms fades, targets incl. music bus 3991942870)?
# Per 5 s window (non-overlapping):
#   g_ls  = <r,x>/<x,x>                                  (least-squares gain, noisy under additive uncorrelated sound)
#   g_ncc = NCC * sqrt(<r,r>/<x,x>)                      (gain estimator unbiased when the rest is uncorrelated with x)
# States: baseline = median g_ncc over high-NCC windows (music nearly alone). A real duck would show
#   a sustained (>=1 s) drop of g_ncc by ~15 dB while NCC stays high.
# Output: results/r46-gain-state.json
import numpy as np, wave, json
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
D = ROOT + '/playback/game-ui/work/r46/bgm-mix/'
def load(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32).reshape(-1, ch) / 32768.0; w.close(); return x, sr
sr = 48000
fit = json.load(open(ROOT + '/playback/game-ui/work/r45/audio-b/results/r45-bgm-bed-fit.json'))
ref, _ = load(ROOT + '/playback/reference/audio-supplement/wav/reference-normal-20261219-1106-full.wav'); ref = ref.mean(axis=1)
out = {'schema': 'r46-bgm-gain-state/1', 'method': 'non-overlapping 5s windows; g_ls, NCC, g_ncc=NCC*sqrt(rr/den); high-NCC subset NCC>=0.65', 'segments': []}
for s in fit['segments']:
    m, _ = load(ROOT + '/playback/audio/round2/web/' + s['file']); m = m.mean(axis=1)
    a = s['ref_start_sample']; b = s['ref_end_sample']; pos0 = s['aligned_music_start_sample']
    x0 = a - pos0; R = ref[a:b]; W = 5 * sr
    rows = []
    for st in range(0, len(R) - W + 1, W):
        r = R[st:st + W].astype(np.float64); x = m[x0 + st:x0 + st + W].astype(np.float64)
        if len(x) != W: continue
        den = float(np.dot(x, x)); rr = float(np.dot(r, r))
        if den <= 0 or rr <= 0: continue
        g = float(np.dot(r, x)) / den; ncc = g * np.sqrt(den / rr)
        gn = ncc * np.sqrt(rr / den)
        rows.append({'t': round(6.0 + (a + st) / sr - 6.0, 1),
                     'g_ls_db': round(10 * np.log10(max(g * g, 1e-30)), 2), 'ncc': round(ncc, 3),
                     'g_ncc_db': round(10 * np.log10(max(gn * gn, 1e-30)), 2),
                     'ref_db': round(10 * np.log10(rr / W), 2), 'mus_db': round(10 * np.log10(den / W), 2)})
    hi = [w for w in rows if w['ncc'] >= 0.65]
    gn_all = np.array([w['g_ncc_db'] for w in rows]); nc = np.array([w['ncc'] for w in rows])
    base = float(np.median([w['g_ncc_db'] for w in hi])) if hi else None
    # duck candidates: g_ncc <= base-10 dB and NCC>=0.5, sustained across consecutive windows
    cands = [w['t'] for w in rows if w['ncc'] >= 0.5 and base is not None and w['g_ncc_db'] <= base - 10]
    print(f"{s['key']}: n={len(rows)} highNCC(>0.65) n={len(hi)}  g_ncc(hi) med {base if base is None else round(base,2)}  "
          f"g_ncc all q10/50/90 {np.percentile(gn_all,[10,50,90]).round(2)}  g_ls<>ncc corr {np.corrcoef(np.array([w['g_ls_db'] for w in rows]),nc)[0,1]:.2f}")
    print('   high-NCC g_ncc:', [w['g_ncc_db'] for w in hi][:30])
    print('   duck-like windows (g_ncc<-10dB vs base, ncc>=.5):', cands[:20], 'count', len(cands))
    out['segments'].append({'key': s['key'], 'windows': rows, 'baseline_g_ncc_db': None if base is None else round(base, 2),
                            'duck_like_t': cands})
json.dump(out, open(D + 'results/r46-gain-state.json', 'w'))
