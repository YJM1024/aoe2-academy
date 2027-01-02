# T053 · 负责人交叉核对

候选 `b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c`，保持交接件不变。五份独立题面（本地存档）只取清单中的资料。重新提取并检查五份首次答复的投影字节、内容摘要及版本对应。以下演算用于复核首轮疑问。岗位意见须由本人另交。

1. 已知研究从游戏 0 起、单倍速、当前为 5000。有效进度 0 与没有进度证明分开。单槽无进度证明仍肯定超时，双槽不能定。只把 5000 改为 5001 违反已过时间约束，应在查询层拒绝。
2. 失败后净扣 3，第二次结 5，同凭据重放仍为 8，冲正后 7。每千独立根按全部合法处理对象归一，含仅由程序处理的一根。教学请求追加预留 5 刚好触及上限，有未结金额时不出单耗，预留 6 过限。与真实用量无关。
3. 仅 beta 支持。游戏 7100 毫秒知悉可澄清，迟 1 毫秒则待补。系统 31 秒撤证后不可再用依赖它的旧单。撤无关证据不应阻断。两条时轴独立。
4. 标准双人海岸分两页取 100 和 160，两个页面都应保留待选择状态。撤权后均停。新读者合法重开可取第一页，旧第二页须刷新。

在本工作区从 009/12-wiki-data 下执行，使用本轮清单及归档首答。以下是实际命令与返回。

```sh
python3 -IBS - <<'PY'
import json,runpy,hashlib,subprocess,sys
from pathlib import Path
from copy import deepcopy
root=Path.cwd().parent
h=json.loads((root/'proof/12.json').read_bytes())['digest']
assert h=="b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c"
d=root/'reviews/12'/h[:16]
for role in 'front service data test analysis'.split():
    b=subprocess.check_output([sys.executable,'-IBS','proof/intake12.py',h,role],cwd=root)
    dig=hashlib.sha256(b).hexdigest()
    assert f'{len(b)} {dig}' in (d/'intake.md').read_text()
    a=(d/f'takeover-recv12{role}-1.md').read_text().split('---\n',1)[1]
    assert h in a and dig in a and str(len(b)) in a
    print(role,len(b),dig)
F=runpy.run_path('12F.py')
base=json.load(open('resume.json'))['request']
for slots in [1,2]:
    for p in [None,0,1999,2000,2001,5000,5001]:
        r=deepcopy(base)
        s=r['query']['context']['state']
        s['facilities']=s['facilities'][:slots]
        s['running']['progress_ms']=p
        o=F['resume_reply'](r)
        if p==5001:
            print(slots,p,o)
            assert o['status']=='invalid_request'
            continue
        t=5000+12000+(50000 if slots==1 else 30000)
        q=[t-5000,t] if p is None else [t-p]*2
        a=o['data']['hypothesis']; ok=True if q[-1]<=45000 else False if q[0]>45000 else None
        print(slots,p,o['status'],a['finish_ms'],a['feasible'])
        assert a['finish_ms']==q and a['feasible'] is ok
        assert o['status']==('unverified' if p is None else 'ok')
D=runpy.run_path('12D.py')
b=json.load(open('12D.json'))['budget']
o=D['balance'](b)
print(o)
assert o['per_thousand']==1750 and o['per_rule']==3.5 and o['net']==7 and max(v+w for k,v,w in o['trace'])==9
for n in [5,6]:
    c=deepcopy(b);c['postings'].append(['r3','reserve','c',n])
    try: t=D['balance'](c)
    except ValueError as e: print(n,e); assert n==6 and str(e)=='cap'
    else: print(n,t); assert n==5 and t['per_rule'] is None and t['held']==5 and t['per_thousand'] is None
C=runpy.run_path('12C.py')
for k in ['match','gamma']:
    for known in [7099,7100,7101]:
        raw=C['sample']()
        raw['documents']['match']['known_ms']=known
        raw['grants'][k]['revoked_at']=31
        batch=C['derive'](raw,['alpha'])
        one=D['renew'](batch,use_at=30)
        def opening(t):return D['correction'](batch,one,'Lee',one['baseline'],use_at=t)
        pair=opening(30),opening(31)
        print(k,known,pair)
        assert pair[0]==('pending' if known>7100 else 'clarify_only')
        assert pair[1]==('unavailable' if k=='match' else pair[0])
a=F['map_request'](mode='standard')
a.update(page_size=1)
first=F['reply'](a)
print(first['status'],first['data']['facts']['options'])
b=dict(a,cursor=first['next'])
second=F['reply'](b)
print(second['status'],second['data']['facts']['options'])
assert [x['data']['facts']['options'][0]['food']['value'] for x in (first,second)]==[100,160]
assert second['next'] is None
for run in (a,b):
    assert F['reply'](run,F['REVOKE'])['status']=='unavailable'
    fresh=F['reply'](dict(run,epoch=9,reader='session-B'),F['RECOVER'])
    print('new scope',fresh['status'])
    assert fresh['status']==('refresh_scope' if run==b else first['status'])
PY
```

```text
front 26316 8dbccdb62bb7726540dbbedfd49b58718ea59f6a10a4c9db4aa856cdc40393e9
service 28762 4d4e50fd67bc09a1c2673947c1e639cceb329c2ecd945cf4a28537727e006e13
data 13784 fec5ba908d3ea0aa765cfec291d7b13453c4bbe1638698047c83394fb20465ae
test 26931 306ad4b7d97d4b6ea9b35067915f43c714494a26bd5805b4255a78e766f72a66
analysis 11699 d1161a79303fae43e67fda49e69fff1f674d4e2b3c708febf571605246831fa3
1 None unverified [62000, 67000] False
1 0 ok [67000, 67000] False
1 1999 ok [65001, 65001] False
1 2000 ok [65000, 65000] False
1 2001 ok [64999, 64999] False
1 5000 ok [62000, 62000] False
1 5001 {'schema': 1, 'request': 'resume-01', 'status': 'invalid_request'}
2 None unverified [42000, 47000] None
2 0 ok [47000, 47000] False
2 1999 ok [45001, 45001] False
2 2000 ok [45000, 45000] True
2 2001 ok [44999, 44999] True
2 5000 ok [42000, 42000] True
2 5001 {'schema': 1, 'request': 'resume-01', 'status': 'invalid_request'}
{'trace': [['r1', 0, 8], ['f1', 3, 0], ['r2', 3, 6], ['f2', 8, 0], ['j1', 7, 0]], 'net': 7, 'held': 0, 'exceptions': [], 'per_thousand': 1750.0, 'per_rule': 3.5}
5 {'trace': [['r1', 0, 8], ['f1', 3, 0], ['r2', 3, 6], ['f2', 8, 0], ['j1', 7, 0], ['r3', 7, 5]], 'net': 7, 'held': 5, 'exceptions': [], 'per_thousand': None, 'per_rule': None}
6 cap
match 7099 ('clarify_only', 'unavailable')
match 7100 ('clarify_only', 'unavailable')
match 7101 ('pending', 'unavailable')
gamma 7099 ('clarify_only', 'clarify_only')
gamma 7100 ('clarify_only', 'clarify_only')
gamma 7101 ('pending', 'pending')
choose_identity [{'option': 'small', 'width': 80, 'height': 80, 'food': {'value': 100, 'unit': 'food', 'step': 1}}]
choose_identity [{'option': 'wide', 'width': 96, 'height': 80, 'food': {'value': 160, 'unit': 'food', 'step': 1}}]
new scope choose_identity
new scope refresh_scope
```
