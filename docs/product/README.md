# 产品设计

四个入口共用对局、时刻、参与者、证据与知识条目编号。用户可以从判断追到比赛，再从该比赛切回原先的学习或备战任务。

| 模块 | 关键问题 | 阅读入口 |
| --- | --- | --- |
| 比赛中心 | 发生了什么，有哪些解释，在当时还能怎么做 | [比赛与战术](../delivery/v1.0.md) · [网页回放](REPLAY-DESIGN.md) · [AR 复盘](DECISION-LAB.md) |
| 游戏 Wiki | 某条机制在哪些规则、版本和情境下成立 | [Wiki 与教学](../delivery/v3.0.md) · [证据与适用范围](../architecture/knowledge.md) |
| 知识图谱 | 判断的前提、变体、前后继与反例是什么 | [知识组织](../domain/KNOWLEDGE-V2.md) · [跨类型问题](../domain/KNOWLEDGE-COMBINATIONS.md) |
| 沙盘与备战 | 怎样从赛制、队伍和对手信息得出可执行分工 | [备战产品](preparation/PREPARATION.md) · [技术方案](preparation/PREPARATION-TECH.md) · [计划示例](preparation/PREPARATION-PLAYBOOK.md) |

回放与 AR 共享比赛时钟。实际轨迹、估计和备选方案分别标识。视角受限时只展示当时能知道的信息。原创画面、动作和声音须对照应出现的对象逐项验收。

继续阅读 [整体体验](PRODUCT-STRATEGY.md)、[画面与动作](REPLAY-FIDELITY.md)、[视觉设计记录](DESIGN.md)、[备战评审](preparation/PREPARATION-REVIEW.md)。历史设计中的进度和工具选择按[当前范围](../imperial-code/SCOPE.md)解释。

## 第十五阶段 · 网页版录像回放

[设计导览](../../specs/008-browser-replay/README.md) · [回放引擎](../../specs/008-browser-replay/engine.md) · [增强与插件](../../specs/008-browser-replay/extensions.md) · [四条验收路径](../../specs/008-browser-replay/quickstart.md) · [开发交接](../../specs/008-browser-replay/handoff.md)

下载仓库后保留 [prototype 目录](../../specs/008-browser-replay/prototype/index.html) 的文件结构，在浏览器中打开 `index.html`。在「芦苇浅滩」查看 00:02.100 同一毫秒内的下令、受理和启动。在「双汊渡口」切换全图与玩家视角，比较 26:22 到场时各自能看到的依据。

008 r1 已完成[设计复审](../../specs/008-browser-replay/reviews/b6.md)和[六岗接手](../../specs/008-browser-replay/reviews/takeover.md)。两局均为合成示例。真实引擎、权限服务、性能与真人体验仍需单独验证。历史试点引用只用于理解本版设计，其他专题的评审状态各自独立。

从仓库根目录运行 `python3 -B specs/008-browser-replay/proof/verify.py --complete` 即可核对交付清单及相对链接。项目管理指令依赖本地 Spec Kit 与 SpecFlow 环境，浏览器复验条件见[走查说明](../../specs/008-browser-replay/proof/browser.md)。
