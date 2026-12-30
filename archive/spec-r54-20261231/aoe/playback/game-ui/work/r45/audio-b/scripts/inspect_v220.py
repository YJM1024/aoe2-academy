import json
m=json.load(open('playback/engine-spec/metrics/replica-metrics-v2.20.json'))
print(list(m.keys()))
leaves=m.get('leaves') or m.get('leafScores') or m.get('leaf_scores')
print(type(leaves), len(leaves) if leaves is not None else None)
if leaves is None:
    # print top-level types
    for k,v in m.items():
        print(k, type(v).__name__, (len(v) if hasattr(v,'__len__') else ''))
