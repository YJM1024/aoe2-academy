# 帝国法典

**帝国学院软件工程建设规范 · SDD 1.1 · 2026-12-15**

先读[现行范围 CHG-SCOPE-03](SCOPE.md)和[建设顺序](ROADMAP.md)，再查[产品交付基准 1.3](DELIVERY.md)和[法典正文](STANDARD.md)。项目主线为比赛中心、游戏 Wiki、知识图谱和战情室互通。V2.0 网页回放与统计、V2.1 AR 与 AI 决策复盘、V2.2 手工原创视听分别独立验收。V4.0 沙盘按赛制动态决定阵容、局制、禁选与阵营关系。

**回放专项更新**　查阅[单位走位与动作验收](BROWSER.md#motion)、[公开引擎与素材来源](studies/engine-sources.md)和[103 个历史构建号逐项来源](trace/replay-builds.csv)。构建号是调查索引。完整重演尚未签收。

**本次交付边界**　V0.1 独立验收六项设计、流程、契约与分派依据。原始产品承诺均未签收。调研原件和例子保留历史判断，不能替代真实引擎、模型、网站或运营证据。

## 七份研究成果

| 读者问题 | 入口 |
|---|---|
| 哪些专业工作容易遗漏 | 01 [22 个领域及参考](DOMAINS.md) |
| 具体要问什么、由谁回答 | 02 [88 项检查主题](trace/topics.csv) |
| 墨线和公开框架如何取舍 | 03 [七套机制的比较](studies/frameworks.md) |
| 采用什么、为什么、何时重评 | 04 [方法、决策与研究边界](RESEARCH.md) |
| 一项工作从需求到交付怎么走 | 05 [主规范](STANDARD.md)、[七份模板](TEMPLATES.md)、[从漏派到拒收的案例](EXAMPLE.md) |
| 如何查漏和复验 | 06 [台账、依赖和补充需求](trace/README.md)、[复验命令与结论](VERIFY.md) |
| 如何派给不同智能体并交接 | 07 [职责、监督与恢复](TEAM.md) · [推理强度与模型基准](TEAM.md#effort) |

## 专项研究

[普通录像、同局盲测与状态包](studies/replay.md)　·　[浏览器回放和原创音画](BROWSER.md)　·　[CaptureAge 与内容许可](RIGHTS.md)　·　[战术、模型、知识与备战](studies/intelligence.md)

## 下一位接手者

1. 在本目录运行 `python3 -B verify.py`。可离线执行，无第三方依赖。
2. 从 [F07](trace/clauses.md#ref-F07) 查依赖。第一项高风险工作是验证普通录像能否产生可对照的连续状态。未取得独立同局参考前，不得对重演能力签收。
3. 从仓库 `docs/architecture/assignments.md` 查 V0.1 接单和退出边界。按[协作规范](TEAM.md)在本版内并行，前版独立验收后才可启动下一版。实际发布另存引用与核验记录。
