# 13B2 游戏 Wiki 作者自查与修复

009 r1 · AOE09-13 Step 5 · US5 · T090 形成候选后执行 T091。作者 /root/wiki13b，六端分片 /root/wiki13b/ports，2026-12-30，13B 第三轮候选。按[原交接 §6.2](../snapshot/specs/003-design-pyramids/history-review-handoff.md)、[规格](../spec.md) FR-001、004、006～008 与 SC-001～003、[计划](../plan.md)、[任务题义](../snapshot/specs/009-history-design-review/13-product/tasks-at-scope.md)及[冻结范围](../snapshot/specs/009-history-design-review/13-product/scope.md)核查。沿用主卡。此件交 T096 负责人核验，不签独审或实际操作。

|候选文件|SHA-256|
|---|---|
|[13B2-check.py](../snapshot/specs/009-history-design-review/13-product/13B2-check.py)|03fa70b6633a73076e04c8b557a49561ec235606fb7124e197460a7ac286c91f|
|[13B2-impact.md](../snapshot/specs/009-history-design-review/13-product/13B2-impact.md)|23cbde4d9a902cb27ad9d19efaf0088b7007fe7a42b60effa7a62bcf0f63949a|
|[13B2-index.csv](../snapshot/specs/009-history-design-review/13-product/13B2-index.csv)|ed197e699cbf29167cc6a940311fd14c6b9150f36d5145abb9cafb74209dbda3|
|[13B2-ports.md](../snapshot/specs/009-history-design-review/13-product/13B2-ports.md)|57331c8ea66151dbc7b4a7b5821c560c525ee5ea1185db0319d2653fa84c6fe7|
|[13B2-ports.py](../snapshot/specs/009-history-design-review/13-product/13B2-ports.py)|f909548ec870437d2b0b94184362d0c853fbfdbc5476123b4c927146acef2129|
|[13B2-tree.csv](../snapshot/specs/009-history-design-review/13-product/13B2-tree.csv)|22e5681d4fd2853418ee9cc02c60e3e5a3edc784b97d74b2398b74a32dea5557|
|[13B2.md](../snapshot/specs/009-history-design-review/13-product/13B2.md)|c6cc7684bd9d678c8c31f1ebf3a8372d0a5a7e9c696df8a2bcc4c4a9ed30eda9|

## 第三轮基版、责任和改动

13A 第三版（本地存档） 713 件 `05e499d3ccfc55c087927fc6a9d9994b9c27d9924fb146ee77138b844cb660bf`，[11 第六轮](11-global.md) 586 件 `dbe95e010f0f1f1fbb16586ae09463464e453d0c7729fd71981e5e5e19f9cdb3`，实跑 009 目录 `python3 -IBS proof/pack.py 13 H` 和 11 对应命令与各自全摘要，前后核 13A 均同版。上一版原件（本地存档）与另六件按同目录同名保留。沿用先验（本地存档）、试读（本地存档）、本轮规则（本地存档）、[共约](../contracts/README.md)及原分母重跑。下文预期和实得均按第三轮七件重新核对。分片按原派单续交，模型与推理配置未取得独立回执。

## 退回题复验

[首次退回](all/665a2f2f1c231f94/returned.md)漏了 S02 原行，[再次退回](all/acbc02e492c73f1d/returned.md)暴露实到地点、展开和跨次取证问题。重跑 13B-joins.py 并核本组四页，原交接与 EC1、R4、S02 追加题同查。改前后逐件核，索引与树表原样保留。

- **R4。** 依[影响算例 §1](../snapshot/specs/009-history-design-review/13-product/13B2-impact.md)逐件读 C1 的目标和四人、C2 同队同任务实启、C3 的 E08/arrival 到场凭据。第一次探读把三件都当成有 proofs，遇 KeyError，改从 C3 按 arrival 取凭据。逐个权限掩码算预期字段，再核 16 组，满权实得 1582000、G/inside、晚交接 22000、晚破口 12000。五种错件和缺件均撤相关投影。选中 F 不能作实到，缺观察不改独立可证的 6000 余量。
- **R5、R6。** 重读 before.log，30 次还焦，20 次原行仍折叠。调用 13A2-return.py 核 5 种目的、2 宽、3 展开前态共 30 组设计向量和 450 个反例。[主稿 §2](../snapshot/specs/009-history-design-review/13-product/13B2.md)另核其中 6 组知识直读。W01 保留 G2「斥候」s1 和 u2，K01 另验 G1 25:18，回 S02 本行展开还焦，关闭再回底页。初写检查只比宽度和前态，漏同宽跨次，普通相等也容许 True 冒用修订 1。现增加尝试号和严格类型比较，6 组各 12 个反例共 72 个均拒。失权清退，换版回列表，证明改变而候选相同仍重取。此处未产生新浏览器日志。
- **分片。** 原作者第三轮记录（本地存档） SHA-256 `bc69673064a9c4b7c7fc2b334519e3299fca3bcde5d678d714ba3914d92abcd4`。复核 183 个取件名，新增十份搜索底页报文，复跑到场及六端界限。按树表复核主对象 24 个、上下文对象 39 个。

## 从需求查设计，再从字段回查来源

- 预期 [basis](../snapshot/specs/009-history-design-review/13-product/basis.csv) 责任 B2 六项。实核 13H004、029、030、042、051、052。保留切构建与查词、原文明科技和时点题，补充版本影响，修正派生请求、拆并与代次。对应[原产品 §3](../snapshot/docs/product/academy/README.md)、[试点资料](../snapshot/outputs/design-pilot/kpx-01/13/0002/out/wiki.md)、[原退件](../snapshot/outputs/design-pilot/kpx-01/13/0001/B1/r2.md)和[结构退件](../snapshot/outputs/design-pilot/kpx-01/13/0001/B1/r3.md)。旧料只读，未运行旧应用。
- 按[验收表](../snapshot/specs/009-history-design-review/13-product/acceptance.csv)的 topic 精确拆项。首次口头估作 7 契约，更正为 6 个，分别 054、067、068、071、074、075。13 操作另列 012、034、036、038、046、060、061、065、066、069、070、072、073。预期 19，实际[索引](../snapshot/specs/009-history-design-review/13-product/13B2-index.csv)同号、同页、同类别 19，另 15 个页面相关用例不增本组分母。抽回 074 通过正文 §2 和 §5、六端 §3 找到分组、焦点与拒绝，能回原 s1、s2、d7 及新增双册，不能用旧 d7 证明拆合。
- [逐点表](../snapshot/specs/009-history-design-review/13-product/13B2-tree.csv)反查 T090 的 16 功能和 21 技术，共 37/37，30 也属 P3。依总表行号反查主对象及两类页面，直接边 68/68，内外各 34。F51.02 另测中间断点及有效范围，不能用 cd 合并充证。S4.02 留独立工程出口。逐点定位不代替技术通过。与 [A1](../snapshot/specs/009-history-design-review/13-product/13A1.md)、[A2](../snapshot/specs/009-history-design-review/13-product/13A2.md)、[回位](../snapshot/specs/009-history-design-review/13-product/13A-state.md)、[接口衔接](../snapshot/specs/009-history-design-review/13-product/13B-joins.md)对读四页及同刻项。另核 M04、K02、B02 的交接意图，领域权限分别独立。

## 预期、复算与反向挑战

项目根运行 `python3 -IBS specs/009-history-design-review/13-product/13B2-check.py` 和 `python3 -IBS specs/009-history-design-review/13-product/13B2-ports.py`。保留断言。两份均退出 0。按 09、10、12、11 的 proof 清单核 22 个来源摘要，三份正文 102 个链接目标文件存在，另验表格分栏。没有用旧程序、真实材料、模型或网页测试。以下先按原行算预期，再对照响应或模拟转移。

1. **索引到案例。** 已复跑分片记录（本地存档）的脚本，核两件摘要一致。原六端 24、追加 30、案例 11 份同版消息一致。G2 s1 为两项而 s2 的 ok 只有科技，仍须选中。G1 entry.duration 与 evaluate 的 route.travel_ms 不能混。五个求值键换 G2 皆拒。漏 focus 拒结构，显传 null 按组分页，错侧、冒读、单侧失权统一不可用。独立题选 b2 保留整 B 组，确认 22，取消回 b 的 50。撤 A 停差，cd 可查 c、d 两端。独立外圈 → case1 → lead 代 2 的 1512000 → duration 和行 13。换 126/3 同为 42 秒，不重用旧关联。重取新授权后按新入口核。手工核查焦点与原词位置，未操作浏览器。
2. **地图与工作轨。** 逐原行核 A-grid 双人两项、自定义 0 食与同名异包。默认 100 木和输入 100 木有效值相同，撤默认依据不能删已证显式值。按独立根和布局去重，完整布局 75%，已测席 4/5，应测 6，删不可达记录后 4/4，只余首图完整。初始范围另一表为内 4、外 1、缺 1。施工两代分别校生存窗，工人 2 与建筑 1 合法，换任一代或工人早退 1 ms 断全段。命令无反馈不作施工。
3. **科技与生效。** 以 tech 行手算 12＋max(20,30)＝42 秒，单槽 62，A 已生效时单槽 50。第二槽延至 25001 释放，最早 45001，拒绝按期。乙差 40 金，补足 100 金时相对 44999 晚 1 ms。已付 A 续排分别枚举 5001 个整数进度，1999／2000 翻转，未知进度双槽至 42000～47000，单槽 62000～67000 必迟。49 食缺 1。损伤逐通道复算建筑 13→16、单位 7→10。删时点撤依赖，另测建筑附加攻击由 6 改为 4 的影响范围。S04 预览误取 4999 的显示错误，手工核 5000 应得 16、旧值 13、取消无 N26，正式异议、提交超时、作者换岗、原批准换件与 A 域顺序 1～6 回退另对 12E 和 A2。未把演算当事务实测。
4. **时限及撤源。** AC075 三人冲突与速度缺项并列。各补一项都无耗时，独立 w0 留 84，双补 42000。G1 初余 6000，拟启边界压线、迟 1、迟 4000，续通才估后两次到达。G2 另按有据换距初余 −2000。回原证只取 G1，实启、到齐和三种返回各自重验。撤外路只停实际依赖，撤 pair 停比较和换距，撤共同规则留独立距离，撤母件后本题仅 E08 另证。I 若缺独立许可或任何必要依据不恢复。AC046 的失效投递与旧卡清退仍需真实系统实测。
5. **下游读数。** 七窗原标签 4/6、按局 3/5，局部加时 6001 后 4/5、3/4，全域同增与 7001 两次旧标签为 3/4 和 3/3，新时限下可判 0/1 与空，不借异题实启。EC1 在各局 EF1、ER1 的 01 净 90 付 80，到账改 100001 缺 20，单槽至 160000。合格 01、05、06，采用 1/2、按期 2/3。ER2 最早 146000 或 166000，均无合格分母。切回重验原成员，04 余额和 05 实启仍未知。

## 失败、修正与交接限制

首轮六端分片曾因取件名 stale 重复在整验退回，改成独立 lineage-stale 再核，B、C 组定位也已指向整组。主稿复核时补入 AC006、099 的场次限制，补清 AC075 原人数须另有读权，扩展按局重算和 I 缺一项即停的反例。按上列两命令重跑通过。原稿、冻结输入及其他作者文件未改。

上述结果限设计、合成输入与静态消息。最弱处是谱系演练、EC1 与四路比较各依赖自己的受控材料和许可，不能直接作为 12F 的已发布服务。实接需要资料方提供独立双册和映射、实局方提供轨道与席位、审批方给原件链和用途授权，重验首查、分页、跨页回位、失权与重取。模型未调用，模型效果和实际开销无证。T097 的视口、键盘与焦点实走、T100 交接、T096 及后续独立评审、真实鉴权和发布均不由本件验收。
