# 无画面模拟器能否接手

[决策和试验](ENGINE-DECISION.md) · [可取得的状态](STATE-PROVIDERS.md) · [构建号来源](../imperial-code/studies/engine-sources.md)

2026-12-15 公开源码核查。未安装或运行第三方引擎。以下结论限定到引用的版本。

## LibreMatch Genie

- [引擎系统说明](https://github.com/librematch/genie/blob/6eb7357074e9ada2f087e479fa108590f5625299/docs/ENGINE_SYSTEMS.md)将图形、音频、输入排除在核心之外，符合离线分析需求。[调试说明](https://github.com/librematch/genie/blob/6eb7357074e9ada2f087e479fa108590f5625299/docs/DEBUGGING.md#L9-L15)只列 158041，对应 101.103.26969.0，需要同版本 DAT 和两份补充表。[许可清单](https://github.com/librematch/genie/blob/6eb7357074e9ada2f087e479fa108590f5625299/NOTICE)区分基础库和引擎工具，后者列 AGPL-3.0-only。代码、配套数据及服务部署须分别核查。本次未引入依赖。
- [校验模块](https://github.com/librematch/genie/blob/6eb7357074e9ada2f087e479fa108590f5625299/crates/tools/genie-oracle/src/lib.rs#L1-L7)以 500 次同步为首个检查点，每位玩家 11 个汇总字。同步次数不能当毫秒，汇总相同不能证明每个单位走位正确。[文档示例](https://github.com/librematch/genie/blob/6eb7357074e9ada2f087e479fa108590f5625299/docs/DEBUGGING.md#L26-L63)中一方在更新 1154 停止，另一方虽对上三个检查点，也在 1759 停止。应检查每个玩家和对象的停止、冻结与失配记录，不能只看 AllDone。该例说明失败语义，不代表当前平均表现。
- [CI](https://github.com/librematch/genie/actions/runs/43719963326)和[合成测试输入](https://github.com/librematch/genie/blob/6eb7357074e9ada2f087e479fa108590f5625299/crates/tools/genie-oracle/src/fixtures.rs#L1-L2)可用于判断工程成熟度。[回归提交](https://github.com/librematch/genie/commit/c99946487199c8bee6c21c2909fbc5f470af7807)报告 55 局和 557 条偏差数据的回归情况。没有退化与完整通过是两个指标。没有独立分母和逐轨实测，不据此估算成功概率。
- [论坛第五帖](https://forums.ageofempires.com/t/arena-wall-generation-bug/281298/5)有文件名匹配的候选录像，未核定实际文件头和使用范围。首帖截图来自另一位玩家，不能配作该局参考。SAGE 列出的 56005 和 175278 也不能作同构建真值。优先使用已有 158041 本地开发与留出录像，仍须另取同局对照。

## 其他项目的适用层

[aoe2rec](https://github.com/aoe2ct/aoe2rec) 和 [aoc-mgz](https://github.com/happyleavesaoc/aoc-mgz)适合对照格式与指令解析。[openage](https://github.com/SFTtech/openage)将 DE 列为数据来源。[OpenAoK](https://github.com/Zaydme/openaok)目标为经典版。[FreeAoE](https://github.com/sandsmark/freeaoe)可作架构参考。本轮未找到它们对 188329 原件输出整局可核对实体轨迹的证据。

将来若要重启 158041 实验，先固定环境指纹和获准输入，跑两次稳定性检查，输出每位玩家最后可信时刻、停止原因和污染范围，再与独立同局参考按世界时间盲比。保留无法判断的轨道，绝不把最后一个命中点之后的预测当事实。只有通过对照的组合才进入转换注册表。
