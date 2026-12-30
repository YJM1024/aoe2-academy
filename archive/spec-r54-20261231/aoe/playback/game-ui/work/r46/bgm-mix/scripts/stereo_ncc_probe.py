# Diagnostic (read-only): (1) per-channel NCC/LS gain (is a mono downmix hiding stereo music energy?);
# (2) distribution of 1 s-window NCC (clean windows where music is nearly alone -> attainable ceiling);
# (3) check whether the reference has any energy-ratio footprint of a -15 dB/0.5 s duck (narrator rule).
import numpy as np, wave, json
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
D = ROOT + '/playback/game-ui/work/r46/bgm-mix/'
def load(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32).reshape(-1, ch) / 32768.0; w.close(); return x, sr
sr = 48000
fit = json.load(open(ROOT + '/playback/game-ui/work/r45/audio-b/results/r45-bgm-bed-fit.json'))
ref, _ = load(ROOT + '/playback/reference/audio-supplement/wav/reference-normal-20261219-1106-full.wav')
out = {'schema': 'r46-bgm-stereo-ncc/1', 'segments': []}
tot_r = 0.0; tot_e = 0.0
for s in fit['segments']:
    m, _ = load(ROOT + '/playback/audio/round2/web/' + s['file'])
    a = s['ref_start_sample']; b = s['ref_end_sample']; pos0 = s['aligned_music_start_sample']
    x0 = a - pos0
    R = ref[a:b].astype(np.float64); X = np.zeros_like(R)
    lo = max(0, x0); hi = min(len(m), x0 + len(R))
    X[lo - x0:hi - x0] = m[lo:hi]
    row = {'key': s['key']}
    for name, r, x in (('L', R[:, 0], X[:, 0]), ('R', R[:, 1], X[:, 1]), ('mono', R.mean(1), X.mean(1))):
        g = float(np.dot(r, x) / np.dot(x, x)); n = g * np.sqrt(np.dot(x, x) / np.dot(r, r))
        row[name] = {'gain_db': round(10 * np.log10(g * g), 2), 'ncc': round(float(n), 4)}
    # stereo coherence: correlation of L-R component between ref and music
    row['ref_S_over_M_db'] = round(10 * np.log10(np.mean((R[:, 0] - R[:, 1]) ** 2) / np.mean((R[:, 0] + R[:, 1]) ** 2)), 2)
    row['mus_S_over_M_db'] = round(10 * np.log10(np.mean((X[:, 0] - X[:, 1]) ** 2) / np.mean((X[:, 0] + X[:, 1]) ** 2)), 2)
    # 1 s NCC distribution on mono
    rm = R.mean(1); xm = X.mean(1); W = sr
    n1 = []
    for st in range(0, len(rm) - W + 1, W):
        r = rm[st:st + W]; x = xm[st:st + W]; den = np.dot(x, x); rr = np.dot(r, r)
        if den > 0 and rr > 0: n1.append(float(np.dot(r, x) / np.sqrt(den * rr)))
    n1 = np.array(n1)
    row['ncc_1s_frac_gt_0.8'] = round(float(np.mean(n1 > 0.8)), 3); row['ncc_1s_frac_gt_0.7'] = round(float(np.mean(n1 > 0.7)), 3)
    row['ncc_1s_frac_lt_0.3'] = round(float(np.mean(n1 < 0.3)), 3); row['ncc_1s_max'] = round(float(n1.max()), 3)
    tot_r += float(np.dot(rm, rm)); tot_e += float(np.dot(rm, xm) ** 2 / np.dot(xm, xm))
    print(s['key'], {k: row[k] for k in ('L', 'R', 'mono', 'ref_S_over_M_db', 'mus_S_over_M_db', 'ncc_1s_frac_gt_0.8', 'ncc_1s_frac_gt_0.7', 'ncc_1s_max')})
    out['segments'].append(row)
out['full_span_energy_share_of_music_bed'] = round(tot_e / tot_r, 4)
print('music-bed energy share over whole span (mono, LS gain per segment):', out['full_span_energy_share_of_music_bed'])
json.dump(out, open(D + 'results/r46-stereo-ncc.json', 'w'))
