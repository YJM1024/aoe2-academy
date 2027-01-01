# 20C 服务作者自查

017 r1 · T008 · 复核 [服务说明](../services.md) 和 [接口字典](../contracts/api.json)。依据为 [007 原契约](../../007-professional-workbench/services.md)、[架构](../architecture.md)、[导航](../contracts/navigation.json)、[身份裁决](../access.md)及[参考表](../contracts/schema.sql)。本次只做设计样例的静态核对和纸面走查。没有运行服务或浏览器，没有实测数据库并发、实际权限、出站和灾备。

## 实际执行的静态核对

下段从本功能目录执行，Python 3 标准库，无文件写入。输出 `27 9 6 8 OK`。分别是 27 对 HTTP 样例、9 对导航报文、6 个命令摘要和 8 类错误。断言只覆盖所列字段组合、分支及样例值。六次摘要用例都是普通字符串和安全整数，不能替代生产跨语言的控制符、码点及大整数边界测试。

```python
import json, hashlib
from pathlib import Path
def unique(items):
    assert len(items) == len(dict(items))
    return dict(items)
def load(name):
    return json.loads(Path(name).read_text(), object_pairs_hook=unique)
def keys(t): return {k.rstrip('?') for k in t}
def fits(obj,t):
    return {k for k in t if not k.endswith('?')} <= set(obj) <= keys(t)
a = load('contracts/api.json')
old = load('../007-professional-workbench/contracts/api.json')
nav = load('contracts/navigation.json')
core = load('contracts/core.json')
legacy, v = old['common'], a['v2']
assert len(old['operations']) == 134
assert a['v1']['commands']['intent_key'] == core['keys']['intent']
assert a['v1']['commands']['digest_fields'] == legacy['hash_fields']
assert a['internal']['keys']['delivery'] == core['keys']['delivery']
assert set(a['errors']) == set(legacy['errors'])
for status, values in a['errors'].items():
    e = legacy['errors'][status]
    assert list(zip([e['http']]*len(e['remedy']),
                    e['reason']*len(e['remedy']) if len(e['reason'])==1 else e['reason'],
                    e['remedy'])) == list(map(tuple, values if type(values[0])==list else [values]))
for name in ['Page','Mode','Option']:
    assert nav['types'][name] == v['types'][name]
for name in ['navigation_options','prepare_handoff']:
    op, n = v['operations'][name], nav['types'][name]
    assert keys(op['in']) == keys(n['input'])
    assert keys(op['out']) | {'snapshot_id'} == keys(n['data'])
h, ctx = set(legacy['request']), set(legacy['context'])
cases = unique([(i['id'],i) for i in a['cases']])
assert cases['C1']['request'] == core['fixture']['pre_revoke_claim']['request']
assert len(cases)==27
digest_count = 0
for c in list(cases.values()) + nav['exchanges']:
    path = c['path'].split('/')[-1]
    req, res = c['request'], c['response']
    assert all(req[k] == res[k] for k in h)
    spec = legacy if c['path'].startswith('/v1') else v
    route = spec['paths'][path]
    public = h | (set() if path == 'views' else ctx)
    extra = set(req) - public
    assert public <= set(req)
    if path == 'commands':
        assert extra == keys(route['in']) | {'input'}
        op = old['operations'][req['action']]
        assert fits(req['input'], op['in']) and req['target']['kind'] in op['target'].split('|')
        body = {k:req[k] for k in legacy['hash_fields']}
        raw = json.dumps(body, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode()
        assert hashlib.sha256(raw).hexdigest() == req['payload_hash']
        digest_count += 1
    if path == 'receipts': assert extra == keys(route['in'])
    if path == 'views': assert fits(extra,route['in']) and req['page'] in v['types']['Page']
    if path == 'queries':
        op = v['operations'][req['query']]
        assert fits(req['input'],op['in'])
        allowed = {'query':1,'input':1,**(route['list_in'] if op['list'] else {})}
        assert fits(extra,allowed) == (c['id'] != 'V10')
    if res['status'] != 'ok':
        assert set(res)==h|{'status','reason','remedy'}
        e = a['errors'][res['status']]
        assert [c['http'],res['reason'],res['remedy']] in (e if type(e[0])==list else [e])
        continue
    assert c.get('http',200)==200 and set(res)==h|ctx|{'status','actions','data'}
    d = res['data']
    if spec is v:
        assert res['actions']==[x for x in v['types']['Query'] if x in res['actions']]
        if path=='views':
            assert fits(d,route['out'])
            if 'anchor' in d: assert fits(d['anchor'],nav['types']['Anchor'])
        else:
            assert fits(d,{**route['out'],**op['out'],**(route['list_out'] if op['list'] else {})})
            for x in d.get('options',[]): assert fits(x,v['types']['Option'])
    else:
        assert fits(d,route['out'])
        if c['id'] in ['C2','C5']: assert d['receipt_only'] is True and res['actions']==[]
        else: assert 'receipt_only' not in d
        assert ('next_dispatch_generation' in d) == (d['state']=='not_accepted')
def data(k):return cases[k]['response']['data']
assert [data(k)['next_dispatch_generation'] for k in ['C7','C11']]==[2,3]
assert data('C12')['receipt_id']=='rc2'
assert data('C1')==data('C3')==core['fixture']['pre_revoke_claim']['receipt']
assert data('C2')==dict(data('C1'),receipt_only=True)
i=a['internal_cases']['I3']
for action in ('preview','approve','commit','inspect'):
    t=a['internal']['admin_v1'][action]
    assert fits(i[action]['request'],t['in'])
    if action!='inspect': assert fits(i[action]['response'],t['out'])
assert i['inspect']['response']==i['commit']['response']
assert i['preview']['request']['plan']==i['preview']['response']['plan']
ops=[dict(space_id='s1',consumer='c',event_id='e1',action=x) for x in ['notify','reindex','notify']]
assert len({tuple(o[k] for k in a['internal']['keys']['consume']) for o in ops})==2
ctl = a['control']
for direction in ['client','server']:
    for seq, frame in enumerate(ctl['example'][direction], 1):
        assert set(frame)==keys(ctl['envelope']) and frame['seq']==seq
        assert frame['type'] in ctl['directions'][direction]
        assert fits(frame['body'],ctl['types'][frame['type']])
check = ctl['example']['client'][0]['body']
clear, denied = [f['body'] for f in ctl['example']['server']]
n1 = nav['exchanges'][0]
assert check['request']=={k:n1['request'][k] for k in h}
assert check['view']=={k:n1['response'][k] for k in ctx}
assert clear['scope_generation']==check['view']['scope_generation']
assert denied=={'check_id':check['check_id'],'status':'deny'}
assert {i['response']['scope_generation'] for i in nav['exchanges']
        if i['request']['request_id'] in ['n1','n4','n7']}=={'scope1','s-r','s-d'}
print(len(cases), len(nav['exchanges']), digest_count, len(a['errors']), 'OK')
```

另按 Control/v1 的双向序号、帧字段、复核号和导航 n1 头检查首秒内旧包抵达的独立反例。n1、n4、n7 所属三项授权向量均需追查，不得把一条 Clear 外推为已清其他代次。

## 纸面推演和改正

| 反例 | 独立推导与定稿 |
|---|---|
| 首投导致切代与重放 | C1 可完整读，C2 已受理，C5 由另一授权者撤许可导致自己的管理视图切代。后两者均仅得安全回执。C3 直接问原号无需 receipt_id，也无 receipt_only。把 C4 的旧权改为同账号重新绑定原人，原代仍不同，仍须 404。失权不能降为代次提示 |
| 多次封代后迟查第一代 | 仅封 1 回 2。曾经的简写“重复查仍回 2”缺少后续代边界。另已封 2 时，开放代是 3，只读追到 3，不能再封一次。C11、C12 各测未知之后的未受理与受理两端。开放代在途不明即停，迟到的 2 不得覆盖 3。已知原号优先于旧前版 |
| 不同位置误合并 | 原先只比较页面、用途和目标引用。[008 工坊](../../008-browser-replay/playback.md)同为 2100 毫秒，第 1、2 组各为 120 木空和 90 木等待。原控件先锁已证来源，再按目标完整锚分别给安全标签和键对。交叉取键拒绝，标签不充当键。时间未知时不能按库存猜前缀 |
| 同一消费方两个动作 | 原先只比消费方与事件会漏动作。notify、reindex、notify 在同一 s1/e1 下应留两个消费键，第三次同文只确认。异文隔离，不能把另一个动作当重复吞掉。I1 缺位置 28 时，水位停 27。发布 3 已失败占位，4 的成功前序仍为 2，不需要构造 3 的成功事件 |
| 空查、消息和撤销 | V11 暂缺索引须 503，V12 完整查空才有空数组。I2 换原许可代次、时窗、观察者、配置或分片根后不再相等。只撤 gr1 不封独立 gr2，撤共同必需源则都封。站内到达不证明实读，实读无业务凭据也不证明采用。收不到同步回应先停，再重建基线 |
| 客户端何时能知道撤权 | 初稿把 Clear 当成可选提示，无法覆盖旧包已放行、撤权后才抵达的空档。现要求独立有序控制连接，到达的受控投影先隔离，撤后申请显示不得放行。若允许确认也在撤前发出，知悉失效前仍可能短暂可见。失联即封，迟到确认不能恢复。sync 仅有布尔值，true 必须全视图隔离并按新基线全读 |
| 同一预览被两次提交 | I3 提交前比较当前 1，写到 2。原键查回执仍认 2。换键再交旧前版冲突。缓存 0 禁用，领取 10 有效。改为 60001 毫秒或 101 项不通过预览。失效、审批撤回、异版节点均不可复用批准，已提交撤回需新修订 |

实施时仍需对真实请求逐字节解码，验证封代与受理并发、提交后失去响应、各出口撤权竞态、事件缺口恢复、配置重载和两端清屏。本记录不给生产质量或独立复审结论。
