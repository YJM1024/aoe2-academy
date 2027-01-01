# 20C 前端作者自查

017 r1 · T006、T008 · FR05 / SC02　[前端](../frontend.md) · [导航](../contracts/navigation.json) · [服务](../contracts/api.json)

**范围。** 我编写了前端设计与导航例。以下为作者对照和静态复算，独立复核、八视图浏览器走查、正式 React 工程与设备验收另计。

| 所查条件 | 实得和边界 |
|---|---|
| 公共字典 | 对照 core、api 解析 18 对导航请求与响应，12 对 200，6 对错误。九次主线、工坊一组来源和两条独立去向、六个独立变例分别计数。初查发现外部类型名带 navigation 前缀，复算按同名字典解析。首次链接检查时本记录尚未写入，落盘后重新核 |
| 连续回程 | n4 交 bm，n7 交 br，n8 用 br 回原局并轮换为 bm2，n9 用 bm2 回原查询。原窗与镜头只在受控帧。前端以新位置键重取。e1 保局清选，e2 两键 400，e3 撤权 404，e4 旧父键 404，e5 原权仍在代次失效 409，e6 合法未用键到期 422 |
| 同刻工坊 | 初读仅按页、用途及对象会合并不同组。改后两个已证锚得独立标签和键对，2100 毫秒第 1、2 组的样本分别为 120、90 木。按第二对查到 90，错配第一对来处与第二对目标无法匹配，预期 404。另核 g1 发生序 2、送达序改 3 后排除 |
| 认领、重放与追代 | 核 C1 / C2 / C3 同为 rc1、修订 4。只有 C2 带 receipt_only。C4 失权拒绝。C6 未确定，C7、C11 复查封代的下一代分别为 2、3，C12 查得已受理 rc2。根据前端第 3 节，迟到代 2 不覆盖 3，旧递交被拦只查账 |
| 令牌和排版 | 纸面、夜蓝说明字对比各约 6.57、9.08，必要边界各约 4.14、5.13。1440 宽按 64 + 48 + 232 + 744 + 352 = 1440，390 宽按 32 + 358 = 390。只验纯色值和给定宽度的设计计算 |
| 失效时序 | 原稿误把服务提交等同本地知悉。已逐项改为服务撤销后禁新放行、端上显示复核、清除优先、已放行确认在途单列。n1/n4/n7 的 scope1、s-r、s-d 各查一条绑定，同链逐代封，另有权 gr2 独立。核 Control/v1 中 n1 的 Check 绑定与 Clear 后 deny。sync 仅布尔提示，true 整视图作废重读，不能猜局部差异 |

**复核限制。** 下列脚本检查给定消息的结构、样本关联、列出的不变量、前端文档链接的文件和配色。响应为设计样本。未运行 HTTP、受控传输、数据库或渲染器，未实测跨端权限传播、计时、真实屏幕、键盘、读屏或网络内容。到期、禁止线和错误顺序按设计走查。真实联验要额外注入撤前已发包、撤前已发显示确认、Clear 先到和失联四种顺序，核客户端真正可见范围。

## 从 017 目录复算

使用 Python 3，不加优化参数。以下只读内存检查，单独运行检查块即可。

```python
from pathlib import Path
import json, re
from datetime import datetime
def unique(pairs):
    assert len(dict(pairs)) == len(pairs)
    return dict(pairs)
def local(fields):
    return {k:t.split('navigation.')[-1] for k,t in fields.items()}
def read(name):
    return json.loads(Path('contracts',name+'.json').read_text(), object_pairs_hook=unique)
nav, api, core = map(read, ['navigation','api','core'])
v = api['v2']
d = nav['types']
assert nav['wire']['base'] == v['base']
for key in ('Page','Mode','Option'):
    assert d[key] == v['types'][key]
for key in ('navigation_options','prepare_handoff'):
    o = v['operations'][key]
    assert not o['list'] and local(o['in'])==d[key]['input']
    assert d[key]['data']=={**v['paths']['queries']['out'], **o['out']}
assert d['Open']==v['paths']['views']['in']
assert d['Opened']==local(v['paths']['views']['out'])
for name,value in nav['rules']['ttl_seconds_max'].items():
    assert value == api['transport'][dict(navigation_options='options',handoff_key='handoff',return_key='return').get(name,name)+'_seconds']
types = {**core['types'], **v['types'], **d}
def check(obj,t):
    if isinstance(t,dict):
        assert isinstance(obj,dict)
        assert {k for k in t if not k.endswith('?')} <= obj.keys() <= {k.rstrip('?') for k in t},obj
        for k,x in obj.items():
            check(x,t.get(k,t.get(k+'?')))
    elif isinstance(t,list):
        assert obj in t
    elif t.endswith('[]'):
        assert isinstance(obj,list)
        for x in obj: check(x,t[:-2])
    elif t=='Key':
        assert isinstance(obj,str) and obj
    elif t in ('Count','Pos'):
        assert type(obj) is int and int(t=='Pos')<=obj<2**53
    elif t=='Utc':
        assert re.fullmatch(r'.{19}\.\d{3}Z',obj)
        datetime.strptime(obj,'%Y-%m-%dT%H:%M:%S.%fZ')
    else:
        check(obj,types[t])
w = nav['workshop']
steps = nav['exchanges'] + nav['independent_cases'] + [w['source']] + w['branches']
used=set()
for step in steps:
    q,a = step['request'],step['response']
    r=q['request_id']
    assert r not in used
    used.add(r)
    h=step.get('http',200)
    for k in types['Request']: assert q[k]==a[k]
    expected={**types['Request']}
    if 'query' in q:
        expected.update(types['View'],query='Query',input=d[q['query']]['input'])
        data=d[q['query']]['data']
    else:
        expected.update(d['Open'])
        assert ('handoff_key' in q and 'return_key' in q)==(h==400)
        data='Opened'
    check(q,expected)
    if h!=200:
        assert set(a)==set(types['Request'])|{'status','reason','remedy'}
        err=api['errors'][a['status']]
        assert [h,a['reason'],a['remedy']] in (err if type(err[0]) is list else [err])
        continue
    check(a,{**types['Request'],**types['View'],'status':['ok'],'actions':'Query[]','data':data})
    assert a['actions']==[k for k in types['Query'] if k in a['actions']]
    b=a['data']
    if 'query' in q:
        for k in types['View']: assert a[k]==q[k]
    else:
        assert b['page']==q['page'] and b['purpose']==q['purpose']
        anchor=b.get('anchor',{})
        if b['mode']=='anchor_lost': assert r=='e1' and anchor['focus_ref']['kind']=='14'
        else: assert bool(anchor)==(b['mode']!='select')
        if anchor:
            keys=anchor['control_keys']
            pos=anchor['position']
            assert len(keys)==len(set(keys))<=256
            assert set(pos['expanded_keys'])<=set(keys)
            assert 'focus_key' not in pos or pos['focus_key'] in keys
        assert sum(k.startswith('return_') for k in anchor) in (0,4)
x=nav['exchanges']
for i in (1,4):
    op=x[i]['response']['data']['options'][0]
    p=x[i+1]['request']['input']
    assert all(op[k]==p[k] for k in ('to','purpose','origin_key','target_key'))
    assert set(p['position']['expanded_keys']+[p['position']['focus_key']])<=set(op['control_keys'])
    assert x[i+2]['request']['handoff_key']==x[i+1]['response']['data']['handoff_key']
    assert x[i+2]['response']['data']['anchor']['focus_ref']==op['focus_ref']
for i in (6,7):
    ar=x[i]['response']['data']['anchor']
    for k in ('page','purpose'): assert ar['return_'+k]==x[i+1]['request'][k]
    assert ar['return_key']==x[i+1]['request']['return_key']
assert x[3]['response']['data']['anchor']['return_key'] != x[7]['response']['data']['anchor']['return_key']
assert not 'return_key' in x[-1]['response']['data']['anchor']
assert [a['request']['epoch'] for a in x]==[2,2,2,3,3,3,4,5,6]
assert [a['http'] for a in nav['independent_cases']]==[200,400,404,404,409,422]
def pair(a):return a['origin_key'],a['target_key']
opts=w['source']['response']['data']['options']
assert len(opts)==len(set(x['target_label'] for x in opts))==2
assert opts[0]['focus_ref']==opts[1]['focus_ref']
lookup={pair(t):(t['at_ms'],t['prefix'],t['wood']) for t in w['bindings']}
assert [lookup[pair(x)] for x in opts]==[(2100,1,120),(2100,2,90)]
assert [lookup.get(pair(x['request']['input'])) for x in w['branches']]==[(2100,2,90),None]
assert [x['http'] for x in w['branches']]==[200,404]
scope=core['fixture']['scope']
event=core['fixture']['observation']
def in_scope(e):
    return all((e[a],e[b])<=(scope['cutoff_ms'],scope['cutoff_order']) for a,b in [('at_ms','order'),('knowable_ms','knowable_order'),('delivered_ms','delivered_order')])
assert in_scope(event) and not in_scope(dict(event,delivered_order=3))
cases={x['id']:x['response'] for x in api['cases']}
receipt=core['fixture']['pre_revoke_claim']['receipt']
assert receipt==cases['C1']['data']==cases['C3']['data']
assert cases['C2']['data']==dict(receipt,receipt_only=True) and cases['C2']['actions']==[]
assert cases['C4']['status']=='unavailable'
assert cases['C6']['data']['state']=='unconfirmed'
assert [cases[k]['data']['next_dispatch_generation'] for k in ['C7','C11']]==[2,3]
assert cases['C12']['data']['receipt_id']=='rc2' and 'next_dispatch_generation' not in cases['C12']['data']
assert next(c for c in api['cases'] if c['id']=='C11')['request']['dispatch_generation']==1
control=api['control']
types.update(control['types'])
assert control['schema']=='Control/v1' and set(control['trial_ms'].values())=={1000}
for side in ('client','server'):
    for i,m in enumerate(control['example'][side],1):
        assert i==m['seq'] and m['type'] in control['directions'][side]
        check(m,{**control['envelope'],'body':m['type']})
ck=control['example']['client'][0]['body']
clear,verdict=control['example']['server']
assert all(x[0]['response'][k]==v for k,v in {**ck['request'],**ck['view']}.items())
assert clear['body']['scope_generation']==ck['view']['scope_generation']
assert verdict['body']==dict(check_id=ck['check_id'],status='deny')
assert [x[i]['response']['scope_generation'] for i in (0,3,6)]==['scope1','s-r','s-d']
def lum(s):
    rgb=[v/255 for v in bytes.fromhex(s)]
    return sum(w*(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4) for c,w in zip(rgb,[.2126,.7152,.0722]))
def ratio(a,b):
    lo,hi=sorted((lum(a),lum(b)))
    return (hi+.05)/(lo+.05)
t=Path('frontend.md').read_text()
for dest in re.findall(r'\]\(([^)]+)\)',t): assert Path(dest.split('#')[0]).is_file(),dest
print('pairs',len(steps),'ok',sum(s.get('http',200)==200 for s in steps))
for bg,ink in [('101D2C','F0F5F8 ACC0D0 7491A4 66E5C2'),('FEFFFD','192B37 4B606B 6B8087 006457 834B00 8C3057')]:
    assert all('#'+c in t for c in [bg,*ink.split()])
    values=[ratio(bg,c) for c in ink.split()]
    assert all(r>=(3 if i==2 else 4.5) for i,r in enumerate(values))
    print(bg,*(round(r,2) for r in values))
```
