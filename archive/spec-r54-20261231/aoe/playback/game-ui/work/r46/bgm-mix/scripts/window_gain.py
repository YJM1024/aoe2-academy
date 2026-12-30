# Diagnostic (read-only): per-window least-squares gain (dB) of music bed in the reference recording.
# Reveals non-stationary mixing: fades, ducking (e.g. narration ducking −15 dB), track switches.
import numpy as np, wave, json
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
def load(p):
    w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); sr=w.getframerate()
    x=np.frombuffer(w.readframes(n),dtype='<i2').astype(np.float32).reshape(-1,ch)/32768.0; w.close(); return x, sr
sr=48000
fit=json.load(open(ROOT+'/playback/game-ui/work/r45/audio-b/results/r45-bgm-bed-fit.json'))
ref,_=load(ROOT+'/playback/reference/audio-supplement/wav/reference-normal-20261219-1106-full.wav')
ref=ref.mean(axis=1)
out={'schema':'r46-bgm-window-gain/1','method':'per-window least-squares gain of aligned music in reference; dB=10log10(g^2); windows 5s step 2s','segments':[]}
for s in fit['segments']:
    m,_=load(ROOT+'/playback/audio/round2/web/'+s['file']); m=m.mean(axis=1)
    a=s['ref_start_sample']; b=s['ref_end_sample']; pos0=s['aligned_music_start_sample']
    L=b-a; seg_m=np.zeros(L,np.float32); src_lo=a-pos0
    lo=max(0,src_lo); hi=min(len(m),src_lo+L)
    seg_m[lo-src_lo:hi-src_lo]=m[lo:hi]
    R=ref[a:b]
    W=5*sr; H=2*sr
    rows=[]
    for st in range(0, L-W+1, H):
        r=R[st:st+W].astype(np.float64); x=seg_m[st:st+W].astype(np.float64)
        den=float(np.dot(x,x)); refe=float(np.dot(r,r))
        if den==0 or refe==0: continue
        g=float(np.dot(r,x))/den
        res=r-g*x
        rows.append((round(6.0+(a-int(6.0*sr)+st)/sr,2),
                     round(10*np.log10(max(g*g,1e-30)),2),
                     round(10*np.log10(refe/W),2),
                     round(10*np.log10(den/W),2),
                     round(1-float(np.dot(res,res))/refe,3)))
    gs=[r[1] for r in rows]
    print(s['key'], 'gain dB q10/50/90', np.percentile(gs,[10,50,90]).round(2), 'min', min(gs), 'at', rows[int(np.argmin(gs))][0], 'max', max(gs))
    print('   t:g:', ' '.join(f"{r[0]}:{r[1]}" for r in rows[::3]))
    out['segments'].append({'key':s['key'],'windows':[{'t':r[0],'g_db':r[1],'ref_db':r[2],'music_db':r[3],'local_expl':r[4]} for r in rows]})
json.dump(out,open(ROOT+'/playback/game-ui/work/r46/bgm-mix/results/r46-window-gain.json','w'))
