# Windows 只读盘点（2026-12-20，SSH aoe-win）

> 依据用户 m00549 的授权：「如果有需要的数据，你可以 SSH 到 Windows 上面去要。唯一的要求就是不要开游戏和 capture。」
> 本次仅通过 `ssh aoe-win` 做目录列举 / 大小统计 / 读取配置文件；**没有启动 AoE2DE、gocade 或 Capture Age，也没有运行任何 Windows 工具**。`tasklist | findstr /i "AoE2DE CaptureAge gocade AoE2"` 无匹配（盘点时两者均未运行）。
> SSH 配置与路径见 `handoff/MAC-TO-WINDOWS-SSH.md`。以下数字均为当场读取的清单结果，不是推测。

> **补充核对**：Mac 本机也已有同一份完整 AoE2DE 安装（`~/Library/Application Support/Steam/steamapps/common/AoE2DE/AgeOfEmpires2Data`，21 GB；含 `.sld`、粒子 JSON/图集、`terrain/textures/2x` DDS、`shaders/d3d11`、`.smp` 等）。下列 Windows 游戏目录清单用于确认两端一致，不代表这些静态素材只能从 Windows 取。Windows 独有的是 Capture Age 1.27.1 安装及其 fx/worker（以及该机器上的用户配置）。

## 1. 可只读访问的游戏安装

`E:\Steam\steamapps\common\AoE2DE`（Steam 813780），共 30 个顶层条目：`BattleServer` `certificates` `Docs` `modes` `resources` `Schema` `SoftwareLicenses` `Support` `Tools_Builds` `webclient` `widgetui` `wwise`，以及 `AoE2DE.dat`（4,054,364 B）、`AoE2DE_s.exe`（72,176,952 B）、`steam_api64.dll`、`WebClient.exe` 等。这是纯静态文件，读取它不需要启动游戏。

| 目录 | 规模 | 与本项目的直接关系 |
|---|---:|---|
| `resources/_common` | 12,739 文件 / 10,832.4 MB | 下面细分；主要是美术、声音与游戏定义 |
| `resources/en` | 120 文件 / 578.6 MB | 英文文本，字段名的对照 |
| `resources/zh` | 121 文件 / 586.6 MB | 中文文本与语音，HUD 文案/本地化证据 |
| `widgetui` | 7,532 文件 / 3,383.9 MB | UI 布局、样式、贴图（HUD/统计/研究/终局等） |
| `wwise` | 29 文件 / 2,672.1 MB | Wwise SoundBank 与流式 WEM（音乐/音效/语音） |
| `Tools_Builds` | 28 文件 / 18.2 MB | 含 `AdvancedGenieEditor3.exe`、`ArtDesk.exe`、`texconv.exe` 等工具 |

`resources/_common` 的分项（文件数 / MB）：`drs` 8,567 / 8,762.9（`gamedata_x2` 360 / 26.8、`graphics` 7,797 / 8,685.5、`interface` 304 / 39.0、`small-trees` 104 / 11.6）；`wpfg` 2,960 / 1,152.9；`particles` 451 / 297.6；`fonts` 51 / 302.0；`terrain` 158 / 225.1；`campaign` 145 / 37.4；`dat` 104 / 20.1；`ai` 55 / 5.1；`performance` 3 / 2.8；`cursors` 60 / 0.4；`palettes` 80 / 0.4；`shaders` 89 / 0.2；其余零星。

细看可提取的静态定义：

- `resources/_common/particles`：**451 个文件、183 个顶层 `.json`**（另有子目录等），示例 `blood_animal_large_slow.json`、`blood_cavalry.json`、`building_levelup_front.json`、`building_researching_glow_2x2.json`、`building_research_complete_2x2.json`。说明**粒子定义与贴图是静态存在的**；缺的是某帧在某坐标/某物件上发射了什么（运行态）。
- `resources/_common/dat`：104 文件 / 20.1 MB：21 个 `.json`、10 个 `.dat`、7 个 `.pal`、2 个 `.txt` 等。示例 `civilizations.json` 58,763 B、`dropsites.json` 31,606 B、`chronicles_selection_group_def.json` 24,210 B、`blendomatic_x1.dat` 741,518 B、`AIConsts.json`、`airesourcetypes.json`、`buttons.json`。
- `resources/_common/shaders`：89 个文件，含 `d3d11` 子目录（着色器源码只有约 0.2 MB）。
- `resources/_common/terrain`：158 文件 / 225.1 MB，子目录 `blends`、`colorcorrection_json`、`masks`、`textures`、`water`、`water_json`。
- `resources/_common/fonts`：18 个 `.ttf`、14 个 `.dds`、13 个 `.png`、3 个 `.box`、2 个 `.txt`、1 个 `.fnt`；含 `combined.box` / `combined.txt` / `combined_0000.DDS` 等组合字形图集。
- `resources/_common/drs/graphics`：7,797 文件 / 8,685.5 MB，是游戏原始 SLP/调色板图形库（需要格式解析，但不需要运行游戏）。
- `widgetui`：顶层 136 项 = 134 个 `.json` + `templates/`（1 文件）+ `textures/`（7,397 文件 / 3,369 MB）。可见 `materials.json` 2,494,306 B、`palette.json`、`icons.json`、`commandpanel.json` 309,785 B、`dialogendgame.json`、`scorepanel.json`、`resourcepanel.json`、`researchpanel/command panel` 等游戏内界面布局，也有大量主菜单界面（与回放复刻无关的可以忽略）。
- `resources/_common/wpfg`：2,960 文件 / 1,152.9 MB；子目录 `WPFUI` 629 / 433.3、`resources` 2,166 / 680.1、`fonts` 13 / 37.4，其余 dialog/screen/tab/panel 与顶层 XAML。
- `wwise`：9 个顶层 `.pck` 共 2,672.1 MB：`Base.1.pck` 733,879,405 B、`Base.pck` 292,260,719 B、`DLC1.pck` 86,967,703 B、`DLC2.pck` 95,434,077 B、`DLC3.pck` 75,999,464 B、`DLC4.pck` 79,229,841 B、`DLC7.pck` 92,243,811 B、`DLCParis.pck` 77,000,578 B、`Pompeii.pck` 230,777,676 B；另有 `en/`、`zh/` 子目录。

## 2. 可只读访问的 Capture Age 安装（仅列文件，未启动）

`C:\Users\YJM1024\AppData\Local\Programs\CaptureAge`，`CaptureAge.exe` 247,112,992 B，文件版本 **1.27.1**。Electron 资源：`resources/app` 594 文件 / 42.1 MB（含 `fx/` 6 文件），另有 `resources.pak` 12,436,085 B、`icudtl.dat`、chromium 二进制等。用户数据 `%APPDATA%\CaptureAge` 存在（含 `customImages`、多种 Cache 等）。

这类静态包可用于「不运行程序地读它的渲染逻辑/公式」；但**不保证** CA 内部的 JS 是明文可读，也不等于可以调用其功能。本轮没有解包或运行它。

## 3. 用户游戏配置 / 模组状态

- 配置根：`C:\Users\YJM1024\Games\Age of Empires 2 DE\76561198866294449`
- `mods\mod-status.json`（3,271 B，读取成功）：**16 个 Mods，全部 `Enabled:false`**，0 个 Unsub。标题：845_Localization Fix and Enhanced Data Tooltip、Small Trees、Advanced Idle Pointer、Age of Mandala - Town Center/Castle/Tower Range Mod、KJ - 1000 population、Legacy ES Maps、[TheLastChieftains] Main Menu、256x Tech Mod - Trinh、3x Tech Mod、6x Tech Mod、9x Tech Mod、[TheVikingSagas] Main Menu、[TheVikingSagas] Main Menu Music、[ThreeKingdoms] Main Menu。
- 这与 `playback/reference/README.md:15` 记录的采集日志 `enabledmods=0 disabledmods=16` 一致；README 同时说用户「平时 8 enabled/8 disabled」是采集时的偏离。**当前 Windows 配置也是 0/16**（可能采集时被关掉后一直如此）。若目标是「用户平时画面」而不是「采集参考画面」，要先定模组口径（Small Trees / Idle Pointer / Mandala 会改变画面）。
- `profile\AdditionalOptions.aop` 2121 B、`profile\Player.nfp` 2140 B、中文名 `.hkp` 1181 B：均为二进制/非明文（本次只读取过字节签名，没有解析其内容）；`savegame` 内有短回放及更早回放。原文配置未修改。

## 4. 工作区对照

`E:\dsh_home\workspaces\aoe` 是 Mac 工作区的早期快照，目录结构与 Mac 对应（analysis/analysis2/analysis3、capture-baseline 538.3 MB、capture-go 3,660.2 MB、capture-short 339.4 MB、replay 57.3 MB、replay2 7.8 MB、research 55.7 MB、rpc-analysis 531.4 MB、client 46 MB、replay-format 1,037.8 MB、verification 1,508.4 MB、playback 12,554.1 MB、tooling 含缓存 1,805 MB 等）。Mac 的 `playback` 因本轮续作已增长到约 13 GB，新增内容在 Mac；没有发现 Windows 侧另有更新的成果目录。Windows 的 `.tmp` / `.pylib` 等缓存未复制到 Mac，也不应作为交付依赖。

## 5. 这对 1:1 意味着什么（一句话）

不启动游戏与 Capture Age 时，**大量静态定义与素材已经可达**：游戏 UI 布局/样式、粒子 JSON、着色器、字体、Wwise PCK、CA 1.27.1 静态包、原始回放与全部既有捕获。真正缺的是「运行时发生了什么、何时发生、引擎实际选了哪条分支/素材、屏幕最终长什么样」的证据——这些不是再读一遍文件能补的。逐子系统的缺口与验收见 `handoff/ONE-TO-ONE-DATA-GAP-MAP.md`。
