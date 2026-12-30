# Diagnostic: fine-grained (0.25 s hop, 1 s window) LS gain + NCC around candidate duck events.
# Purpose: check whether observed gain dips match a −15 dB duck with 500 ms InvSCurve fades (bus 930427193).
import numpy as np, wave, json
ROOT='/Users/yangjunmin/dsh-workspaces/aoe'
def load(p):
    w=wave.open(p); n=w.getnframes(); ch=w.getnchannels(); sr=w.getframerate()
    x=np.frombuffer(w.readframes(n),dtype='<i2').astype(np.float32).reshape(-1,ch)/32768.0; w.close(); return x, sr
sr=48000
fit=json.load(open(ROOT+'/playback/game-ui/work/r45/audio-b/results/r45-bgm-bed-fit.json'))
ref,_=load(ROOT+'/playback/reference/audio-supplement/wav/reference-normal-20261219-1106-full.wav'); ref=ref.mean(axis=1)
def trace(seg_key, t0, t1, W=1.0, H=0.25):
    s=[x for x in fit['segments'] if x['key']==seg_key][0]
    m,_=load(ROOT+'/playback/audio/round2/web/'+s['file']); m=m.mean(axis=1)
    a=s['ref_start_sample']; b=s['ref_end_sample']; pos0=s['aligned_music_start_sample']; L=b-a
    seg_m=np.zeros(L,np.float32); lo=max(0,a-pos0); hi=min(len(m),a-pos0+L)
    seg_m[lo-(a-pos0):hi-(a-pos0)]=m[lo:hi]
    out=[]; st=int(t0*sr)
    while st+int(W*sr)<min(L,int(t1*sr)):
        r=ref[a+st:a+st+int(W*sr)].astype(np.float64); x=seg_m[st:st+int(W*sr)].astype(np.float64)
        den=float(np.dot(x,x)); rr=float(np.dot(r,r))
        if den>0 and rr>0:
            g=float(np.dot(r,x))/den; ncc=float(np.dot(r,x))/np.sqrt(den*rr)
            out.append((round(6.0+st/sr,2), round(10*np.log10(max(g*g,1e-30)),2), round(ncc,3), round(10*np.log10(rr/len(r)),1), round(10*np.log10(den/len(x)),1)))
        st+=int(H*sr)
    return out
tr=trace('B',60.0,72.0)
print('t  gain_dB  ncc  ref_dB  music_dB')
for row in tr: print(f"{row[0]:7.2f} {row[1]:7.2f} {row[2]:5.3f} {row[3]:7.1f} {row[4]:7.1f}")
# also around 136-140
print('--- B 135-140')
for row in trace('B',135.0,140.0): print(f"{row[0]:7.2f} {row[1]:7.2f} {row[2]:5.3f} {row[3]:7.1f} {row[4]:7.1f}")
