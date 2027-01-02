# 10 · 第三层 · 独立开发接手

[清单](original/10.json) · 完整设计归档（本地存档） · [隔离演算](10/b45e2cb9d5b4ca3c/isolated.md)

候选 `b45e2cb9d5b4ca3c0b3908de7ed1bc9d532638eea4681ca61cc20977a4ce5765`

**T036 第二十版五个岗位通过独立开发接手。** 五人均用空白上下文，不含作者、修复人或前两层评审人。先按限题输入及题目（本地存档）独立拆分并保留疑问，全部首轮原文归档后，才准按同一份清单的 204 件核对。没有口头补定契约。两轮记录都保留，首轮提案和假设不能直接当作实现依据。

|岗位|首轮留白或误判|第二轮定位与实际验收|
|---|---|---|
|前端及交互|将冻结和效果投影列为待核，假定点分母即可下钻。未见独立地形汇总|实取三页 4、4、1，冻结六局七窗。全体选择、冻结凭据和成员摘要分开。逐窗需双端审计权，普通票 403，审计包不能直接给浏览器。独立检索 C009，区分原件缺失、终点为空与查无登记。24 项研究回包及六个换防样本逐项核验。页面实走留 13|
|后端与服务|首次拟稿把审批请求的前序号写入成功回包，遗漏获准范围。重试与回退条件未定|用 10E.py 逐字重建 u1 及拒绝响应，实收 decision=d8、verdict=limited、families 为 BLOCK、EARLY。五步重放不重复产生事件。超费 401 拒恢复，单纯时延超限按新审只恢复 BLOCK。名册与实际分层取件分开，封存不符不读结果。F 实结 16 仍禁止切换|
|数据与分析|未分清一局调查缺证和撤局，EC 可用木不等于扣价后余额|换防、两地形和转兵独算与正式结果对应。单个 f 仍可判，局调查缺证仅撤整局否定，出现 3/4。撤局则改合格窗和组差。交存同刻 EC-04 余额可能 −20 或 10，换 36 秒规则无合格者。互换 FG-02 的 b、c 或 C001、C009 的结果仍须更换反例。旧空读变化影响七点|
|测试与质量|检索是否先筛 G1、分位数用途、触发门槛及续跑仍需确认|初查保留 G2，冻结时剔除。独验 d 启动前后 1 毫秒、三种缺证和 46656 次抽取，首轮试算的分位数不得作为本题产品区间。实跑错卷、结算和撤权。r8 停读后另行批准 r9，回指内容 7。重试为费用，四批净额与延迟分列|
|战术与 AI|把研究请求可另读后效误当参数越界，草案给了模型过多行动字段。姿态变换与距离定义待核|按 10C.md §6 和模型样例重建 11 列。获准读后效须先冻结，模型不见该层及坐标、命令等。W 只镜像横轴，甲乙距离 1/25。乙提前被截能改变执行轨，累计实启与模型提示不变，完整旧交件仍作废。补齐丁后重算，甲乙仅可作候选假设|

主会话直接在[演化课堂](../snapshot/specs/009-history-design-review/10-cross-match/10E.py)复现 u1 的返回与重取，在[发现课堂](../snapshot/specs/009-history-design-review/10-cross-match/10C.py)分别核准见与后效权限。后效请求获准为 200 PARTIAL，缺权为 403。独立新键只取前缀时两种后效权限下均为 200 PARTIAL 且没有后效引用。与两位接手人各自的更正相符。

数据岗说明第二轮定位教学句子时包内检索同时命中历史 before 片段。核清单含 10/0001/out/before-1～3.md，首轮未给这部分材料，第二轮未用该评语作裁决依据。本次新稿评语不在供题包内。接手仅核同版设计能否拆任务、判行为和写验收，工程能力、真实资料与实战结论未作验证。

## 原始记录

- [takeover-take20ai-1](10/b45e2cb9d5b4ca3c/takeover-take20ai-1.md)
- [takeover-take20ai-2](10/b45e2cb9d5b4ca3c/takeover-take20ai-2.md)
- [takeover-take20back-1](10/b45e2cb9d5b4ca3c/takeover-take20back-1.md)
- [takeover-take20back-2](10/b45e2cb9d5b4ca3c/takeover-take20back-2.md)
- [takeover-take20data-1](10/b45e2cb9d5b4ca3c/takeover-take20data-1.md)
- [takeover-take20data-2](10/b45e2cb9d5b4ca3c/takeover-take20data-2.md)
- [takeover-take20front-1](10/b45e2cb9d5b4ca3c/takeover-take20front-1.md)
- [takeover-take20front-2](10/b45e2cb9d5b4ca3c/takeover-take20front-2.md)
- [takeover-take20qa-1](10/b45e2cb9d5b4ca3c/takeover-take20qa-1.md)
- [takeover-take20qa-2](10/b45e2cb9d5b4ca3c/takeover-take20qa-2.md)
