#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R51 audio-b: four-BGM bed fit against the existing reference recording.

Copied from work/r49/audio-b/scripts/recheck_bgm_bed_fit.py; only output path, schema/round tag,
output file name and the embedded baseline helper changed (R51 rerun on app.js 2ec6dd0a).

Reads (all workspace WAVs, no game binaries, no network, no playback):
  - playback/reference/audio-supplement/wav/reference-normal-20261219-1106-full.wav  (720.772 s, 48 kHz stereo)
  - playback/audio/round2/web/music-{A,B,C,D}-*.wav  (four confirmed BGM decodes)
  - playback/audio/round2/analysis/evidence/music-timeline-final.json (measured audio intervals)

For each BGM segment:
  * coarse lag search via FFT cross-correlation of a 10 s mid-track excerpt against the reference,
  * per-segment least-squares scalar gain g (reference ~= g * music),
  * normalised correlation over the whole segment, RMS of reference / estimate / residual,
  * energy-explained fraction.
This is a *music-bed* measurement only. It is not an auditory test and not a 1:1 acceptance:
residual includes SFX, ambience and any mix mismatch.

Run with the numpy-enabled runtime python:
  ~/.dsh/dsh-runtimes/dsh-primary-runtime/dependencies/python/bin/python3 tools/w4_bgm_bed_fit.py
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import sys
import time
import wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import r51baseline as r49baseline

import numpy as np

WS = "/Users/yangjunmin/dsh-workspaces/aoe"
OUT = WS + "/playback/game-ui/work/r51/audio-b/results/r51-bgm-bed-fit.json"
REF = os.path.join(WS, "playback", "reference", "audio-supplement", "wav",
                   "reference-normal-20261219-1106-full.wav")
WEB = os.path.join(WS, "playback", "audio", "round2", "web")
TIMELINE = os.path.join(WS, "playback", "audio", "round2", "analysis", "evidence",
                        "music-timeline-final.json")
OUT = os.path.join(WS, "playback/game-ui/work/r51/audio-b/results", "r51-bgm-bed-fit.json")


def read_wav(path: str):
    with wave.open(path, "rb") as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    assert sw == 2, (path, sw)
    a = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch)
    return a, sr, ch


def db(x: float) -> float:
    return float(10.0 * np.log10(max(x, 1e-20)))


def main() -> None:
    t0 = time.time()
    _h = hashlib.sha256(open(os.path.join(WS, "playback/game-ui/public/app.js"), "rb").read()).hexdigest()
    assert _h == "2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d", "default app.js is not 2ec6dd0a: " + _h
    print("APP_JS_SHA_ASSERT_OK", _h, flush=True)
    ref, sr, ch = read_wav(REF)
    ref_mono = ref.mean(axis=1) if ref.ndim > 1 else ref
    nref = len(ref_mono)
    files = sorted(glob.glob(os.path.join(WEB, "music-[ABCD]-*.wav")))
    assert len(files) == 4, files
    # measured audio-clock intervals (seconds) from the round2 follow-up; verified below by lag
    segs = {"A": (6.0, 41.3), "B": (41.3, 323.3), "C": (323.3, 571.1), "D": (571.1, nref / sr)}
    out = {"schema": "aoe2de-r51-bgm-bed-fit/1",
           "round": "R51",
           "baseline": r49baseline.collect(),
           "generated_by": "playback/game-ui/work/r51/audio-b/scripts/recheck_bgm_bed_fit.py",
           "inputs": {"reference": os.path.relpath(REF, WS), "reference_sr": sr, "reference_channels": ch,
                      "reference_samples": nref, "reference_duration_s": round(nref / sr, 3),
                      "music_files": [os.path.basename(f) for f in files],
                      "segments_source": "playback/audio/round2/analysis/REFERENCE-AUDIO-FOLLOWUP.md §1 (measured audio clock)"},
           "segments": []}
    tot_ref_e = tot_res_e = 0.0
    for f in files:
        key = os.path.basename(f).split("-")[1]
        m, msr, mch = read_wav(f)
        assert msr == sr, (f, msr)
        mm = m.mean(axis=1) if m.ndim > 1 else m
        s0, s1 = segs[key]
        a = int(round(s0 * sr))
        b = min(int(round(s1 * sr)), nref)
        rseg = ref_mono[a:b]
        # coarse lag: 10 s excerpt starting 20% into the music, search +-3 s around segment start
        ex_len = min(int(10 * sr), len(mm))
        ex0 = min(int(0.2 * len(mm)), len(mm) - ex_len)
        ex = mm[ex0:ex0 + ex_len]
        buf0 = max(0, a - 3 * sr)
        buf1 = min(nref, a + 3 * sr + ex0 + ex_len)
        buffer = ref_mono[buf0:buf1]
        nfft = 1 << int(np.ceil(np.log2(len(buffer) + ex_len)))
        cc = np.fft.irfft(np.fft.rfft(buffer, nfft) * np.conj(np.fft.rfft(ex, nfft)), nfft)
        cc = cc[:len(buffer) - ex_len + 1]
        k = int(np.argmax(cc))
        pos0 = buf0 + k - ex0           # reference sample aligned with m[0]
        lag_ms = (pos0 - a) / sr * 1000.0
        # build aligned music for the whole segment [a,b)
        L = b - a
        seg_m = np.zeros(L, dtype=np.float32)
        src_lo = a - pos0
        lo = max(0, src_lo)
        hi = min(len(mm), src_lo + L)
        if hi > lo:
            seg_m[lo - src_lo:hi - src_lo] = mm[lo:hi]
        # least squares gain on aligned overlap
        num = float(np.dot(rseg, seg_m))
        den = float(np.dot(seg_m, seg_m))
        g = num / den if den > 0 else 0.0
        res = rseg - g * seg_m
        ref_e = float(np.dot(rseg, rseg))
        res_e = float(np.dot(res, res))
        est_e = float(np.dot(g * seg_m, g * seg_m))
        ncc = float(num / np.sqrt(max(den * ref_e, 1e-20)))
        seg = {"key": key, "file": os.path.basename(f), "music_duration_s": round(len(mm) / sr, 3),
               "music_channels": mch,
               "audio_interval_s": [round(s0, 3), round(s1, 3)],
               "ref_start_sample": a, "ref_end_sample": b,
               "aligned_music_start_sample": int(pos0), "lag_ms": round(lag_ms, 3),
               "fit_gain_linear": round(g, 5), "fit_gain_db": round(db(g * g), 3),
               "ncc": round(ncc, 4),
               "ref_rms_dbfs": round(db(ref_e / L), 2),
               "music_rms_dbfs": round(db(den / L), 2),
               "estimated_music_rms_dbfs": round(db(est_e / L), 2),
               "residual_rms_dbfs": round(db(res_e / L), 2),
               "energy_explained_fraction": round(1.0 - res_e / ref_e, 4),
               "energy_reduction_db": round(10 * np.log10(ref_e / max(res_e, 1e-20)), 2)}
        out["segments"].append(seg)
        tot_ref_e += ref_e
        tot_res_e += res_e
    out["overall"] = {"modeled_span_s": [6.0, round(nref / sr, 3)],
                      "ref_rms_dbfs": round(db(tot_ref_e / sum(int(round((min(b, nref) - a))) for a, b in
                            [ (int(6.0*sr), int(41.3*sr)), (int(41.3*sr), int(323.3*sr)), (int(323.3*sr), int(571.1*sr)), (int(571.1*sr), nref) ])), 2),
                      "residual_rms_dbfs": round(db(tot_res_e / sum((min(int(round(segs[k][1]*sr)), nref) - int(round(segs[k][0]*sr))) for k in "ABCD")), 2),
                      "energy_explained_fraction": round(1.0 - tot_res_e / tot_ref_e, 4),
                      "energy_reduction_db": round(10 * np.log10(tot_ref_e / max(tot_res_e, 1e-20)), 2)}
    # 0-6 s lead-in: what the BGM bed does not explain at all
    pre = ref_mono[:int(6.0 * sr)]
    out["lead_in_0_6s"] = {"ref_rms_dbfs": round(db(float(np.dot(pre, pre)) / len(pre)), 2),
                           "note": "no confirmed BGM; not modeled"}
    out["verdict"] = ("four BGM segments were independently re-aligned and least-squares fitted to the reference; "
                      "this is a waveform/model measurement of the music bed, not a listening test, not SFX verification, "
                      "and not 1:1 acceptance. Residual contains SFX/ambience plus any gain/eQ/mix mismatch.")
    out["elapsed_s"] = round(time.time() - t0, 1)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for s in out["segments"]:
        print(s["key"], "lag_ms", s["lag_ms"], "gain_db", s["fit_gain_db"], "ncc", s["ncc"],
              "ref", s["ref_rms_dbfs"], "res", s["residual_rms_dbfs"], "expl", s["energy_explained_fraction"])
    print("overall", out["overall"], "lead_in", out["lead_in_0_6s"], "elapsed", out["elapsed_s"])


if __name__ == "__main__":
    main()
