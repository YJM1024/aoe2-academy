# 10D 作者自查与退修记录

009 r1 · T028、T029 · US2 · 二级作者 samples10/effect_d · 交 samples10 核验。限合成设计。沿用主会话 AOE09-13，不改任务表，不作独立签收。正文和报文见[入口](../snapshot/specs/009-history-design-review/10-cross-match/10D.md)、[演算](../snapshot/specs/009-history-design-review/10-cross-match/10D.py)、[向量](../snapshot/specs/009-history-design-review/10-cross-match/10D.json)、[复核程序](../snapshot/specs/009-history-design-review/10-cross-match/10D-check.py)。

## 查漏范围

- 对[交接第 5～9 节](../snapshot/specs/003-design-pyramids/history-review-handoff.md)、009 [规格](../spec.md) FR-001、003、007、008、010 和 [任务 T028～029](../tasks.md)，反查[本轮冻结范围](../snapshot/specs/009-history-design-review/10-cross-match/scope.md)、[共同契约](../snapshot/specs/009-history-design-review/10-cross-match/contract.md)、T021 失败与试读（本地存档）。D 负责可行性对统计的影响、采用和出现、执行、交付、混杂及缺失、反例和使用边界。A 冻结与供给，B 分层参照，C 识别，E 发布，F 重算；D 不代签其他专题。
- 原 r15 [指标](../snapshot/docs/architecture/cross-match/README.md)与 [r18.1 订正](../snapshot/docs/architecture/cross-match/cases.md)保留。对 kpx-01 独立 US25 T094～096 的[原比较](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/comparison.md) A～C、[初次退回](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/before-1.md)、[早删未知的退修](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/evidence.md)逐项复验。D 正文第 6 节保留双向映射。新增补题只为取消、代价和结算通道验算，互不接入 N20，不删旧要求。
- 实读 [trace.csv](../snapshot/specs/009-history-design-review/10-cross-match/trace.csv)，D 相关 10/10 个末项均有去向。F17.02.a、F26.03.a/b、K5.02.c 到第 1～3 节和反例；F17.02.b、F12.05.a/b、M7.01、M7.02.a/b 由 A/B/D 合作，D 第 2、4 节验缺席、组权与限制。未把这 10 项计作独立新增义务或 D 独验全部 P2。正文相对链接逐个核路径，37/37 存在，未链接滚动评审。
- 本候选四件 SHA-256 见下。完整上游及整体候选以主会话清单为准。自查负责专题查漏，Spec Kit 整体查漏、同版封存和独立开发接手由主会话统一执行。

```text
4fb5d12456b50b03bec763a38db5ed30c8226b0cac0f2c5cbdd1c5c98817f7fa  10D-check.py
81805556545dcd6e7161f22264ed115f94f5df2bc3ab8327e92de88dba58fedf  10D.json
621202d70d447909d42725347c1a5fa25fc620fe5cdcf9048fdbf99fc08854e3  10D.md
85f90504fea9f9f3e7b19122bd32fb0e4199def62c6d5b5acdd43acc636def5f  10D.py
```

## 预期、实测及结论

仓库根运行 `python3 -IBS specs/009-history-design-review/10-cross-match/10D-check.py`。并按相同方式执行 [10AD-check.py](../snapshot/specs/009-history-design-review/10-cross-match/10AD-check.py)、[research.py](../snapshot/specs/009-history-design-review/10-cross-match/research.py)、[10F.py](../snapshot/specs/009-history-design-review/10-cross-match/10F.py)，四项退出 0。测试每个场景都从当前 10A.build 取原包，读取的是获准的合成教学分项，未执行旧试点。下列数学推算独立于程序输出，不能当独立人员评审。

|核查动作与预期|同版实际|
|---|---|
|按原件和[09 分项](../snapshot/specs/009-history-design-review/09-ai-review/outbound.json)核教学时钟。a 有效送达及整队可动 1512000，最晚 1560000−42000=1518000。C5 查空后才判未及时采用。启动和首达各晚 22000 ms|逐窗余量秒 6、13、4、8、18、7、5。七窗到达差为 +22、−5、+3、0、缺、−2、+1。m1 一根，m2 与改令一根。a 能由摘要和明细回查 q1、q2、C5、q8；无 q9|
|独立手算采用 bcde/abcdef，出现 02、03、04 / 01～05，按期 bdf/abcdfg。交集 abcdf，差 2/3−1/2。五个可见外路根均启动|4/6、3/5、3/6、5 窗、+1/6、5/5。02 有成有败。加已取消和缺跟踪两根后 5/6，另 1 未判。c 受阻和 f 近路准时两个反例键齐全，撤终点或撤局后各自失效|
|g 与 e 分别补选择和终点，当 e 未按期且 g 采用为 2/5−1/2，反向组合为 3/4−1/3。零分母不可算|界 −1/10 至 5/12。g 双缺联合 e 八种，界 −1/6 至 5/12。空集各率、差、界均空；仅 a 空采用臂，差空且标 empty_arm|
|变动资格、送达、空查、拟启、成员或终点。预期同率可异号、同成员可异结论。历史 C06b～f 先保留全部窗口|18/18 个登记场景逐窗一致，具体值见下。单给 01 加未知窗，整局由否转未知，出现 3/4；给 03 加未知窗仍 3/5。逐一枚举 1～4 窗的 120 种三态，用所有二元补全独核，另验 120 种其他窗未查齐。拟启晚 4 秒仅条件估算，原观察整个报告不变|
|六独立教学组各保全窗。两臂各有结果的组均为两组，双方均缺者两组。有放回空臂抽次 2×4⁶−2⁶|46656 抽次中 8128 不可算，38528 可算，四局双可判，无可靠区间或推荐。施压独立补题先验正时差与重叠两例，净木 +25、−5；混单位、重叠、缺对照均停。M7 同通道冲突与跨通道异值按方保留|
|失权优先、错误不回数据、恢复重验、新旧代次隔离|同版 10AD 完成 18 套检索、冻结、无票拒绝、持票对照和回包前撤权；research 19 请求按接收者重建结果；10F 逐包全量核对及撤回演算退出 0。无真实身份网关或事务提交|

## 失败与修复

1. **辅助函数过宽。** 10D.py 初稿摘要 `8e3b76e5c12afcf4d4bd8656d347a131fde3011b025527fece2f9769cd16b484`。逐一将基准 a 设成 `slot=True、latest_ms=1518001、goal=False、path=blocked、survey=0、refs={}`，直接调用 window，实际六项均返回 eligible=True，预期六项均拒绝。外层 evaluate 已比完整来源，但局部复算可能绕过这道校验。改为核登记键及整数类型、前置、推导值、根、同题闭窗和引用，另拒隐性布尔、浮点、根错配。复验十项在逐窗及重签伪包两处均拒绝。缺 q2 覆盖与不含末点的有效区间降为 gap，形式错误拒绝，独立实启和到场保留。
2. **执行向量输入层次。** 最初在 attempts 用 `r['key']` 读取仅 D 逐窗投影才有的派生键，原始 A 行加取消补题时实报 `KeyError: 'key'`。改从五元组重建，复测重复根不增重、取消和缺测分开。A 尚未增加 superseded 时 late 对接曾正确拒为 override；A 补齐后重跑 late、lateReceipt，新值分别替代 E06.c、E06.d，父引用保留定位，不再作为当前证明。
3. **授权失败探针。** 初稿试验适配把三项读权视作可用摘要前提，缺 principal、scope、purpose、scope 为 null 时，分别实报 AttributeError、KeyError、KeyError、TypeError。改为受信研究登记和独立票，读取及回包前重复核权，任一缺件统一 DENIED。组内旧探针首次仍用普通身份，base effect 返回 null；换成现版 reader 后，原身份作拒绝样例。有权试题逐窗核当前票，late、lateReceipt、withdraw 不发旧 C5 权。测试覆盖读者缺任一字段、三项权未获研究票、少一窗、错用途、失权和重授。给 null 复验也为 DENIED。
4. **交接措辞。** 初版标题易误为按人聚合，拟启预计时间未说明超保证，链接误带滚动自查和代码伪链接。已按机会改题，写明 26:04 仅耗时不变时可推，删滚动链接并复核路径。零样本与空臂补 unavailable 字段及实际空值断言。

## 复核实录与未检部分

以下各行依次为场景、机会采用、出现、可见根实启、按期、双可判差及条件补全界。原始可判数保留，差与界为约分整数对。

```text
base [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
bothGap [4, 6] [3, 5] [5, 5] [3, 5] [1, 6] [[-1, 6], [5, 12]]
extra [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
gap [4, 5] [3, 4] [5, 5] [3, 6] [-1, 3] [[-2, 3], [5, 12]]
late [4, 5] [3, 4] [5, 5] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
lateReceipt [4, 5] [3, 4] [5, 5] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
mixed [2, 5] [2, 4] [3, 3] [3, 6] [1, 3] [[-5, 12], [3, 5]]
omit5 [4, 5] [3, 4] [5, 5] [2, 5] [2, 3] [[2, 5], [3, 4]]
once [3, 6] [3, 5] [4, 4] [3, 6] [2, 3] [[1, 6], [3, 4]]
outcomeGap [4, 6] [3, 5] [5, 5] [3, 5] [1, 2] [[-1, 10], [2, 3]]
partial [3, 5] [3, 5] [4, 4] [3, 6] [1, 2] [[-1, 10], [3, 4]]
positive [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
recover [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
silent [4, 7] [3, 6] [5, 5] [3, 6] [1, 3] [[1, 6], [5, 12]]
surveyGap [4, 6] [3, 4] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
unscanned [4, 5] [3, 4] [5, 5] [3, 6] [-1, 3] [[-2, 3], [5, 12]]
whatif [4, 6] [3, 5] [5, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
withdraw [4, 5] [3, 4] [5, 5] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
rejected 10 corruptions locally and at intake, 6 coverage faults, duplicate; empty arm, roots OK
appearance 120 complete and 120 incomplete surveys OK
group draws 46656 valid 38528 empty 8128
pressure endpoints [[2, 13], [-8, 3]] net [25, -5] M7 channel separation OK
study/1 effect: summary and detail, denial before version, revoked at send, reissue OK
```

**最弱部分。** 六局均为已曝光合成教学数据，选择偏差和关联关系没有真实来源校验。D 只在给定单席及所列分层中实算，复杂多席由 B 检验。真实授权与撤销竞态、命中和空读供给、连续行军证明、多层大样本联合优化的性能、模型及人审、真实净收益和胜率均未实测。恢复须由来源、许可及研究方重核供给、独立样本与签发，再按 A/D/F 同版对照、11 知识角色及 13 展示重验。本文不签跨专题、独立复审、开发接手、生产上线或用户终验。

<details><summary>初稿故障留存，供只读核对</summary>

以下为从上列当前 10D.py 到初稿的反向差异，不用于候选交付。只有在隔离副本中方可还原故障。此版先于后续授权探针脚本。

```diff
--- 10D.py
+++ 10D.py
@@ -13 +12,0 @@
-DESIGN = json.loads((K / '10A-data.json').read_text(encoding='utf-8'))
@@ -49,10 +48 @@
-    check(type(r['slot']) is int and type(r['window']) is int and
-          [r[k] for k in KEY] in DESIGN['decisions'], 'identity')
-    check((r['build'], r['option'], r['path']) == ('G1', 'outer', 'open') and
-          r['goal'] is True and type(r['survey']) is bool and r['match'] == r['group'], 'stratum')
-    refs = r['refs']
-    check(isinstance(refs, dict) and 'scan' in refs and
-          all(refs.get(k) for k in ('prefix', 'action', 'result', 'item', 'context')), 'evidence')
-    check(r['route'] in ('outer', 'short', 'unknown') and
-          {DESIGN['order_parent'].get(k, k) for k in r['orders']} ==
-          ({r['root']} if r['root'] else set()), 'root')
+    check((r['build'], r['actor'], r['slot']) == ('G1', 'U', 1), 'stratum')
@@ -60 +50 @@
-    for name in ('receipt', 'free', 'ordered', 'accepted', 'start', 'arrival'):
+    for name in ('receipt', 'free', 'deadline', 'travel', 'start', 'arrival'):
@@ -64 +53,0 @@
-    check(all(type(t) is int and t > 0 for t in (d, travel)), 'duration')
@@ -68,34 +57,2 @@
-    eligible = False if any(t is not None and t > latest for t in (s, f)) else (
-        None if slack is None else slack >= 0)
-    check(r['eligible'] is eligible and canonical([r[k] for k in ('ready_ms', 'latest_ms', 'slack_ms')])
-          == canonical([ready, latest, slack]), 'prefix')
-    scan = refs['scan']
-    superseded = refs.get('superseded', [])
-    override = refs.get('prefix_override', {})
-    if r['source'] == 'a':
-        names = {'free_ms':'E06.c', 'receipt_ms':'E06.d'}
-        check(len(override) <= 1 and all(k in names and r[k] == v for k,v in override.items())
-              and superseded == [names[k] for k in override] and set(superseded) <= set(refs['prefix']),
-              'override')
-        check(r['fact'] in ('F1', 'F1-withdraw') and
-              ('E06.d' in refs['prefix']) == (s is not None) == (r['fact'] == 'F1'), 'delivery')
-        if eligible:
-            check(type(scan) is dict and scan['id'] == 'C5' and scan['closed_ms'] == [ready, latest]
-                  and scan['grant']['fact'] == r['fact'], 'certificate')
-            def covers(span):
-                if span is None:
-                    return False
-                check(type(span) is list and len(span) == 2 and all(type(t) is int for t in span)
-                      and 0 <= span[0] <= span[1], 'scan_format')
-                return span[0] <= ready <= latest <= span[1]
-            covered = [covers(scan.get(field)) for field in ('coverage_closed_ms', 'action_closed_ms')]
-            full = (scan['complete'] is True and scan['unresolved'] == 0 and scan['hits'] == []
-                    and scan['shards'] == scan['scanned'] != [] and all(covered) and
-                    (scan['cell'], scan['reason']) == ('KNOWN', 'EMPTY_COMPLETE'))
-            check(r['scan'] == ('full' if full else
-                  'unscanned' if scan['reason'] == 'UNSCANNED' else 'gap'), 'partial_scan')
-        else:
-            check(r['scan'] == 'na' and scan is None, 'unexpected_scan')
-    else:
-        check(r['fact'] == 'fv1' and not override and not superseded and
-              scan == ['signals.csv', r['match'], r['source'], 'order_covered', r['scan']], 'track')
+    eligible = None if slack is None else slack >= 0
+    check(r['eligible'] is eligible and r['ready_ms'] == ready and r['slack_ms'] == slack, 'prefix')
@@ -118 +74,0 @@
-             effective_prefix=dict(refs=[x for x in refs['prefix'] if x not in superseded], test=override),
@@ -134 +90 @@
-        item = dict(key=key, window=[r[k] for k in KEY], orders=r['orders'], eligible=r['eligible'],
+        item = dict(key=key, window=r['key'], orders=r['orders'], eligible=r['eligible'],
@@ -158,2 +113,0 @@
-    if not rows:
-        return None, [], 0
@@ -199 +153 @@
-    result = dict(games=len(games), eligible=len(admitted), both=len(complete),
+    return dict(games=len(games), eligible=len(admitted), both=len(complete),
@@ -212,8 +165,0 @@
-    missing = {'adoption':'no_known_choice', 'appearance':'no_classified_match',
-               'equal_match':'no_seat_value', 'execution':'no_classified_root',
-               'eligible_execution':'no_classified_eligible_root', 'arrival':'no_known_outcome',
-               'use_arrival':'no_known_use_outcome', 'other_arrival':'no_known_other_outcome',
-               'delta':'empty_arm', 'bounds':'no_defined_completion'}
-    result['unavailable'] = {k: v if admitted or k == 'execution' else 'no_eligible_window'
-                             for k,v in missing.items() if result[k] is None}
-    return result
@@ -232,2 +178 @@
-    report = {k: a[k] for k in ('study', 'rev', 'snapshot', 'fingerprint', 'digest', 'epoch',
-                                'watermark', 'branch', 'protocol', 'freeze', 'observed_digest')}
+    report = {k: a[k] for k in ('study', 'rev', 'snapshot', 'fingerprint', 'digest', 'epoch')}
@@ -240,2 +185 @@
-    fields = ('study', 'rev', 'branch', 'epoch', 'watermark', 'fingerprint', 'method', 'scope',
-              'inference', 'interval', 'recommendation',
+    fields = ('study', 'rev', 'method', 'scope', 'inference', 'interval', 'recommendation',
@@ -244 +188 @@
-              'bounds', 'undefined', 'unavailable')
+              'bounds', 'undefined')
```

</details>

## T035 第一轮退修后的追加自查 · 009 r1

T028、T029 原作者 samples10/effect_d。上方记录原样保留，指向第一轮封存前的四件。上方的反向差异仅适用于第一轮 10D.py。首轮 199 件封存包（本地存档） 摘要 490f23e31085814064e34f4c27214c7ff07e1f515152709fcbd141b259c122e1，专业退回原文（本地存档）点出逐窗目标与盲序两项。另对照交接退回（本地存档）、比较复核（本地存档）、重算复核（本地存档）。仅修原分工内 D，A 的生产顺序、F 的增量依赖和上层接收由各原作者负责，以下属接口复核。

### 本轮四件

```text
6cf74438f595dceb782aa91e6939f5e4d11dddb42d932321f5e615c673d5b58d  10D-check.py
81805556545dcd6e7161f22264ed115f94f5df2bc3ab8327e92de88dba58fedf  10D.json
de1dfa3d9b5d70dc8ffe2d7b528bf089c775c06c1558bb551c04d7c3051d6ad0  10D.md
aacae487dbdb95ca122d0c19fca741a18fe897bf079340f96431736d19270191  10D.py
```

### 失败、处理和同版复测

|第一轮失败及风险|本轮修改与预期|实际|
|---|---|---|
|V02 目标未知时错误地一并否决 b、c，D 的 stratum 又将未知视作不合法|10D 第 1～3 节和 choose 分别核 refs.goal、形成时刻、收报或 q1 的当时上界、三态及独立否决。A 中 b 取 V02，c 取 window_goals.c；D 不从另一窗补。保留有权到场，不让不合资格或待核窗增加分组、反例与合格根|9/9 个 Y/N/U 对调一致。独立内存修改 V02.goal、c.goal 分别及同时撤证，授权源内按全窗封存复算；旧登记重新接入这些改件均拒绝。目标晚于收报 1 毫秒，a 撤送达后晚于路线已知上界 1 毫秒，以及把 b 的目标给 c 均拒绝。无资格和待核不混，b、c 联合待核时 FG-02 记 PENDING，明确双否记 OUT|
|旧 A 在全部选择判完前已读 q8，不能证明结果不污染选择|10D 第 1 节，验证无动作与无结果可单独冻结。A 形成全窗选择摘要后才准取两路后效。D 再以列白名单复算所有选择，核完整摘要再验终点。错摘要与结果提前送进 choose 均须拒绝|盲序探针正常，禁读行动和结果时 qualify 成功；不在结果期直接读 q8 或结果表拒绝。错摘要时观察到 7 次选择复核，0 次到场读取。恢复匹配摘要后逐行取 7 次到场。只改到场 c 为 1799000，同登记试件选择摘要不变，按期 4/6、差 1/2，观察摘要改变。用上一版标识拼新件拒绝|
|仅 f 缺轨与撤 f 同得差 2/3，可能误删已证按期|10D 第 3 节加 fGap。保留合格窗，撤及时选择及相应反例|采用 4/5、出现 3/4、按期 3/6、差 2/3、界 −1/10 至 4/5，保留 c 的失败。撤 f 是按期 2/5，两种读口逐窗不同|
|授权不全时通过错误码探知其他对象是否退役。返修中对缺字段或无效值的探针也曾回 410|10D 第 5 节与 trial_reply。effect 票同时限 study、rev、snapshot；未知、缺失、空名、类型非法、越界均先 403。仅已核准目标可以给 410，域内方法或成员冲突 409|三个身份键逐一换值，正常与退役叠加均 DENIED，缺一局的票查旧六局和未知快照均拒绝。原授权合法退役仍回 410，现版成员不符 409。空值、错误类型及不完整研究票无泄露|
|返修中初次自测错误要求 outcomeGap 与 base 的 choice_digest 相等，实报 AssertionError|两份快照不同，资格冻结已包含快照，选择封存必须随之更换。跨快照只比盲判内容。同一登记在隔离副本改结果才可逐字节比封存。同时修正可迭代行重复消费问题|两快照选择内容相同、摘要不同。同一登记仅改到场，选择摘要相同。迭代器与列表输出相同|

手算复核。除 b、c 外，稳定五窗中 d、e 采用，a、f 确认为否，g 未判；d、f 按期，a、g 迟到，e 缺证。b 为按期采用，c 为未按期采用。单撤 b 的目标只剩 c，采用 3/5、出现 3/5、按期 2/5，差 1/2−1/2=0。单撤 c 只剩 b，前两率不变，按期 3/5，差 2/2−1/2=1/2。双撤后两窗均不入组，三率各 2/4，差 1/2。合格 b 已否而 c 资格未知时，整局是否出现仍未知；若 c 确认无资格且查齐，则可判未出现。b 有正证时，两者都能确认已出现。

仓库根以 `python3 -IBS` 执行 10-cross-match 的五个脚本。10D-check.py 保留原 18 案、120+120 种完整与不完整名册、46656 组抽次、净收益、M7 与授权反例，另验九种逐窗目标及 fGap。10AD-check.py 核 18 个登记和 10 个附加试验；10F.py 核原 18 分支、额外 10 个试验局部更新 13 窗、6 次增量盲序；research.py 核 24 个交接请求；backtrace.py 核渡口六快照和 14 种错件、地形四组和 C009、转兵四种错件及三份封存输入。均退出 0。10D.md 相对路径 42/42 存在，原十项 P2 对照与开发入口保留，未删旧要求。

**留待后续核验。** 本轮是原作者自查。真实来源、身份鉴权、服务时序、撤权传播和生产性能均未连接。使用受控教学源与内存故障探针，不能据此判定真实实战效果、未见局或生产保证。交专题负责人复核；同版独立专业复审、联审及接手另记。

### 同轮追加退修 · 授权目录与票据交叉

主会话与专题负责人补测。在上列中间件上独立复现六项，重复一条 scope 仍回 200，未登记的 scenario 叠加退役回 410，缺 scenario 时出现 KeyError，在役标志为 null、整数 1 分别回 410、200，授权代次为布尔真叠加退役回 410。上述均应统一拒绝。

10D 第 5 节及 10D-check 的 registered、reader、trial_reply 已按受托端实际登记重核。登记、票与请求分别核对，读权只接唯一完整分轨集合，场景和分支由服务端确定，客户端自报拒绝。代次须正整数，在役标志须布尔，缺件或无法核验始终先 403。base 与 whatif 各自签发，即使返回的父观察相同也不能互换研究票。evaluate 直接收到未登记或缺失场景的内部件同样拒绝，不能借换名接受另一版。

当前作者候选四件以下列 SHA-256 为准。原表仅用于保留修复经过。重复执行上一节的五个脚本均退出 0。10AD-check.py 新增 26 种缺权、混票与失效冲突，全部先拒。18 个登记互换研究票共 324 组，同场景 18 组可读，异场景 306 组 403，拒绝的 snapshot 和 data 均空。成员、观察和整包三种摘要的不同值个数依次为 3、17、18。独立的 10 个局部试验仍全数复验。研究服务及真实许可未接入，仍只作作者层设计验算。

```text
c5a16cd313f4dc8f3c750abcfb84c06b2d9729795fab05384056e4bf0a892b43  10D-check.py
81805556545dcd6e7161f22264ed115f94f5df2bc3ab8327e92de88dba58fedf  10D.json
96cde0f8efeb2df08b9a2f7d8e283fcffa086b3a52dc1e0580d3c638c8820659  10D.md
e0228371502a825a0649494a69c35c70e87332481e9e5c5d0d2273cc1553d675  10D.py
```

## T037 第四层全审退回后重开 T028、T029

**原始失败与范围。** 复读 第四层全审（本地存档），对归档 `ed4757359f4d06cf5fc2d5a4dd868745a70926dd55292036ea79a7e90b5e00f5` 复跑两道原探针，均以 1 退出。时钟探针（本地存档）在内存中把 FG-02 首窗 b 的 1555 秒同时放进次窗 c 的 signals 与结果投影。局部、全量、研究视图均把 c 计作成功，回 4/6，c 仍有 1555000、真，违反冲突留空。旧键探针（本地存档）有 6/21 未先拒绝，A、B 各 1，C 共 4。旧键问题交各自作者和统一受理端。本次只改 10D 四件并向这里追加。

**定位与修复。** 上一版 D 核对引文、行键和摘要，随后直接比较截止。两个来源同时错时，重取同版也会拿到相同误值。现在在全窗选择封存后，以独立的 V1 五元登记比对 task_windows，从窗起点和已证前置取得下界，仅 b 用下一互斥任务的不含上界。实启先验归属，再验到达不早于实启。缺实启仍可用独立首达，42 秒只用于事前选项。逐窗重算五种冲突原因，核原值、空投影和原引。隔离来源矛盾，拒收错误交接。选择封存不含冲突原值。原值只供另获审计票的 detail，入站与发出前均核。默认票可读汇总，撤审计权不能泄漏明细或退役状态。跨代重放由 receipts 统一验证。

**同版复验。** 仓库根运行下列命令。两道原探针加 `old` 可复现上述失败，不加参数验本轮。下列七项及两道当前探针均退出 0。

```sh
D=specs/009-history-design-review
K=$D/10-cross-match
R=$D/reviews/10/ed4757359f4d06cf
for f in 10A-check 10D-check 10AD-check 10F research backtrace receipts
do
  python3 -IBS "$K/$f.py" || exit 1
done
python3 -IBS "$R/clock-negative.py"
python3 -IBS "$R/owner-negative.py"
```

- 10D 检查 23 组整数毫秒边界、8 组登记缺失或污染、6 组独立缺证和撤回。另测 b 的上界不随 c 目标三态移动，c 无实启、a 撤信号时同刻与前 1 毫秒分判。早启、逆序、越界、恰在交接时限、41 秒到达、原值布尔冒充整数、伪造原因、同原因换原值并重算两项摘要均按预期处理。错误封存不允许提前读取冲突字段。
- 错窗时 c 命中 BEFORE_WINDOW，首达、按期和到达差均空，其余六窗与五个外路尝试根逐项不变。采用 4/6，出现 3/5，执行 5/5，按期 3/5，组差 2/2 减 1/2 得 +1/2。八种补全界 −1/10 至 +2/3，撤去 FG-02 混合标签和 c 的迟到反例，保留 f。原错误差值也是 +1/2，只有按逐窗状态和分母验才能检出。恢复后重新取得 c 原证，报告回基线。授权摘要没有 raw_ms，审计票两次均有效方可取错窗明细，跨源旧票被拒。
- 10A 的 A12、A14 与 10AD 的 18 组登记及 10 组局部题复验通过。用原探针同样的临时目录方式解开归档，对两目录的 10D-check 分别 runpy 载入，按 CHANGES 和 GOAL_CASES 的并集逐一 build、evaluate，对规范 JSON 作完整比较。未施加故障时 28 组 A 包和 D 全报告逐组相同。当前原时钟探针三条路径均按期 3/5，c 双空，旧键探针 21 项无失败。正文 47 处相对链接均可定位。

**当前作者候选 SHA-256。** 合成离线设计自查，只证明上述输入、传递与计算。未验真实时钟误差、生产授权、持久事务或未曝光样本。未代签独立复审。

```text
2a7e99ee5e178b5ebc7bfe1e5d78be6509295546f07bed2b3e0fe39213a5593f  10D-check.py
e2dd6024b65399c30830fa3533934db9e40ac7b533ae18dcffe8d8ee7ca2e43e  10D.json
48cf50dc176cfd2807eb3816861cc27fcb9c432dcbbe09059010aaae3168ad00  10D.md
195f09152684c67202224ee9c40826a1805411d16d47d60885f3cda5506ed337  10D.py
```

## T035 第七版联审退回后重开 T028、T029

**复现。** 查阅 第七版联审（本地存档）、追加问题（本地存档）及原始探针（本地存档）。在封存件 `334005486d20386ac9867c60845fb475bef311cff53403301d97a7352ac89647` 复跑带 old 的探针，资料方失权后实得 409 共 122 次，403 共 56 次，200 共 20 次。另按追加问题在原包临时解压副本及当前目录分别持旧研究票，把 s1 换成 s2。原包 D 和 A 都回 200，当前两个入口都回 403。原脚本 old 只报告计数，不对不符项报错。

**缺陷与修复。** 原先 D 仅用下游票和源摘要复核，重算时另载 10A 恢复了初始凭据。单次读口还把所有 ValueError 统一归为 409。现在来源服务与签发、读取、重算共用同一实例，跨模块由受托端将 A 传给 evaluate 的 issuer 参数，客户端自报拒绝。签票、读前、重算返回及发出前读当代许可。完整报告核资料方模板、单独签发、三项原件权和接收方票，审计明细另核 audit。s1 原代 1 与实际签发 1、7、8、9 分开核，撤证用 s5 与当次代 5。q1、q2、q8 任一步实际拒绝时停止后续读取，403 优于错版与退役，data 和 snapshot 均空。单次读口本身不写账，跨键重放仍由统一受理演算检验。

**复验。** 仓库根执行以下命令。七项演算、当轮原探针与先前两道退回探针在此候选均退出 0。

```sh
D=specs/009-history-design-review
K=$D/10-cross-match
R=$D/reviews/10/334005486d20386a
python3 -IBS "$R/owner-negative.py" old
python3 -IBS "$R/owner-negative.py"
for f in 10D-check 10AD-check 10A-check 10F research backtrace receipts
do
  python3 -IBS "$K/$f.py" || exit 1
done
python3 -IBS "$D/reviews/10/ed4757359f4d06cf/owner-negative.py"
python3 -IBS "$D/reviews/10/ed4757359f4d06cf/clock-negative.py"
```

- 新增 provider_authorization。base、withdraw、recover、omit5、extra、late、gap 每组分别污染原模板和签发登记，两端各 14 种故障，逐一走汇总、明细、方法错版、错版叠加退役，784 次均 403。逐项删除任一必要列即停签。单撤全局列仍可读，资格读取与完整效果分开。未授权的 issuer 请求字段也被拒绝。
- 两端登记相符时令 09 仅在某一实际投影用 s2 拒绝，21 次均在相应步骤中止并回 403。整包构建完才撤签发，7 次都在 evaluate 返回前以 DENIED 中止。已算出汇总再单撤模板或签发，14 次仍回 403。恢复内存后重复原始合法请求与基线一致。另验真实教学重授走 recover 新键，旧票不能取回。
- 本轮原探针 198 次全为 403，未返回正文或快照，未占新键、未改既有受理记录。前轮旧键 21 项无失败，错窗三条路径仍为 3/5 且 c 双空。对本轮封存包用原探针同样的临时目录解压方式，两目录分别 runpy 加载 10D-check，遍历 CHANGES 和 GOAL_CASES 的并集。28 组正常来源包、完整报告、summary 与持审计票的 detail 按规范 JSON 四项各 28/28 相同。正文 48 处本地链接目标均可定位。

**本轮作者候选 SHA-256。** 只改 10D.py、10D-check.py、10D.md 和本自查。10D.json 沿用上一版正常报文。仅为合成资料、进程内权限与调用顺序的自验，真实来源服务、跨进程撤回、事务锁和同版独立复审另验。

```text
23920f393e5ea0e1653c5b970e267dc91796f5724e5f572064765d43f21f371e  10D-check.py
e2dd6024b65399c30830fa3533934db9e40ac7b533ae18dcffe8d8ee7ca2e43e  10D.json
c24437e91909f061d0efc88f52abf791aed94c6ce83bf41b82ca94dee54beff4  10D.md
ef35b8be5182cb1d8db03f5006cd38f5479ccd8fe80a3b86e4f4a32c0069e97e  10D.py
```

## T035 第八版专业复审退回后重开 T028、T029

**归档复现。** 复读抽样专业复审（本地存档）、主会话复现（本地存档）及原探针（本地存档）。封存摘要 `6ec09878b02cabe4421029c29aa73d41c09db5a7b1fafcaf230fea8e6e57797b`。带 old 复跑原探针，重号 V05 的反向两次都得到 200，仅变行序便令差从 +1/6 改为 +2/3。再在原包临时解压副本取 receipts 的 D、A，对 A 读取的 intake 在 V05 后附同席同值 V05b、r5b，按基线研究票先受理。分别只将副本 goal 改为 no、ready_offset_s 改为 −48、travel_s 改为 41。三次均能续签，空账和原键重取均为 200，观察摘要前缀都为 f9e37116cbab，复算均仍为 +1/6。只核行键、观察摘要和先前的主件无法发现遗漏的证据。

**修改。** 10A 负责核全批原件号、同席已知声明、逐窗明细、主件及证据修订。10D 另核原件编号唯一、登记主件仍在和逐窗引用，签发前核对本次真实原包。签发、重算返回和发件前核当前原件名册，比较中仅去掉 status、unselected。名册漂移再取当前完整授权原件，先确认有无未裁决的矛盾，禁止看到摘要不同便认定已合法换版。对当前有效的受托票，观察与整包摘要都可核且确有新的合法来源版本时，旧件回 410。冲突或错包 409，任一端失权优先 403。签发由受托服务负责，调用方自报或重算摘要不构成权威。跨键与原键重取服从统一受理记录。

**复验命令。** 仓库根执行下列各项。带 old 仅复现归档，不把该分支的进程退出当作测试通过。当前七项演算及四道原探针均退出 0。

```sh
D=specs/009-history-design-review
K=$D/10-cross-match
R=$D/reviews/10
python3 -IBS "$R/6ec09878b02cabe4/owner-negative.py" old
for f in 10A-check 10D-check 10AD-check 10F research backtrace receipts
do
  python3 -IBS "$K/$f.py" || exit 1
done
python3 -IBS "$R/6ec09878b02cabe4/owner-negative.py"
python3 -IBS "$R/334005486d20386a/owner-negative.py"
python3 -IBS "$R/ed4757359f4d06cf/owner-negative.py"
python3 -IBS "$R/ed4757359f4d06cf/clock-negative.py"
```

- 新增 source_copies。两种行序各试三列相反值、同号同值、同号异值、跨局借号。逐一实走拒签、直接复算、审计明细、空账首取、原账重取和上游同时失权。资料冲突均拒签并拦截复算，明细与两种读取回 409，失权时仍为 403。撤去冲突前不改旧账、不写空账。两件同报耗时 41 与原始明细相悖也被拒绝。新原探针重号两种顺序均回 409，data 和 snapshot 双空。
- 允许一致副本，临时重排行序可重取。副本编号排在主件之前仍指向 V05，逐窗和尝试账与原本一致。对方 p2 的反向声明不改变 p1，只剩 p2 时停签。借 V01b 或 A05 当主件被拒绝。V02 目标未知而副本肯定时，b 待核，独立 c 的资格与采用仍为真，互不补证。
- V05b 改标 r5c 后成员及汇总数值相同，观察修订不同。旧包不能重签，旧票单读、原键用旧票和新票重取均 410，新票新键 200。给原包增假原件号再重算外层摘要仍为 409。汇总计算后插入目标矛盾或合规改标分别得到 409、410，均未入账。前轮 198 次资料方拒绝仍全为 403，旧键 21 项无失败，错窗三路径 c 仍双空。
- 参照原探针临时解压方式，对原包和当前目录分别用 runpy 加载 10D-check，遍历 CHANGES 与 GOAL_CASES 并集。28 组正常原包、D 全报告、汇总与审计明细四项逐项对规范 JSON 各 28/28 相同。正文 49 处本地链接可定位。

**本轮作者候选 SHA-256。** 只修改 10D.py、10D-check.py、10D.md 和本自查，正常 10D.json 未改。仅为受托签发前提下的离线演算，无法验证真实许可签章、并发持久化或跨服务的原子提交，待同版独立复审。

```text
4bed107ee20d2d4dbc4c3b14028db79b2cdc6887cc9008b6f68b855ac8035127  10D-check.py
e2dd6024b65399c30830fa3533934db9e40ac7b533ae18dcffe8d8ee7ca2e43e  10D.json
0cb38b9835f6edb906bfe24598589cf6670a50464a675752383594d8971969df  10D.md
278cf9a73a02509a60689ad9404c8c2c560f2d975544582b9c99757a2f121b39  10D.py
```

## T035 第九版专业复验退回后重开 T028、T029

**原包复现。** 已查专业结论（本地存档）、主会话记录（本地存档）及原探针（本地存档）。归档 SHA-256 为 `38dc2b86f78655050d8eb6845d7e7355dbb93b640d5d17e565392d863e1007c2`。带 old 分组复现。b～g 逐窗撤耗时、耗时并封路、耗时并缺可调，18 次全 409，另三种对照 18 次全 200。前缀及目标登记同时撤截止，b、c、d、f、g 抛出整数与空值不能比较，e 无到场而未触发该处异常。另在同版临时解压件拦截 10D 的 summary，汇总生成后才让 csv.DictReader 改 f 的 travel 为空或 41，两次单读都发出旧摘要 200、差 +1/6。原单读仅复核原件名册，未核本次前缀修订。

**修复。** 10D 独立复算允许前缀时值缺失，逐项保留最早可动、最晚实启与余量的已证部分。给定的交接截止和外路耗时须为正整数，其他时点允许零，耗时严格正的前提仅用于本题非零路程。封路或任务为否优先。负的最晚实启、已知时点过界，以及耗时未知但已到截止，仍可排除。只有按期与到场差依赖有效截止，独立实启与到场另验。缺耗时不撤已证按期。试题部分回包保留可判窗，排除或待核窗不入组。

签发、直接复算和单次读取各自核前后登记，包含 A.roster 的逐窗目标、前缀修订与授权范围。发生漂移才重取原件区分冲突和合规换版。按上一段同一 csv.DictReader 试法，稳定时回 200 PARTIAL，实际 ask 仅依次取 prefix、action、result 各一次。改为空回 410，改为 41 回 409，均无 snapshot 或 data。失权优先 403。

**复验入口。** 在 009 目录执行以下命令。old 只作失败对照，本轮 A/D 原探针与七项演算均退出 0。

```sh
python3 -IBS reviews/10/38dc2b86f7865505/owner-negative.py old only ad
python3 -IBS reviews/10/38dc2b86f7865505/owner-negative.py only ad
for f in 10D-check 10AD-check 10A-check 10F research backtrace receipts
do
  python3 -IBS "10-cross-match/$f.py" || exit 1
done
```

- 修订件 36 次均回 200 PARTIAL。前缀和登记均缺截止的六窗保留实启和到场原值，包括 e 只有实启、g 只有到场。f 缺耗时仍有实启 1540000、到场 1558000、按期为真。单撤截止则保留两时点，按期和时差均空。两种情形其余窗口采用 4/5、出现 3/4、按期 2/5、差 +2/3。
- 10D-check 的 clock_matrix 令六窗同步按收报、可调、前缀截止、耗时、实启、到场、登记截止和封路八项分别切换。256 组全部逐窗核对，并用封存行全复用重建等值包。单看 b 至 g，有 252 组无合格分母，保留不可算原因。含 a 时这些组合只余一臂，差值为空。time_endpoints 再逐一单窗撤时值，30 次实走签票、明细、单窗新取配其余旧行复用和旧票退役。b、c 互不代填，已证另一窗采用时该局仍出现。
- 边界另核零收报、零可调、缺耗时恰到截止与早一秒、两时点皆缺时外路耗时大于或等于截止、封路和无任务优先。非正截止及耗时、布尔冒充整数、负时点、小数、两份截止冲突及明细耗时和摘要冲突均被拦。旧件读取同时撤上游权限始终 403。
- 参照原探针临时目录解压方法，分别加载原版和现版 10D-check，遍历 CHANGES 与 GOAL_CASES 并集。正常原包、D 全报告、汇总、获审计权明细按规范 JSON 对照均为 28/28 相同。10D 正文 49 处本地链接目标可定位。

**本轮作者候选 SHA-256。** 10D.json 沿用旧正常报文。只验教学数据和进程内调用，未实测真实时钟、资料签发或并发提交。本条不替代独立复审。

```text
e5683f8bbe41d131c80296956f60b3680bdb773106f65ae8236817855ecdd13d  10D-check.py
e2dd6024b65399c30830fa3533934db9e40ac7b533ae18dcffe8d8ee7ca2e43e  10D.json
d93f21b500f71c73845f6f39c51d96a2fd0e0a1474407c928e5a35587eeb6371  10D.md
cc03a02b468af03bae967180e3ff50ef87dd7210391fe638005cc5405e9385b3  10D.py
```

## T035 第十版专业复验退回后重开 T028、T029

**原版实错。** 对照专业复验（本地存档）、主会话复现（本地存档）与原试验（本地存档）。原清单摘要 `95ebe078b2e4961e2106cbfea61306c222bdc8de010040d145ed0354443ecaec`。先撤 c 收报再把其目标 yes 改为 unknown，或先撤 f 的前缀截止再把其目标登记截止改为 null。旧版资格均已待核，归一列遮住了原件变化。复跑原试验，两组均为同包、200、原账未变。修后均为异包、410、原账未变。

另将原包在临时目录解压，与候选分别载入各自的 receipts.py。用同一服务在内存内同步撤 signals 和 prefix 的上述单元，按实际成员改请求中的 fingerprint，先以合法票受理一次，再改同窗目标登记和重取票。表内分别列冻结和观察摘要前十位。两次重取均用原键，第一列响应使用原包原票，第二列使用现包现票。四组均未改账。

|版与窗|冻结前后|观察前后|原包原票|现包现票|
|---|---|---|---|---|
|封存 c|db45a68b54 未变|ec2231442b 未变|200|200|
|封存 f|91fc269c8a 未变|c8c2b1fec3 未变|200|200|
|候选 c|000ad36020 → b69820cebf|059f1ba738 → 3480c7180d|410|410|
|候选 f|540274115f → 165094ea8a|38d62347b1 → 760e7d0e49|410|410|

**修订及联调失败。** 10D 核对 10A 名册和封存行的 source_revision，按授权读取先后分开核前缀、目标、行动、结果四项修订。按当前来源整包比对后再复查已读原件。中途变化重新取证，先拒失权 403，再区分冲突 409 和合规替换 410。首次联调正常包的 revisions_equal 曾为假，基础票签不出，10A 修正冻结摘要自包含后复测。初接任务查询只核整批许可，能够在 omit5 读到已撤的 f。现由同一个受托实例在查询前后核本期签发、赛程和唯一五元键，独立按题定边界复判。未到结果层或无到场点不查。10F 沿用同一查询入口。

**复验命令。** 在 009 目录执行。下列入口均退出 0。old 用于取回原失败行为。

```sh
python3 -IBS reviews/10/95ebe078b2e4961e/owner-negative.py old
python3 -IBS reviews/10/95ebe078b2e4961e/owner-negative.py
for f in 10D-check 10F research backtrace receipts
do
  python3 -IBS "10-cross-match/$f.py" || exit 1
done
```

- 10D-check 的 evidence_changes 单独改 c 的目标、形成时间、显式空与缺项，f 的登记截止、空与缺项、可调时点前导零、资格未明时的命令覆盖，以及 b 启动、c 到场的前导零。九组的单窗业务值和汇总均未变。只有相应的来源修订和后续封存变化。原件不能重签，汇总后临时改件当次读取即 410。旧行全部复用失败，重取该窗配其余复用行与新全量一致。旧票串新件、撤权后再查均为 403，失败不记账，新票新键可取合法汇总。四项修订各自缺失、显式空、空串、布尔、错误长度和非法字符均拒。对方未用目标或 omit5 已撤窗的前缀、行动、结果和目标改动不影响原包。
- task_revisions 记录查询顺序。坏选择摘要零查询，正常仅 a、b、c、d、f、g。缺赛程、决策漏项或重号、布尔冒席、借相邻窗、直接索取 omit5 的 f 均拒。仅在受托 10A 撤 c 登记时，当前观察按期为 3/5，c 隔离为 WINDOW_UNKNOWN。缺项再改成显式空、残项和借 b 的登记，分别复核修订。恢复后回到原包。撤未达 e 的登记不影响观察。
- 临时目录与候选逐一遍历 CHANGES 和 GOAL_CASES 并集。28 组汇总报文规范 JSON 完全相同。原包、复算报告及获准审计明细每组均有变化，仅去除上述五项修订和 prefix_digest、freeze、choice_digest、observed_digest、digest 后逐字段全等。旧包均不能补签，已签旧票重取旧件 28/28 回 410 且无数据与快照。基础包冻结现为 `a7bcb16d3a187c07544e6f421bfd2c884f0127c78779c11ce03dcf2fcca546e3`，观察为 `54905d33992fd2a25df1809974b06c83f02a6fb04fdb93efb41f0dc1a7117b4a`。正文 51 处本地链接目标可定位。

**本轮作者候选 SHA-256。** 10D.json 保持原汇总样例。本次为合成数据上的设计演算，未实测线上签发、并发原子提交或外部回收，不替代独立复验。

```text
1deb34c4ccfca4e314e626d40eea119d8fc5b517f68fd0173b393b2b143a94a5  10D-check.py
e2dd6024b65399c30830fa3533934db9e40ac7b533ae18dcffe8d8ee7ca2e43e  10D.json
66c30e6d1ab2cff0ab3535af25c6c639b88af4532f4a02eb949d2bd89188f413  10D.md
9f6347d783322250f9cb790cb6ffd7686a2cb4eec5762c9ad8f61fc79f356412  10D.py
```

## T035 第十一版退回后重开 T028、T029 · 第十二版作者复验

**原错与新增边界。** 据独立专业复验（本地存档）、原问题（本地存档）和对照程序（本地存档）复跑，原清单摘要 `10a2c68f5e04de94c6b0dd8c762648ae9c38116f3a3c054ed40b903005846764`。c 的令分别改为 m2、m2r，各配外路、近路和未知。原来六例均能完成 10A，研究出站仅外路两例后置拒绝，四例误发并记账。另只改 c 或 d 的路线为未知，原来两例都按已证未采用计算。

我另将原件解压到临时目录，两版各自载入 receipts.py，内存同步替换 signals.csv 和 10A-action.csv，计一次 build 内实际进入 outcome 的行数，并经 effect 走首发。冲突后用原有权票重试同题。再试三种启动越界。下表为各自独立改一窗的实测。

|修改|封存版|本轮候选|
|---|---|---|
|c 用 m2r 近路|已读 7 行结果，200，记一笔|ROOT_COLLISION，读 0 行结果，409，不记账|
|c 用 m2r 外路|已读 7 行结果，409|ROOT_COLLISION，读 0 行结果，409，不记账|
|c 自有 m3，及时启动，路线未知|采用 3/6，差 +2/3|采用 3/5，出现 3/5，按期 3/6，差 +1/2|
|d 恰在最晚时刻启动，路线未知|采用 3/6，出现 2/5，差 −1/6|采用 3/5，出现 2/4，按期 3/6，差 0|
|c 启动 1513 秒、e 启动 1 秒、b 启动 1749 秒，分别单改|三次外路执行均为 5/5|每次 4/4，另有一根执行未判，原始启动点与 OUTSIDE_TASK 同存|

**修订。** 原执行统计先过滤非外路，近路等记录逃过检查。现按局、主体、席和真实父链归根，核到唯一完整五元键，再计执行。读口先筛已见令与显式根冲突。凭当前权限对完整受托来源重取，复核全部盲行的资格、行动定位、选择、根归属及选择摘要，才比整包或接结果。F 局部计算显式接入同一受托服务的 order_reader 与 task_reader。题内 m1 为固定执行别名，可沿登记到 m100。m2r 未登记直指 m2 即拒，m2 本身不得再有父。各项先验权限，失权回 403。

全扫仅证明搜索完整。及时实启却缺路线时用 route_unknown，保留独立按期。整队任务区间另按行动层固定授权核定，越界不将原值挪到邻窗。即使未读到场或到场登记被撤，也可判此项。早于可调但仍在任务内可计执行，不能证及时采用。已受理后取消的独立执行例加结构证明，核完整身份、覆盖、从未启动、取消与终止关系、无重启，重复原证不增加权重。

**联调记录。** 首次接入时 10A 正在改动，正常 build 一度返回 CHOICE_DRIFT，待同伴完成逐令修订核对后重新取数。组内另发现 c 借 b 的行动定位或擅填发令、受理时点，原局部演算可接受。已与 10A 同步，D 对 b 至 g 分别核全部定位、两项空值与覆写。新增越界对照第一次把局部表直接交给 summary 导致缺 study，现先核局部字段逐项等于完整报告，再从 evaluate 的报告取汇总复验。

**复验入口与实测。** 在 009 目录重放。旧件仅供对照。修订件下列命令均退出 0。组内交叉程序此处只计点名的五项。

```sh
python3 -IBS reviews/10/10a2c68f5e04de94/owner-negative.py old
python3 -IBS reviews/10/10a2c68f5e04de94/owner-negative.py
for f in 10D-check 10F research backtrace receipts
do
  python3 -IBS "10-cross-match/$f.py" || exit 1
done
python3 -IBS - <<'PY'
import runpy
suite=runpy.run_path('10-cross-match/10AD-check.py')
for name in ('check_assignment','check_route_evidence','check_parent_sources','check_action_reuse','check_start_ownership'):
    suite[name]()
PY
```

- 10D-check 的 order_ownership 枚举 b 与 c 资格三态、路线三类、有无实启、行序正反，共 648 次跨窗校验。即使重新计算选择摘要也在首个结果访问前拦截。实测缺项、重复、空段、非法令号、缺父、环、多根、跨窗引用与伪造时点均拒。异局同号、未用旁支和合法别名可保留。授权丢失先 403。
- route_and_execution 逐毫秒试 d，7 种时点含空、3 路线、3 覆盖、带令或不带令，共 126 格。24 是、26 否、76 未知。结构取消与缺轨附题得到 5/6、1 未判。重启、错根、覆盖缺一端、矛盾启动或缺证明均被拒。
- action_windows 全七窗 24 个毫秒界值，23 次真实合成源替换配局部复用，另有 5 个变体。错标、漏标、空标均拒，撤结果登记不改行动封存。无到场的 e 独立留存行动越界。测试结束后基础包恢复一致。
- 组内交叉另验 108 次跨窗冲突、108 格 c 行动、同根异链换版、六种借字段和六次中途换父。启动边界 66 格，其中 16 次同时走效果和研究出站。另有 18 格越界叠加命令与覆盖差异，及两项不完整扫描下有独立及时外路证据。
- 正常 18 个场景及 10 个局部场景逐一比第十一版。原包、报告、汇总、审计明细、票均 28/28 规范 JSON 全等，对原件原票重读亦一致。关键修复只改变受影响的异常输入和独立取消练习。正文 52 处本地链接目标可定位。

**本轮作者候选 SHA-256。** 保留旧证。这里只验证合成资料、离线时界与进程内授权切换，真实签发、分布式原子提交及实局效果仍未验证。本条不替代独立复审。

```text
5f85b84e099dc1c6b6bdde377f772e597085d0a968828610e7ca78b19d907053  10D-check.py
b03e58bed5cd7d63f6224721c0eaa10658f35db8970a54f8cbc317da9303452d  10D.json
66bce2adb582ec0a25cddd2245daa2e8a44040d812238af7b3de585af72de9d6  10D.md
c27a2a2aa0244fd34ee1f9b1c4a539e31b91ba4ea484233cb4d3b1edb39f631a  10D.py
```

## T035 第十二版退回后重开 T028、T029 · 第十三版作者复验

**复现。** 原清单摘要 `febd201de333daf36775df23e5436433f60b14f0b59bb1067942fcc29492b419`。按专业意见（本地存档）、主会话判据（本地存档）与原对照程序（本地存档）在 009 功能目录复跑。原程序只看布尔空格，未检查补出的终点能否与启动共存。e 截止 1560 秒，启动改为 1561 秒。缺到场、报到场 1559、报到场 1560 三种情形中，原版都允许 e 按期，错误下界 −1/6。其余九个时点组合未出现这一错误。

**纠正及边界。** 先核行动时界、已证实启和有效首达。无法确认任务归属时停发整批条件界与假设，不把归属冲突充当未按期。仅到场点过早或过晚越窗时丢弃该点，按其他有权证据计算。前述三例 e 仍缺到场且未及时采用，按期 3/6、观察差 +1/6 不变。e 只允许假设未按期，g 可分别假设采用和未采用，两项差为 2/4−1/3 与 2/3−1/4，界为 +1/6 至 +5/12。1559 或 1560 实启且缺到场仍有四种，界为 −1/6 至 +5/12。

曾评估把已见启动当作唯一一次。该前提在未扫或扫描有缺口时缺证。按 [09 交接](../snapshot/specs/009-history-design-review/09-ai-review/bridge.md)中 E08 的已见任务根和 C5 独立扫描约定，主报保留“是否曾及时启动外路”，另以单次假定做条件对照。近路占据的毫秒不能再给外路，有效到场早于最晚启动时还要收紧上界。允许假设未见的行动不改变任何已证启动、令根、观察分母或机会。全扫下只能补明及时而路线未知的点。

**复验命令。** old 用于重现失败，其余为本次候选，均退出 0。

```sh
python3 -IBS reviews/10/febd201de333daf3/owner-negative.py old
python3 -IBS reviews/10/febd201de333daf3/owner-negative.py
for f in 10D-check 10F research backtrace receipts
do
  python3 -IBS "10-cross-match/$f.py" || exit 1
done
```

- completion_times 通过 10A 的 raw 入口在内存替换提供方实际读取的 10A-action.csv 与 10A-result.csv 分列，未读取或更改 signals.csv。原 owner-negative.py 则在 csv.DictReader 层统一替换所读的对应字段。前者逐次核 12 组实绩、假设成员与差。另在同一分列入口重跑，30 种可行假设逐条核两组未约分计数分别为 [2,3+g] 和 [1+e,4−g]，g 为假设采用标志，e 为已判或假设按期标志。原件变更后用原票读原件或新票查原键均为 410，串票 403，账未改，新账 200，复原后原键可再验。另试截止前一毫秒、同刻、后一毫秒，缺到场时均未另开结果登记。
- completion_choices 把及时窗限定为一个或两个整数毫秒，用逐点查找独立比对区间算法。宽度两种、三类覆盖、三条路线状态、有无令、四种启动和四种到场共 576 格，主报及单次对照逐项核可行配置。另核 b 的互斥上界、错点隔离、重复机会与跨窗同根、全部空臂、部分空臂、无合格窗。gap、unscanned 和 fGap 由主报八种配置到单次假定四种，单次假定均为 −1/10 至 +5/12，未写回主报。
- action_windows 与 task_revisions 复核 OUTSIDE_TASK、任务内早于可调、START_OUTSIDE 与 WINDOW_UNKNOWN，均只对合格窗触发 `unresolved_task_binding`。此时无界、无假设、空臂计数为零。资格待核或明确排除的异常窗不能否决已经入组的其他窗。另一种情况是可行假设都有空臂，此时仍保留假设与未定义次数，原因 no_defined_completion。
- 将原包解至临时目录，和候选分别载入 10D-check，遍历 18 个场景与 10 个局部变体。原包、报告、汇总、审计明细和签票均 28/28 规范 JSON 全等，原票在相同资料下重读亦等值。原件相同但旧算法发错界时，旧受理键还须按回包核对。跨版四口受理账对照由组内另验，此处未重复计入。正文 53 处本地链接目标可定位。

**本轮作者候选 SHA-256。** 保留历史证据，10D.json 无改动。上述为合成资料离线自查，未验证实际服务、线上授权和真实比赛效果，待独立复验。

```text
eac357a87e3dc2cdde9e18233a0140771cb8cb1d291bbd6a983bbd111ff60f4a  10D-check.py
b03e58bed5cd7d63f6224721c0eaa10658f35db8970a54f8cbc317da9303452d  10D.json
46784d1d20a65a5b30b02b5e06aa1dd282aab7637b7d7e9ea6fc2ea97ada067f  10D.md
2266bcd0d46af758f2446c111411a291841f269a21662825ad243f6c9c806cc3  10D.py
```

## T022、T023 第十三版退回影响 10D · 第十四版授权探针复验

**原件与职责。** 原清单摘要 `29a9fe3c26edd696f47695901fc9e6b2d9c23bec08086fa409224048fbfa3623`。原专业意见（本地存档）及主会话复现（本地存档）记录了资格来源变化后仍开结果、最终才拒绝的实错。按[交接顺序](../snapshot/specs/009-history-design-review/10-cross-match/exchange.md)和末次复核试验（本地存档）核职责。原件逐层核验由 10A 修订，本次 10D 仅改权限试验和本记录，未改算法、样例、正文或受理账。

**原断言为何须换。** 封存件 10D-check 第 262 行假定实际只取 prefix、action、result 各一次，按通道统一拒绝，只能触及该通道的第一次。用新 10A 在首次 q2 取证时才传入无权 s2，实见 prefix、prefix、action 后止于 403。旧断言预期 prefix、action，且无法检查第二次 q1 能否被拒。现用实际顺序逐位置拒一次，若有任何一次少取、多取、错层或拒绝后续取，均令断言失败。

|环节|正常时按次序实取的 09 通道|核验要求|
|---|---|---|
|首次组装|q1，冻结后 q1，q2，封存后 q1、q2，q8，最后 q1、q2、q8|行动和结果分列须在相应阶段才读|
|完整观察再核|q1、q2，再核 q1、q2，q8，最后 q1、q2、q8|已获旧票不免除当次核权|
|签票|9 加 8 共 17 次|任意一次拒绝均不签发|
|单次效果读取|9 加两轮 8 共 25 次。whatif 另取基线 9 次，共 34 次|任意一次拒绝均回 403 DENIED，数据、快照均空|

**实测。** 在 009 功能目录执行 `python3 -IBS -u 10-cross-match/10D-check.py`。本册完整运行一次，退出 0。10A.py 与四个 10D 文件的首尾摘要一致。另组换件、重放、两出口和审批复验未在本册重复计数。

- 保留 base、withdraw、recover、omit5、extra、late、gap，再加 mixed 和 whatif。九例各先核正常签发和读取序列与回包，然后分别拒签票链上的 153 个位置和单读链上的 234 个位置。每次送入真实 09 教学 transfer，限定实际授权层、单项 scope、代次、原窗和事实，只有指定一次被置为 s2，拒绝后不得继续读取原表、证据、其他投影、扫描、结果或旧结果行。
- 两端登记损坏或撤权拒绝 1008 次，重算完成时撤权 9 次，生成汇总后撤权 18 次。仅撤 observed-global 仍可读。单独只给前缀时只核两次 q1，分别拒绝各次均立即停止。六个非 a 单窗和已撤的 f 不读 09。对三层逐一尝试错层投影和全局请求，均在实取前阻断。仅改未用的破口时刻，初取九次与复核八次均未涉全局权限，包与原件一致且复核为真。
- 基线采用 4/6、出现 3/5、执行 5/5、按期 3/6、差 +1/6。已修的令根归属、实启独立边界、可行补全、资格组合、时值缺失、任务登记、撤回与恢复均随本册复跑。以上仅证明合成资料在离线读取边界上的行为，不能据此宣称生产事务具备跨服务原子性。待独立复审。

**本轮核对 SHA-256。**

```text
e35c3f90ff76fe72872453e9265ea17952368fa625a0f7906bcdbd00ad7a6002  10A.py
61f2f6fdb1589a902366d4d72ff2e74f267d667085993698c4ac7e1f0cac436b  10D-check.py
b03e58bed5cd7d63f6224721c0eaa10658f35db8970a54f8cbc317da9303452d  10D.json
46784d1d20a65a5b30b02b5e06aa1dd282aab7637b7d7e9ea6fc2ea97ada067f  10D.md
2266bcd0d46af758f2446c111411a291841f269a21662825ad243f6c9c806cc3  10D.py
```

## 第十五版 · T028、T029、T034 名册预读和完整确认

[上轮联审](10-joint.md)指出“稳定时不另取 q1”容易被误读为资料方也能跳过 q1。核对 [10F 的复核过程](../snapshot/specs/009-history-design-review/10-cross-match/10F.md)与 [10D 的逐次取读检查](../snapshot/specs/009-history-design-review/10-cross-match/10D-check.py) 后，仅修改 [10D 第 305 行](../snapshot/specs/009-history-design-review/10-cross-match/10D.md)。受托端预读名册只查授权前缀登记，资料方完整确认仍须重取 q1。将该行改动在内存中逆替换，整篇摘要与上一版一致。10A.py、10D.py、10D.json、10D-check.py 的摘要均与上表相同。新版 10D.md 的 SHA-256 为 `fbe5e4b7fe5355bd89dbbe073564b075f6685a1d473c222e6d0a046a5193b978`。

以 `python3 -IBS` 和 `runpy.run_path` 载入 10D-check.py，用 `trace_transfers` 短验 base、withdraw、recover、whatif 四个场景。

- `index_stamp` 预读四例均未调用 09，取得的原件修订与包内一致。直接调用 `confirm_index` 和 `revisions_equal` 各自均按 q1、q2、q1、q2、q8、q1、q2、q8 顺序实取。分别拒绝完整确认第 1、3、6 次调用，四例共 12 次均在对应 q1 处停止，返回 DENIED。
- `trial_reply` 正常四例均回 200。前三例各实取 25 次，分别拒第 15、23 次。whatif 实取 34 次，分别拒第 24、32 次。上述 8 次拒绝都在对应 q1 处停止，回 403。另撤各例的当前签发登记后再测，名册预读和单次读取均未调用 09，前者报 DENIED，后者回 403。

本轮只核以上四例的授权与取读顺序。全册和跨册隔离复验由主会话统筹，作者短验不作独立验收。

## 第十九版 · T028、T029 压线到场和研究登记

**原题与原判。** 第十八版候选 `ca557ecedcf19722` 退件后，我在 D 原题的 base 上分别改研究修订、修订连登记号、压线约定和最小刻度。最初单读为 200。四次变动均使原票读到 410，却能用更换后的登记重新取包签票，换键返回 200，仍给出相同 V1 正文。恢复登记后读回原答。供稿前后相同不能证明它符合事先登记的判据。

**中断前所做复核。** 本轮已在 10D.py 和 10D-check.py 加入完整登记核对。资料方尚在改版时，我重试相同四项，已授权原票均回 409。此时错版未能获签，用空票试读得到 403，恢复登记后原答一致。空票的 403 不能充当有权换键应报 409 的证据。资料方接入新判据期间，我另核了正常原题的登记摘要 `6e8bd772…` 和 d 到场等于截止的 1560000 毫秒，按期为真。以上只记录当时实际见到的结果。

**课堂手算。** 按 [10A 研究登记](../snapshot/specs/009-history-design-review/10-cross-match/10A.md)、[前缀](../snapshot/specs/009-history-design-review/10-cross-match/10A-prefix.csv)、[行动](../snapshot/specs/009-history-design-review/10-cross-match/10A-action.csv)、[终点](../snapshot/specs/009-history-design-review/10-cross-match/10A-result.csv)及[原始逐窗表](../snapshot/outputs/design-pilot/kpx-01/10/0001/out/signals.csv)对照 FG-03 的 d，最晚启动 1560−42＝1518 秒，实启与首达各自压线。按 V1，双可判组差为 2/3−1/2＝+1/6。固定分组只要求到场严格早于截止，则为 1/3−1/2＝−1/6。两种判法下 e 和 g 仍各缺一项。按 e 按期与 g 采用的否是、否否、是是、是否顺序，后一判法的四种补全分别为 −3/10、−1/12、−1/10、+1/6。若改动启动边界，c 也压线，不能照搬这个差。手算没有建立新协议或改写观察。

**本次交回范围。** 工具风险提示中断后，按主会话缩小的分工，我仅补 [10D 正文](../snapshot/specs/009-history-design-review/10-cross-match/10D.md) §3 的课堂解释、§5 的研究登记判断及本条自查，没有再修改或运行计算脚本。正文 SHA-256 为 `8d30e8e956330faeea2dfdc160fe05010c8083486b1df140b87681b98c1a84b7`。本人未在锁定组合上独立跑完初载、在途切换、新旧键、复用与恢复，相关联验由主会话另记。本条只作作者自查，不能替代同版验收。

**第十九版锁件核对。** 对照 `proof/10.json` 所列候选 `2b5b404182f02f7fd5cbd07673fbdcfacdd7d172046060c63ad4428c711af75d`，本机 `shasum -a 256` 的四项结果逐项相同。中断前修改 10D.py 和 10D-check.py，随后修订 10D.md，10D.json 沿用原件。此次只核版本，未追加演算。

```text
35af34b648d6d5eabd6a83779fafd1be722aeb040aa1a9d816bf838b0d435702  10D-check.py
b03e58bed5cd7d63f6224721c0eaa10658f35db8970a54f8cbc317da9303452d  10D.json
8d30e8e956330faeea2dfdc160fe05010c8083486b1df140b87681b98c1a84b7  10D.md
40d9d8e7b514dfb279e3f1ce46dc79f047602781e03858de34f52a19915d95ed  10D.py
```
