# 历史版本、重演来源和素材出处

2026-12-15 复核，适用于 F07、F08、F29、F35 与 R01、R02。本轮查看公开资料、仓库文件与本地历史记录，未下载游戏文件、登录 Steam 或运行历史客户端。未找到微软向公众发布的全版本 DE 独立重演引擎、引擎源码或可供学院批量处理的通用授权。

## 103 从哪里来

原调查日期为 2026-12-13。口径为《决定版》PC 游戏内构建号，以 Windows Steam 为主，排除 HD、经典版、预览和其他平台独有版本。见[逐构建台账](../trace/replay-builds.csv)。同一游戏的构建号、Steam 发布编号、文件清单号和录像格式号分别记录。

1. [AoE2 DE Patcher 固定快照](https://github.com/DJSchaffner/aoe2de_patcher/blob/6055d8c957e9d501f194ff30e806f5eb4f499603/remote/patches.json)有 99 条，按 version 去重后仍为 99，范围从 32911 到 188329。本次读取的默认分支清单与固定快照内容一致。年份按 UTC 统计。
2. 原表另有 [32708 论坛首发日志](https://forums.ageofempires.com/t/game-crashes-during-splash-screen-full-screen-or-when-launching-a-game/61509)和三份官方公告 [34793](https://www.ageofempires.com/news/aoe2de-hotfix-34793/)、[36202](https://www.ageofempires.com/news/aoe2de-update-36202/)、[85614](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-hotfix-85614/)。四项都不在那 99 条内。原表与并集逐项一致。首发日志是社区报告，证据强度与公告有别。
3. 复算上述 99 项的 [Windows、游戏资源、美术内容包](https://steamdb.info/app/813780/depots/)清单号，分别有 99、49、53 个不同值。清单仅标识一批文件，无法据此统计有多少套互不兼容的模拟逻辑，也无法确认今天还有多少套可用。
4. 本地指令适配记录涉及 107882、158041、188329，均限定存档编码。另有 79888，查到[预览版样本记录](https://forums.ageofempires.com/t/pup-units-get-stuck-in-uncrossable-paths/227756)，未并入历史正式版口径。此表是历史调查下限。103 项中尚无学院通过 R01 验收的完整重演。

## 可获得的东西及其限制

| 来源 | 实际可查内容 | 对学院的决定 |
|---|---|---|
| [Steam 正版产品](https://store.steampowered.com/app/813780/Age_of_Empires_II_Definitive_Edition/)、[分支说明](https://partner.steamgames.com/doc/store/application/branches)、[官方预览说明](https://support.ageofempires.com/hc/en-us/articles/360057040552-Public-Update-Preview-Age-II-DE) | 正版游戏客户端与发行方开放的分支。公开分支和受限分支有别 | 在许可范围内获取同局对照。未找到面向一般玩家的 103 版任选档案或独立引擎 SDK |
| [AoE2 DE Patcher](https://github.com/DJSchaffner/aoe2de_patcher)、[DE Replays Manager](https://github.com/gregstein/DE-Replays-Manager) | 社区版本及录像管理工具。前者声明需要具有游戏访问权的 Steam 账号，游戏文件由 Steam 提供 | 只将版本清单作为候选索引。未逐版验证下载、启动、配套规则和录像兼容性。工具作者不能代授游戏部署权 |
| [LibreMatch Genie](https://github.com/librematch/genie)、[适用范围](https://github.com/librematch/genie/blob/6eb7357074e9ada2f087e479fa108590f5625299/docs/DEBUGGING.md)、[许可](https://github.com/librematch/genie/blob/main/NOTICE) | 社区 Rust 重演研究。现行调试说明与固定快照一致，仅列 [158041](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-158041/)，要求配套数据。示例有未建模行为导致的提前停止。引擎与工具为 AGPL-3.0-only | V0.2 限定对照候选。先核对依赖及许可，独立验证完整度。不能套用到 [188329](https://www.ageofempires.com/news/age-of-empires-ii-definitive-edition-update-188329/)，不能把单个检查点符合算作轨迹一致 |
| [openage](https://github.com/SFTtech/openage)、[FreeAoE](https://github.com/sandsmark/freeaoe)、[OpenAoK](https://github.com/Zaydme/openaok) | 社区引擎项目。前两者需要外部游戏数据，后者以 1999 年经典版为目标 | 可以研究架构。未见可签收 DE 全历史版本重演的证据 |
| [CaptureAge 说明](https://captureage.com/cade/docs/cade-latest/caderecs)、[官方合作](https://www.ageofempires.com/news/captureage-now-avialable-122020/) | 自有记录可在不启动游戏进程时回看，仍需要已安装的游戏素材。已公开合作关系 | 如需官方能力，优先询证有无获准的只读状态服务及其构建覆盖、导出、部署和分发条款。未取得接口或授权，也未对外联系 |

上线前逐项核对访问、存储、服务器批处理、对外展示和离线导出的许可。按[Steam 订户协议](https://store.steampowered.com/subscriber_agreement/)和[微软服务协议](https://www.microsoft.com/en-us/servicesagreement)的一般个人使用条款，不能仅凭已购游戏认定可以为公众托管。单独协议和适用法律需另核。

## OpenAoK 为什么能显示经典版

[作者说明](https://github.com/Zaydme/openaok)和[支持范围](https://zaydme.github.io/openaok/guide/game-files)将其限定在 1999 年《帝王世纪》原版。作者另写 C++20 引擎，使用 SDL 2 和 EnTT，游戏数据和音画由玩家自己的原版光盘提供。仓库的代码许可不覆盖这些外部资源。项目明确排除《征服者》、HD 和《决定版》。

按[引擎文档](https://zaydme.github.io/openaok/engine/)及[移动说明](https://zaydme.github.io/openaok/engine/pathfinding)，模拟层负责运动、阻挡和任务，显示层读取位置并在相邻更新间平滑绘制。[录像定义](https://github.com/Zaydme/openaok/blob/3dc1c63ed82e382354f951720b1e800c0f575f91/src/save/Recording.h)与[确定性说明](https://zaydme.github.io/openaok/engine/determinism)表明其自有录像记录对局设置、各步命令和周期性状态摘要。回放时重新计算并检测偏离。可重复计算自身对局，只能证明自身的一致性。学院需另与同局的独立状态、动作和画面对照，不能将其视为 DE 运行时。本次只审阅了文档和源码，未实际运行。

## AoE2 Replays 的图形从哪里来

作者在[素材来源表](https://github.com/sk8erlucas/aoe2-replays/blob/main/apps/web/public/images/CREDITS.md)区分了本地安装的《决定版》游戏图形和六首游戏音乐、游戏官网发布的首页宣传画，以及自绘站标。[项目说明](https://github.com/sk8erlucas/aoe2-replays)明确排除游戏美术的 MIT 授权，也说明单位路径、采集和交战结果含估算。作者援引 [Xbox 内容规则](https://www.xbox.com/en-US/developers/rules)，无法由此确认取得素材与再分发的具体授权。学院沿用原创媒体路线，独立核验[单位走位与步态](../BROWSER.md#motion)。

## 下一次实测的先后

优先为 188329 找同构建的授权状态和独立参照，单独评估 158041 的公开研究候选。两组都按[同局盲测方案](replay.md)执行。缺配套数据、缺参考或不支持时标记明确缺口，禁止替换成相近构建。仅有普通指令时保留命令时间线。以获得同局证据的构建数量汇报进度，单列未验证和不兼容。
