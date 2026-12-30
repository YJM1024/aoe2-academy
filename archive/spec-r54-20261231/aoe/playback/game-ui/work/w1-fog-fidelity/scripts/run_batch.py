#!/usr/bin/env python3
"""Run capture jobs (label, app, query, port) with a fixed thread pool; args passed as a list (no shell quoting)."""
import subprocess, sys, concurrent.futures, time
from pathlib import Path
W=Path(__file__).resolve().parents[1]
JOBS=[('base','variants/base.js','',54448),('oogfix','variants/oogfix.js','',54449),
 ('fogshift','variants/fog-shift.js','',54450),('fogshifttone','variants/fog-shift-tone.js','',54451),
 ('fogshifttonesmooth','variants/fog-shift-tone-smooth.js','',54452),('oogsmooth','variants/fog-oog-smooth.js','',54453),
 ('oogtonesmooth','variants/fog-oog-tone-smooth.js','',54454),('oogshiftsmooth','variants/fog-oog-shift-smooth.js','',54455),
 ('gatedsmooth','variants/fog-gated-smooth.js','',54456),('gatedtone','variants/fog-gated-tone.js','',54457),
 ('gatedtonesmooth','variants/fog-gated-tone-smooth.js','',54458),('fogtonesmooth','variants/fog-tone-smooth.js','',54459),
 ('fogsmooth','variants/fog-smooth.js','',54460),('gated','variants/fog-gated.js','',54461),
 ('fogshiftsmooth','variants/fog-shift-smooth.js','',54462),('fogp1','variants/base.js','fogp=p1',54463),
 ('gatedtonesmoothp1','variants/fog-gated-tone-smooth.js','fogp=p1',54464)]
def run(j):
    l,a,q,port=j; t=time.time()
    r=subprocess.run([str(W/'scripts/run_one.sh'),l,a,q or '-','-',str(port)],capture_output=True,text=True)
    return (l,r.returncode,round(time.time()-t,1),(r.stdout or '').strip().splitlines()[-1:] )
if __name__=='__main__':
    only=sys.argv[1:] 
    js=[j for j in JOBS if not only or j[0] in only]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for l,rc,dt,tail in ex.map(run,js): print(f'{l:22s} rc={rc} {dt:5.1f}s {tail}')
