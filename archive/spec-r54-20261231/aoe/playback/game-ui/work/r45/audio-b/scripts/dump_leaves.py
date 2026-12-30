import json
m=json.load(open('playback/engine-spec/metrics/replica-metrics-v2.20.json'))
out=[]
for dim in ['audio','acceptance']:
    d=m[dim]
    for g in d['groups']:
        for leaf in g.get('leaves',[]):
            out.append((dim,g.get('id') or g.get('name'),leaf))
print('total',len(out))
print('leaf keys sample:', list(out[0][2].keys()))
for dim,gname,leaf in out:
    lid=leaf.get('id')
    if lid not in ('B1','B2','B3a','B3b','B4a','B4b','B5a','B5b','B6','E2','E3'): continue
    print('\n###',dim,gname,lid)
    for k,v in leaf.items():
        s=json.dumps(v,ensure_ascii=False)
        print(f'[{k}]', s if len(s)<2500 else s[:2500]+'…')
