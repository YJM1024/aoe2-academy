#!/usr/bin/env python3
import json, os, subprocess, sys, time, shutil
V2 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(V2, 'scripts')
LABEL_BASE = 'final-9c5c2cca-v2'
NEED = 5; MAX_ATTEMPTS = 14
env = {k: v for k, v in os.environ.items() if 'proxy' not in k.lower()}
env.update({'NO_PROXY': '127.0.0.1,localhost', 'no_proxy': '127.0.0.1,localhost', 'NODE_USE_ENV_PROXY': '0'})
valid = 0
log = []
for k in range(1, MAX_ATTEMPTS + 1):
    if valid >= NEED: break
    label = f'{LABEL_BASE}-a{k:02d}'
    shot = os.path.join(V2, 'results', 'perf', f'shot-{label}.png')
    lp = os.path.join(V2, 'logs', f'perf-v2-a{k:02d}.log')
    t0 = time.time()
    with open(lp, 'w') as lf:
        p = subprocess.run(['node', os.path.join(SCRIPTS, 'bench-final.mjs'), '--label', label, '--app', os.path.join(V2, 'snapshot', 'app.js'), '--shot', shot], cwd=V2, env=env, stdout=lf, stderr=subprocess.STDOUT)
    jp = os.path.join(V2, 'results', 'perf', f'{label}.json')
    info = {'attempt': k, 'label': label, 'rc': p.returncode, 'wallSec': round(time.time()-t0, 1)}
    if os.path.exists(jp):
        r = json.load(open(jp)); tr = r.get('interp', {}).get('trace', [])
        info['nodeWindowMs'] = r.get('windowMs')
        info['pagePlayWindowMs'] = round(r['pause']['pauseMs'] - tr[0]['ms'], 1) if tr and r.get('pause') else None
        info['draws'] = r.get('render', {}).get('drawCountInWindow')
        info['trueMs'] = r.get('render', {}).get('trueDrawMsPerDraw')
        info['rafP50'] = r.get('raf', {}).get('intervalsMs', {}).get('p50') if r.get('raf', {}).get('intervalsMs') else None
        info['rafP90'] = r.get('raf', {}).get('intervalsMs', {}).get('p90') if r.get('raf', {}).get('intervalsMs') else None
        info['active'] = r.get('interp', {}).get('activePaintRate')
        info['playingDraws'] = r.get('interp', {}).get('playingDraws')
        info['activeDraws'] = r.get('interp', {}).get('activeDraws')
        info['fogDelta'] = r.get('fog', {}).get('delta')
        info['fogBefore'] = {x: r.get('fog', {}).get('before', {}).get(x) for x in ['mode', 'policy', 'fallback', 'fetchErrors', 'failed', 'applies', 'currentCached']}
        info['shotSha'] = (r.get('shot') or {}).get('sha256')
        info['errors'] = len(r.get('consoleErrors', [])); info['fatal'] = r.get('fatal')
        win = info['pagePlayWindowMs']; info['valid'] = (p.returncode == 0 and not r.get('fatal') and info['errors'] == 0 and win is not None and 5850 <= win <= 6300 and r.get('fog', {}).get('before', {}).get('mode') == 'live' and r.get('fog', {}).get('after', {}).get('mode') == 'live')
        if info['valid']:
            valid += 1
            info['validIndex'] = valid
            # canonical copy: keep raw attempts too, copy valid to r{valid}
            for s in ('json', 'png'):
                if s == 'json':
                    shutil.copyfile(jp, os.path.join(V2, 'results', 'perf', f'{LABEL_BASE}-r{valid}.json'))
                elif os.path.exists(shot):
                    shutil.copyfile(shot, os.path.join(V2, 'results', 'perf', f'shot-{LABEL_BASE}-r{valid}.png'))
            shutil.copyfile(lp, os.path.join(V2, 'logs', f'perf-v2-r{valid}.log'))
        info['loadavgEnd'] = r.get('loadavgAtEnd')
    log.append(info)
    print(json.dumps(info, ensure_ascii=False), flush=True)
    with open(os.path.join(V2, 'results', 'perf', '_driver_log.json'), 'w') as f: json.dump({'valid': valid, 'need': NEED, 'attempts': log}, f, indent=1)
print('VALID', valid, '/', NEED, 'attempts', len(log))
sys.exit(0 if valid >= NEED else 2)
