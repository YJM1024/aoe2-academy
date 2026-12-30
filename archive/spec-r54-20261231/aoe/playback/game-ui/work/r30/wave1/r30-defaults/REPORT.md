# R30 默认行为清理（DEFAULTS）报告

> 2026-12-26 21:24（CST）· 轨道 `r30-defaults`（父 `lead`，树 `tree-6ea798a7a5b603dd`）· 第二波第一轮 P0 第 6 项。
> 改动只落在 `playback/game-ui/work/r30/wave1/r30-defaults/snap/app.js`；`playback/game-ui/public/` 未改；未启动 Chrome/GPU，未运行重测试；未删除任何工作区文件，未提交 git。

## 1. 结论

对初版《默认行为定级清单》（`work/p1-spec/p1-arch/DEFAULT-BEHAVIOR-INVENTORY.md`，39 个 URL 参数 + 7 个常量）逐项核对了当前默认路径。结论是：清单里绝大多数「默认开且只有拟合依据」的项目已在 R28-C6 等前几轮关闭，本轮只需再关闭 **六处**仍默认开启的无依据或近似实现——世界对齐地形贴图、顶底装饰条与分数位平移、新版小地图、小地图迷雾、精简页的玩家色/阴影层、基础页的玩家色/阴影层。全部改为默认关闭、仅保留显式试验开关，并在原处加 `R30-DEFAULT` 注释与规范编号。其余有引擎依据、纯性能调度或只影响开发的默认（精简主页的无损重排、页面调度、播放显示插值、资产预算）保持开启；属于镜头、缩放、皮肤、血条、时钟的项留给对应轨道。

## 2. 本轮改动（6 处，均在 snap/app.js）

| 参数/常量 | 原默认 | 新默认 | 试验开关 | 规范依据 | 位置 |
|---|---|---|---|---|---|
| `terrain`（TERRAIN_UV_MODE） | 未给参数即开：世界对齐 UV（内含相位 4.5/0.5 与 mip1 层级） | 关：旧的逐格缩略图 | `?terrain=world` | p1-terrain SPEC-FINAL U2（相位与 mip 无程序字面依据，不得进正式版）；R2 主公式已证 | app.js:13-14 |
| `hudfix`（HUDFIX） | 未给参数即 all：顶/底装饰条 + 分数榜左移 2px | 关（全 false） | `?hudfix=all｜bottom｜top｜score` | p1-hud HUD-F-11-01（顶底栏是否采用未决）；W3-R28-UI-EVIDENCE §4-1/§4-5/§6-2（拉伸与平移是拟合） | app.js:29-38 |
| `minimap`（MINIMAP_MODE） | 开：新版菱形小地图 | 关：旧整块渲染 | `?minimap=native` | p1-fog SPEC §3.6 U-9；p1-controls CTL-13 只有 Capture Age 依据；现实现用拟合孔洞多边形、参考图取样色板、拟合聚焦框偏移 | app.js:288-295 |
| `mmfog`（MM_FOG） | 开：team1 已探索并集遮罩 | 关 | `?mmfog=on` | p1-fog SPEC §3.6/U-9（小地图迷雾的绘制与可见度读取未定位） | app.js:305-311 |
| `lite-layers`（ST.liteLayers） | 开：lite 页的玩家色 mask + 1/4 阴影层 | 关 | `?lite-layers=1` | p1-sprites SPEC-FINAL（玩家色线性叠加、离线黑 alpha 1/4 阴影与引擎结构不等价；常量与状态补齐前不得进入正式版） | app.js:3009-3011 |
| `layers`（ST.layers.player/shadow）及 ST 字面量 | player、shadow 均为 true | 均为 false（损伤层本就 false） | `?layers=player｜shadow｜player,shadow` | 同上 SP-17/18/19/31 | app.js:411-413、3016-3022 |

`?lite-layers=0`、`?layers=none`、`?minimap=legacy`、`?terrain=legacy`、`?hudfix=off` 等旧关闭写法在新默认下与不传参等价（无副作用）。`?hudfix=1/on/all`、`?minimap=native`、`?mmfog=on`、`?terrain=world`、`?lite-layers=1`、`?layers=player,shadow` 是唯一打开试验路径的方式。

### 保持开启（有依据或纯性能/开发）

- `lite` 开（精简主页是无损重排：assetpack-lite README:35 逐字节复制的裁剪，无重采样；仅其玩家色/阴影层是近似，已随上面两项关闭）。
- `sched` 开（只影响页面装载顺序，不改内容）、`interp` 开（ST-06/25：暂停精确帧、播放可插值；时间轨负责）、三项资产预算保持 48/60/240。
- `terrain` 的旧缩略图路径只加载非 mip1 的原始地形贴图（`/data/terrain/<pict>.png` 均存在）。

### 核查确认「本来就是关」的 14 项

`tint`、`grade`、`hudnext`、`r19`、`oldsb`、`statfit`、`fog`（fit/live 均需显式参数）、`rtfit`、`selcard`、`flm`/`flmphase`、`music`、`decay-lite`、`markers`、`mainmenu` 全部默认关（源码核对：`TINT_MODE = TINT_PRESETS[TINT_Q] ? … : null`；`FOG_LIVE = FOG_Q === 'live'`；`FOG_MODE = FOG_PRESETS[FOG_Q] ? … : null`；`HUDNEXT` 只在 `minimap/all/on/1` 开；`R19` 只在显式值开；`OLDSB/STATFIT/RTFIT/SELCARD` 均 `=== '1'`；`music/flm/hp/markers/decay-lite` 均白名单显式值；`MM_ENABLED` 仅 `mainmenu=1`）。其中 `tint` 与 `mainmenu` 头部注释仍写「默认开」，属过期注释，代码为准，本轮未改注释以免与其他轨冲突；`hp` 保持 opt-in，由 `r30-hp` 轨按 OV 规则重接。

### 留给其它轨道的项（本轮不改）

镜头（`cam`/`zoom`/DEFAULT_CAM 与 ST.cameraEnabled：`r30-camera`，P0 3–5）、`skin`（`r30-hud`，hud_style 选择未定位）、`hp`/`sel`（`r30-hp`）、`interp`（`r30-time` 复核）、`fogp` 策略（雾轨；其消费方 FOG_LIVE 已默认关，当前无效果）、`stats`/`mainmenu`（菜单轨）。`ST.cameraEnabled` 字面量虽是 true，但 boot() 第 2931 行在无 `?cam=` 与无 `refcam` 时赋 false，故实际默认一致为关；真正的默认改为录像 VIEWLOCK 属 `r30-camera`。

## 3. 验证

- `node --check snap/app.js` 通过。
- `tools/check_defaults.cjs`（新增，纯静态）逐项求值六处表达式与 HUDFIX IIFE：默认 URL 全部为关；显式试验 URL 为开；旧关闭写法的语义保持不变；ST 字面量断言通过。6/6 PASS。
- `diff -u snap/app.js.before snap/app.js` 复核改动仅涉及上述六处及注释（`app.js.before` 为改动前的 pristine 副本）。
- 未做浏览器/GPU 实测：按任务约束不启动 Chrome；因此默认路径的实际像素效果（旧缩略图地形、旧整块小地图、无装饰条/无玩家色无阴影的精灵）由后续 `r30-gate` 统一回归验证。

## 4. 风险与后续

1. 默认关闭玩家色与阴影后，世界精灵将只有主体贴图（base 与 lite main 页），实拍对照中「有玩家色/投影」的差距会扩大——这是规范要求的取舍：近似式不得进默认/正式版，待常量与状态取证后按 SP-17..31 接入。
2. `lite` 默认仍开（297 个超大精灵由无损小页覆盖）；若 gate 需要回退可用 `?lite=0`。
3. 小地图默认回到 R24 前的整块渲染后，`r30-controls` 若在同一文件实现了小地图点击命中，应以 `MINIMAP_MODE` 判断新旧两套几何，勿假设新版必开。
4. 机器可读处置清单见 `DISPOSITION.json`（46 条，含 39 参数 + 7 常量）。

## 5. 校验记录

- 改动前 snap/app.js sha256 = `e7daf94b96599ceb69a05818d6578c7b2db6109090075c06da39d80da24236f0`（与 r30/base 一致；保留副本 `snap/app.js.before`）。
- 改动后 snap/app.js sha256 见下方 `sha256sum` 输出或 gate 日志；`app.css`、`index.html`、`audio-engine.js`、`ui-fonts.js`、`mainmenu/` 字节未动。
8c6be0e359762cbc875e283ab214dfa4ed0ddeb94fddb5961020f1081ee6a2e1
