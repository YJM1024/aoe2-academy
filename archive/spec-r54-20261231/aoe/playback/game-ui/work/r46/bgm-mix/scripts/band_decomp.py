# Diagnostic: per-band energy share of reference recording vs B5b residual model.
# Read-only inputs; no fitting, reuses R45 segment lags/gains from r45-bgm-bed-fit.json.
import numpy as np, wave, json, sys, os
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
def load(p):
    w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); sr=w.getframerate()
    x=np.frombuffer(w.readframes(n),dtype='<i2').astype(np.float32).reshape(-1,ch)/32768.0; w.close(); return x, sr
fit=json.load(open(ROOT+'/playback/game-ui/work/r45/audio-b/results/r45-bgm-bed-fit.json'))
print(type(fit), list(fit)[:20] if isinstance(fit,dict) else len(fit))
