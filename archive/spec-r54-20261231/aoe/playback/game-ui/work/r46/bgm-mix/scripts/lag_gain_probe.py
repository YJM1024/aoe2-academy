# Diagnostic (read-only): is the windowed gain dip explained by residual lag / sample-clock drift?
# Per 5 s window: zero-lag NCC, best-lag NCC within +-50 ms, and LS gain at the best lag.
# Also local sub-sample (parabolic) lag estimate. Output: results/r46-lag-gain.json
import numpy as np, wave, json
ROOT = '/Users/yangjunmin/dsh-workspaces/aoe'
D = ROOT + '/playback/game-ui/work/r46/bgm-mix/'
def load(p):
    w = wave.open(p); n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
    x = np.frombuffer(w.readframes(n), dtype='<i2').astype(np.float32).reshape(-1, ch) / 32768.0; w.close(); return x, sr
sr = 48000
fit = json.load(open(ROOT + '/playback/game-ui/work/r45/audio-b/results/r45-bgm-bed-fit.json'))
ref, _ = load(ROOT + '/playback/reference/audio-supplement/wav/reference-normal-20261219-1106-full.wav'); ref = ref.mean(axis=1)
out = {'schema': 'r46-bgm-lag-gain/1', 'method': 'per-5s window, step 2s: zero-lag NCC & LS gain; best-lag (+-50 ms) NCC & LS gain at that lag; parabolic sub-sample peak', 'segments': []}
for s in fit['segments']:
    m, _ = load(ROOT + '/playback/audio/round2/web/' + s['file']); m = m.mean(axis=1)
    a = s['ref_start_sample']; b = s['ref_end_sample']; pos0 = s['aligned_music_start_sample']
    L = b - a; x0 = a - pos0
    R = ref[a:b]
    W = 5 * sr; H = 2 * sr; rows = []
    # precompute FFT-based cross-correlation to keep it fast
    N = 1 << int(np.ceil(np.log2(W * 2 + 20000)))
    for st in range(0, L - W + 1, H):
        r = R[st:st + W]
        lo = x0 + st; hi = lo + W
        if lo < 0 or hi > len(m): continue
        x = m[lo:hi]
        den = float(np.dot(x, x)); rr = float(np.dot(r, r))
        if den <= 0 or rr <= 0: continue
        g0 = float(np.dot(r, x)) / den
        Fr = np.fft.rfft(r.astype(np.float64), N); Fx = np.fft.rfft(x.astype(np.float64), N)
        cc = np.fft.irfft(Fr * np.conj(Fx), N)
        mx = 2400
        seg = np.concatenate([cc[-mx:], cc[:mx + 1]])
        k = int(np.argmax(seg)); lag = k - mx
        # shift x by lag: x_shift[t] = x[t+lag]
        xs = np.zeros(W)
        if lag >= 0:
            xs[:W - lag] = x[lag:]
        else:
            xs[-lag:] = x[:W + lag]
        gb = float(np.dot(r, xs)) / max(float(np.dot(xs, xs)), 1e-30)
        nb = gb * np.sqrt(float(np.dot(xs, xs)) / rr)
        # parabolic refine
        y0 = seg[k - 1]; y1 = seg[k]; y2 = seg[k + 1]
        d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2) if (y0 - 2 * y1 + y2) != 0 else 0.0
        rows.append({'t': round(6.0 + st / sr, 2), 'g0_db': round(10 * np.log10(max(g0 * g0, 1e-30)), 2),
                     'n0': round(float(np.dot(r, x)) / np.sqrt(den * rr), 3), 'lag': lag, 'lag_sub': round(lag + float(d), 2),
                     'gb_db': round(10 * np.log10(max(gb * gb, 1e-30)), 2), 'nb': round(float(nb), 3)})
    out['segments'].append({'key': s['key'], 'windows': rows})
    a0 = np.array([w['n0'] for w in rows]); ab = np.array([w['nb'] for w in rows])
    lags = np.array([w['lag'] for w in rows]); g0 = np.array([w['g0_db'] for w in rows]); gb = np.array([w['gb_db'] for w in rows])
    print(s['key'], 'n', len(rows), 'n0 med', round(float(np.median(a0)), 3), 'nb med', round(float(np.median(ab)), 3),
          'lag q10/50/90', np.percentile(lags, [10, 50, 90]).round(1), 'g0 med', round(float(np.median(g0)), 2), 'gb med', round(float(np.median(gb)), 2),
          'corr(n0,g0)', round(float(np.corrcoef(a0, g0)[0, 1]), 2))
json.dump(out, open(D + 'results/r46-lag-gain.json', 'w'))
