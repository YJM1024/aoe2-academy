# 12B　规则运算作者自查与退修

**当前仅采用[候选 8 自查与联验记录](#current-b)。** 候选 1～7 均已退回，下方旧件自查、摘要及当时结论均已失效。历史段落中的同名文件按各自封存包取件，不能用现行同名稿替换。

## 候选 1 · 历史记录

**任务、作者、版本。** SpecFlow AOE09-13 r1 · Spec Kit 009 r1 · Phase 5 US3 · T041、T042。作者 /root/wikiab/b，组长 /root/wikiab。仅自查，未给自己出独立意见。接受条件为 [FR-004、007、008 和 SC-002、003](../spec.md)、[原始交接](../snapshot/specs/003-design-pyramids/history-review-handoff.md) 4～10、分工（本地存档）。上层负责阶段查漏与验收。未改旧稿、试点、框架或生产系统。

**候选证据。** [正文](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md) SHA-256 `e7a5a2873aac5ca85a213c63dcec51b324405a199648cf2005adb6a48f16f1b7`。[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py) SHA-256 `124035a6064dd3f792a2c9436cb02f9b7a2babc33fc8550ac9befb4655705ea7`。自查作为外置证据不自散列，组内另核。

**原始依据及反查。** 按 [范围](../snapshot/specs/009-history-design-review/12-wiki-data/scope.md) 中两套独立 003 故事和任务对照原 FR-075～077、SC-030 与试点 FR-092、SC-038。核 r17、r18.1 时点修正、原六专题批准方案 2、6、试点 W 的 design、rules A～D、domain、fields、sources 公告、contracts、ports、evidence A～F、fixture、vectors、opportunities、intake。原件 W 指 [12/0002/out](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/design.md)。直接读原输入再对照预期，未运行旧演算。另查 DES-05 原摘要和 09 bridge、economy，真实观测和合成账轨隔离。无删减或推迟原题。补在研入口、局部与全域分开、道路条件附题和 EC 第二链。旧 0001 初审缺口见初审第 2 专题、topics-v1-1 在研与种子两项、stage-review 第 12.6 的三类退回。B 实走 h/t 条件及独立求值，目录和已有 35 对 21 的校验各归 A/F，本记录不替代其验证。

**执行与证据位置。** Python 3.12.16 从项目根 `python3 -IBS specs/009-history-design-review/12-wiki-data/12B.py`，再以绝对路径从 /private/tmp 复跑，均退出 0、无标准错误。两次标准输出逐字节相同，137 行，SHA-256 `6ebf4bccb7242d3c16c7f1f645761df841a7b01e2860e50380ce91e0abb83d02`。其中 20 行 rejected 为刻意错误或越界被截住。执行中将函数运算与下列手算、旧题及扩展预期逐字段对照。读取 [history/sources](../snapshot/specs/009-history-design-review/history/sources.json) 的 12.sources，19/19 SHA-256 一致。正文 41 处链接共 34 个不同目标含锚点可读。按 [trace](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv) 过滤 T041 的 31/31 项在正文第 10 节可定位，直接 10、共同 21。[edges](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv) 任一端关联 53 条，按功能与技术双向定位，不宣称已验其它阶段产品。以下方法名也是脚本中的原始证据定位。

|专题和位置|预期及本轮实得|刻意改变与恢复|
|---|---|---|
|A、C1 · scheduling / plan|h1～6、t1～4、resume-01 共 11 项状态和 data 对照。甲共前置只付 90 食、60 金，双槽 42000 单槽 62000，已生效变 30000/50000。乙 60 金缺 40，100 金走 D 到 45000|单槽错称 42000 被拒，强制环拒，D 单独通过。改起点 5000 未开工仍需 42000 且晚 2000。槽 2 晚释放时最早 50000|
|A 扩展 · resume|当前 5000，已付 A，有效 5000，双槽或单槽还需 37000/57000，绝对 42000/62000。进度缺失时双槽 [42000,47000] 不定，单槽 [62000,67000] 必迟。零进度到 47000，2000 进度刚好 45000|12 项结构错均被拒。49 食短 1，拒硬算。补进度和余额后恢复。暂停、速率变化重取，缺段不补|
|B、C4 · operators|目标建筑与单位 13/7→16/10，仅改建筑通道 16/7。顺序 18/17，取整 14/15，团队 10/12/10。公告摘记合计 650 食 900 金|无舍入与错单位被拒，覆盖链中例外被覆盖后原规则有效。未知时序保留两个值，护甲缺件只保留独立单位。实际命中证据 5 项各撤后阻断|
|C、C2～3 · construction|甲窗差 9000/1002，乙 3159/1001，施工存续 819、取消至移除 13。合成木材实收后 175，转账后两池合 171。满队拒收，双容量一槽最早 30000|去下窗与命令仍保留能证明的事实。去退款变 60 或 135，擅花 100 被拒，补回恢复。观测原料无确切构建，不借规则推退款|
|D、C5、C7 · terrain|三独立根、五席、完整图 3/4、实测席 4/5，出生均值 36、标准差 6。替路 13 可用、14 超限。胜负甲、平、未知|缺 s2 席只余一图完整，恢复证据回 3/4。同种子异指纹拒绝。复现先后与席位形状修复见下|
|E、C6 · movement|外路余 6000、0、−4000、−2000。两近路 18000。只换距离 −2000、换速整包 +23000。原观察分别晚 22000/12000|撤 G2 外路、重签、撤 M、I 只给长度、I 齐备新发、再撤 I 逐次核四值。travel1 通行例按否决、缺证、恢复检查|
|F · editing|接入原文 U 2 秒与 2000 毫秒仅两根，V 5/6 待裁，观测 3000 核减等待 1000 才一致|误当 2 毫秒被拒。撤 alpha 只余 beta 的独立依据，再撤 beta 则无。许可、审批及正式六端传播由 C～F 验|
|EC · economics|六局 ER1 资格依次真、假、假、未知、真、真。ER2 双槽 146000、单槽 166000，六局时间均失败|同刻先、未定、后得真、未知、假。后件全改不改前缀。05 交付仍不填实启。ER2 冒充原局被拒|
|共同供给 · handoff|两种合法单槽序同解，999 食仍缺金。信号恰到有效，晚 1 毫秒只留事后。共同生效不生成强化证据|无槽且能力高也不能排程。反例去掉必然断言，保留可证条件。负荷、能力和判断内容本身留给消费方|

## 本轮失败、修复与复验

1. 组长预审命中旧脚本 `fae6f13fd921c4996572bfe37a49f762128d9b23aa3823370a756e549712e668` 的 map_stats。已在内存按下方逆差分还原且核准摘要，实复现 s4 先到 KeyError，s1=[10] 误计两图完整，空数组 ZeroDivisionError，三席未被拒。原因是先到者占用了独立根且只检查 null。现按确定重播关系将 s4 排除于独立测量，原席位表必须恰两个位置、每位合法。退修后 s4 前置、后置均不改变 3/4、4/5，单件不增根，1、0、3 席或布尔假量均拒绝。
2. 压力题原手算假设七窗全部命中 +6001 时预填 [3,3,3,3]，脚本实际 [3,4,3,4] 触发断言。回看原机会行，FG-05/A 的 49 秒窗口还余 999 毫秒，虽改近路仍有外路机会。修正预期并保留 `FG-05 short adoption bias` 反向注错，七窗余量逐项复验。原仅 FG-01/A 受影响的预期仍为 4/5、3/4，另题不混入。全域规则本身不能证明另六局符合适用条件。
3. 附题 travel1 先写成统一 /teaching/ 定位，接口组实际对外路和近路分别取 /layouts/G1/outer_u、/layouts/G1/short_u。经组长指出，核 12F 的侧号和路径后修正，速度 /rules、通行 /teaching/road，保留无回跳外壳。已对照教学给定态，不报 F 端实装。模式、时钟由服务内解析，不增加请求未知键。

**缺口。** 七组专业计算有正反演算，所有通用条件、时变排程、动态地形和结算规则的任意组合未穷举。完整原轨、真实游戏构建、许可实查、系统缓存并发和性能未执行。缺实际构建则只保留授权原码和观测，涉及实局计算与 11、13 的相应取用需补件后重跑。模型不参与求值。产品页面、真实费用及生产效果不适用。段级查漏、独立接手和统一复审由上层另行核签。

## 可还原的旧失败版本

逆差分相对于上述 SHA-256 为 124035a6… 的 12B.py。按 UTF-8 读取并 `splitlines(keepends=True)`，依序在内存执行每项 `lines[a:b] = replacements`，再 `''.join(lines)`。已还原并核对 fae6f13f…，不得写回现稿。

```json
[[794, 795, ["    for test in (scheduling, operators, construction, terrain, movement, editing, economics):\n"]], [759, 793, []], [683, 688, []], [653, 663, []], [623, 624, ["        delay = penalty if (x['match'], x['opportunity']) == ('FG-01','A') else 0\n"]], [620, 621, ["def opportunities(penalty):\n"]], [591, 598, []], [582, 590, []], [552, 559, []], [549, 550, ["        root, seed, layout = roots.get(name), seeds.get(name), layouts[name]\n"]], [544, 547, ["    for name in dict.fromkeys(copies):\n"]], [508, 511, []], [336, 339, []], [257, 259, []], [230, 251, []], [162, 164, []], [144, 145, ["def plan(goals, at, free, done=(), requires=PREREQ):\n"]]]
```

退修前函数全文如下。

```python
def map_stats(data, copies, seeds, layouts, roots, spawn):
    accepted, unknown, signatures, seen = [], [], {}, set()
    for name in dict.fromkeys(copies):
        if name in ('failed', 'redrawn'):
            continue
        root, seed, layout = roots.get(name), seeds.get(name), layouts[name]
        if seed is not None and signatures.setdefault(seed, layout) != layout:
            raise ValueError('inconsistent deterministic layout')
        if root is None:
            unknown.append(name)
        elif root not in seen:
            seen.add(root)
            accepted.append(name)
    observations = [v for k in accepted for v in data[k] if v is not None]
    complete = [k for k in accepted if None not in data[k]]
    mean = sum(Q(sum(v != 'blocked' for v in data[k]), len(data[k])) for k in complete)
    rate = Q(sum(v != 'blocked' for v in observations), len(observations)) if observations else None
    gaps = [spawn[k] for k in accepted if spawn[k] is not None]
    return [len(accepted), len(accepted)*2, len(observations), len(complete),
            str(mean/len(complete)) if complete else None, str(rate) if rate is not None else None,
            sum(gaps)/len(gaps) if gaps else None, unknown, len({layouts[k] for k in accepted})]
```

---

<a id="archive-b2"></a>
## T052 退修后的候选 2 · 历史记录

本节为候选 2 旧记录。上文的摘要、逆差分和初查结论止于候选 1，旧文中“上述”均指原件。候选 1 封存包（本地存档）及原 自查（本地存档）保留原貌。按退回复审（本地存档）及重做分工（本地存档）追加当轮证据。SpecFlow AOE09-13 r1，Spec Kit 009 r1，T041、T042。作者 /root/wikiab/b，原作者返修交组长 /root/wikiab 内审。作者不作独立通过结论。

### 候选、来源与方法

|新件|SHA-256|
|---|---|
|[规则与变更依据](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md)|af66db7e5cc12fccc0315da2680f6df7098644ffec8fcf9c29fda54158e105da|
|[演算及错报](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)|775cdd32b85c04a44ba1e0c2ae908a73ad9b7d119e4f85926f85084f02774db6|
|[属性与样本原始题设](../snapshot/specs/009-history-design-review/12-wiki-data/12B-stats.json)|05550e9d48265b51ddd9e94259be0d6b2bf28479ad3572b644a8b1411bab84d5|
|[初始坐标题设](../snapshot/specs/009-history-design-review/12-wiki-data/12B-spawn.json)|04a37896b85a7ca23702994f151efbd42ac85edc8d8d4b08a6153d7e716039b8|

回核六份原评语和 [产品树 F47～52](../snapshot/docs/capabilities/product-tree.md#f47)、[K1.02～06](../snapshot/docs/capabilities/capability-tree.md#k1-02) 及 [任务分表](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv) 中含 T041 的 31 项原动作。A 核装包与词典，B 核公式、时代、作用、坐标、时间和许可范围，F 核权限、原词和读回。C、D、E 的取得时间、纠错任务绑定、声明限度和同值换件提醒，分别落实为独立样本授权、实例与时序查验、只用已知支撑和不同原件换定位。没有把跨组退件计作 B 已修项。六份原评语和整版摘要可经上方退回入口查阅。未改原始批准分母，不借旧签。

### 复现、修改与验法

|原退回或近似遗漏|旧件实际及整改|预期与本轮结果|
|---|---|---|
|B 评语（本地存档） 1 和 A 装包|原 124035a6… 配套装包 standard、event 均成功但无 channel。新件读 A 的真实 effect，按字段、通道、组拆键|两种模式均返回 mark/personal/mark，另证 team 时独立，依次删除 effect 的 12 个必填键，每次仅删一个，12 次均拒算|
|B 评语 2 与 F 重叠顺序|从原 t3 只加 B、只加 C 或加 ABCD，甲乙均冲突，未知文明在旧 B 和 F 均只报 actor。完整前置 AB 时未知文明确应待核。将文明无关与所有文明均不能满足的条件提前判|t3+B 回 conflict / completed 和 actor 缺口，补 A 后只报 actor。独立真值表 16 个完成子集 × 3 种文明输入（甲、乙、未知）× 3 种时代输入（已达、未达、未知）共 144 组。另走 F 原读口 48 组逐字段相符。第二槽释放从 25000 改 25001 翻转按期性|
|F47～49 只演示单发，未并列两侧全属性|按同一可查询词条增 12B-stats，需时代、文明、升级条件和显式观察授权。保留缺量定性关系|两边基础 40/8/1、180/5/3，生效 40/10/1、180/7/3。理论 16 独立于 120−104。改损失 15 报冲突，缺附加数值仅去理论 damage，保留定性和独立有权样本。缺文明或时代的观察不得借用|
|时间和来源|初联时 F.audit 用默认截止拒绝晚窗，且同一 65 起初承载四份不同观测。改显式提前、晚到与损失分件，三道变体独立 19、65、定位，F 回查真实原件与 66 的样本用途和窗口|同刻有序可见，无序或发生晚于知晓拦截。5002 知、5001 截止不命中，改截止 5003 可取。无样本授权不扫，撤显式对象先拒。早期提示、空查、替换席位、代次或命中、恢复均按 stat_tests 和下列联验|
|K1.06 从间距不能还原坐标|另用合成初始轨，原例不变。组长预审指出早版附题先筛后验会漏掉同根变更，False 冒充起点，同种独立抽取和复现概念也需拆分。先验全批根及类型，加固定种子协议，W 原例也拒同根异图|6 席内 4 合、1 范围外、1 缺。改 9 个配置轴均独立排除，换席变 3、2、1。重播不增重，错根或同种异图拒判。补齐并纠正边界为 6、0、0|
|共同供给|核 11.5 所列退出、首个偏离、机会、教学负荷和适用门槛，七窗原表仅证采用情况和到达|未据 FG-02/B 断言实际按时启动。全域加 7000→7001 可比两率由 3/4 变 3/3，ER1 第二项工作量 35000→35001 从恰好改迟 1。原 A～F、C1～7 及 EC 仍完整复跑|

从项目根和 /private/tmp 用 Python 3.12.16 `-IBS` 对新 12B.py 复跑，标准输出两次相同，209 行（41 行为刻意错报或越界被拒），摘要 `9f85b04e2d9f1e4db33d203aa2f8f1b803865ad74259d01ca5084bd4e86b6882`。正文 48 处链接、40 个不同目标含锚点检查，原 W 的 19/19 件摘要相符。T041 在正文可定位 31/31 项，关联 53 条正反关系，覆盖口径同原自查。其余原稿主张和真实运行边界保持。

### 组审纠错与计数复验

本轮组长发现正文第 11.1 节与当前自查把 effect 字段数都误写成 13。先前正文摘要为 `99fece93a59a4ec3d9c2873e62ea233a7a3e8e5604ff8afb1bea7c75dd0f5c32`，此前自查摘要为 `74f0f8877ea6b60b84d3affb53c42ed48b39c28ba78ab8e5076369511e97137f`。现从 [N04 原卡](../snapshot/specs/009-history-design-review/12-wiki-data/12A-cards.json) 的 /local/N04/effect 读取键名，与正文逐项核对，再提取脚本输出以 effect requires 开头的逐键拒算行。原件、正文和拒算清单为相同的 12 个键，含 channel，均无重复。这 12 行属于上述 41 行，和在研输入的 12 个结构反例分开。更正文档及自查，演算和数据未改。重新核正文链接、31 个任务项、53 条关联、历史来源、两次全量演算和下列跨组复验，当前候选摘要见本节文件表。

### 候选 2 实际跨组读回

以下无凭据的 read66 调用只适用 ec545a93 旧版（本地存档）。候选 3 须用同次 invoke 的内部凭据。旧件对 FG-02/B 的保留意见已因纳入口径 V1 重新判定，见[当轮更正](#archive-b3)。

下列为从仓库根 `python3 -IBS` 独立取同题实测的复现片段。首次将非默认响应交默认态的 read66 时，校验拒绝，按实际给定态重读后 21 组状态和数据、可见 65 的原件路径、命中的 66 来源均相符。不能用同题默认答案替换给定态。自查只记录当次实际收到的 A、F 接口，统一候选仍需组内、联审及整体复核。

```python
from pathlib import Path
import runpy,itertools,json
K=Path('specs/009-history-design-review/12-wiki-data')
a,b,f=[runpy.run_path(str(K/f'12{x}.py')) for x in 'ABF']
for mode in ('standard','event'):
 z=a['assemble'](a['cards'](),a['dictionary'](),mode)
 print(mode,b['unlock_key'](z['definitions']['N04']['effect']))
q=b['comparison_request']()
for term,key in [('弓手','actor'),('箭楼','target')]:
 assert a['search']('G1',term)==[q['query']['context'][key]]
print('search both OK')
raw=b['read'](K/'12B-stats.json')
for g in ('','stats_no_hit','stats_missing_bonus','stats_early','stats_order_missing','stats_cutoff_order_missing','stats_precedes','stats_late','stats_wider','stats_wrong_seat','stats_wrong_generation','stats_other_build','stats_missing_age','stats_missing_civ','stats_confounded','stats_missing_projectile','stats_missing_settlement','stats_different_loss','stats_no_match_grant','stats_hit_revoked','stats_revoked'):
 r=b['comparison_request']()
 x=f['reply'](r,g)
 assert b['compare'](r['query']['context'],g)==(x['status'],x.get('data')),(g,x)
 f['audit'](r,x)
 if 'data' in x:
  y=f['read66'](r,x,g)
  for p in x['proof']:
   s=raw
   for k in p['locator'].strip('/').split('/'):s=s[k]
   if p['track']=='observed':
    assert (s['before']-s['after'])==x['data']['facts']['sample']['damage']['value']
    assert y['sample']['source']['id']==x['data']['facts']['sample']['source']
 print(g,x['status'])
t=next(v for v in b['read'](b['W']/'ports.json') if v['request']['request']=='t3')
q=t['request']
c=q['query']['context']
n=0
for actor in [None,b['ref']('Civilization','a'),b['ref']('Civilization','b')]:
 c['actor']=actor
 for d in itertools.product((0,1), repeat=4):
  c['state']['completed']=[b['ref']('Technology',k) for k,v in zip('ABCD',d) if v]
  expect=b['evaluate']('research.route',c)
  x=f['reply'](q,t['given'])
  assert expect==(x['status'],x.get('data'))
  n+=1
print('T3 variants',n)
```

**缺口和下游。** 实战原局、真实稳定抽样、服务器时钟与票据、真实身份保护及并发撤权仍未验证。新增题仅为合成可执行条件。未访外部、未运行旧试点。11、13 可接收有据字段及明确限制，不以这些练习签专业推荐或真实对局结论。

<a id="archive-b3"></a>
## T052 退修后的候选 3 · 历史记录

**责任与来源。** SpecFlow AOE09-13 r1，Spec Kit 009 r1 · US3 · T041、T042。原作者 /root/wikiab/b 自查，交 /root/wikiab 内审。按原分工（本地存档）、本轮安排（本地存档）、候选 1 原审（本地存档）、候选 2 六份专业原审（本地存档）及整合复现（本地存档）重核。候选 2 归档（本地存档）的清单（本地存档）摘要 ec545a93a7c374b9894d8b517e4752bf9ad4e687db78cb2dd8aa723d50ccd046，逐项验 118 件内容。其原自查（本地存档）摘要 cab642aaf078d5123910502a592fc726a1764a41be09e19044521cb6d85ec8c1。两轮旧评语、旧稿和失败仅供追溯。

|候选 3 文件|SHA-256|
|---|---|
|[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md)|37f93009c26b6abc95e46b7661ea27e3dc5a6e97ed987432c856ef1601333678|
|[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)|919112e4e9985825725c449773f29a232a1203d68514ab04f8be499845d4df22|
|[实测题设及新补件](../snapshot/specs/009-history-design-review/12-wiki-data/12B-stats.json)|7777fce7631cf63a3338666f445fe1a9520939ba7bebcf18d0e71bb8d500e668|
|[初始坐标题设，未改，已重测](../snapshot/specs/009-history-design-review/12-wiki-data/12B-spawn.json)|04a37896b85a7ca23702994f151efbd42ac85edc8d8d4b08a6153d7e716039b8|

### 原错、影响和修后结果

1. **空扫截点误退。** 复现规则审查（本地存档）第一项。旧版 stats_wider 查询在 5000 升级生效时实测一条、截止 5003，仅改生效至 4999 后空扫却落回 5001。会漏掉 5002 才可知的新件。现由 `compare_with_scan` 在查样本前按环境锁定截止和序。`scan_and_recheck` 和下方真实读回均检出命中与空扫为同一截止 5003。空扫命中数 0，未选 19，仍可重查实际目录及原件。新原证 OBS1-late-fix 与原筛选相符，5002 知晓，另取一次凭据后命中，旧据仍为 0。模拟迟知仅在副本上改 5002，截止 5001 时不可见，真实读入的 OBS1 及覆盖差分分列。恢复默认值仍为 5001 知晓。独立原件、模拟演练及失权不读三种状态见[正文 11.3](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md#comparison)。
2. **点被写成空段。** 复现消费审查（本地存档）第三项。旧版命中及未命中均可写 [5000,5000]。按实体 common 第 32 行、08-execution 第 209～225 行，点和时段分存。现 4999、5000、5001 三个所问点的取用段分别为 [4999,5000)、[5000,5001)、[5001,5002)。五份独立原件 × 三所问点 × 三生效点共 45 组，逐次核实际 66、65、19、推算 13/16 及命中，证据仅在 5000 且升级条件吻合时命中。另验知晓早于发生、同刻缺接收序、同刻缺冻结序均不能作证。无实测许可只保留规则答，样本未扫描。
3. **同值异问借旧答重建 66。** 复现规则审查第二项。旧版有效时点 4999、所问点 5000 与 5001 的同号空答互换后仍可重建另一窗口。现 F 在 `invoke` 中取 B 当次扫描，并把内部凭据与完整输入、给定态及输出绑定。五对同值异问分别改两种环境下的所问点、同问改环境、改生效点、t1 将截止 45000 改 44000。双向试用对方凭据和无凭据均拒，各自原据可读。明确撤样本、撤对象、失权、恢复仍用旧代次均不发据。换 session-C 第 12 代重新授权，才重新取得实测。
4. **恢复登记定义。** 第 2 版把 02/B 仅作路线选择，缺了安全时段语义。[原口径 V1](../snapshot/outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md)第 7、13、30、32 行给出定义、实绩和边界（此处已改正候选 3 误写的两个空行行号）。摘要 89fcfea9c965d0f14dc534a169702e9e2e5a6818ad116ac5ff59dc5db614d23f 为整份文件 SHA-256。同目录原始 opportunities.csv 与 W 表逐字节相等，均为 50a8863cbe1de1bcb904e770f4a0e2b92bafecffcd6fc736162a6dff40774866。G1 行程先从规则独算 42000，后对七行表。02/B 在 [−46000,−42000] 及时实启，受阻后到场 +3000，能反驳“及时启动一定按时到”，无从否定限定不中断的命题。只缩该窗 1 毫秒，原是改待补。实启 −43000 与 −42000 的另证分别翻为是、否，−41000 虽也能配出到场却与 V1 冲突。只缩 4001 后原合法点保留但该窗失格。全加 18001 后仍拒原窗外点、原未知、否和错窗。组长指出目标集重复会被静默去重，已改为拒绝，并拒裸字符串、含非文本及非法时长。
5. **区分重切资格与重判及时。** [正文第 12 节](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md#ferry)及 `ferry_tests`。原两率 4/6、3/5，局部 01/A 加 6001 为 4/5、3/4。全加 6001 合格 02/A、03/A、04/A、05/A，冻结原标签为 3/4、3/4，重判前三项待补，05/A 仍否，两者已知均 0/1，界为 0/4 至 3/4。全加 7001 去 05/A 后冻结两率 3/3，重判三项待补，无可判分母。对应 01/A 绝对最迟 1510999，余 −1001。另验原口径 V1 缺失、单窗撤证、全撤及恢复。缺协议只留内部待核项，无从报告采用率。独立以原表端点核 23 个增量 × 128 种命中子集，重算每窗、每局名单及界。无权、任务改变或原证矛盾的补件不进演算。只说明重判口径，不重写原实绩。

### 重做同版全查

- 由 [trace](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv) 的 T041 回查 31 项，含规则 10、共同供给 21，[edges](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv) 两端关联 53 对。原 US21、试点 US27 与 009 仍各取原分母。A 的相关性、C 的证据时间、D 的反例、E 的 7001 校正和 F 的错窗在 B 只核实际交界。A 的标准及活动 N04 均可读通道键，原卡、正文与逐删拒算均同 12 名。G1 的弓手、箭楼搜索各得到对应 Ref。t3 的三种文明态与 16 个完成集共 48 组过 F，B 内部另核三种时代。原装包、许可签出和六端整体复验另由各责任人承担。
- 从项目根执行 `python3 -IBS specs/009-history-design-review/12-wiki-data/12B.py`，再从 /private/tmp 用绝对路径执行同件。Python 3.12.16，两次退出 0、标准错误空，逐字节相等。263 行，其中 62 行是主动错报、错形或越界被拒。输出 SHA-256 为 8e5f94fed6cce3b01b9d072ce7476141e380823511f01e2003e530c010d25c58。正文 51 处链接、42 个不同目标含锚点可达。历史 12.sources 共 19 件逐一核原摘要。
- 本轮仍跑 scheduling、operators、construction、terrain、movement、editing、economics、handoff、revised_research、stat_tests、spawn_tests 及两项新增复演。按原输入独算，甲两槽 42000、单槽 62000，已工作 5000 后剩 37000、57000，次槽 25000/25001 翻转。顺序 18/17，取整 14/15/16，建筑与单位 13/7→16/10，受控实损 16 改 15 报冲突。乙施工 3159、1001、819、13，合成两池合计 171。原布局完整图 3/4、实测席 4/5，新坐标 4 合 1 越界 1 缺，补证 6 合。四路 42000、18000、50000、18000，撤母件全停，独立齐备仅恢复 G1 外路。EC 同刻无序按 60～90，ER1 六局真、假、假、未知、真、真，ER2 六局均失时，05 仍不补实启。未见新偏差。

### 联验原始命令

从项目根在 `python3 -IBS` 执行以下片段。对 22 种给定态核数据、原证及实际读取，另核错配、补件和资格。此处 2,944 组为作者按端点重新枚举，不与组核重复计数。原始教学样本、时序和身份是设计题设，未验真实游戏、稳定抽样、时钟、授权并发与线上撤权。未跑旧试点。11、13 不得把这些推演当作实际能力或推荐证据。下一步为组长内审和整版重新验收。

```python
from pathlib import Path
import runpy,itertools,json
K=Path('specs/009-history-design-review/12-wiki-data')
a,b,f=[runpy.run_path(str(K/f'12{x}.py')) for x in 'ABF']
op=b['inputs']('operator')
scale=b['Q'](*op['ratio'])
assert [b['apply_steps'](op['round_base'],[('mul',scale,'scalar',step),('mul',2,'scalar','floor')])[0]
        for step in ('floor','none','even')]==[14,15,16]
for mode in ('standard','event'):
 z=a['assemble'](a['cards'](),a['dictionary'](),mode)
 print(mode,b['unlock_key'](z['definitions']['N04']['effect']))
q=b['comparison_request']()
for term,key in [('弓手','actor'),('箭楼','target')]:
 assert a['search']('G1',term)==[q['query']['context'][key]]
print('search both OK')
raw=b['read'](K/'12B-stats.json')
for g in ('','stats_no_hit','stats_missing_bonus','stats_early','stats_order_missing','stats_cutoff_order_missing','stats_precedes','stats_late','stats_wider','stats_wider_fixed','stats_wrong_seat','stats_wrong_generation','stats_other_build','stats_missing_age','stats_missing_civ','stats_confounded','stats_missing_projectile','stats_missing_settlement','stats_different_loss','stats_no_match_grant','stats_hit_revoked','stats_revoked'):
 r=b['comparison_request']()
 x,ticket=f['invoke'](r,g)
 assert b['compare'](r['query']['context'],g)==(x['status'],x.get('data')),(g,x)
 f['audit'](r,x)
 if 'data' in x:
  y=f['read66'](r,x,g,receipt=ticket)
  assert y['sample_scan']==b['compare_with_scan'](r['query']['context'],g)[2]
  for p in x['proof']:
   s=raw
   for k in p['locator'].strip('/').split('/'):s=s[k]
   if p['track']=='observed':
    assert (s['before']-s['after'])==x['data']['facts']['sample']['damage']['value']
    assert y['sample']['source']['id']==x['data']['facts']['sample']['source']
 print(g,x['status'])
t=next(v for v in b['read'](b['W']/'ports.json') if v['request']['request']=='t3')
q=t['request']
c=q['query']['context']
n=0
for actor in [None,b['ref']('Civilization','a'),b['ref']('Civilization','b')]:
 c['actor']=actor
 for d in itertools.product((0,1), repeat=4):
  c['state']['completed']=[b['ref']('Technology',k) for k,v in zip('ABCD',d) if v]
  expect=b['evaluate']('research.route',c)
  x=f['reply'](q,t['given'])
  assert expect==(x['status'],x.get('data'))
  n+=1
print('T3 variants',n)
from copy import deepcopy
def same_reply(q,g,r,h):
 x,A=f['invoke'](q,g)
 y,B=f['invoke'](r,h)
 assert A and B and A is not B and x==y
 for request,env,result,ok,bad in ((q,g,x,A,B),(r,h,y,B,A)):
  assert f['read66'](request,result,env,receipt=ok)['request']==request
  for other in (bad,None):
   try:f['read66'](request,result,env,receipt=other)
   except ValueError:continue
   raise AssertionError('accepted unbound read')
q=b['comparison_request']()
q['query']['context']['state']['effective_ms']=4999
r=deepcopy(q)
r['query']['context']['at_ms']=5001
for g in ('','stats_wider'):
 same_reply(q,g,r,g)
same_reply(q,'',q,'stats_wider')
r=deepcopy(q)
r['query']['context']['state']['effective_ms']=4998
same_reply(q,'stats_wider',r,'stats_wider')
t=next(v for v in b['read'](b['W']/'ports.json') if v['request']['request']=='t1')
r=deepcopy(t['request'])
r['query']['context']['state']['deadline_ms']=44000
same_reply(t['request'],t['given'],r,t['given'])
print('same public, different input or scope',5)
n=0
for env,at,effect in itertools.product(('','stats_early','stats_wider','stats_wider_fixed','stats_different_loss'),
                                      (4999,5000,5001),(4999,5000,5001)):
 r=b['comparison_request']()
 c=r['query']['context']
 c['at_ms'],c['state']['effective_ms']=at,effect
 x,ticket=f['invoke'](r,env)
 record=f['read66'](r,x,env,receipt=ticket)
 scan=record['sample_scan']
 match=at==5000 and effect==(4999 if env=='stats_wider_fixed' else 5000)
 assert scan['point_ms']==at and scan['window']==[at,at+1] and scan['selector']==c
 assert scan['cutoff_ms']==(5003 if env.startswith('stats_wider') else 5001)
 assert scan['cutoff_seq']==3 and scan['hits']==int(match) and ('sample' in record)==match
 assert (scan['source'] is not None)==match and ('sample' in x['data']['facts'])==match
 assert x['data']['hypothesis']['damage']['value']==(16 if at>=effect else 13)
 if match:
  proof,=[p for p in x['proof'] if p['track']=='observed']
  group,name=proof['locator'].split('/')[1:]
  row=raw[group][name]
  assert row['at_ms']==at and row['effective_ms']==effect and row['cutoff_ms']==scan['cutoff_ms']
  assert x['data']['facts']['sample']['source']==scan['source']==record['sample']['source']['id']
 n+=1
print('5 sources times 9 point/effect combinations',n)
x,ticket=f['invoke'](q,'stats_wider')
y,new=f['invoke'](q,'stats_wider_fixed')
assert f['read66'](q,y,'stats_wider_fixed',receipt=new)['sample_scan']['hits']==1
assert f['read66'](q,x,'stats_wider',receipt=ticket)['sample_scan']['hits']==0
for env in ('stats_revoked','stats_hit_revoked',f['REVOKE'],f['RESTORE']):
 v,t=f['invoke'](q,env)
 assert t is None and 'data' not in v
r=dict(b['comparison_request'](),epoch=12,reader='session-C')
v,t=f['invoke'](r,f['RESTORE'])
assert v['status']=='ok' and f['read66'](r,v,f['RESTORE'],receipt=t)['sample_scan']['hits']==1
print('fresh rights',v['status'])
items=['FG-'+k for k in ['01/A','02/A','02/B','03/A','04/A','05/A','06/A']]
slack=[6000,13000,4000,8000,18000,7000,5000]
old=['no','yes','yes','yes','yes','no','unknown']
thresholds={0,1}|{s+d for s,d in itertools.product(slack,(-1,0,1))}
n=0
for e,mask in itertools.product(sorted(thresholds),range(128)):
 names=[k for i,k in enumerate(items) if mask>>i&1]
 table=b['ferry'](e,names)
 for use in ('frozen','timely'):
  expected={}
  for k,budget,label in zip(items,slack,old):
   delay=e if k in names else 0
   state=label
   if use=='timely' and label=='yes':
    possible={s<=-42000-delay for s in (-42000-budget,-42000)}
    state='yes' if possible=={True} else 'unknown'
   if budget>=delay:expected[k]=state
   assert table['windows'][k][use]==expected.get(k)
  games={}
  for game in {k.split('/')[0] for k in expected}:
   values={v for k,v in expected.items() if k.startswith(game+'/')}
   games[game]='yes' if 'yes' in values else 'no' if values=={'no'} else 'unknown'
  for level,states in (('windows',expected),('games',games)):
   z=table[use][level]
   for label in ('yes','no','unknown'):
    assert z[label]==sorted(k for k in states if states[k]==label)
   y,u,total=len(z['yes']),len(z['unknown']),len(states)
   assert z['known']==total-u and z['bounds']==([y,y+u,total] if total else None)
 n+=1
print('eligibility and both readings',n)
```

<a id="archive-b4"></a>
## T052 退修后的候选 4 · 历史记录

**责任、范围与版本。** SpecFlow AOE09-13 r1 · Step 3，Spec Kit 009 r1 · US3 · T041、T042。原作者 /root/wikiab/b 自查，交 /root/wikiab 内审。按原始职责（本地存档）、第二轮分工（本地存档）、第三轮分工（本地存档）及本轮安排（本地存档）重核。候选 3 摘要 ed9cdd9c18ef7d419ce5ea19b8fb1706b846478a248dcecc3e182b579017b711。读取固定六岗意见（本地存档）和主会话复现（本地存档），以清单（本地存档）逐件比对封存包（本地存档）的 119 件内容。旧自查（本地存档）摘要 1ae7685c2b65bb0f895253cbb1bd338c8acf7b2f74de5487458743ecd36db352。历史分工、中间稿和旧自查不替代当前结果。

|候选 4 交件|SHA-256|
|---|---|
|[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md)|5c734b70f4e2d3242aebc683388f7439ddb82df000a4ba5beb23a2fc5e493909|
|[离线演算](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)|6b13aef3f1ba97a9382a1737bd2f4b8dc9e5df712cffa989e39b78fb01efaeae|
|[新增的文明与先修题设](../snapshot/specs/009-history-design-review/12-wiki-data/12B-route.json)|4aed1a0a16ccb9633861ed6156e7a5438a2f2708d6e4d3bbf40b991ecf9bd1f3|
|[属性与实测，未改已重验](../snapshot/specs/009-history-design-review/12-wiki-data/12B-stats.json)|7777fce7631cf63a3338666f445fe1a9520939ba7bebcf18d0e71bb8d500e668|
|[初始坐标，未改已重验](../snapshot/specs/009-history-design-review/12-wiki-data/12B-spawn.json)|04a37896b85a7ca23702994f151efbd42ac85edc8d8d4b08a6153d7e716039b8|

### 失败复现、纠错及复验

- **独立否定被遗漏。** 按规则原审（本地存档）及 [F48.01、F48.02、K1.02](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv)复建。旧 t3 改 100 金，明给文明时两支在 3000 起步分别可、不可，3001 起步两支都不可。删文明却都只报 actor。现先核完备性，再对相容分支逐一排程和报价。后一题保留 unverified / actor，另报 feasible=false、within_deadline=false。实际完成点 45001、48001。截止改为 45001、已完成 A、目录未全分别撤去该共同否定。只缺 A 而声称 B 已生效在两类目录中都冲突。ABCD 仅在甲乙穷尽且未明给文明时才可由两支共同否决，明给任一方各查其自身限制。`research_path` 同源展开，时代不详时只保留最宽松假设下仍成立的否决。详见[正文 11.1.1](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md#route-check)和 `route_tests`。
- **余额、时代、完成项和时限不能替代。** 双槽 3000 起步，截止 45000，89 食 100 金，甲欠 1 食，乙超时 3000。共同只能判不可行。减 1 金后两支均欠，再晚起 1 毫秒两支均迟。改为不问时限后只剩欠款共同否定。明给乙、余 60 金，0 起步保留原 t2 缺 40 金，3001 起步加独立超时。单槽、双槽、时代未达、先修错序、已生效 D、已生效 A、补证和无时限均重算。结构错误时 route_value 与 evaluate 均给 invalid_request，无数据，不冒充冲突。
- **同值冲突丢失读取边。** 原 B 与 ABCD 两题经 F 同次凭据都只有空公开依据，没有实际先修或候选排除记录。现由 B 在取件时登记 reads，经 F 交同次 `route_scan`。前一题记录 B 缺 A，后一题分别为甲禁 D 与乙禁 B+C，均不读取排程和工费。补 A 后出现合法路径和槽及工费读边。两份相同公答互换凭据双向拒绝。只改 expected 不改计算，改 C 为 29 秒撤去共同迟到，改 C 需金 61 时原 t3 两路都欠，续排报价亦变 61。内存试换版本头四项均停，撤掉试换恢复。校验由原件开始，tech-a/b → tech-common，route-a/b → work-cost → [W 的四个原始字段](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/vectors.json)，见正文 11.1.2 和下方复演。
- **在研读两次的风险。** 初次对接时 F 先按附件验款，B 又从默认环境取同名资料。组审指出可能混用版本。改为 `resume_precheck` 产生一次性标识和附件，F 核 50 食 60 金，49 食不调续排，50 食足额才由 `resume` 核对原选择、原条件及冻结原值后单次消费。换工期、换截止、错环境、伪附件、重复使用、余额不足和过期均拒。原直接演算入口及原报文不改。核同一案件上的 `resume_scan` 与 `resume_funded`。
- **访问侧和历史记录。** 按消费原审（本地存档）复现四题在两种外侧来源、两代的 16 组错误，旧版各 8 组错给刷新和补版。F 修后全部不可读，无凭据。联验另发现 t1、t3、stats1、map1 四题变更当前版时误拒有权历史件。F 先核相关侧的权限和有效版本，B 接受核准后的历史与无关侧条件并原样登记。五题两种读法六种环境共 60 组，当前变更须刷新，历史仍可读，历史失权与过期均按所问侧停。首次退回过的 54 个原场景现逐字段一致。
- **原义和行号。** [原口径](../snapshot/outputs/design-pilot/kpx-01/source/docs/architecture/cross-match/cases.md)原引用两个空行有误。第 7 行是定义，13 行是 02/B，30 行是反例判别，32 行是 01/A 原局回查。已更正正文第 12 节及上方历史记录的定位，`resume_reads` 核原句。原分类与重判各自保留。全域增加 6001 后原标签 3/4，重判 0/1，三项待补，增加 7001 后无可判项。未改原研究材料。

### 同版全量实测及边界

按 [009 原规格](../spec.md) FR-004、007、008，[原交接](../snapshot/specs/003-design-pyramids/history-review-handoff.md) §6.2 和[关联](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv)反核 T041 的 31 项，直接规则 10、供给 21，共 53 条关联。旧试点 US27 和历史 US21 分列。目录词典、许可、命题、传播与六端由各责任人核本范围，B 在边界上查已选成员、既有许可、反例、纠错和实取件。未据其他作者上一轮签字判定本轮成立。

Python 3.12.16，自项目根运行 `python3 -IBS specs/009-history-design-review/12-wiki-data/12B.py`，再以绝对路径从 /private/tmp 执行。两次均退出 0、无标准错误，逐字节一致，296 行含 72 行主动错报或非法输入被拒，输出 SHA-256 为 c7131996149a15e39dbcad195a61bf8a466237da44455f9d19c9609a8e029795。正文 56 个链接、44 个不同目标含锚点可达，历史原件 19 件逐项核摘要，N04 的 12 个键与正文、拒错清单一致。再次按上方候选 3 联验片段在当前件核 22 种观察环境、48 组 t3、5 对同值异问、45 组观察时点与 2,944 组换窗。与组审相同的题不重复记入独立覆盖。

原七类求值和 A～F 题全量复跑。甲双槽、单槽 42000、62000，已工作 5000 后剩 37000、57000。顺序 18/17、舍入 14/15/16。建筑和单位 13/7 到 16/10。另证 15 与理论 16 冲突，5003 截止的旧空查和补件仍分开。施工存续 819、移除差 13，合成两池 171。原图完整图和实测席 3/4、4/5，新图 4 合、1 越界、1 缺证。G1/G2 外路 42000、50000，独立撤补按原范围。EC 仍核交存同刻、ER1 六项真、假、假、未知、真、真，ER2 全迟，05 交付仍不能补实启。

本次额外独算双槽 16 种已完成集合 × 3 种主体 × 2 种目录 × 6 种起点和截止 × 4 种余额，共 2,304 组，连 F 的实际响应、未公开读取及 65 字段一起核对。下方仅在内存试改源值、保留原文件。未接真实许可、实战、并发发布和线上凭据，未评模型或性能。当前最弱处为授权与冻结事务只做课堂演练。11、13 仍须按实际数据另核资格。交组长重验，不作独立验收判断。

### 本轮复演

在仓库根用 `python3 -IBS` 执行以下片段。

```python
import runpy,json
from copy import deepcopy
from itertools import product
from pathlib import Path
K=Path("specs/009-history-design-review/12-wiki-data")
b,f=[runpy.run_path(str(K/("12"+k+".py"))) for k in "BF"]
ports={v['request']['request']:v['request'] for v in b['read'](b['W']/'ports.json')}
def invoke(q,g=''):
 o,t=f['invoke'](q,g)
 if t is None:
  assert 'data' not in o
  return o,None
 d=f['read66'](q,o,g,receipt=t)
 assert d['environment']==g and d['request']==q
 return o,d
legacy=list(f['cases']())
assert len(legacy)==54
for _,g,q,expected in legacy:
 assert b['exact'](invoke(q,g)[0],expected)
print('legacy',len(legacy))
valid={'a':{'','A','AB','AC','ABC'},'b':{'','A','AB','AC','D','AD','ABD','ACD'}}
starts=((0,41999),(0,42000),(0,45000),(3000,45000),(3001,45000),(3001,None))
funds=((90,100),(89,100),(89,99),(50,60))
n=0
for mask,actor,env,(at,due),(food,gold) in product(range(16),'ab?',('','route_open'),starts,funds):
 done=''.join(k for i,k in enumerate('ABCD') if mask>>i&1)
 q=deepcopy(ports['t3'])
 c=q['query']['context']
 c.update(actor=None if actor=='?' else b['ref']('Civilization',actor),at_ms=at)
 c['state'].update(food=food,gold=gold,deadline_ms=due,completed=[b['ref']('Technology',k) for k in done])
 o,d=invoke(q,env)
 log=d['route_scan']
 assert b['route_with_scan'](c,env)==(o['status'],o['data'],log)
 assert log['selector']==c and log['conditions']==env and log['completed']==list(done)
 assert log['catalog_complete']==(not env)
 closed=actor!='?' or not env
 assert log['exhaustive']==closed
 live=[]
 for side in ('ab' if actor=='?' else actor):
  branch=log['candidates'][side]
  if done not in valid[side]:
   assert branch['reasons'] and 'finish_ms' not in branch and 'route-'+side not in log['reads']
   continue
  assert not branch['reasons']
  if side=='a':
   elapsed=12000*('A' not in done)+max(20000*('B' not in done),30000*('C' not in done))
   cost=(40*('A' not in done)+50*('B' not in done),60*('C' not in done))
  else:
   elapsed=45000*('D' not in done)
   cost=(0,100*('D' not in done))
  late=due is not None and at+elapsed>due
  short=[b['amount'](x-y,u) for x,y,u in zip(cost,(food,gold),('food','gold')) if x>y]
  assert branch['finish_ms']==at+elapsed and branch['due']==dict(zip(('food','gold'),cost))
  assert branch['within_deadline'] is (None if due is None else not late)
  assert branch['affordable']==(not short) and branch['feasible']==(not late and not short)
  live.append((late,bool(short)))
 conflict=('A' not in done and bool(set(done)&set('BC'))) or (closed and not live)
 if conflict:
  assert o['status']=='conflict' and o['data']['gap']=='completed' and not o['proof']
 elif actor=='?':
  want={'gap':'actor'}
  if closed and live and all(x or y for x,y in live):
   h=want['hypothesis']={'feasible':False}
   if all(x for x,y in live):h['within_deadline']=False
   if all(y for x,y in live):h['affordable']=False
  assert o['status']=='unverified' and o['data']==want
 else:
  h={'feasible':not late and not short}
  if short:
   h['shortage']=short[0] if len(short)==1 else short
   if late:h['within_deadline']=False
  else:h.update(route='B+C' if actor=='a' else 'D',finish=b['amount'](elapsed,'ms'))
  assert o['status']=='ok' and o['data']=={'hypothesis':h}
 assert {p['ref']['id']:[v.removeprefix('/data/') for v in p['supports']] for p in o['proof']}==log['supports']
 n+=1
print('independent matrix',n)
resume=b['read'](K/'resume.json')['request']
for req in (ports['t1'],ports['h1'],resume,b['comparison_request']()):
 for src,epoch in product((ports['s2']['scopes'][0],f['map_scope']()),(6,7)):
  q=deepcopy(dict(req,epoch=epoch,scopes=[src]))
  q['scopes'][0].update(dict.fromkeys(f['COMBINATION']))
  v,d=invoke(q)
  assert v['status']=='unavailable' and d is None
print('wrong source',16)
m=0
for req in [ports['t1'],ports['t3'],b['comparison_request'](),f['map_request'](),resume]:
 for mode in ('current','historical'):
  q=deepcopy(req)
  q['scopes'][0]['read_mode']=mode
  base=invoke(q)[0]
  for g in ('','current_changed','right_changed','history_denied','revoke_right','expired_rights'):
   o,d=invoke(q,g)
   if g=='expired_rights' or (g=='history_denied' and mode=='historical'):
    assert o['status']=='unavailable' and d is None
   elif g=='current_changed' and mode=='current':
    assert o['status']=='refresh_scope' and d is None
   else:
    assert o==base
    for k in ('route_scan','sample_scan','resume_scan'):
     if k in d:assert d[k]['conditions']==g
   m+=1
print('current or historical',m)
for food in (49,50):
 q=deepcopy(resume)
 q['query']['context']['state']['food']=food
 o,d=invoke(q,'C1-resume')
 assert d['resume_funded']==(food==50)
 assert d['resume_scan']['due']=={'food':50,'gold':60}
 assert o['data']['hypothesis']['feasible']==(food==50)
print('resume funded threshold',2)
from zipfile import ZipFile
from hashlib import sha256
p=K.parent/'reviews/12/ed9cdd9c18ef7d41'
old=b['read'](p/'manifest.json')
with ZipFile(p/'package.zip') as z:
 assert len(old['files'])==119
 for name,digest in old['files'].items():
  assert sha256(z.read(name)).hexdigest()==digest
print('archived files',len(old['files']))
ctx=deepcopy(ports['t3']['query']['context'])
ctx['at_ms']=3001
ctx['state']['gold']=100
call=b['route_with_scan']
scope=call.__globals__
source=scope['read']
def change(path):
 raw=source(path)
 if path.name=='12B-route.json':raw.update(header)
 if path.name=='vectors.json':raw['tech'].update(override)
 return raw
header,override={},{}
reference=call(ctx)
try:
 scope['read']=change
 for key,value in [('build','G2'),('ruleset','other'),('recording','book2'),('revision',True)]:
  header={key:value}
  assert call(ctx)==('unavailable',None,None)
 header={}
 override={'expected':'irrelevant'}
 assert call(ctx)==reference
 override={'work_s':[12,20,29]}
 assert call(ctx)[1]=={'gap':'actor'}
 override={'gold':[0,0,61]}
 base=deepcopy(ports['t3']['query']['context'])
 assert call(base)[1]['hypothesis']=={'feasible':False,'affordable':False}
 scan,token=b['resume_precheck'](resume['query']['context'],'C1-resume')
 assert scan['due']['gold']==61
finally:
 scope['read']=source
assert call(ctx)==reference
print('header, duration, price and removal restored')
for code in ('B','ABCD'):
 q=deepcopy(ports['t3'])
 q['query']['context']['state']['completed']=[b['ref']('Technology',x) for x in code]
 o,t=f['invoke'](q)
 if code=='B':q1,x1,t1=q,o,t
 else:q2,x2,t2=q,o,t
assert x1==x2
for q,x,t in [(q1,x1,t2),(q2,x2,t1)]:
 try:f['read66'](q,x,receipt=t)
 except ValueError:continue
 raise AssertionError('swapped read accepted')
print('conflicts, wrong receipts both rejected')
```

<a id="archive-b5"></a>
## T052 第五轮 · B 历史自查

**责任与版本。** SpecFlow AOE09-13 r1 · Step 3，Spec Kit 009 r1 · US3，T041、T042。原作者 /root/wikiab/b 自查，交 /root/wikiab 内审。按原分工（本地存档）、上一轮要求（本地存档）、本轮安排（本地存档）、[原交接](../snapshot/specs/003-design-pyramids/history-review-handoff.md) §6.2、六岗意见（本地存档）及整合复现（本地存档）执行。候选 4 归档（本地存档）按清单（本地存档）核 120 件，锁定摘要 1a2c7bfd1ef49ae739a98edcbb26853382946361c39e073b87be5c902e642e75。B 上轮意见（本地存档）仅限旧件。上轮整包退回，本轮重新查证。

|候选 5 作者交件，均与上轮封存内容逐字节相同|SHA-256|
|---|---|
|[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md)|5c734b70f4e2d3242aebc683388f7439ddb82df000a4ba5beb23a2fc5e493909|
|[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)|6b13aef3f1ba97a9382a1737bd2f4b8dc9e5df712cffa989e39b78fb01efaeae|
|[文明与先修](../snapshot/specs/009-history-design-review/12-wiki-data/12B-route.json)|4aed1a0a16ccb9633861ed6156e7a5438a2f2708d6e4d3bbf40b991ecf9bd1f3|
|[属性与观测](../snapshot/specs/009-history-design-review/12-wiki-data/12B-stats.json)|7777fce7631cf63a3338666f445fe1a9520939ba7bebcf18d0e71bb8d500e668|
|[出生坐标](../snapshot/specs/009-history-design-review/12-wiki-data/12B-spawn.json)|04a37896b85a7ca23702994f151efbd42ac85edc8d8d4b08a6153d7e716039b8|

### 复核依据和复演范围

1. 逐项核对[分表](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv)中含 T041 的十项规则设计与二十一项供给条件，正文均可定位，[功能与技术关联](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv)共 53 对。F47.01、F51.01～02、F52.01～02 的名称证据、跨版比较和回位由 A、F 实取，B 只用已选且已核本侧的定义。第 7 节的异议交接依赖 C、D 的授权和受理，旧批失效须停止沿用。两项本轮退回分别影响这些消费关系，不改变七类计算定义。
2. Python 3.12.16 在项目根以 `python3 -IBS specs/009-history-design-review/12-wiki-data/12B.py` 全跑，再从 /private/tmp 按同一文件绝对路径执行。两个进程均退出 0，无标准错误。标准输出相同，296 行，含 72 行主动拒错，摘要 c7131996149a15e39dbcad195a61bf8a466237da44455f9d19c9609a8e029795。正文 56 处链接和锚点共 44 个目标。核原历史来源 19 件、N04 的原卡与正文和逐键删除共 12 个同名键。实际跑过七类计算、六个问题、双构建、在研、地图、施工观察、编辑与 EC 交存及 ER1/ER2。仅重读旧资料，没有运行旧试点。
3. 取上轮自查存档（本地存档）的最后两个 Python 段，分别在本轮当前包执行，分别核 22 种观测环境、48 组 t3、5 对同值异问、45 组时点与 2,944 组换窗，以及原 54 题、2,304 组文明排程、16 组错来源、60 组历史与当前条件、在研两侧余额边界、同答冲突错凭与原值替换。原脚本的 119 件校验针对候选 3，候选 4 的 120 件另核。两段均通过，不复用往轮运行结果。

### 本轮相邻分支与反证

**追加排程。** 已核 A 生效，起点 5000，50 食，第二槽 26000 可用时先让较长的 C 在首槽到 35000，B 用第二槽到 46000。只把第二槽推迟 1 毫秒，最早完成变 46001。乙 D 需至 50000。截止 46000、金 60、未知文明时，后者两路都迟，但仅乙欠款。目录未穷尽不声称全域都迟。以两个目录、三种文明状态、三档金、五个释放点和四种时限共 360 组交 F 的同次 66 与手算比对。六份记录均追到共同先修，乙限制四份，乙路线两份，工费和槽各四份，改 expected 无一命中。转运同名的单位不能用于科技求值，G2 的科技也不能进入 G1 的三个科技题。

**时间与许可。** 按受理退回（本地存档）先复现旧版，三种必要附件分别查空，交叉撤销、许可截止和留存截止，九种旧批的系统 31、32 秒仍可另开单。新版第 30 秒合法受理，31、32 秒均拒。旧批若实际取过译文，到期也被拒。新批剔除已失权译文后可用原公告另开，未读译文和无关 gamma 不拖停。六种材料状态 × 三种权利边界 × 三个时刻，共 54 组，每组对照旧批和按该时点重建的新批。恢复到合法原材料后可重算，未恢复原失效批次。

**名称与配对。** 按实体原审（本地存档）在旧件上复现单条原名相斥和缺证明都判待核。新版 [A](../snapshot/specs/009-history-design-review/12-wiki-data/12A.py) 双向目录和 [F](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py) 的 d5、d7、s1、s2、端点五口按 12 个原件状态联测。单条相斥、左右登记名或同域属性名冲突、重复或对立证明须裁定。撤去证明须补证。各保留可核的 30、35 hp 及无关的新增、退出和独立科技。仅同名不推数差，有证同名延续和有证改名均得 +5 hp。G1 的转运、弓手、箭楼仍可按版本与类型查询，不能以 G2 的同形词代入。恢复后按同一次 66 复核旧空查，未使用恢复后的新凭据替代旧证。

我在本轮联验发现单条相斥同时缺右侧生命量时，初版 5c2c8841 的内部记录已知两因，公开仅给 mapping。按旧 [contracts.md](../snapshot/outputs/design-pilot/kpx-01/12/0002/out/contracts.md) 第 43 行回报作者。复验 name_mixed 后已给 conflict 及 mapping、profile 两个缺口，只保留 30 hp，不发缺失的 35 或推算差值。另验 name_missing 和 name_mapping_denied 两份公开答复相同，66 能区分读到空表与未获读取，互换凭据均拒。

**词条恢复。** 五种环境各试两个词。已有改名证据撤去，原别名不可用，当前本名仍可读。两端本名相同但缺对应时可读各自本名，不能因此跨版配对。另取冲突、缺件、重获原证三个目录，各以单项分页取三页，拼回各自全查。六次换材料后继续使用上一页的凭据都要求刷新。未登记的名称给定态在三类入口均拒绝。

**边界。** 本轮仅更新 B 作者自查，五件均未改。B 的登记、求值、消费证据已经在本地教学范围复核，未测真实游戏、生产身份核验、持久凭据、并发撤权、模型效果与性能。涉及 11 与 13 的供给仍须使用同一合法快照，不能根据本演练直接推荐或上线。下游整体、跨组及独立复审均另核。

首遍汇总校验误把五份联验脚本与 B 的五份交件互比，复查时 A、F 也已更新，该遍不取证。改为逐路径比较起止摘要，重新执行上述各项及以下联验。

### 本轮新增联验原件

仓库根以 `python3 -IBS` 执行下列片段。计数按实际题设及检查口径分别列示。

```python
from pathlib import Path
from itertools import product
from copy import deepcopy
import runpy,json
K=Path("specs/009-history-design-review/12-wiki-data")
a,b,c,d,f=[runpy.run_path(str(K/('12'+k+'.py'))) for k in 'ABCDF']
ports={r['request']['request']:r for r in b['read'](b['W']/'ports.json')}
def audit(q,g=''):
 answer,ticket=f['invoke'](q,g)
 if 'data' not in answer:
  assert ticket is None
  return answer,None
 received=f['read66'](q,answer,g,receipt=ticket)
 assert received['request']==q and received['environment']==g
 return answer,received
# 先修已生效，双槽中长任务先上较早释放的槽。
n=0
for env,civ,balance,free,limit in product(('','route_open'),(None,'a','b'),(59,60,100),(24999,25000,26000,26001,36000),(45999,46000,46001,None)):
 q=deepcopy(ports['t3']['request'])
 z=q['query']['context']
 z.update(actor=b['ref']('Civilization',civ) if civ else None,at_ms=5000)
 z['state'].update(completed=[b['ref']('Technology','A')],food=50,gold=balance,deadline_ms=limit)
 z['state']['facilities'][1]['free_ms']=free
 o,r=audit(q,env)
 s=r['route_scan']
 assert s['selector']==z and s['conditions']==env and s['exhaustive']==(bool(civ) or env=='')
 # 空闲槽可在 35000 接第二件，若另一槽在此之前可用则另占一槽。
 nominal={'a':(max(35000,min(free,35000)+20000),60),'b':(50000,100)}
 want={}
 for k in ('ab' if civ is None else civ):
  end,gold=nominal[k]
  ok=balance>=gold and (limit is None or end<=limit)
  late=limit is not None and end>limit
  row=s['candidates'][k]
  assert (row['finish_ms'],row['affordable'],row['feasible'])==(end,balance>=gold,ok)
  assert row['within_deadline'] is (None if limit is None else not late)
  want[k]=(ok,late,balance<gold)
 if not civ:
  expect={'gap':'actor'}
  if not env and not any(v[0] for v in want.values()):
   h=expect['hypothesis']={'feasible':False}
   if all(v[1] for v in want.values()):h['within_deadline']=False
   if all(v[2] for v in want.values()):h['affordable']=False
  assert o['status']=='unverified' and o['data']==expect
 else:
  assert o['data']['hypothesis']['feasible']==want[civ][0]
 n+=1
print('joint late-slot, before and after',n)
logs=[]
for uid,done in [('t1',''),('t2',''),('t3',''),('t3','B'),('t3','ABCD')]:
 q=deepcopy(ports[uid]['request'])
 q['query']['context']['state']['completed']=[b['ref']('Technology',k) for k in done]
 logs.append(audit(q)[1]['route_scan'])
logs.append(audit(b['read'](K/'resume.json')['request'],'C1-resume')[1]['resume_scan'])
for log in logs:
 for key,edge in log['reads'].items():
  raw=json.loads(Path(edge['file']).read_text())
  for part in edge['locator'].strip('/').split('/'):raw=raw[part]
  assert {k:raw[k] for k in edge['fields']}==edge['value']
keys=('tech-common','tech-b','route-b','work-cost','slots')
counts=[sum(bool(b['route_dependents'](log,key)) for log in logs) for key in keys]
assert counts==[6,4,2,4,4]
assert not any(b['route_dependents'](log,'work-cost',['expected']) for log in logs)
print('actual reads across 6 requests',counts)
# 两类身份同码，取到错误类型也不得以另一身份求值。
assert a['search']('G1','转运')==[b['ref'](kind,'goal') for kind in ('Technology','UnitType')]
for name in ('t1','t2','t3'):
 good=ports[name]['request']
 assert audit(good,ports[name]['given'])[0]==ports[name]['expect']
 for wrong in (b['ref']('UnitType','goal'),b['ref']('Technology','t1')):
  assert audit(dict(good,ref=wrong))[0]['status']=='unavailable'
print('typed members 3 valid 6 denied')
# 同一旧批的查空、已用译文及未读附件，在实际系统时刻再核。
def issued(batch,t):
 try:return d['renew'](batch,use_at=t)
 except ValueError:return None
def prepare(v):
 batch=c['derive'](v,['alpha'])
 c['verify'](v,batch,['alpha'])
 return batch
runs=0
for case,(field,last) in product(('match','bulletin','correction','gamma','used','unused'),
                                 [('revoked_at',31),('valid',[10,31]),('retain_until',31)]):
 name='translation' if case in ('used','unused') else case
 v=c['sample']()
 if case=='match':v['documents'][name]['known_ms']=7101
 elif case in ('bulletin','correction','unused'):v['documents'][name]['text']=''
 v['grants'][name][field]=last
 original=prepare(v)
 if case in ('match','bulletin','correction','unused'):assert name not in original['documents']
 if case=='used':assert name in original['documents']
 required=case not in ('gamma','unused')
 first=issued(original,30)
 assert first and (name in first['grants'])==required
 for t in (30,31,32):
  assert c['allowed'](v['grants'][name],name,t,'wiki')==(t==30)
  assert bool(issued(original,t))==(t==30 or not required)
  fresh=prepare(dict(v,clock=t))
  assert bool(issued(fresh,t))==(t==30 or case in ('used','unused','gamma'))
  runs+=1
 restored=prepare(c['sample']())
 assert issued(restored,32) and bool(issued(original,32))==bool(not required)
print('old and new grants at boundary',runs)
# 在原义与单个变更上检查可判定的 30/35 生命与有据同一性。
variants=['name_left','name_right','name_stat','name_stat_right','name_title','name_title_right',
          'name_repeat','name_disagree','name_missing','name_continued','name_homonym','name_restored']
for env in variants:
 raw=a['name_fixture'](env)
 item=raw['units']
 signed={'name_restored':'renamed','name_continued':'continued'}.get(env)
 state='ok' if signed else 'unverified' if env in ('name_missing','name_homonym') else 'conflict'
 for direction in (True,False):
  flag,doc=a['diff'](item,reverse=direction)
  assert flag==state,(env,direction,flag)
  changes=doc['facts']['changes']
  assert len([x for x in changes if x['change'] in ('added','removed')])==2
  known=[x['change'] for x in changes if x['change'] in ('continued','renamed')]
  assert known==([signed] if signed else []),(env,known)
 flag,data=a['parallel_terms'](item)
 assert flag==state and data['facts']['left']['value']==30 and data['facts']['right']['value']==35
 if signed:
  assert data['derived']==dict(mapping=signed,delta=b['amount'](5,'hp'))
 else:
  assert 'derived' not in data
 # G1 转运、弓手、箭楼均非本次争议的目标，故不依赖该对端的改名证明。
 for term,kind,code in [('转运','Technology','goal'),('弓手','UnitType','archer'),('箭楼','BuildingType','target')]:
  assert a['search']('G1',term,kind,raw=raw)==[b['ref'](kind,code)]
print('catalog and directly bound members',len(variants))
# 仅读取有权课堂的姓名更正。争议不推翻每侧独立生命，邻近科技可照常读取。
seen=[]
for env in variants:
 flag='ok' if env in ('name_continued','name_restored') else 'unverified' if env in ('name_missing','name_homonym') else 'conflict'
 q=f['term_pair_request']()
 out,t=f['invoke'](q,env)
 assert out['status']==flag,(env,out)
 log=f['read66'](q,out,env,receipt=t)
 assert log['environment']==env and log['name_scan']['conditions']==env
 ev=[r for r in log['name_scan']['events'] if r['op']=='diff']
 assert len(ev)==2
 for item in ev:
  observed=item['reads']['/units/titleProof']
  assert observed['value']==a['name_fixture'](env)['units']['titleProof']
 facts=out['data']['facts']
 assert (facts['left']['value'],facts['right']['value'])==(30,35)
 assert facts['left']['unit']==facts['right']['unit']=='hp'
 if flag=='ok':
  assert out['data']['derived']==dict(mapping='continued' if env=='name_continued' else 'renamed',delta=b['amount'](5,'hp'))
 else:
  assert 'derived' not in out['data']
  assert 'titleProof' not in [v['ref']['id'] for v in out['proof']]
 seen.append((q,out,t,env,log))
 for name in ('d5','d7'):
  query=ports[name]['request']
  val,dep=audit(query,env)
  assert val['status']==flag,(name,env,val)
  assert dep['name_scan']
  changes=val['data']['facts']['changes']
  varied={x['change'] for x in changes}
  if name=='d7':assert {'added','removed'}<=varied
  assert ('renamed' in varied)==(env=='name_restored')
  assert ('continued' in varied)==(env=='name_continued')
 for name in ('s1','s2'):
  value,entry=audit(ports[name]['request'],env)
  members=value['data']['facts']['candidates']
  assert b['ref']('Technology','t1') in members
  assert (b['ref']('UnitType','u2') in members)==(env in ('name_continued','name_homonym','name_restored') and name=='s1')
for (q,out,t,env,log) in seen:
 assert f['read66'](q,out,env,receipt=t)==log
 if env=='name_restored':continue
 try:f['read66'](q,out,env,receipt=seen[-1][2])
 except ValueError:continue
 raise AssertionError('restored receipt replaced an older reading')
print('name states through endpoint, catalog and search',len(seen)*5)
q=f['term_pair_request']()
mixed,d0=audit(q,'name_mixed')
assert mixed['status']=='conflict' and set(mixed['data']['gap'])=={'mapping','profile'}
assert mixed['data']['facts']['left']['value']==30
assert 'right' not in mixed['data']['facts'] and 'derived' not in mixed['data']
old=[]
for g in ('name_missing','name_mapping_denied'):
 o,t=f['invoke'](q,g)
 log=f['read66'](q,o,g,receipt=t)
 old.append((o,t))
 for v in log['name_scan']['events']:
  if v['op']=='diff':
   p='/units/titleProof'
   if g=='name_missing':
    assert v['reads'][p]['value']==[]
   else:
    assert p not in v['reads'] and v['skipped'][p]=='not_authorized'
assert old[0][0]==old[1][0]
for index,g in enumerate(('name_missing','name_mapping_denied')):
 try:f['read66'](q,old[index][0],g,receipt=old[1-index][1])
 except ValueError:continue
 raise AssertionError('same answer cannot substitute for another read')
print('same public, different evidence')
# 对可判的本名与别名分别点读。核三个场景的分页边界及更正后失效。
for env in ('name_left','name_missing','name_continued','name_homonym','name_restored'):
 for term in ('斥候','先遣'):
  ok=(env in ('name_continued','name_homonym','name_restored') if term=='斥候'
      else env not in ('name_continued','name_homonym'))
  out,log=audit(f['name_entry'](term),env)
  assert out['status']==('ok' if ok else 'unavailable')
  assert bool(out.get('return_key'))==ok and bool(log)==ok
for env in ('name_left','name_missing','name_restored'):
 q=ports['d7']['request']
 full,_=audit(q,env)
 page=dict(q,page_size=1)
 visible=[]
 for offset in range(3):
  out,log=audit(page,env)
  assert log['name_scan']['page']['start']==offset
  visible.extend(out['data']['facts']['changes'])
  if offset<2:
   page=dict(page,cursor=out['next'])
   other='name_left' if env=='name_restored' else 'name_restored'
   o,r=audit(page,other)
   assert o['status']=='refresh_scope' and r is None
  else:
   assert out['next'] is None
 assert visible==full['data']['facts']['changes']
for req in (f['term_pair_request'](),f['name_entry'](),ports['d7']['request']):
 assert audit(req,'name_unknown')[0]['status']=='unavailable'
print('10 entries, 9 pages, 6 cross-edition stops, 3 unknowns')
```

<a id="archive-b6"></a>
## T052 第六轮 · B 历史自查

**责任和交件。** SpecFlow AOE09-13 r1 · Step 3，Spec Kit 009 r1 · US3 T041～042。/root/wikiab/b 按原分工（本地存档）、上轮范围（本地存档）、本轮要求（本地存档）与[原交接](../snapshot/specs/003-design-pyramids/history-review-handoff.md) §6.2 复查，交 /root/wikiab 内审。六岗原审（本地存档）中的 B 意见（本地存档）仅对旧件有效。原包（本地存档）逐件比对清单（本地存档） 120 件，摘要 65b0c6ab04f43ebeb2488e3ac956c9bfd62e9a9dc3d4e4d7486ced34f0b6da95。B 五件原文保留，本次仅新增作者复验记录。

|第六轮 B 交件|SHA-256|
|---|---|
|[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md)|5c734b70f4e2d3242aebc683388f7439ddb82df000a4ba5beb23a2fc5e493909|
|[离线演算](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)|6b13aef3f1ba97a9382a1737bd2f4b8dc9e5df712cffa989e39b78fb01efaeae|
|[文明与先修](../snapshot/specs/009-history-design-review/12-wiki-data/12B-route.json)|4aed1a0a16ccb9633861ed6156e7a5438a2f2708d6e4d3bbf40b991ecf9bd1f3|
|[属性与观测](../snapshot/specs/009-history-design-review/12-wiki-data/12B-stats.json)|7777fce7631cf63a3338666f445fe1a9520939ba7bebcf18d0e71bb8d500e668|
|[出生坐标](../snapshot/specs/009-history-design-review/12-wiki-data/12B-spawn.json)|04a37896b85a7ca23702994f151efbd42ac85edc8d8d4b08a6153d7e716039b8|

### 差异与手算核对

1. **旧件失配。** 依实体原审（本地存档）和主会话复现（本地存档），在旧 A d055fce1、F 142eaf7d 逐一改内存原件，将 G1 海岸的 /words/G1/5 拆为标准和自定义两行。两种行序各问两个模式，错两次。只重复标准，自定义仍错指标准。修订 true 置于修订 1 之前，两侧都读到人为写入的“错版”。八次点读错五次。读取后还原原件。
2. **配置和依据。** [A](../snapshot/specs/009-history-design-review/12-wiki-data/12A.py) 与 [F](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py) 修后复验上述八问，加原共享行和仅标准行各两问。十次可读均核原行、65 与同次 66，另两次因同模式重复或本模式缺件拒读。标准两选分别为 80×80、100 食及 96×80、160 食。自定义为 72×72、0 食。配置的 65 指向地图，66 另核所取词行与地图、内容包。仅交换行序时两种模式的配置答复都相同，实读位置不同，沿用旧位置均须刷新。撤地图许可均拒，其他独立科技保持。
3. **转运求值。** 两类同名同号，G1 标准科技为研究目标，单位为搬运单位。八组给定含互换位置、错型修订、未登记模式、重复科技且原码相斥、分别缺件与恢复。共十六次点读、十六次带来处的求值。仅六次能沿科技原词进入排程，甲双槽在 42000 毫秒完成。单位从不进入科技排程。重复或缺科技词条也封锁依赖该来处的请求。直接按已核 G1 科技、登记目录和 C1 等原给定态求值，原 t1～3 的二十四次结果都未受词条改变影响。
4. **分组。** §11.4 的随机出生题另有模板。r3 原席 1 在界内，席 2 未知。只把该次模板换成同尺寸海岸，或只换模式，均排除 m3、m4，范围内、范围外及未测由 4、1、1 变为 3、1、0，恢复后回到 4、1、1。没有把海岸地图选项当成真实出生证据。
5. **词条与固定路线。** 据组检，先前 F 3d1ae602 在 G1 外路词录重复时，w2、w4、m1 等抛出异常。本人在新增四项 [routeMembers](../snapshot/specs/009-history-design-review/12-wiki-data/12A-origin.json) 的同版件复验。将登记行倒序，分别重复名册、重复词条、撤去该构建的规则词条、倒排词条。w2、w4、m1～4 的 24 次独立读取仍与原答相同。前三种变更阻断依赖词义的 w0。登记原序 G1 外路、近路分别在第 0、2 行，倒排后在第 3、1 行，按实际行核 66。四项登记逐一缺行、重复、用布尔修订及换错定位，交叉 G1 两路与通行已知或待补共 64 次。登记有误影响本侧明确所指时先拒读，其余按实际条件判断。恢复后两路均可重算。
6. **附题 travel1。** 用原 h1 外壳按 §6 的路线、道路、通行、人数和同速 2×2×3×3×3 组合，76 次有明确反证，30 次缺件，均只核明确的路线登记，监看 A、B 的 fixture.json 实读次数均为 0。2 次足证按每秒 2 单位得外路 84÷2、近路 36÷2 秒。核 65 的对应距离、/rules、/teaching/road，66 的登记、规则和布局，另验每路错成员、错修订、错道路拒读及人数布尔错型。修订影响 A 的查证和 F 的消费，B 沿用原先已核身份后的计算约定。

### 同版自查

在仓库根用 Python 3.12 `-IBS` 单进程串行执行。重核[分表](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv) 10 项规则设计、21 项供给边界与[关系](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv) 53 对、历史来源 19 件、N04 逐删 12 项。用 runpy 从项目根及 /private/tmp 取同一 B 绝对路径，七类规则及六题、双构建、推进中状态、EC 与 ER1、ER2 等各项通过。两次均无标准错误，输出均 296 行，72 行主动拒错，SHA-256 为 c7131996149a15e39dbcad195a61bf8a466237da44455f9d19c9609a8e029795。

取上轮作者存档（本地存档）最后三段 Python，按本轮文件逐段重做。观测 22 态、45 组时点、t3 的 48 组、换窗 2,944 组，原 54 题、排程 2,304 组、16 组错来源、60 组读权、在研余额、换件及拒错，另加 360 组槽释放、六份实际依赖、54 组新旧批、60 组名称入口、10 次词条点读、9 次分页及补证均合。追加四对公开同答、依据不同的回位核对，原件可回，换件刷新，八次凭据交叉均拒。

执行前后逐件比对 A、B、C、D、F 脚本、配套原件、关系及分表、B 正文及本记录共 21 件的摘要，均未变化。本轮仅核本地合成题中的规则计算与直接交接，身份和模式仍由上游鉴别。下游若沿原词定位，须随原件重核。未测实局、生产鉴权、持久回位、并发、模型和性能。组内及独立复审另行判断。

### 新增联验原件

仓库根下以 `python3 -IBS` 执行。原件只读，变参均在内存副本中完成。

```python
from pathlib import Path
from copy import deepcopy as cp
import json,runpy
K=Path('specs/009-history-design-review/12-wiki-data')
b,f=[runpy.run_path(str(K/('12'+k+'.py'))) for k in 'BF']
a=f['lesson']('A')
prior=a['origin']
ctx=prior.__globals__
source=json.loads((K/'12A-origin.json').read_text())
ports={p['request']['request']:p for p in b['read'](b['W']/'ports.json')}
def entry(q,term):
 t=q['ref']['kind']
 back=dict(f['comeback']('wiki',q['ref']),query=term,filters={'type':t},field='definition')
 return dict(cp(q),query=dict(mode='entry',field='definition',type=t,term=term,examples=False),return_to=back)
def invoke(q,expected,g=''):
 ans,key=f['invoke'](q,g)
 assert ans['status']==expected,(q['query']['field'],expected,ans)
 if expected=='unavailable':
  assert key is None and len(ans)==3
  return None,None
 log=f['read66'](q,ans,g,receipt=key)
 return ans,log
def trace(q,index):
 out,info=invoke(q,'ok')
 point='/words/G1/'+str(index)
 assert [p['locator'] for p in out['proof']]==[point]
 row=raw['words']['G1'][index]
 assert out['data']['facts']=={k:row[k] for k in ('code','modes','meaning','name')}
 defs=[v for v in info['name_scan']['events'] if v['op']=='definition']
 assert len(defs)==1 and defs[0]['decision']['word']==point
 assert defs[0]['reads'][point]['value']==row
 return out
def install(before,count,rows):
 global raw
 raw=cp(source)
 raw['words']['G1'][before:before+count]=cp(rows)
 a['origin']=ctx['origin']=lambda:cp(raw)
def restore():
 a['origin']=ctx['origin']=prior
def shifts(q,old,new):
 assert old[0]==new[0] and old[1]!=new[1]
 bind=f['frozen'](q,'class',old[1])
 assert f['reopen'](bind,q,'class',new[1])['status']=='refresh_scope'
def pos(q):
 out,key=f['invoke'](q)
 return out,f['position66'](q,out,receipt=key)
w=source['words']['G1']
z=w[5]
s,c=[dict(cp(z),modes=[m]) for m in ('standard','custom')]
tests=[([z],5,5),([s,c],5,6),([c,s],6,5),([s,s,c],None,7),([s],5,None),
       ([dict(z,revision=True,meaning='错版'),z],6,6)]
saved={}
try:
 for n,(rows,left,right) in enumerate(tests):
  install(5,1,rows)
  for mode,i,values in [('standard',left,[('small',80,80,100),('wide',96,80,160)]),
                        ('custom',right,[('c1',72,72,0)])]:
   m=f['map_request']('coast1',mode,2,None)
   q=entry(m,'海岸')
   if i is None:
    for r in (q,m):invoke(r,'unavailable')
    continue
   trace(q,i)
   o,log=invoke(m,'ok' if mode=='custom' else 'choose_identity')
   opts=o['data']['facts']['options']
   assert [(v['option'],v['width'],v['height'],v['food']['value']) for v in opts]==values
   assert [p['locator'] for p in o['proof']]==['/maps/coast1']
   events=log['name_scan']['events']
   ptr='/words/G1/'+str(i)
   maps=[e for e in events if e['op']=='map_query']
   assert len(maps)==1 and maps[0]['decision']['word']==ptr
   ix=(0,1) if mode=='standard' else (2,)
   assert maps[0]['decision']['profiles']==['/maps/coast1/profiles/'+str(j) for j in ix]
   reads={p:v['value'] for p,v in maps[0]['reads'].items() if v['present']}
   assert reads[ptr]==raw['words']['G1'][i]
   for k in ('maps','packs'):assert reads['/'+k+'/coast1']==raw[k]['coast1']
   if n==1:saved[mode]=pos(m)
   if n==2:shifts(m,saved[mode],pos(m))
   invoke(m,'unavailable','map_denied')
  assert f['reply'](ports['t1']['request'],'C1')==ports['t1']['expect']
finally:restore()
assert prior()==source and a['origin']==ctx['origin']==prior
print('coast, 12 mode cases and two moved positions')
t,u=w[:2]
variants=[([t,u],0,1),([u,t],1,0),([dict(t,revision=True,meaning='错版'),t,u],1,2),
          ([dict(t,modes=['wrong']),t,u],1,2),([t,dict(t,code='other'),u],None,2),
          ([u],None,0),([t],0,None),([t,u],0,1)]
try:
 for rows,tech,unit in variants:
  install(0,2,rows)
  for k,i in [('Technology',tech),('UnitType',unit)]:
   ref=b['ref'](k,'goal')
   direct=ports['t1']['request']
   word=entry(dict(direct,ref=ref),'转运')
   if i is None:invoke(word,'unavailable')
   else:trace(word,i)
   linked=dict(direct,ref=ref,return_to=word['return_to'])
   if k=='UnitType' or i is None:
    invoke(linked,'unavailable','C1')
   else:
    out,info=invoke(linked,'ok','C1')
    assert out['data']['hypothesis']['finish']['value']==42000
    assert info['route_scan']['candidates']['a']['finish_ms']==42000
    assert any('/words/G1/'+str(i) in e['reads'] for e in info['name_scan']['events'])
  for key in ('t1','t2','t3'):
   req=ports[key]
   assert f['reply'](req['request'],req['given'])==req['expect']
finally:restore()
assert prior()==source and a['origin']==ctx['origin']==prior
print('transfer, 16 names, 16 linked requests, 24 separate requests')
def report(grid):
 d=cp(drill)
 for r in d['observations']:
  if r['root']=='r3':r['grid']=grid
 return b['spawn_report'](d)
drill=json.loads((K/'12B-spawn.json').read_text())
orig=drill['rules']['grid']
for grid in [orig,orig[:1]+['coast1@1']+orig[2:],orig[:2]+['custom']+orig[3:]]:
 stat=report(grid)
 if grid==orig:
  assert stat['counts']==[4,1,1] and stat['excluded']==['m4']
 else:
  assert stat['counts']==[3,1,0] and stat['excluded']==['m3','m4']
assert report(orig)['counts']==[4,1,1]
print('spawn, independent source, two exclusions and recovery')

# 同公开答复，位置回查与错凭据。
pairs=[(f['term_pair_request'](),'name_left','name_right'),
       (f['term_pair_request'](),'name_missing','name_mapping_denied'),
       (ports['d7']['request'],'name_repeat','name_disagree'),
       (ports['s1']['request'],'name_missing','name_mapping_denied')]
for r,x,y in pairs:
 answer,t=f['invoke'](r,x)
 second,u=f['invoke'](r,y)
 assert answer==second
 oldpos=f['position66'](r,answer,x,receipt=t)
 newpos=f['position66'](r,second,y,receipt=u)
 assert oldpos!=newpos and 'conditions' not in oldpos['material']
 assert f['reopen'](f['frozen'](r,'class',oldpos),r,'class',newpos,y)==dict(status='refresh_scope')
 assert f['reopen'](f['frozen'](r,'class',oldpos),r,'class',oldpos,x)['status']=='ok'
 for g,tk in ((x,u),(y,t)):
  try:f['position66'](r,answer,g,receipt=tk)
  except ValueError:continue
  raise AssertionError('wrong receipt')
 print('position66',x,y, 'same public, different reads, refresh; own ok, both crossed rejected')

# 组检追加。取 F 本次实际调用的 A 与 B，在内存监看 fixture 读取。
from itertools import product
b=f['lesson']('B')
old=a['origin']
ctx=old.__globals__
source=old()
fixture=b['read'](b['W']/'fixture.json')
ports={r['request']['request']:r for p in ('requests','ports') for r in b['read'](b['W']/(p+'.json'))}
ref=b['ref']
def travel(road,terrain=True,clear=True,party=4,same=True):
 st=dict(route=road,terrain=ref('TerrainType','road') if terrain else None,
         clear=clear,party=party,same_speed=same)
 c=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),state=st,
        scenario_mode='hypothetical',at_ms=1512000)
 return dict(cp(ports['h1']['request']),request='travel1',ref=ref('GameRule',road+'1'),return_to=None,
             query=dict(mode='evaluate',field='route.travel_ms',context=c))
ctx_b=b['fg'].__globals__
reads=[]
def watched(fn,owner):
 def call(p):
  if p.name=='fixture.json':reads.append(owner)
  return fn(p)
 return call
def install(m):
 global book
 book=m
 a['origin']=ctx['origin']=lambda:cp(book)
def stop(q,result):
 out,t=f['invoke'](q)
 assert t is None and out['status']==result and len(out)==3
def run(q):
 out,t=f['invoke'](q)
 m=f['read66'](q,out,receipt=t)
 assert m['request']==q
 return out,m['layout_scan']['events']
def verify(road,terrain,clear,party,same):
 q=travel(road,terrain,clear,party,same)
 reads.clear()
 out,events=run(q)
 states=[terrain,clear,party,same]
 keys=['terrain','clear','party','same_speed']
 idx,=[i for i,r in enumerate(book['routeMembers']) if r['ref']==q['ref']]
 ptr='/routeMembers/'+str(idx)
 if clear is False or party==3 or same is False:
  result='inapplicable'
  data={'limitations':['outside_movement_conditions']}
 elif None in states:
  result='unverified'
  data={'gap':keys[states.index(None)]}
 else:
  result='ok'
  ms={'outer':42000,'short':18000}[road]
  data={'hypothesis':{'duration':{'value':ms,'unit':'ms','step':1}}}
 assert out['status']==result and out['data']==data
 ops=['member']
 if result=='ok':
  assert 'A' in reads and 'B' in reads
  ops+=['route','layout','member']
  loc='/layouts/G1/'+road+'_u'
  assert [e['locator'] for e in out['proof']]==[loc,'/rules','/teaching/road']
  assert out['parameters']=={'/data/hypothesis/duration':['/ref','/query/context']}
  assert events[1]['reads']['/rules']['value']==fixture['rules']
  assert events[2]['reads'][loc]['value']==ms//500
 else:
  assert not reads,reads
  assert not out['proof'] and not out.get('parameters')
 assert [x['op'] for x in events]==ops
 for x in events:
  if x['op']=='member':
   assert list(x['reads'])==[ptr] and x['reads'][ptr]['value']==book['routeMembers'][idx]
 return result
from collections import Counter
def matrix():
 return Counter(verify(*fields) for fields in product(('outer','short'),(True,None),
         (True,False,None),(4,3,None),(True,False,None)))
orig_a,orig_b=ctx['read'],ctx_b['read']
try:
 ctx['read'],ctx_b['read']=watched(orig_a,'A'),watched(orig_b,'B')
 install(cp(source))
 m=matrix()
 assert m=={'ok':2,'unverified':30,'inapplicable':76}
 print('base',m)
 for road in ('outer','short'):
  q=travel(road)
  for miss in ('ref','revision','terrain','wrong_type'):
   wrong=cp(q)
   if miss=='ref':wrong['ref']['id']='short1' if road=='outer' else 'outer1'
   if miss=='revision':wrong['ref']['revision']=2
   if miss=='terrain':wrong['query']['context']['state']['terrain']['id']='mud'
   if miss=='wrong_type':wrong['query']['context']['state']['party']=True
   stop(wrong,'invalid_request' if miss=='wrong_type' else 'unavailable')
 tags=('w2','w4','m1','m2','m3','m4')
 baseline={k:run(ports[k]['request'])[0] for k in tags}
 for way in ('vocabulary','words','no_words','reversed'):
  install(cp(source))
  book['routeMembers'].reverse()
  w=book['words']['G1']
  if way=='vocabulary':
   v=book['vocabulary']
   v.append(cp(next(x for x in v if x[:3]==['G1','GameRule','outer1'])))
  if way=='words':w.append(cp(next(x for x in w if x['id']=='outer1')))
  if way=='no_words':w[:]=[x for x in w if x['kind']!='GameRule']
  if way=='reversed':w.reverse()
  for k in tags:
   out,ev=run(ports[k]['request'])
   assert out==baseline[k] and any(x['op']=='member' for x in ev)
  if way!='reversed':stop(ports['w0']['request'],'unavailable')
  for road in ('outer','short'):
   assert verify(road,True,True,4,True)=='ok'
 print('changed words',4*len(tags))
 for i,change in product(range(4),('missing','duplicate','revision','locator')):
  install(cp(source))
  table=book['routeMembers']
  oldrow=table[i]
  if change=='missing':table.pop(i)
  if change=='duplicate':table.append(cp(oldrow))
  if change=='revision':oldrow['ref']['revision']=True
  if change=='locator':oldrow['locator']='/layouts/G1/unrelated'
  for road,clear in product(('outer','short'),(True,None)):
   if oldrow['ref']['id']==road+'1':
    reads.clear()
    stop(travel(road,clear=clear),'unavailable')
    assert not reads
   else:
    assert verify(road,True,clear,4,True)==('ok' if clear else 'unverified')
 install(cp(source))
 for road in ('outer','short'):assert verify(road,True,True,4,True)=='ok'
 print('64 registration combinations and two restored')
finally:
 ctx['read'],ctx_b['read']=orig_a,orig_b
 a['origin']=ctx['origin']=old
assert old()==source
```

<a id="archive-b7"></a>
## T052 第七轮 · B 历史自查

**责任。** 原作者 /root/wikiab/b，交 /root/wikiab 内审。SpecFlow AOE09-13 r1 · Step 3，Spec Kit 009 r1 · US3 T041～042。依原分工（本地存档）、上轮范围（本地存档）、本轮退修（本地存档）及[交接](../snapshot/specs/003-design-pyramids/history-review-handoff.md) §6.2 工作。已读六岗意见（本地存档）。候选 6 以清单（本地存档）和归档（本地存档）逐一比对 120 件，原摘要 dde4a1e2214ca0761ba5680a3a90cfbf6246b47c92ce78e081d04c4d65967cdc。

|第七轮交件|本轮变化|SHA-256|
|---|---|---|
|[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md)|§6、§9 细化取件、冲突、恢复与内部调用|9ef72a7106aba0873034aae48aeadde614b2aacda0e9798d2519e22b7c36fc62|
|[计算](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)|增加受托原件运算和交叉反例|d29c09951b9d30427f0850085c72a2e2b9484062a22de951a8b508da24fd60a7|
|[文明](../snapshot/specs/009-history-design-review/12-wiki-data/12B-route.json)|原有研究登记不取行程原料，重核排程，字节未改|4aed1a0a16ccb9633861ed6156e7a5438a2f2708d6e4d3bbf40b991ecf9bd1f3|
|[属性](../snapshot/specs/009-history-design-review/12-wiki-data/12B-stats.json)|受控观察仍按自身时点与授权，字节未改|7777fce7631cf63a3338666f445fe1a9520939ba7bebcf18d0e71bb8d500e668|
|[出生](../snapshot/specs/009-history-design-review/12-wiki-data/12B-spawn.json)|独立生成分组与固定路线无共用取值，字节未改|04a37896b85a7ca23702994f151efbd42ac85edc8d8d4b08a6153d7e716039b8|

### 退件、补修和观察

1. **旧答。** 在原 A eb194fd8、B 6b13aef3、F d7c59710 按B 原审（本地存档）经 invoke 和同次 read66 复现。w0、travel1 均单改三人判冲突，单删速度判缺速，同时改却仅报缺速。改取整、准备 1 毫秒后各缺速也漏冲突。零速再缺准备只报待核。按主会话反例（本地存档）实跑300 次（本地存档），210 次漏冲突，90 次独立读取正确。
2. **追加错报。** A 实读改为左 95、右 117、速度 3，旧 w0 给 31667 毫秒，旧 travel1 却报 conflict、layout。两次 66 中的 A 取值合法。B 先按固定旧题算 42000，F 再与当前材料核对，误把不应读取的另一份布局当成反证。原先向 fg 传速度和距离也会再读旧版取整与准备。现由 [A](../snapshot/specs/009-history-design-review/12-wiki-data/12A.py) 逐字段给实读证据，[F](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py) 留住各因并按依赖决定是否交算，[B](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md#course) 直接以同次有权路线原件计算。对受托 B 再读默认原档直接设断言。独立 W 题照原入口可算。
3. **修后。** 300 次重跑，210 次明确冲突且同时保留待补，90 次同原答。按逐字段原值、状态、路径、65 和 66 再核。另做 24 次单项及多因，含布尔准备、布尔速度、数组终点、五项问题同在。8 次只改近路放行条件，外路无此依赖。原速度证明未取、实读缺键与显式 null 的内部记录各不同。只补速度仍冲突，先核正人数仍待补。两项齐备方可重算，旧票仍回原证。正文的公开示例与真实离线响应逐字段核同。
4. **边界。** 旧代和当代失权共 24 次均无票。18 次缺可动、缺队伍或迟知，4 次封路或通行未知，均不读规则。另核实际时钟 null、布尔假、晚 1 毫秒下共 21 次，缺时钟与时钟冲突分判，独立词条仍保留规则冲突。布局距离相斥且缺程序、单位错时列三项，不查规则。双端一缺一冲突不相减，图谱可保留独立反例，右侧距离冲突不消除合法原局余量。
5. **算术与回查。** 按 84、100、2 和 126、150、3 两组距离与速度，均得 42000、50000 毫秒，历史和当前同答各取自己的凭据。95、117、3 得 31667、39000，115、95、7 得 16429、13572。四组各过十个原请求、两种 travel1 读法、两种替换。只换距离不取右侧速度，整包替换才用右侧规则，倍速另记。确认假设、原局基线与实际所取字段一致。用来处回查时，同答换证要求刷新。

### 全项重验与复演方法

单进程 Python 3.12 `-IBS`，仓库根和 /private/tmp 各用绝对路径执行 12B.py。两次 297 行无标准错误，72 行主动拒错，SHA-256 为 987a813a6827d896130a8a4cdee9df1a8132c00bdd00d466549053a40ecabf7b。重核[分表](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv) 10 项规则与 21 项供给、[关联](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv) 53 对、历史来源 19 件、N04 的 12 个键。七类规则、六题、双构建、在研、地图、EC 与 ER1、ER2 均按原件重验。

取封存自查（本地存档）末四段 Python 对当前件重做。前三段原样。末段只在内存中改两处已被本轮修正的预期。通行成立时 `assert 'A' in reads and 'B' in reads` 改为 `assert reads==['A']`。规则值与整表相等改为与本路投影相等，近路七项全取，外路六项去掉 short_only_if_clear。封存记录不改。旧 54 题、2,944 组换窗、2,304 组排程、360 组槽位变化、观察与在研、54 组新旧批、权利与补证、名称、分模式行、同答异证、108 组行程条件、登记与恢复及另加的 48 次地图授权组合均通过。第一次全跑取 F 18375b94，后续 F 更新，按组内指定件另作完整重验。复验时 A～F 脚本和配套原件、追溯双表、B 正文及本记录共 22 件逐件起止摘要一致。与此次计算直接对接的 [A](../snapshot/specs/009-history-design-review/12-wiki-data/12A.py) 为 233cc877990d04ef58f0197d512f767320478e28f32cfc568a894429333b0223，[F](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py) 为 32f0ac01b7be85715aebbba5ff58706cfcf19cdb2ac2f9187269d51344c1f4be。

仅本地合成演算。旧票回读不等于可据此恢复旧权限。真实材料、并发换版、授权执行、持久取证、性能和模型仍待工程验证。本文只给作者自查，组审和独审另判。

### 本轮联验原件

仓库根执行下列 Python，先取课堂脚本，再于内存改变同一侧原料。故意禁止 B 另读 fixture.json。旧原题不变。

```python
from pathlib import Path
from itertools import product
from copy import deepcopy as cp
import json,runpy
K=Path('specs/009-history-design-review/12-wiki-data')
f=runpy.run_path(str(K/'12F.py'))
a,b=(f['lesson'](k) for k in 'AB')
old=a['origin']
ctx=old.__globals__
source=old()
fixture=b['read'](b['W']/'fixture.json')
ports={r['request']['request']:r for p in ('requests','ports') for r in b['read'](b['W']/(p+'.json'))}
ref=b['ref']
def travel(road,terrain=True,clear=True,party=4,same=True):
 st=dict(route=road,terrain=ref('TerrainType','road') if terrain else None,
         clear=clear,party=party,same_speed=same)
 c=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),state=st,
        scenario_mode='hypothetical',at_ms=1512000)
 return dict(cp(ports['h1']['request']),request='travel1',ref=ref('GameRule',road+'1'),return_to=None,
             query=dict(mode='evaluate',field='route.travel_ms',context=c))

get=ctx['read']
def replace(m):
 global val
 val=m
 ctx['read']=lambda p:cp(m) if p.name=='fixture.json' else get(p)
req=[ports['w'+str(i)]['request'] for i in range(6)]+[ports['m'+str(i)]['request'] for i in range(1,5)]+[travel('outer'),travel('short')]
def ask(q,g=''):
 out,t=f['invoke'](q,g)
 log=f['read66'](q,out,g,receipt=t) if t else {}
 return out, log.get('layout_scan',{}),t

from itertools import permutations
from collections import Counter
import io,contextlib
bc=b['fg'].__globals__
saved=bc['read']
def no_default(p):
 assert p.name!='fixture.json','unexpected default course'
 return saved(p)
bad={'party':3,'motion':'fast','rounding':'floor_ms','preparation_ms':True,
     'endpoint':'exclusive','speed_u_per_s':0}
fields=set(bad)
def expected(road,broken,missing):
 return [dict(build='G1',road=road,field='rules.'+k,source='/rules/'+k,
              status='conflict' if k in broken else 'unverified') for k in sorted(set(broken)|set(missing))]
def examine(q,edits,deletions):
 road=q['query'].get('context',{}).get('state',{}).get('route','outer')
 match=fields|({'short_only_if_clear'} if road=='short' else set())
 issues=expected(road,match&set(edits),match&set(deletions))
 out,scan,r=ask(q)
 entries=[e for e in scan['events'] if e['op']=='route']
 if q['request'] in ('w1','w3','m1'):
  assert not entries and out==baseline[q['request']]
  return 'independent'
 assert len(entries)==1
 e=entries[0]
 raw=e['reads']['/rules']
 assert raw['fields']==sorted(match)
 assert raw['value']=={k:v for k,v in val['rules'].items() if k in match}
 assert e['decision']['issues']==issues
 status='conflict' if match&set(edits) else 'unverified' if issues else 'ok'
 assert e['status']==out['status']==status
 data=out['data']
 if issues:
  assert not ({'derived','hypothesis'} & set(data))
  assert data['items']==[dict(field='G1.'+road+'.'+u['field'],status=u['status'],gaps=[u['source']]) for u in issues]
  if len(issues)>1:assert data['gap']==[u['field'] for u in issues]
  if q['request']=='w0':
   assert data['facts']['distance']['value']==84
   if len(issues)==1:assert data['gap']==('speed' if issues[0]['field']=='rules.speed_u_per_s' and status=='unverified' else 'rules')
  if q['request'] in ('w2','w4','w5','m4'):assert data['facts']=={'ready_ms':1512000}
 else:
  assert data['hypothesis']['duration']['value']==42000
 return status
def inject(edit,delete):
 z=cp(fixture)
 z['rules'].update(edit)
 for k in delete:del z['rules'][k]
 replace(z)
try:
 bc['read']=no_default
 baseline={q['request']:ask(q)[0] for q in req[:10]}
 counts=Counter()
 for broken,missing in permutations(bad,2):
  inject({broken:bad[broken]},[missing])
  for q in req[:10]:
   counts[examine(q,[broken],[missing])]+=1
 assert counts=={'conflict':210,'independent':90}
 print('ordered incorrect plus missing',counts)
 for changes,gaps in [({'party':3},[]),({},['speed_u_per_s']),({'party':3},['speed_u_per_s']),
                      ({'rounding':'floor_ms'},['speed_u_per_s']),({'preparation_ms':1},['speed_u_per_s']),
                      ({'speed_u_per_s':0},['preparation_ms']),
                      ({'party':True,'speed_u_per_s':False,'endpoint':[]},['motion','rounding']),
                      ({'preparation_ms':False,'motion':'fast'},['party','speed_u_per_s','endpoint'])]:
  inject(changes,gaps)
  for q in (req[0],req[-2],req[-1]):examine(q,changes,gaps)
 print('single and grouped causes',24)
 for y in (False,1,'yes',None):
  inject({'short_only_if_clear':y},[])
  for q in req[-2:]:
   examine(q,['short_only_if_clear'] if y is not None else [],[] if y is not None else ['short_only_if_clear'])
 print('only short uses seventh field',8)
finally:
 ctx['read'],bc['read']=get,saved
def rules_read(log):
 return [e['reads']['/rules'] for e in log.get('events',[]) if '/rules' in e['reads']]
fc=f['dispatch'].__globals__
load=fc['load']
try:
 bc['read']=no_default
 fc['load']=lambda p:cp(val) if p.name=='fixture.json' else load(p)
 inject({'party':3},['speed_u_per_s'])
 for q in req:
  for e in (6,7):
   out,log,t=ask(dict(q,epoch=e),'expired_rights')
   assert out['status']=='unavailable' and len(out)==3 and t is None
 for i in (2,4,5,7,8,9):
  for g in ('missing_group_ready','known_after_cut','missing_formation'):
   out,log,t=ask(req[i],g)
   assert out['status']=='unverified' and 'items' not in out['data'] and not rules_read(log)
 for road in ('outer','short'):
  for clear in (False,None):
   out,log,t=ask(travel(road,clear=clear))
   assert out['status']==('unverified' if clear is None else 'inapplicable')
   assert [e['op'] for e in log['events']]==['member']
 out,log,t=ask(req[0],'speed_missing')
 assert out['status']=='unverified' and out['data']['gap']=='speed' and not rules_read(log)
 out,log,t=ask(req[5],'assume_blocked')
 assert out['status']=='conflict' and set(out['data']['gap'])=={'rules.party','rules.speed_u_per_s','fork_blocked'}
 print('rights 24, hidden formation or time 18, clear 4, speed absent and blocked fork')
 for tm in (None,False,1512001):
  val['match']['ready_ms']=tm
  for i in (2,4,5,7,8,9):
   out,log,t=ask(req[i])
   status='conflict' if tm is False else 'unverified'
   assert out['status']==status and not rules_read(log)
   state=f['read66'](req[i],out,receipt=t)['readiness']
   assert state['status']==status and 'at_ms' not in state
  # 缺可动时钟与规则无关的点读仍须保留真实冲突。
  assert ask(req[0])[0]['status']=='conflict'
 print('clock independent and dependent reads',21)
 inject({},[])
 del val['rules']
 for i in (0,10,11):
  out,log,t=ask(req[i])
  assert out['status']=='unverified' and not rules_read(log)[0]['present']
  assert out['data']['items'][0]['gaps']==['/rules']
  if i==0:assert out['data']['facts']['distance']['value']==84
 # 缺键与 null 同为待补，现场定位不可沿用。
 q=req[0]
 for changes,gaps in [({},['speed_u_per_s']),({'speed_u_per_s':None},[])]:
  inject(changes,gaps)
  answer,scan,key=ask(q)
  view=f['position66'](q,answer,receipt=key)
  if gaps:
   before=answer,scan,key,view
  else:
   assert answer==before[0] and view!=before[3]
   assert f['reopen'](f['frozen'](q,'class',before[3]),q,'class',view)['status']=='refresh_scope'
   assert 'speed_u_per_s' not in rules_read(before[1])[0]['value']
   assert rules_read(scan)[0]['value']['speed_u_per_s'] is None
 inject({'party':3},['speed_u_per_s'])
 detached=ask(q)
 for problem,absent,status in [({'party':3},[],'conflict'),({},['speed_u_per_s'],'unverified'),({},[],'ok')]:
  inject(problem,absent)
  assert ask(q)[0]['status']==status
 assert f['read66'](q,detached[0],receipt=detached[2])['layout_scan']==detached[1]
 current=json.loads((K/'12B.md').read_text().split('下列 data')[1].split(chr(96)*3+'json')[1].split(chr(96)*3)[0])
 assert detached[0]['data']==current
 print('missing rules, same public with null, two repair orders and frozen receipt')
finally:ctx['read'],bc['read'],fc['load']=get,saved,load
try:
 bc['read']=no_default
 fork=cp(req[5])
 fork['query'].update(mode='ruleset',replace=[{'field':'bundle','from':ref('Recording','book1'),
                                              'to':ref('Recording','book2')}])
 base=travel('outer')
 saved_log=[]
 for left,right,velocity,left_ms,right_ms in [(84,100,2,42000,50000),(126,150,3,42000,50000),
                                              (95,117,3,31667,39000),(115,95,7,16429,13572)]:
  inject({'speed_u_per_s':velocity},[])
  val['layouts']['G1']['outer_u']=left
  val['layouts']['G2']['outer_u']=right
  for historical in (False,True):
   q=cp(base)
   if historical:q['scopes'][0]['read_mode']='historical'
   g='current_changed' if historical else ''
   out,l,t=ask(q,g)
   assert out['status']==('historical' if historical else 'ok')
   assert out['data']['hypothesis']['duration']['value']==left_ms
   assert rules_read(l)[0]['value']['speed_u_per_s']==velocity
   assert l['events'][2]['reads']['/layouts/G1/outer_u']['value']==left
   if left in (84,126):saved_log.append((q,g,out,l,t))
  for i in range(10):
   data=ask(req[i])[0]['data']
   if i==0:assert data['derived']['duration']['value']==left_ms
   if i==1:assert data['derived']['delta']['value']==right-left
   if i==4:assert data['derived']['margin']['value']==48000-left_ms
   if i==5:assert data['hypothesis']['margin']['value']==48000-right_ms
   if i==6:assert data['facts']['outer']['value']==left
   if i in (2,7,8,9):assert data['derived']['M']['duration']['value']==left_ms
  for q in (req[5],fork):
   out,l,t=ask(q,'double_right_speed')
   alt=out['data']['hypothesis']
   goal=right_ms if q is req[5] else (right*1000+2*velocity-1)//(2*velocity)
   assert alt['duration']['value']==goal and alt['margin']['value']==48000-goal
   course=l['replacement']['course']
   assert course['distance']==right
   assert course['rules']['speed_u_per_s']==velocity*(1 if q is req[5] else 2)
   assert course['ref']==ref('GameRule','outer1' if q is req[5] else 'outer2')
   assert len(rules_read(l))==(1 if q is req[5] else 2)
   assert b['course_fg'](course)['duration_ms']==goal
 for i in (0,1):
  assert saved_log[i][2]==saved_log[i+2][2] and saved_log[i][3]!=saved_log[i+2][3]
 for q,g,out,l,t in saved_log:assert f['read66'](q,out,g,receipt=t)['layout_scan']==l
 print('four legal fixtures: 40 contexts, 8 travel values, 8 substitutions, historical receipts')
 inject({},[])
 del val['layouts']['G1']['outer_u']
 val['layouts']['G2']['outer_u']=False
 out,l,t=ask(req[1])
 assert out['status']=='conflict' and not rules_read(l)
 assert [(i['field'],i['status']) for i in out['data']['items']]==[
   ('G1.outer.layout.distance','unverified'),('G2.outer.layout.distance','conflict')]
 assert 'derived' not in out['data']
 out,l,t=ask(req[3])
 assert 'counter' in out['data']['facts'] and 'requires' not in out['data']['facts']
 inject({'party':3},['speed_u_per_s'])
 del val['program']
 val['unit']='ms'
 val['layouts']['G1']['outer_u']=0
 for q in (req[0],req[3],base):
  out,l,t=ask(q)
  assert out['status']=='conflict' and not rules_read(l)
  assert {v['field'] for v in out['data']['items']}=={'G1.outer.layout.'+n for n in ('distance','unit','program')}
 inject({},[])
 val['layouts']['G2']['outer_u']=False
 for q in (req[5],fork):
  out,l,t=ask(q)
  assert out['status']=='conflict' and out['data']['derived']['base_slack']['value']==6000
  assert 'hypothesis' not in out['data']
 print('layout errors, counter and original baseline')
finally:ctx['read'],bc['read']=get,saved
```
<a id="current-b"></a>
## T052 第八轮 · B 当前自查

**责任。** 原作者 /root/wikiab/b，交 /root/wikiab 内审。SpecFlow AOE09-13 r1 · Step 3，Spec Kit 009 r1 · US3 T041～042。依原分工（本地存档）、前轮范围（本地存档）、本轮退修（本地存档）和[交接](../snapshot/specs/003-design-pyramids/history-review-handoff.md) §6.2，核六岗原审（本地存档）、来源（本地存档）、冻结发布（本地存档）、规则（本地存档）及主会话复现（本地存档）。候选 7 的清单（本地存档）与封包（本地存档）逐件核 120 件，原摘要 e77c74cf087a97dd3eae01fe0649e9cdff888d03521e82e1ab56da037c18fec6。原稿留存，旧签失效。

|第八轮交件|实际变化与核法|SHA-256|
|---|---|---|
|[正文](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md#range)|§6、§9、§12 约定原值、运算、交付数域及新窗分母|2bf3ce7ae6b5fa4637c1a014a20ba443008473ccebc10aa3f344003b4494ffb9|
|[演算](../snapshot/specs/009-history-design-review/12-wiki-data/12B.py)|限定本题严格整数范围，按需交付，换窗与旧入口保留未知资格|e67a4dc160f007a0375df2c88114673333e48b771e38b8618e53bb17074bf9a3|
|[文明](../snapshot/specs/009-history-design-review/12-wiki-data/12B-route.json)|沿用研究登记，重验时限、余额、冲突与在研，字节未改|4aed1a0a16ccb9633861ed6156e7a5438a2f2708d6e4d3bbf40b991ecf9bd1f3|
|[属性](../snapshot/specs/009-history-design-review/12-wiki-data/12B-stats.json)|独立命中、授权、时钟及观察截止复核，字节未改|7777fce7631cf63a3338666f445fe1a9520939ba7bebcf18d0e71bb8d500e668|
|[出生](../snapshot/specs/009-history-design-review/12-wiki-data/12B-spawn.json)|独立生成与席位重验，不套固定道路下限，字节未改|04a37896b85a7ca23702994f151efbd42ac85edc8d8d4b08a6153d7e716039b8|

### 从原错答追到新证据

- **两处入口。** 原审指出编辑途径把零距算作零耗时并可冻结，最后发布另有核对。旧 B 独立练习传零距会拒绝，传 1、速度 2 得 500。另测旧 B 的上界，记 H=2⁶³−1。距离 H、速度 2 竟交付 4611686018427387903500 毫秒，原距 H＋1 也通过。换窗增量 H，01/A 竟以最迟 −9223372036854817807 判失格。两处均需在形成可交付结果时检查确切数域。
- **修后取件。** 重跑90 组单路与三组并行（本地存档）。缺键和空值共 20 组待补，错距 60 组冲突，均未查该路规则，未出有值候选。合法距离 1 共 10 组得 500 毫秒。另与三路并存，改 0 或 1 均未从正式结果取到该路新值，其他三路仍可用。恢复 84 后取到 42000。邻近题（本地存档）的 w0，零、负、布尔假、小数、文本和 H＋1 均冲突，空值待补，均未取规则。1、84 分别得 500、42000。原距 H、原速 2 时读了规则，原距仍有证，只停越界耗时。布局总表或 G1 层的 null、空表均待补，列表、布尔假、文本均冲突。
- **精确计算。** 以有理数独立向上取整，8 对距离速度、5 档额外准备、5 个可动和 4 个截止，共 800 组及 3200 次指定字段。208 组全可交付，480 组耗时越界，停四个毫秒量，55 组仅预计到达越界，57 组预计到达及余量越界。H÷1000 秒、截止 0 时，首个可动从 1 改 2，余量由 −H−1 变为越界，耗时 H 和最晚 −H 均保留。D 的 40 项对读用其独立允许的准备模拟等量额外准备，固定行程原准备仍为零。
- **分开两次替换。** 右距 H、速度 999，左距 84 可算基线。只换距离仍用 999，耗时停。整包倍速 1998 得 4616302320748136040 毫秒。原速改 H 时，只换距离得 1000，整包倍速超过 H，保留基线与右距。右距改 H＋1 两者均冲突且不算替换。另核 w0～5、m1～4、外路 travel1 各两组边界和撤权，w4、w5、m3 各两组余量边界。逐次用 66 的原件、请求字段和实参复核 F 所用的数值，未请求到达时不报到达越界。恢复原距后旧票仍指向原先越界的读取。
- **合格窗和待补窗。** [两种换窗问法](../snapshot/specs/009-history-design-review/12-wiki-data/12B.md#ferry)在 B、D、E 用局部与全域两种范围、5 档增量、缺 V1 或有 V1 且有无实启补点三种情形，共 30 组逐窗 210 次。计数同口径比较，B 的 [Y,Y＋U,N] 和 D 的三整数界在 N 为零时分别是空值和 [0,0,0]，E 把有分母的界写成两个分数。先转换后核两种分类的按窗、按局结果。耗时超过 H 的命中窗均不入新分母，另列待核。独立 B 额外只改 02/B，核合法补点 −46000 留在原窗，−41999 拒绝。D、E 不把失格或待核窗的原补点当新窗补证。增量 H 全域无可判分母，局部仅改 01/A 时其余是、可判数按窗为 4、5，按局为 3、4。
- **组审补退。** 独立 fg 题用 31af2839，整份已解析原件换成 null、布尔假、空列表、0 或文本均引发 AttributeError。该题始终取固定课堂档，因此先验对象根。补修后同查上述五项、空对象、题名错、单位错，按原量和同时替换距离速度各一次，16 次均按原约定拒算 ValueError，恢复后 42000。受托计算仍只用 A、F 实际取得的同次原件，不另读独立练习题。

### 本轮复演范围与证据

仓库根以 Python 3.12 `-IBS` 单进程复验。分别在仓库根和 /private/tmp 用绝对路径载入 12B.py 按主程序执行，两处各 300 行，74 行主动拒错，标准错误空，输出 SHA-256 均为 99a04904804bcd505dab67b269f79496f8f1fa91fc2a3d140a7cd8df910047b8。按原件核七类运算、六题、双构建、在研、地图、EC 与 ER1、ER2，复核[分工表](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv) 10 项规则与 21 项供给、[关联表](../snapshot/specs/009-history-design-review/12-wiki-data/edges.csv) 53 对、19 份历史来源、N04 的 12 项必需键。

取上轮封存自查（本地存档）最后五段 Python。沿用该记录的复演方法，仅在内存中把倒数第二段的通行读件预期改为只读 A，规则预期改按近路七项、外路不取 short_only_if_clear 六项。其余段原样。共覆盖旧 54 题、2944 组换窗、2304 组排程、360 组槽位变化、受控观察、历史、在研与补证、54 组授权、名称、分模式、同答异证、108 组通行条件、64 组登记及恢复。另重核 48 组地图授权与300 组混合规则（本地存档），其中 210 组冲突、90 组独立读取。前述全量含本轮补修，使用以下同版脚本。A～F 脚本及相关原件、追溯双表、B 正文和本记录共 22 件，起止摘要一致。

|协作脚本|复验 SHA-256|
|---|---|
|[A](../snapshot/specs/009-history-design-review/12-wiki-data/12A.py)|b8c12f3387ae7434e1d62ce85b5dcf9b892f3948b6159f6cef104ddd159d9792|
|[C](../snapshot/specs/009-history-design-review/12-wiki-data/12C.py)|2675bf67617a54ce7b9cfed0ffa05d652a6573a5f8c262518b45a5d044611622|
|[D](../snapshot/specs/009-history-design-review/12-wiki-data/12D.py)|0cb25bb019fa2690bed51f5341b7adc4464a259d1fb74f5bd822f464915ee35c|
|[E](../snapshot/specs/009-history-design-review/12-wiki-data/12E.py)|2640d2193b23cc2390d60dd2fc49aabbffd45984b7f2817c16d04f5afe908d1d|
|[F](../snapshot/specs/009-history-design-review/12-wiki-data/12F.py)|13345967ecfe55e3266082db1be601f766bc6fc468ea88517d9b4d1e72e9dacc|

仅本地教学材料及内存变体。数域是本题约定。真实引擎、授权服务、持久凭据、并发与实际观察均未由此验证。作者自查交组内复核，专业复审另判。

### 新增联验

在仓库根执行下列 Python。换料只在同一进程的读取处进行，结束恢复。全量另跑上列原题和邻接题。
```python
from pathlib import Path
from itertools import product
from copy import deepcopy as cp
import json,runpy
K=Path('specs/009-history-design-review/12-wiki-data')
f=runpy.run_path(str(K/'12F.py'))
a,b=(f['lesson'](k) for k in 'AB')
old=a['origin']
ctx=old.__globals__
fixture=b['read'](b['W']/'fixture.json')
ports={r['request']['request']:r for p in ('requests','ports') for r in b['read'](b['W']/(p+'.json'))}
ref=b['ref']
def travel(road,terrain=True,clear=True,party=4,same=True):
 st=dict(route=road,terrain=ref('TerrainType','road') if terrain else None,
         clear=clear,party=party,same_speed=same)
 c=dict(actor=ref('UnitType','courier'),target=ref('Map','drill'),state=st,
        scenario_mode='hypothetical',at_ms=1512000)
 return dict(cp(ports['h1']['request']),request='travel1',ref=ref('GameRule',road+'1'),return_to=None,
             query=dict(mode='evaluate',field='route.travel_ms',context=c))

get=ctx['read']
def replace(m):
 ctx['read']=lambda p:cp(m) if p.name=='fixture.json' else get(p)
req=[ports['w'+str(i)]['request'] for i in range(6)]+[ports['m'+str(i)]['request'] for i in range(1,5)]+[travel('outer'),travel('short')]
def ask(q,g=''):
 out,t=f['invoke'](q,g)
 log=f['read66'](q,out,g,receipt=t) if t else {}
 return out, log.get('layout_scan',{}),t

m=(1<<63)-1
def patch(left,right,speed):
 z=cp(fixture)
 for side,x in [('G1',left),('G2',right)]:
  z['layouts'][side]['outer_u']=x
 z['rules']['speed_u_per_s']=speed
 replace(z)
book_ctx=b['fg'].__globals__
prior=book_ctx['read']
rejections=0
try:
 for bad in [None,False,[],0,'broken',{},dict(fixture,program='other'),dict(fixture,unit='meter')]:
  book_ctx['read']=lambda path:cp(bad)
  for options in [{},{'distance':84,'speed':2}]:
   try:b['fg'](**options)
   except ValueError as exc:
    assert str(exc)=='invalid_request'
    rejections+=1
   else:raise AssertionError((bad,options))
finally:
 book_ctx['read']=prior
assert rejections==16 and b['fg']()['duration_ms']==42000
print('分别按原量和替换量验题名、单位与根',rejections)
from fractions import Fraction
from math import ceil
from collections import Counter
d,e=(runpy.run_path(str(K/f'12{k}.py')) for k in 'DE')
course=a['route']('G1','outer')
counts=Counter()
pairs=[(1,m),(m,m),(m,999),(m,1000),(m,1001),(m//1000,1),(m//1000+1,1),(84,2)]
for (dist,v),extra in product(pairs,(0,1,m-42000,m-41999,m)):
 course['distance']=dist
 course['rules']['speed_u_per_s']=v
 t=ceil(Fraction(1000*dist,v))+extra
 assert d['travel'](dist,dict(fixture['rules'],preparation_ms=extra,speed_u_per_s=v))==(t if t<=m else None)
 for start,end in product((0,1,2,1512000,m),(0,1,1560000,m)):
  opts=dict(ready_ms=start,deadline_ms=end,extra_ms=extra)
  expected=dict(distance_u=dist,duration_ms=t if t<=m else None,
    latest_ms=end-t if t<=m else None,arrival_ms=start+t if start+t<=m else None,
    margin_ms=end-t-start if t<=m and end-t-start>=-m-1 else None)
  assert b['course_fg'](course,**opts)==expected
  for keys in [('arrival_ms',),('margin_ms','latest_ms'),('duration_ms',),('distance_u',)]:
   assert b['course_fg'](course,required=keys,**opts)=={k:expected[k] for k in keys}
  counts[tuple(sorted(k for k,u in expected.items() if u is None))]+=1
assert sum(counts.values())==800
print('整数边界',counts)
rows=0
for all_windows,extra,protocol,pt in product((False,True),(0,6001,m-42000,m-41999,m),(False,True),(None,-43000)):
 if not protocol and pt is not None:continue
 targets=None if all_windows else ['FG-01/A']
 args=dict(evidence=protocol,exact={'FG-02/B':pt} if pt is not None else {})
 B=b['ferry'](extra,targets,**args)
 D=d['ferry'](extra,targets,**args)
 E=e['rejudge'](extra,all_windows=all_windows,protocol=protocol,exact=args['exact'])
 pending=(targets or list(B['windows'])) if extra>m-42000 else []
 for batch in (B,D,E):
  assert batch.get('unknown_eligibility',[])==pending
 for k,w in B['windows'].items():
  dd,ee=D['rows'][k],E['rows'][k]
  assert w['eligible'] is dd['eligible'] is ee['eligible']
  assert w['timely']==dd['timely']==ee['timely']
  assert w['label']==ee['original'] and w['latest_ms']==dd['latest_ms']
  assert w['frozen']==dd['frozen'] and w['old_latest_ms']==dd['original_ms']==-42000
  if k in pending:
   assert w['eligible'] is None and w['label']==dd['original']
   assert all(z['gap']=='duration_out_of_range' for z in (w,dd,ee))
   assert w['exact_ms']==args['exact'].get(k) and ee['reads']['revised'] is None
  rows+=1
 for mode,j in [('frozen','frozen'),('timely','revised')]:
  for unit,ratio,bounds in [('windows','adopt','bounds'),('games','occurrence','game_bounds')]:
   z=B[mode][unit]
   assert [len(z['yes']),z['known']]==E[j][ratio]==D[mode][unit]['ratio']
   bounds3=z['bounds']
   assert E[j][bounds]==([[q,bounds3[2]] for q in bounds3[:2]] if bounds3 else None)
   assert (z['bounds'] or [0,0,0])==D[mode][unit]['bounds']
 if protocol:
  v=E['frozen']['adopt']+E['frozen']['occurrence']
  assert b['opportunities'](extra,all_windows)==(dict(known_counts=v,
   unknown_eligibility=pending,gap='duration_out_of_range') if pending else v)
assert rows==210
print('跨册逐窗',rows)
whole=cp(req[5])
whole['query'].update(mode='ruleset',replace=[{'field':'bundle',
 'from':ref('Recording','book1'),'to':ref('Recording','book2')}])
def prove(q,g=''):
 out,log,t=ask(q,g)
 assert t is not None
 for calc in log.get('calculations',[]):
  assert 'arrival_ms' not in calc['required']
  if calc['issues']==['speed_out_of_range']:continue
  c=calc['course']
  opts=calc['inputs']
  assert calc['results']==b['course_fg'](c,required=tuple(calc['required']),**opts)
 return out,log,t
try:
 for speed in (999,1000):
  patch(m,100,speed)
  for i,q in enumerate(req[:11]):
   o,x,t=prove(q)
   if i in (1,3,6):
    assert 'calculations' not in x and o['status']=='ok'
   elif speed==999:
    assert o['status']=='unverified' and 'duration_out_of_range' in o['data']['gap']
    calc,=x['calculations']
    assert calc['issues']==['duration_out_of_range'] and calc['blocked']==calc['required'][1:]
   else:
    assert o['status']=='ok' and x['calculations'][0]['results']['duration_ms']==m
   o,x,t=ask(q,'revoke_left')
   assert o['status']=='unavailable' and t is None
 for i,end in product((4,5,8),(1511999,1511998)):
  q=cp(req[i]);q['query']['deadline_ms']=end
  o,x,t=prove(q)
  first=x['calculations'][0]
  assert first['results']['duration_ms']==m
  if end==1511999:
   assert first['results']['margin_ms']==-m-1 and o['status']=='ok'
  else:
   assert first['issues']==['margin_out_of_range'] and o['status']=='unverified'
   assert first['results']['margin_ms'] is None
   data=o['data']
   if i==4:assert data['derived']=={'latest_ms':end-m}
   if i==5:assert 'hypothesis' not in data and len(x['calculations'])==1
   if i==8:assert data['derived']['M']['duration']['value']==m
 for r,v in ((m,999),(m,m),(m+1,m)):
  patch(84,r,v)
  for q in (req[5],whole):
   o,x,t=prove(q,'double_right_speed')
   data=o['data']
   assert data['derived']['base_slack']['value']==48000-ceil(Fraction(84000,v))
   if r>m:
    assert o['status']=='conflict' and len(x['calculations'])==1 and 'hypothesis' not in data
   else:
    assert data['hypothesis']['outer']['value']==r
    second=x['calculations'][1]
    if v==m and q is whole or v==999 and q is req[5]:
     reason='speed_out_of_range' if q is whole else 'duration_out_of_range'
     assert second['issues']==[reason] and o['status']=='unverified' and data['gap']==reason
     assert set(data['hypothesis'])=={'outer'}
    else:
     fv=v*2 if q is whole else v
     assert o['status']=='ok' and data['hypothesis']['duration']['value']==ceil(Fraction(m*1000,fv))
   assert ask(q,'revoke_right')[0]['status']=='unavailable'
 patch(m,100,999)
 out,x,t=prove(req[0])
 patch(84,100,2)
 fresh,x2,t2=prove(req[0])
 assert fresh['data']['derived']['duration']['value']==42000
 assert f['read66'](req[0],out,receipt=t)['layout_scan']==x and x2!=x
 print('前端范围与取证复核完成')
finally:
 ctx['read']=get
```
