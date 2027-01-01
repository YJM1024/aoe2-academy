# 独立全局复审

017 r1 · AOE20 · T020 · [需求映射](../trace.md) · [独立接手](takeover.md) · [复算](../tests.md)

**两人分别通过。** 甲、乙均以全新上下文验收，未参与编写、修复和接手首答。审前、审后 T001～019 的 50 个登记件总摘要均为 `f16afcf07b53abecacf91728a262a7e61cb957ccf382c20de62a80bc421eb932`。算法同 [b4](b4.md)。两人都复核了前四批及两岗首答，独立判断覆盖完整、可按设计拆单，没有未决设计阻断。下列为两人的结论摘要。本文加入后的 51 件另由原生独立复审人签收。项目负责人意见不在此代填。

| 复审人 | 独立依据与实得 |
|---|---|
| 甲 · `独立全审甲` | 核 8 专题、12 FR、5 SC、4 入口、10 资产、24 项能力、12 份自查。复验 007 的 134 项、27 对报文、同刻多锚、连续封代、17 个授权例及组合、逐槽缺索引和修复。空库 53 拒例；独立核 28 组整包限流和 7 种占槽时长。同局第 77 版、错空间、缺备战许可、同根曝光及超支均拒，用木 0 和 120 均准。复跑 J1～J6 和离线网页。两岗的 545 MU 及返回新父键正确 |
| 乙 · `独立全审乙` | 核范围、上游和两岗接手。空库 46 表、53 拒例。序 6 先成后迟到序 5 不降版。租约截止前 1 毫秒可选，等时、超时、提前结束及旧持有人均拒。收费事实同项换行拒重，独立附加项可登。信心 0、1、73、79、80、100 各核 62 拒例。恢复 32 例及额外 6 个故障均命中。独算 5 档、12 种时长、9 档令牌窗、零价和缺价，保留千万档约 1114.29 秒与多用户 100.419% 的失败判据 |

两人各自无参离线重放 Chrome，1440×900 与 390×844 各 8 页、67 动作、28 导航，同版一致。再各自验告警叠加与分步解除、迟到和重复回执。页面通过只覆盖模拟行为。真实权限、终端时效、供应方、三塔、生产并发、负载和灾备仍按[工程交接](../handoff.md)逐项验收。

## 工程接入提示　双向查证

乙指出 J1 的小型投影把实读统一记为 `read`。它验证了从报告向输入追到唯一来源。B §2.1 反向找受影响使用方只遍历 `source`、`actual`、`potential`、`grant`。直接将前者的样例行拿给后者查询只命中原件。工程按 B 分别写关系，不能拿演练短名做正式映射。潜在依赖和授权边各自登记，查询未命中还要走扫描范围。开发验收同时做报告到来源、来源到受影响报告两次核对。

主会话在本目录以两份新内存库做以下对照。只有这组已知的直接输入边按来源或实际读取分类，未更改任何已签件。按原样例返回 1 行，按 B 分类后返回 9 行，后者命中 69/report1@1。两次都排除不存在的来源。该补验限固定链，不证明生产失效索引完整。

```python
from pathlib import Path
import runpy
d = runpy.run_path('proof/journeys.py')
first = Path('data-model.md').read_text().split('```sql\n')[1].split(';')[0]
case = d['J']['J1']
for typed in (False, True):
    store = d['Store']()
    raw = store.sql
    def project(stmt, args=()):
        if typed and stmt.startswith('INSERT INTO edge '):
            s, rid, path, relation, dep = args
            kind = raw('SELECT kind FROM revision WHERE space_id=? AND rid=?',(s,dep)).fetchone()[0]
            args = (s,rid,path,'source' if kind=='19' else 'actual',dep)
        return raw(stmt,args)
    store.sql = project
    d['intake'](case, store)
    affected = lambda kind, obj: {i[0] for i in raw(first,dict(s='s1',kind=kind,id=obj,v=1))}
    rows = affected('19','src1')
    assert (store.ids[case['analysis']['claim']] in rows) == typed
    assert not affected('19','absent')
    print(typed,len(rows),case['analysis']['claim'])
    store.finish()
```
