# Diagnostic (read-only): is the unexplained 71% stationary, or time-varying (other sounds) / drift?
# Alignment identical to playback/engine-spec/sound/tools/w4_bgm_bed_fit.py: m[src_lo+t] lines up with ref[a+t].
import numpy as np, wave, json
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
def load(p):
    w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); sr=w.getframerate()
    x=np.frombuffer(w.readframes(n),dtype='<i2').astype(np.float32).reshape(-1,ch)/32768.0; w.close(); return x, sr
sr=48000
fit=json.load(open(ROOT+'/playback/game-ui/work/r45/audio-b/results/r45-bgm-bed-fit.json'))
ref,_=load(ROOT+'/playback/reference/audio-supplement/wav/reference-normal-20261219-1106-full.wav')
ref=ref.mean(axis=1)
res={'schema':'r46-bgm-window-ncc/1','method':'per-5s-window zero-lag NCC at the segment alignment, plus best lag +-50 ms','segments':[]}
for s in fit['segments']:
    m,_=load(ROOT+'/playback/audio/round2/web/'+s['file'])
    m=m.mean(axis=1)
    a=s['ref_start_sample']; b=s['ref_end_sample']; pos0=s['aligned_music_start_sample']
    L=b-a; seg_m=np.zeros(L,np.float32); src_lo=a-pos0
    lo=max(0,src_lo); hi=min(len(m),src_lo+L)
    if hi>lo: seg_m[lo-src_lo:hi-src_lo]=m[lo:hi]
    R=ref[a:b]
    W=5*sr; H=2*sr
    out=[]
    for st in range(0, L-W, H):
        r=R[st:st+W]; x=seg_m[st:st+W]
        if (r*r).sum()==0 or (x*x).sum()==0: continue
        den=np.sqrt((r*r).sum()*(x*x).sum())
        c0=float((r*x).sum()/den)
        # local lag (samples) via FFT xcorr, +-48 ms
        N=1<<int(np.ceil(np.log2(2*W)))
        cc=np.fft.irfft(np.fft.rfft(r,N)*np.conj(np.fft.rfft(x,N)),N)
        mx=2304
        seg=np.concatenate([cc[-mx:],cc[:mx+1]])
        k=int(np.argmax(np.abs(seg)))
        # correlation coefficient at that lag
        if k<mx:
            xr=np.concatenate([x[-(mx-k):],x[:W-(mx-k)]]) if mx-k>0 else x
        else:
            xr=np.concatenate([x[k-mx:],x[:k-mx]]) if k-mx>0 else x
        cb=float((r*xr).sum()/np.sqrt((r*r).sum()*(xr*xr).sum()))
        out.append((round(6.0+(a-int(6.0*sr)+st)/sr,2), round(c0,3), round(cb,3), int(k-mx)))
    c0s=np.array([o[1] for o in out]); cbs=np.array([o[2] for o in out]); lags=np.array([o[3] for o in out])/48.0
    q=lambda v,p: round(float(np.percentile(v,p)),3)
    print(f"{s['key']} nwin={len(out)} zero-lag NCC q10/50/90 = {q(c0s,10)}/{q(c0s,50)}/{q(c0s,90)} | best-lag {q(cbs,10)}/{q(cbs,50)}/{q(cbs,90)} | lag ms q10/50/90 = {q(lags,10)}/{q(lags,50)}/{q(lags,90)} | lagmean {round(float(lags.mean()),2)}")
    print('   every 6th NCC(c0):', [o[1] for o in out[::6]])
    res['segments'].append({'key':s['key'],'windows':out})
json.dump(res,open(ROOT+'/playback/game-ui/work/r46/bgm-mix/results/r46-window-ncc.json','w'))
