# R32 新默认（R31 第二波）18 帧画面证据实测（A1 世界 / A6 HUD）

- 对象：当前 `playback/game-ui/public` 默认，app.js `37ddf06e78a55bcd4127ffabf5686ea6a97292ab509c2bf3ab574fbd498207ff`（338,756 B）、app.css `b8bd6c995be2a8c6b287b0fa74cb47b3efd59b5962606f5d360569c84baab5be`、index.html `e7cfd1106bca0f61535f138e05e7d7c803c71d6d874d8ee3c1c5516ca7c959f9`、ui-fonts.js `10f6f4ed…`。
- 归因：执行者是 w5-r25-promotion-gate（子智能体）。写入范围仅本目录 `playback/game-ui/work/r32/world-hud/`；未改 public、未提交 git。运行前后 public 三件文件哈希一致。
- 方法：沿用 R28 的 18 帧采集与评分（`work/w1-r28-postproc-gate/scripts/r25_capture.mjs` + `r25_score.py`，评分内核为 `verification/pixel-baseline/measure_ssim.py`）。参考帧 = `engine-spec/camera/reference-cameras.json` 前 18 条（hd-01…hd-08 为播放态、hd-09…hd-18 为暂停态）。旧默认 = `work/w3-r28-hud-clean/candidate`（app.js `e7daf94b…`，app.css `6dc9c0b9…`，index.html `48f535b6…`）。新默认 = public 四个文件的冻结拷贝 `snapshot-new/`。
- 采集：单个 headless Chrome 严格顺序执行，先跑完旧默认 18 帧并关闭，再启动新默认 18 帧；服务为私有临时 `server.mjs --port 0` 加 loopback gzip 静态代理（只读服务快照字节）。播放态 8 帧走真实鼠标点击 `#btn-play`，点击前以 rAF 队列冻结时钟，暂停态 10 帧走 `seekFrame`；每帧 `setManualCamera(u,v,s)` 后等待 1 s 再截图。采集脚本改动仅：快照路径、变体名 old/new、单 Chrome 顺序循环、增加三条后台节流关闭参数（与 R31 gate 一致）。
- 结果文件：`results/r32-capture.json`（36 帧记录、哈希、网络/异常）、`results/r32-score.json`（全量 ROI/诊断/插槽/逐帧）、`results/r32-summary.json`（摘要）。截图 `shots/base/`（旧默认）、`shots/cand/`（新默认）、`shots/r28c6-prior/`（旧 e7daf94b 历史截图备份）、`shots/crops/`（对比裁图）。日志 `logs/`。脚本 `scripts/r25_capture.mjs`（已改）、`scripts/r32_score.py`、`scripts/transport.mjs`、`scripts/specs18.json`。

## 1. 结论

新默认在 18 帧上与参考帧的绝对 SSIM 仍远低于验收线，且相对 R28-C6 旧默认整体下降，其中小地图与底部栏两项肉眼可见地退化。A1（世界整屏 ≥0.98）、A6（HUD 关键区 ≥0.95）均为 0/18 帧通过，维持 FAIL、0 分。

## 2. 分数（luma SSIM，均值；旧默认 → 新默认，Δ）

| 指标 | 旧默认 e7daf94b | 新默认 37ddf06e | Δ | 阈值 | 新默认达标帧 |
|---|---:|---:|---:|---:|---:|
| world_roi（A1 用） | 0.55890 | 0.53380 | −0.02510 | ≥.98 | 0/18 |
| full（整屏） | 0.55063 | 0.51085 | −0.03978 | ≥.98 | 0/18 |
| hud_union（A6 用） | 0.48372 | 0.40524 | −0.07849 | ≥.95 | 0/18 |

- 新默认区间：world 0.42698–0.58531；full 0.42815–0.57329；hud 0.36999–0.41890。
- RGB SSIM：world 0.57297→0.54804；full 0.56014→0.52043；hud 0.48609→0.40760。
- MAE luma：world 25.344→24.823（略降）；full 29.870→31.065；hud 36.474→42.958。
- 逐帧方向：full 与 hud 18/18 帧下降；world 16/18 帧下降，仅 hd-04（.5224→.5249）、hd-05（.5386→.5400）两帧微升。逐帧数值见 `results/r32-summary.json` 的 `perFrame`。

### ROI 分解（Δ luma）

| ROI | 旧 | 新 | Δ |
|---|---:|---:|---:|
| minimap | 0.52525 | 0.18518 | −0.34007 |
| bottom_bar | 0.52705 | 0.13876 | −0.38829 |
| topbar | 0.70242 | 0.57803 | −0.12439 |
| top_age_time | — | — | −0.26052 |
| top_resources | — | — | −0.00189 |
| top_buttons | — | — | −0.00144 |
| bottomleft_controls | 0.60432 | 0.62098 | +0.01666 |
| bottomcenter_panel | 0.64989 | 0.64748 | −0.00242 |
| topleft_log | 0.33599 | 0.33259 | −0.00340 |
| topleft_idleicons | 0.34981 | 0.35163 | +0.00182 |
| playerlist_right | 0.10961 | 0.11696 | +0.00735 |

### 分组

- playing（hd-01…08）：hud .49296→.40996（−.08301）；full .50118→.46575；world .52357→.51167（−.01190）；bottom_bar .49171→.12997；bottomleft_controls +.01371；slot_x98_pause_icon .11976→.44534（+.32558）；slot_x60_play_icon −.01647。
- paused（hd-09…18）：hud .47633→.40146（−.07487）；full .59019→.54694；world .58716→.55150（−.03566）；bottom_bar .55533→.14580；bottomleft_controls +.01902；slot_x98_pause_icon +.32564；slot_x60_play_icon .16657→.43456（+.26799）。

## 3. 可见差异（与 R28-C6 旧默认逐区对照）

1. **小地图**：旧默认是菱形裁切、深色底、带地图纹理与聚集色块的小地图；新默认变成一块平铺的半透明橄榄色矩形，彩色点散布其上，无菱形边框、无地图底图，只保留四个角按钮与右下聚焦框。`MINIMAP_MODE` 在旧默认默认 native（`minimap` 参数非 legacy 即 native），新默认改为默认 legacy（`?minimap=native` 仍可开）。此项直接造成 minimap −0.340。
2. **底部装饰条**：旧默认在 x≈900–1500、y≈1034–1080 有一条深色木质底栏；新默认整段消失，透出下方世界地形（`HUDFIX` 默认由 on 改为 `_hq===null → off`，`?hudfix=bottom|all` 可恢复）。bottom_bar −0.388，是 18 帧下降的最大单一来源。
3. **顶部年代与时间区**：资源数字、图标、按钮面、城堡时代文字肉眼几乎一致；但 x≈839–1588 区间背景装饰条不再出现（同 HUDFIX.top 默认关闭），且 top_age_time −0.261 说明年代/时段区域文字或底色像素有变化（放大对比见 `shots/crops/topage-2x-old-new.png`，时间文字字重/位置略有变化；未进一步归因）。topbar 合计 −0.124。
4. **播放控制面**：R30-HUD 的 HUD-F-09-05 改动生效——旧默认 slot x98 是镜像的 PlayChapter（暂停态该槽 icon 与参考差很多，.12），新默认用 RecordedGamePlayChapter 原生面；新默认另有 `ButtonSwitchStatView`（40×40，x207.5,y929）从隐藏变为显示（bottomleft_controls +0.017）。slot x60 播放态 icon 与旧默认相近（−.016），暂停态 +.268。
5. **世界区（world_roi）**：无缺图/缺 sprite；树、建筑、地形都在。差异是整体亮度/对比微调（新默认 world 平均 RGB 145.49/107.29/64.66 → 147.92/109.61/65.98，偏亮偏黄），且 R31-TER-FIX 的共享顶点高程使地形起伏与旧默认（逐格抬升）略有不同；旧-新灰度相关系数 0.868，旧-参考 0.823，新-参考 0.767——新默认在统计上离参考更远（参考 B 通道均值 54.57，偏暖更深）。world −0.0251。
6. **顶栏资源区**：top_resources −0.0019、top_buttons −0.0014，基本一致；topleft_log、idleicons 基本持平。

## 4. 异常检查

- **网络/异常**：旧默认 914 次请求、新默认 559 次请求；两者 httpErrors 0、loadingFailed 0、Runtime.exceptionThrown 0、consoleErrors 0、logEntries(error) 0。无 404。字体 6/6 页解码成功（old、new 同）。
- **状态**：36 帧状态核验通过——新默认每帧 `frame == dataFrame == 参考帧`、hd-01…08 `playing=true`、hd-09…18 `playing=false`、rows > 0。
- **黑块**：以 max(R,G,B)≤8 取黑像素并做 8 连通域最大块：hd-01 13,247→297、hd-05 11,203→297（R31-TER-FIX 后播放态黑块明显减少）；hd-09 370,494→356,476、hd-13 370,678→356,763、hd-18 180,244→194,360（暂停态大块黑是地图外黑底，参考帧同样有，非新增黑块）。world ROI 内黑像素数新默认不高于旧默认。未发现新的黑块、错位遮挡或缺失素材。
- **错位**：无可见错位；顶部与底部条消失属开关默认值变化（R30-DEFAULT HUD-S12/HUD-F-11-01），不是渲染失败。
- 运行期间 public 哈希前后一致；采集结束时 Chrome、私有服务、静态代理均关闭；未触碰 54420 live 服务。

## 5. 未确认 / 后续

- `top_age_time` −0.261 的具体像素来源（文字或底纹）未逐像素定位，建议对照 `shots/crops/topage-2x-old-new.png` 与参考帧。
- 新默认与参考帧的色偏（B 通道比参考高约 11）属世界渲染色彩链问题，不在本次任务范围。
- 若需把 minimap 的 −0.340 与 bottom_bar 的 −0.388 拉回，属 R30-DEFAULT 决策复核，不在本任务改动范围；本报告只给证据基线。
- 旧的 c3 行为探针另有 2 条 `/mainmenu/*` 默认启动请求与 6 条小地图检查失败，本任务只做画面证据，未涉及。
