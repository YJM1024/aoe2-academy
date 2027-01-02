# 第 9～13 阶段历史设计复审与开发交接

帝国学院 · 009 r1 · [验收指南](delivery/README.md) · [五阶段贯通独审](reviews/global.md) · [框架复审](reviews/framework.md) · [归档说明](ARCHIVE.md)

**先体验，再核对设计。** 下载[离线开发包](delivery/package.zip)，在空目录解压，用浏览器打开 `specs/009-history-design-review/13-product/index.html`。GitHub 文件页只显示源码。全部案例使用合成数据。

- **换防时曾经有选择吗？** 在比赛中心打开 FG-01。先把拟出发时刻改为 25:22，再把首次可动时刻改为 25:22。两次都晚 4 秒，只有前者曾有 6 秒的行动窗口。[查看证据与判据](snapshot/specs/009-history-design-review/delivery/ferry.md)
- **能支付就能按期交货吗？** 从 EC-01 的账面余额开始，切换单槽和双槽，再查 EC-05。已交付的记录不能补全缺失的开工记录。[查看逐局计算](snapshot/specs/009-history-design-review/delivery/economy.md)

## 按工作入口查阅

| 设计 | 重点 | 签收记录 |
|---|---|---|
| [09 单局复盘](snapshot/specs/009-history-design-review/09-ai-review/README.md) | 当时可知、赛后事实及按句撤证 | [09 独审](reviews/09-global.md) |
| [10 跨局研究](snapshot/specs/009-history-design-review/10-cross-match/README.md) | 机会、成员、分母及版本回退 | [10 独审](reviews/10-global.md) |
| [12 版本规则](snapshot/specs/009-history-design-review/12-wiki-data/README.md) | 六端规则、条件、权限及恢复 | [12 独审](reviews/12-global.md) |
| [11 知识与专业分析](snapshot/specs/009-history-design-review/11-knowledge/README.md) | 主张、反证、讲解及可见范围 | [11 独审](reviews/11-global.md) |
| [13 产品设计](snapshot/specs/009-history-design-review/13-product/README.md) | 四入口、交互原型、契约及测试 | [13 独审](reviews/13-global.md) |

开发从[接手指南](snapshot/specs/009-history-design-review/delivery/START.md)进入，先看[两条业务链](snapshot/specs/009-history-design-review/delivery/chains.md)。独立试答时只读[接手练习](snapshot/specs/009-history-design-review/delivery/intake.md)指定的输入。项目范围见[规格](spec.md)、[计划](plan.md)和[任务](tasks.md)。

原签收件已完成五阶段独立复审和框架复审。公开版保留签收版本的业务设计、演算条件和原型，另列脱敏差异。生产供数、真实授权、事务、真机性能、模型和教学效果仍须另验。归档不替换 003 的历史基线。
