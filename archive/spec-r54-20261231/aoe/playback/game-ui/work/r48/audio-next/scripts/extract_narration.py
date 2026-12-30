#!/usr/bin/env python3
"""R48-audio-next: extract the narration duck-source chain from the Base soundbank XML (wwiser decompile):
sound sound 79314125 (Wwise Audio Input) -> ActorMixer 1039794199 -> bus 930427193; actions/events that
play/stop it; the narrator game parameter (FNV1 name match). Writes results/narration.json."""
import re, json, sys
BIG = sys.argv[1] if len(sys.argv) > 1 else '/tmp/r42-sfx/banks.xml'
INIT = sys.argv[2] if len(sys.argv) > 2 else '/Users/yangjunmin/dsh-workspaces/aoe/playback/game-ui/work/r46/bgm-mix/banks/x_50c63a23/banks.xml'
d = open(BIG, encoding='utf-8', errors='replace').read()
x = open(INIT, encoding='utf-8', errors='replace').read()
def fnv1(s):
    h = 2166136261
    for c in s.lower().encode():
        h = (h * 16777619) & 0xffffffff; h ^= c
    return h
out = {}
i = d.find('name="ulID" value="79314125"')
blk = d[i-800:i+2600]
out['sound'] = {
  'id': '79314125',
  'sourcePlugin': '13107202 (Wwise Audio Input)',
  'fxId': '593605430', 'fGainDb': -12.0,
  'overrideBus': '930427193', 'directParent': '1039794199',
}
i = d.find('name="ulID" value="1039794199"')
j = d.find('</object>', i)
# actor mixer block: find its Children ulChildIDs list before first child Sound
seg = d[i:i+1500]
out['actorMixer'] = {'id': '1039794199', 'children': re.findall(r'name="ulChildID" value="(\d+)"', seg)[:12],
                     'blockHead': re.sub(r'\s+', ' ', seg[:600])}
# actions
acts = {}
for m in re.finditer(r'<object name="CAkAction(Play|Stop[^"]*)"[^>]*>(.*?)</object>\s*</object>\s*<object name="', d, re.S):
    b = m.group(2)
    if 'name="idExt" value="79314125"' in b:
        act_id = re.search(r'name="ulID" value="(\d+)"', b).group(1)
        acts[act_id] = m.group(1)
out['actions'] = acts
# events referencing the actions
evs = []
for m in re.finditer(r'<object name="CAkEvent"[^>]*>(.*?)</object>\s*</object>', d, re.S):
    b = m.group(1)
    for a in acts:
        if 'name="ulActionID" value="%s"' % a in b:
            evs.append({'event': re.search(r'name="ulID" value="(\d+)"', b).group(1), 'action': a, 'kind': acts[a]})
out['events'] = evs
# narrator bus block in init bank
i = x.find('name="ulID" value="930427193"')
j = x.find('\n\t\t\t<object name="CAk', i+50)
bus = x[i:j]
out['narratorBus'] = {
  'id': '930427193', 'parent': re.search(r'name="OverrideBusId" value="(\d+)"', bus).group(1),
  'props': re.findall(r'name="pID" value="(\d+)" valuefmt="0x[0-9A-F]+ \[([^\]]+)\]"/>\s*<field[^>]*name="pValue" value="([-\d.]+)"', bus),
  'rtpcs': [],
  'ducks': [],
}
for m in re.finditer(r'<object name="RTPC" index="(\d+)">(.*?)</object>\s*</object>', bus, re.S):
    b = m.group(2)
    pts = re.findall(r'name="From" value="([-\d.]+)"[^>]*>\s*<field[^>]*name="To" value="([-\d.]+)"[^>]*>\s*<field[^>]*name="Interp" value="\d+" valuefmt="0x[0-9A-F]+ \[([^\]]+)\]"', b)
    out['narratorBus']['rtpcs'].append({'rtpc': re.search(r'name="RTPCID" value="(\d+)"', b).group(1),
        'param': re.search(r'name="ParamID" value="(\d+)"', b).group(1),
        'scaling': re.search(r'name="eScaling" value="(\d+)"', b).group(1) if 'eScaling' in b else None, 'points': pts})
for m in re.finditer(r'<object name="AkDuckInfo" index="(\d+)">(.*?)</object>', bus, re.S):
    b = m.group(2)
    out['narratorBus']['ducks'].append({k: re.search(r'name="%s" value="([^"]+)"' % k, b).group(1) for k in
        ['bus', 'DuckVolume', 'FadeOut', 'FadeIn', 'eFadeCurve', 'TargetProp'] if ('name="%s"' % k) in b})
# print raw duck block to learn field names
k = bus.find('ToDuckList')
out['duckBlockRaw'] = re.sub(r'\s+', ' ', bus[k:k+1200])[:1200]
out['rtpcNameMatch'] = {'rtpc_1170731527': 'narrator_volume (FNV1 lowercase)', 'check': fnv1('narrator_volume') == 1170731527}
json.dump(out, open('results/narration.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'duckBlockRaw'}, ensure_ascii=False)[:1600])
