# 017 · 规划依据与取舍

| 取舍 | 直接依据 | 对设计的约束 |
|---|---|---|
| 先按模块集中部署，允许执行进程独立扩缩 | [既有领域图](../../docs/architecture/README.md)、[工程标准](../../docs/imperial-code/DELIVERY.md)、[当前依赖](../../go.mod) | 跨进程搬迁先核事务与失效，不由局数直接决定拆分 |
| 元数据与大件分层 | [工作台存储](../007-professional-workbench/storage.md)和[可靠性](../007-professional-workbench/reliability.md) | 沿用单写、固定修订与独立授权的约束。历史每局体积是压力假设，需可替换 |
| 复用第19阶段分析语义 | [接手责任](../016-analysis-evolution/handoff.md)、[运行](../016-analysis-evolution/runtime.md)、[执行器](../016-analysis-evolution/executors.md)、[发布](../016-analysis-evolution/release.md) | 区分出站、回执、会计和可见提交，验证撤权与迟到交错 |
| 以用户路径核实公共能力 | [互通验收](../../docs/imperial-code/DELIVERY.md)、[跨模块关系](../../docs/architecture/des-05.md) | 真实回放状态和三塔专业定义仍由专项提供，先验固定引用、时间、权限和缺口 |
| 原型与正式平台分开 | [协作说明](../../docs/design-process/README.md) | 同一合成场景可重置，故障可复查。真实负载、费用、权限、服务商和升级另取证 |

原始委托为第二十阶段正式设计，含已对齐的原型、五批、八专题、开发接手和全局签收。第21～23阶段仍为规划建议。不得用本阶段的接入清单替代专项定稿或全项目复审。
