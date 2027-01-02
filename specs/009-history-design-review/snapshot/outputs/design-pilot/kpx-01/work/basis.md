# 来源、差异与验收输入

**批次 kpx-01**　[第十阶段复审与优化](phase-10.md) · [第十一阶段方案](phase-11.md) · [本次授权与来源指纹](../baseline.json) · [试点操作卡](../source/specs/005-design-pilot/quickstart.md)

## 委托补充

负责人在本会话确认“保留试点原规则，正式串行按 10→12→11→13 执行”，随后要求“你先给我第10阶段的设计方案吧”，强调“做个复审和优化”。本次方案从 r15 与 r18.1 的实质判据开始。原始授权记录不回写，后续正式轮次仍需独立评审。

## 固定版本

Mac 工作目录在 main 的 1cde7c2789ce11dc67952321d537178adf266569，有其他会话未提交的文件。保留原目录和默认 002 指针。远程 [003 设计分支本次取证提交](https://github.com/YJM1024/aoe2-academy/commit/a72795b3832dd6b69cdb390264aebba2995babf4) 比同一主线多 21 次提交。本次比较取该提交的 Git 文件对象号，逐一与本地原字节的 Git blob 身份核对。只比较 docs/ 和 specs/003-design-pyramids/。两者共有 224 个远程路径，本地均存在，216 份相同、8 份不同。下列差异保留在隔离来源内。

- 改动 8 份为 knowledge-analysis/README.md，003 的 spec、plan、tasks、data-model、quickstart、research 及 checklists/requirements.md。
- 本地新增的 4 份 r19 材料为[领域模型](../source/docs/architecture/knowledge-analysis/domain-model.md)、[实例](../source/docs/architecture/knowledge-analysis/domain-examples.md)、[审查记录](../source/specs/003-design-pyramids/knowledge-model-review.md)和[清单](../source/specs/003-design-pyramids/checklists/knowledge-model.md)。另有 docs/academy-design.html 及隐藏的本地管理记录各一份。隐藏记录不进入试点。
- 试点按本地完整来源固定 233 份文件，含治理、操作卡及工具。远程 r18.1 和本地 r19 的自审不能作为本批独立验收。003 的[正式历史](../source/specs/003-design-pyramids/spec.md)不修改。原会话已明确将四阶段交接给新会话。准备前未见同目录在途批次。SpecFlow show 未返回有效记录、quota show task 无当前会话卡，项目停止线为剩余 0% 及以下。本批按项目约定复用 Spec Kit，不增设任务卡。
- 原设计讨论 review-ae657bd4f5c4 的 2026-12-19 候选表已按原次序摘录为[核对输入](historical-dimensions.csv)。H001–114 仅是本次来源序号。8 层分别 10、12、15、15、13、14、17、18 项。Windows 已核 D 盘 CodexData 会话索引，指定会话 ID、003 分支名及知识金字塔等检索词无匹配，常见项目路径未命中。该结果仅限索引和所查路径。本次基准取 Mac 固定来源和远程文件比对。

## 独立于输出的检查依据

| 资料 | 复核问题 |
|---|---|
| [宪法](../source/.specify/memory/constitution.md) · [范围](../source/docs/imperial-code/SCOPE.md) · [交付](../source/docs/imperial-code/DELIVERY.md) | 设计审查与产品验收分开。首轮失败和漏项保留，不改原始承诺 |
| [规格](../source/specs/003-design-pyramids/spec.md) · [计划](../source/specs/003-design-pyramids/plan.md) · [任务](../source/specs/003-design-pyramids/tasks.md) · [上一批次](../source/specs/003-design-pyramids/batch-10-13/global-review.md) | 003 原始问题、阶段责任、前次口径修正与尚未独立验证的假设 |
| [三塔](../source/docs/architecture/pyramids/README.md) · [实体](../source/docs/architecture/entities/README.md) · [三树索引](../source/docs/capabilities/entity-map.csv) | r3 的 110 点不变，r4 仍为设计依据。按三树索引复计功能 417、技术 399。P2 为 32 和 24，P3 为 60 和 48。旧版原始 CSV 不替代现行索引 |
| [比赛](../source/docs/architecture/match-analysis/README.md) · [战术](../source/docs/architecture/tactical-analysis/README.md) · [复盘](../source/docs/architecture/ai-review/README.md) | 使用 003 的 M0–M7 与 L0–L7。旧 M0–M6 记法不覆盖 M7 终局结算。事前和赛后分开 |
| [跨局](../source/docs/architecture/cross-match/README.md) · [Wiki](../source/docs/architecture/wiki-data/contracts.md) · [知识](../source/docs/architecture/knowledge-analysis/README.md) | 将真实发生、可知、能行动、选择、执行、到达、局面收益分开。G1/G2 为教学构建 |
| [原知识体系](../source/docs/domain/KNOWLEDGE-V2.md) · [镜头与多线](../source/docs/domain/KNOWLEDGE-CAMERA.md) · [维度旧稿](../source/docs/domain/DIMENSIONS.md) | 无比赛自述、无命名经验、异局迁移、证据成熟度和学习表现单列。旧稿的层号依来源解释 |
| [产品目标](../source/docs/product/README.md) · [原型设计](../source/docs/product/academy/README.md) · [P3 对照](../source/docs/product/academy/scope.md) | 证据往返、学习、复盘、备战和版本变化。原有教学片段仅作输入 |

## 可重复的前置核查

1. 读 [v2.1 原件](../source/docs/domain/knowledge_atlas.json)的 towers、nodes、inputs 和 used_by，按地址去重。按 inputs 反建 used_by 并拓扑排序，得到 19/99、24/83、146 条 P 到 X、84 条 X 到 X，182 个节点均可排序。原位置、文字、加查、反查详见[目录核对表](atlas-inputs.csv)。P 有 624 次列举、X 有 314 次。12 个 P 没有显式 X 消费者。仅 X06.b 在输出文字提到两个直接输入外的专业地址。无地址的自然语言条件仍须人工逐条核对。
2. 从[跨局机会](../source/docs/architecture/cross-match/opportunities.csv)排除选择未知项，按机会统计采用 4/6，按可判原局统计出现 3/5。仅在反事实副本去掉 FG-01/A 后分别为 4/5、3/4。原 7 项机会、6 局不回写。按[合成规则](../source/docs/architecture/wiki-data/fixture.json)用距离除以速度、向上取整到毫秒，重算四个最早可动余量为 6000、0、−4000、−2000 毫秒。
3. 结合只读前置查漏意见，保留 X06.b 条件缺口、X23 嵌套条件、连续施压与净收益、K7 独立自述和空查询转反证五类风险。原 K7 的 k7.position 输入只列 k7.stability，必须检验无比赛陈述是否被误挡。原 4v4 镜头材料仅引用已归档摘要，没有重新读取原录像。
4. 上述是来源核对、静态计算和合成演算，不代表专业覆盖、盲测召回、模型质量、真实运行或本批任何阶段已经验收。
