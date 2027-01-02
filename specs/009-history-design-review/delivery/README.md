# 帝国学院 09、10、12、11、13 · 历史设计复审与验收

009 · r1　[四入口离线体验](../snapshot/specs/009-history-design-review/13-product/index.html)　[两条业务线与逐项证据](../snapshot/specs/009-history-design-review/delivery/chains.md)　[开发拆工](../snapshot/specs/009-history-design-review/delivery/START.md)　[资源账](usage.md)

**本轮独立总审通过，设计已具备拆分开发任务和编写验收用例的条件。** 内部开发阻断 0，影响设计拆工的必要依赖缺口 0。五阶段贯通第三轮由 5 名专业评审、3 名联审、5 名接手者及 1 名独立总审完成，14 名非作者、19 份原卷。框架结果以 AOE09-13 本轮同版回执为准。**待项目负责人终验。**

[各层独立结论](../reviews/global.md) · [总审原文](../reviews/all/bf2f374027a41a06/global-overall6c-1.md) · [开发接手原答及核差](../reviews/all/bf2f374027a41a06/takeover.md) · [历版核对](../reviews/all/bf2f374027a41a06/history.txt) · [反例试验](../reviews/all/bf2f374027a41a06/negative.md) · [框架初退](../reviews/all/665a2f2f1c231f94/returned.md) · [框架再退](../reviews/all/acbc02e492c73f1d/returned.md) · [整合退回](../reviews/13/ce90db59bdd579b7/read-expert.md)

建议先在离线原型按下方三问走一遍，再按表点开有疑问的设计。续读时在 Wiki 选 G2 并检索“斥候”。进入“我的学院”后，不要先展开记录，直接按“继续”读“外路启动窗口”。后退时应先看到本人续读原行和已展开的详情，原动作聚焦且可见，私注空。此时按 Escape 才回资料按钮，G2 和查询仍在。只核地址和焦点会漏掉详情未展开。可开大字，在 390×844 与 844×390 间切换再改读报告，核对行名和焦点环。

[下载同版开发包](package.zip) · [总清单](../snapshot/specs/009-history-design-review/proof/all.json) · [空目录验算](../reviews/all/bf2f374027a41a06/isolated.md) · [自查](../reviews/all/bf2f374027a41a06/owner.md) · [内审](../reviews/all/bf2f374027a41a06/leader.md)

公开副本内容摘要 `1fda7971897e37ac6b5a9047a108b538722f6333f292052e4a8db83a1f27db24`，共 1,000 件，另附清单。ZIP 的 SHA-256 为 `51c9df52c5a6f2cfe845ba5e8f16f7b2882fc2f8c549068d8612c294ece209f8`。原签收件与公开件的差异见[归档说明](../ARCHIVE.md)。解压至空目录，保留结构，从 `specs/009-history-design-review/delivery/START.md` 进入。原始评语、验收状态和用量统计在包外。

## 给项目负责人的验收顺序

**第一问，晚了就是判断错了吗？** 进比赛中心看 FG-01 在东门内侧的实际到场，渡口仅为手选点，分别核晚交接 22 秒和晚破口 12 秒，再查时限、规则、研究反例和私人拟启。原条件下 25:12 即可动，最迟 25:18（1518000 毫秒）出发，曾有 6 秒。试算拟启 25:22 晚 4 秒。若改的是首次可动点，25:22 已经来不及。撤送达须先停原题，另获许可并明确重问才答“机会未知”，不把已见结局灌回事前。看[换防逐站记录](../snapshot/specs/009-history-design-review/delivery/ferry.md)。

**第二问，能付就交得出来吗？** 从 EC-01 的 100000 毫秒支付点看木账，试改研究槽，再查 EC-05。能算出 90 木可用不证明已经付款，观察到按时交付也不能补造及时开工。页面实际切换 ER1 和 ER2，第二研究从 30000 变为 36000 毫秒，对应 [操作脚本](../snapshot/specs/009-history-design-review/13-product/checks/economy.cjs)与 chains 所引 economy 第 187 项。另用[独立演算](../snapshot/specs/009-history-design-review/delivery/economy.py)把 35000 改为 35001 毫秒，六局都失去时间资格，两个比率应留空。后一项不计入页面实走。看[经济转兵逐站记录](../snapshot/specs/009-history-design-review/delivery/economy.md)。

**第三问，撤掉什么，哪些结论应当留下？** 试单撤外路规则、单撤收报、再从原基线撤整个构建。按独立读权区分原事实、研究与推演。再试旧链接、导出、缓存和后退。工程实现必须按[交接次序](../snapshot/specs/009-history-design-review/delivery/START.md)重新验权，不能从“能看到”推断“可以传播”。

## 五阶段对照

每行的分母只适用于本行，专题、点、边、契约、样例和真实能力不能混算。下表中的数字按封存及当版验算列示，真实验证缺口另列。与旧材料不一致时先按同版入口的现行说明查到具体替代条款。各阶段旧简报中的“待后续”仅记录当时状态。

|阶段与交件|主要修订及对开发的影响|本版设计和核验范围|证据与退修|
|---|---|---|---|
|[09 复盘](../snapshot/specs/009-history-design-review/09-ai-review/README.md) · [去向](../snapshot/specs/009-history-design-review/09-ai-review/trace.csv)|拆开双方事前可知与赛后事实，按章句追到同根事件。端点间隔不证明途中连续无停顿，撤消息不能一并删除行动|10/10 项原要求、12/12 个原任务，六章与附录 7/7、方向 9/9、33/33 分析单元，32 功能、41 技术、64 边，316 个读键，109 句 349 分句。4/4 契约、6/6 流程|[交接与缺口](09.md) · [3 轮](../reviews/09/rounds.md) · [独审](../reviews/09-global.md)|
|[10 研究](../snapshot/specs/009-history-design-review/10-cross-match/README.md) · [去向](../snapshot/specs/009-history-design-review/10-cross-match/trace.csv)|分开机会、采用、出现与结果，保留同局多窗、混杂和缺失。相同比例换成员也要重算引用。未命名发现须经留出、监测与回退|原与试点 4/4 项、6/6 个任务。32/32 功能、24/24 技术、82/82 边，新增核 14 个跨界技术对端。6/6 契约、6/6 流程|[交接与缺口](10.md) · [20 轮](../reviews/10/rounds.md) · [独审](../reviews/10-global.md)|
|[12 版本规则](../snapshot/specs/009-history-design-review/12-wiki-data/README.md) · [去向](../snapshot/specs/009-history-design-review/12-wiki-data/trace.csv)|同名不共用身份，保留已付成本、已有进度、各侧版次和来源许可。撤权按实际读边传播，不能让旧批次复活|4/4 项、6/6 个任务，60/60 功能、48/48 技术、147/147 边，10 类实体、66 个字段、4 类来源。六组读、六组写与供给、六场景，六端 54 组及 11 条往返|[交接与前提](12.md) · [8 轮](../reviews/12/rounds.md) · [独审](../reviews/12-global.md)|
|[11 知识](../snapshot/specs/009-history-design-review/11-knowledge/README.md) · [去向](../snapshot/specs/009-history-design-review/11-knowledge/obligations.csv)|区分主张、分类和一次作答。原 230 口与当前 252 口分开，多个入口不重复计证。按现行判据分开计划和实到，核定时限、回收、反例和纠错|72/72 项含两项待证，34/34 点、47/47 边。K0～K7、19 类专业 99 个位置、24 类综合 83 个节点。137/137 问有特征，7/7 例及 36/36 外题。四段后另整合|[现行勘误](../snapshot/specs/009-history-design-review/11-knowledge/current.md) · [整合 6 轮](../reviews/11/rounds.md) · [独审](../reviews/11-global.md)|
|[13 产品](../snapshot/specs/009-history-design-review/13-product/README.md) · [去向](../snapshot/specs/009-history-design-review/13-product/trace.csv)|从用户任务串联四入口，按同次展开、可读、还焦和换向实测，分别处理回上层、定位实启、回原事件。研究与原库材料隔离，换主不自动增代，正式发布不排待核|72/72 项，816/816 点、905/905 边、110/110 实体有承接。24/24 页面及任务、24/24 层、6/6 跨域组。74/74 操作组双宽实走，36/36 契约组另核。20/20 页和 4/4 公共操作|[分段 24 版](../reviews/13/parts.md) · [整合 4 轮](../reviews/13/rounds.md) · [证据分级](../snapshot/specs/009-history-design-review/13-product/13D1.md) · [独审](../reviews/13-global.md)|

09、10、12、11 本批没有独立页面，不用接口演算填报可操作页数。13 的 417 个功能末项中 144 有直接操作片段、126 仅相关、141 仅设计、6 为引擎历史。399 个技术末项中 208 仅相关、182 仅设计、9 为历史。没有以页面替代技术验收。双靶场和前置压塔保留专项算例，未单独实走。AC107 组合没有可单独表达的末项，按公共契约验并列入三树维护反馈，未修改原树。

## 按公开副本取件

|阶段|完整 SHA-256|清单内件数，含上游|
|---|---|---:|
|[09](../snapshot/specs/009-history-design-review/proof/09.json)|`795b8a7336d1df9b086ad39467f629f5bc2c6f3f6b9e97356618cccf3f19f114`|118|
|[10](../snapshot/specs/009-history-design-review/proof/10.json)|`5adc2a4e51fc88519386c396964d905f4b5f0874bdfec4b15b0c1c2de899fc95`|204|
|[12](../snapshot/specs/009-history-design-review/proof/12.json)|`224ca77a6f3a899fdd2d37c171d3ef31caed2bac876c12b301777a5a7d25272d`|120|
|[11](../snapshot/specs/009-history-design-review/proof/11.json)|`35d48ea91ffdb86f670e62ed5575bb2450c6969e46f3f040ec13b01abbac32c3`|586|
|[13](../snapshot/specs/009-history-design-review/proof/13.json)|`78921dfd59817195662f39f3a236e08c5bd5eed0225a78cbc9b8d68c449f0f71`|925|

五套输入按路径与字节去重。总包内有五份清单与全部阶段文件，另收两条逐站验法、新一轮浏览器观察和开发入口。原始依据和演练来源锁定，旧试点仅供历史追溯。包外保存评审过程、资源及签收，避免意见和交件自我引用。独立判断以当版原卷为准。

## 如何区分冻结版和现行仓库

原始依据按 T082 冻结，003 的[规格](../snapshot/specs/009-history-design-review/history/13-t082/spec.md.txt)、[计划](../snapshot/specs/009-history-design-review/history/13-t082/plan.md.txt)、[任务](../snapshot/specs/009-history-design-review/history/13-t082/tasks.md.txt)均在包内。当前仓库后加 US34，任务另有原 003 管理状态更新。两者不改变本批 009 的历史输入，不能用工作区新稿替换签收件。本版 009 按五份清单对照在用材料和归档，没有借旧包跳过现版校验。

## 哪些能力仍要验证

|供应方与缺件|当前可继续|取得后必须重新验证|
|---|---|---|
|比赛与战术团队、赛事资料方。含 09 的 27 个直接读键及间接 obs.holes、真实覆盖、观察者可知和主体消歧|按合成原件拆读口、拒收、缺证、回查及消费者。缺实证不归因|同构建同席核时钟、代次、可动、原轨与扫描，重做章句、研究样本、知识和页面回查|
|资料、研究和知识方。真实来源与使用许可、版本对应、签发，EC 的正式 12F 和 11 主张绑定|两例计算与拒收可实施。EC1 仅验教学适配，不造上线成功凭据|重建受影响的命中、查空、对照、引用及发布，再试撤回与恢复。原题、改版和未命名发现分开验|
|教研、编辑、模型团队。E04 陌生局教学迁移、E05 旧种子原件 0/19，实际模型能力、时延、费用及留出效果|先验确定性算法、模拟讲解及纠错。时限题模型实见为空。旧种子不作实测依据|逐件补授权原版和近反例，核最弱组与危险错误。重做独立盲测、成本及降级，不以合成课次推教学效果|
|平台、终端、回放和赛务。真实鉴权、事务与账目保留期、撤权传播、跨端、真机与性能|可按契约拆工。离线双宽已验 S02 后退先回本人原行并展开、K04 信心越界与首错关联、K05 换席隔离。历史切席等操作等待曾超时，复走通过，根因未定|实际环境重验先返原行再关闭、失权清行、即时播报和纠正重交。对实机验证设备读屏、迟回、重复投递、同步、真实禁辅、连续视听与性能|

未恢复生产开发、全引擎、旧试点或对外发布。本包不替换 003 正式基线，也不对 01～08、14 以后作新验收。

## 独立复核时要保留的差异

- **界面与研究判定。** EC-06 的窗外实启若缺完整扫描应为待核，采用按 1/1、交付按 2/3。旧版演示简式已更新。核[当前原型](../snapshot/specs/009-history-design-review/13-product/index.html)的 work_closed 分支与[经济核验单](../snapshot/specs/009-history-design-review/delivery/economy.md)的时序合法性。无权时先停用旧答。A3 撤送达后第 5 代重签见 study 第 487～493 条和 trial 第 636～637 条。A2 晚释放有改值与演算，整批重签的页面消费未实走。
- **布局与辅助设备。** [18 套操作与差异](../snapshot/specs/009-history-design-review/delivery/chains.md)含 41 份完整记录，30092 项值按原判据逐一核验。759 像素宽有一次专题目录点按超时，保留失败并原时限重测通过。键盘返回时视觉标记在两次采集中最多相差 2 像素，整行、焦点环和命中满足已定判据。[专业复审](../reviews/all/bf2f374027a41a06/expert-r3ux-1.md)时 390 宽确认锁答有一次等待稳定超过 5.5 秒，恢复原限后整组 15 趟和对照 9 趟均通过。地图点按曾超时，重排后下缘滚轮偶不动。根因和真实设备另验。
- **局部演算的使用限制。** [09D 与 09E](09.md)合验提前拟启，[S04 委托](../snapshot/specs/009-history-design-review/delivery/ferry.py)同时核原始时点与实值。M07 的合成练习不能直接充当资格算法。[两项条件同时变化](../reviews/all/bf2f374027a41a06/combination.md)时，缺送达仍可能被已知晚释放单独否决，按 10A 逐行验。V1 只签含等截止。另题若须严格早于、仅余 1 毫秒、行程精确值未知但至少 1 毫秒，应按 [10A](../snapshot/specs/009-history-design-review/10-cross-match/10A.md) 的区间上界排除。单用 judge 会留在待核，须按[另行登记要求](../snapshot/specs/009-history-design-review/10-cross-match/exchange.md)重算。EC-04 的零额交存仍须保留同刻缺序，按 [economy.py](../snapshot/specs/009-history-design-review/delivery/economy.py) 第 628～631 行所调的 10 接口核对。
- **签收时的包内链接。** [临时解包与引用核对](../reviews/all/bf2f374027a41a06/pack-proof.txt)在 009 正文核到 4353 处带路径的本地引用，4346 处随包。另 7 处来自 009 的 spec、plan、research，其中 003 规格和任务两处按上列 T082 快照读。其余指向 009 任务表、数据说明、试读路线及 007、008 背景。均不提供独有业务判据。开发入口及两条路径所引材料可在包内读取。

## 请负责人确认的范围与反馈方式

1. 是否接受以上五份设计按本版统一交接。优先看换防为何不能只按到场晚归因，再看转兵为什么要分开支付、开工和交付。
2. 是否接受表内独立的实证边界。尤其是未确认的教学迁移与种子原件、EC 的正式绑定、原型细节和三树维护反馈。未确认的项目继续保留，不能计作实测完成。
3. 若有退回，请按页面或案例给出你期望看到的判断和依据。沿原始输入修订，重跑受影响步骤及下游。关键输入或交付包一旦变化，原接手和全局签字不沿用。

本次只请验收历史设计复审与优化。后续产品实施、替换基线、发布均需另行授权。
