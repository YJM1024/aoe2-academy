# R33-HUD 工作报告

任务：对局界面常驻元素（顶栏、底栏、计时文字、分数榜/记录表、小地图）的剩余差距。只写 `playback/game-ui/work/r33/hud/`。

## 结论

本轮有三项有依据的改动，全部留在 `snap/`：

1. 顶栏装饰底条恢复为原版材质与真实几何（默认开启）。
2. 底栏装饰底条恢复为原版材质与真实几何（默认开启）。
3. 顶部计时文字补回速度后缀（与 18 帧参考全部一致）。

小地图、分数榜、记录表、玩家列表本轮没有引擎依据，保持不变并写明依据缺口。

18 帧对照（同一无头 Chrome、同一环境、基线=现行 public，候选=snap）：

| 区域（亮度 SSIM） | 基线 | 候选 |
|---|---|---|
| hud_union | 0.40524 | 0.44963 |
| topbar | 0.57803 | 0.75131 |
| bottom_bar | 0.13876 | 0.54225 |
| top_age_time | 0.44240 | 0.80608 |
| top_clock（诊断区） | 0.38507 | 0.76524 |
| top_age_zone（诊断区） | 0.39542 | 0.84879 |
| minimap | 0.18518 | 0.18638 |
| world_roi | 0.53380 | 0.53380 |
| full | 0.51085 | 0.52397 |

world_roi 逐帧变化为 0（改动只落在 HUD 区域）。18 帧状态审计全部符合预期（hd-01..08 播放态、hd-09..18 暂停态，帧号一致）。仍远低于 0.95 的验收线，差距主要在文字/MSDF 笔形、未绘制的资源面板与底栏控件、小地图等。

## 规则 → 实现

### 1. 顶栏 / 底栏装饰条（HUD-F-11-01，BlankTopPanel / BlankBottomPanel）

依据（`work/p1-spec/p1-hud/data/widgetui-blanktoppanel.json`、`widgetui-blankbottompanel.json`）：

- `BlankTopPanel`：ViewPort TopCentre (1920,0,3840,52)；子控件 `BlankTop` Image (1920,0,3840,52) noclip TopCentre；材质 `CivAsiaTopbar`；Wrap width 1920。
- `BlankBottomPanel`：ViewPort BottomCentre (1920,2160,3840,73)；子控件 `BlankBottom` Image (1920,0,3840,73) noclip TopCentre，ViewPort (0,73,3840,73) BottomLeft；材质 `CivAsiaBottombar`；Wrap width 360。

按设计分辨率 2 倍（3840 宽设计 → 1920 屏幕）换算：

- 顶条：1920×26（52/2）。材质 `CivAfriTopbar.png`（1920×54）半缩到 960×26，最近邻，再水平平铺 2 次铺满 1920。
- 底条：1920×37（73/2=36.5，向上取整 37，锚定屏幕底部 y1043..1079）。材质 `CivAfriBottombar.png`（1920×73）半缩到 960×37，最近邻，水平平铺 2 次。

验证依据：参考帧 09 顶部木纹横向自相关周期 180px（= 材质原生周期 360px 的 1/2），两个材质均为 1920 宽双层底板；960×26 NEAREST 平铺在参考顶条 y0..25 的干净波段（x1050..1480）平均误差 4.0（整幅拉伸为 10.3，旧默认整幅为 16.4）；960×37 NEAREST 平铺在参考底条 y1043..1079 平均误差 9–10.4（整幅 73 高为 50，36 高错位为 12.3）。参考底条 y1043 为暗行、y1044 为亮行，与材质第 0/1 行在 960×37 半缩后的像素一一对应。

实现（`snap/app.css`、`snap/index.html`、`snap/app.js`）：

- `index.html` 中 `#hudfix-top/#hudfix-bottom` 由 `<img hidden>` 改为 `<div class="ui hudfix-bar">`。
- CSS：`background-image` 用 `/ui-afri/CivAfriTopbar.png`、`/ui-afri/CivAfriBottombar.png`，`background-repeat: repeat-x`，`background-size: 960px 26px` / `960px 37px`，`image-rendering: pixelated`，位置 `top:0` / `top:1043px`，宽 1920。
- `app.js` HUDFIX：无查询参数时默认 `{on:true, bottom:true, top:true, score:false}`；`?hudfix=0` 仍可回退关闭全部；`?hudfix=all|top|bottom` 仍生效；分数位平移保持关闭（无引擎依据，原 R30 判断不变）。

### 2. 计时文字速度后缀（HUD-F-03-03）

依据：

- `worldtimerpanel.json`：`WorldTimerLabel` TopLeft(0,12) 1000×40 → (850,6) 500×20，FontIndex 3 / 40 → 20px 白，TopLeft（已在原实现中）。
- 18 帧参考全部显示 `HH:MM:SS (快 - 2.0) (极限)`（`tmp/crops/ref_clocks_all.png`）；参考 09 帧计时墨迹 x851..1019（169px），仅 `00:06:06` 为 60px。
- 现行数据 `data/hud-extra.json`：`gameSpeed:2`、`turboEnabled:true`。原代码中已有 `clockSpeedSuffix()`（`if (e.gameSpeed === 2) s += ' (快 - 2.0)'; if (e.turboEnabled) s += ' (极限)';`），但默认绘制路径未调用它。R30 判为「未解」而删去；本轮以 18 帧参考为直接观察依据恢复调用。

实现：`snap/app.js` `drawHudText()` 中 `drawText(ctx, fmtHMS(...) + clockSpeedSuffix(), 850, 22, 20, '#ffffff', {})`。

效果：top_clock 0.385→0.765，top_age_time 0.442→0.806。

### 3. 未改动项与依据缺口

- 小地图：`p1-fog` §3.6 U-9「小地图迷雾未解」，`p1-controls` CTL-13 只有 Capture Age 参考，不是原版依据；菱形投影、孔洞多边形、调色板、聚焦框偏移均为取样拟合。原 R30 默认关回旧整块渲染，本轮不改（`?minimap=native` 试验开关仍在）。需从原版游戏程序/着色器反编译或资源定义中取得小地图绘制规则后再实现。minimap 区维持 0.185→0.186。
- 分数榜 / 记录表 / 玩家列表：playerlist_right 0.117、bottomcenter_panel 0.647、topleft_log 0.333。R30 已关闭分数位平移（拟合），文字字形差异属 MSDF 字体层，非本轮 HUD 常驻底板问题；无新引擎依据，不改。
- 顶部时代进度条：参考帧 09 红色填充条（Age 升级进度）在候选画面中仍为空白；ageUp 起止时间只有 P1 为 `shots-pixel-fit` 拟合值，非引擎事实，保持不绘制。

## 交付物

- `snap/`：候选快照（public 全量复制后改，仅 app.js / app.css / index.html 三处变化）。`backup_public_app.js/app.css/index.html` 为与 public 同哈希的改前备份。
- `diff/app.js.diff`、`diff/app.css.diff`、`diff/index.html.diff`：相对 public 的统一 diff。
- `sha256.txt`：public 三件、snap 三件及 diffs 的 sha256。
- `results/r33-capture.json`（候选 vs 基线完整采集记录，含 network 计数 0 失败）、`results/r33-score.json`（18 帧 ROI 指标）、`results/r33-score-r1.json`（未加后缀前的第一轮）。
- `shots/base/`（= old 基线）、`shots/cand/`（= new 候选）、`shots/old/`、`shots/new/`（原始采集）、`shots/new-r1/`、`results/r33-capture-r1.json`（第一轮留档）。
- `tmp/crops/`：对照图（`top3_ref_base_cand.png`、`bot3_ref_base_cand.png`、`clock2_ref_cand.png`、`ref_clocks_all.png`、`ref_vs_afri_bottom_2x.png` 等）。
- `scripts/`：r25_capture.mjs、transport.mjs、r32_score.py、specs18.json（r32 工具，修复了 r32_score.py 第 142 行 `else tag` → `else 'base'` 的键错误）。

## 复现

```
cd playback/game-ui/work/r33/hud
ln -sfn ../../r32/world-hud/snapshot-new snapshot-old   # 基线 = 现行 public
ln -sfn snap snapshot-new
node scripts/r25_capture.mjs --variants old,new --out results/r33-capture.json
cp results/r33-capture.json results/r32-capture.json
$PY scripts/r32_score.py --base old --cand new --json results/r33-score.json
```

注意：脚本按 `WORK/shots/<tag>/<tag>-hd-NN.png` 取图；第二轮只重采候选（`--variants new --out results/r33-capture-r2-new.json`）后复制为 `results/r32-capture.json` 再评分。Chrome 用完即退，无残留进程。

## 回退

- 关闭顶/底条：URL 加 `?hudfix=0`（或 `?hudfix=off|legacy|none`）。
- 关闭计时后缀：把 `drawHudText()` 中 `fmtHMS(...) + clockSpeedSuffix()` 改回 `fmtHMS(...)`。
- 整包回退：以 `backup_public_app.js`、`backup_public_app.css`、`backup_public_index.html`（与 public 三件同哈希）覆盖，或直接使用 public。`snap/app.js.orig` 是 public 目录自带的更早文件，不是本轮改前备份；`snap/app.css.orig`、`snap/index.html.orig` 为改前副本。
