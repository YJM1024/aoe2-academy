# R38 逻辑一致性台账：镜头与投影、回放状态与时间、局内操作反馈、引擎结构与一帧渲染链路

> 审计者：r38-logic-audit/la-cam-state（只读静态审计）
> 日期：2026-12-27
> 配套台账：`camera-state-controls-engine.tsv`（91 条规则行 + 表头，7 列）

## 1. 范围与被测版本

- 被测实现：`playback/game-ui/public/app.js`，4,387 行，sha256 `b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd`（前 16 位 `b4812c6d6bc71f0c`，与本轮 SCHEMA 约定的 R37-MERGE2 默认版本一致，审计前后两次 `shasum -a 256` 相同）。
- 对照文件（只读）：`public/app.css`、`public/index.html`、`public/audio-voice.js`、`public/colorlight.js`；数据侧只读核对 `scripts/prepare-data.mjs`、`server.mjs`、`server/scene-reader.mjs`、`playback/derive/internal/formula/formula.go`，未把派生层算在 `app.js` 行号下（台账的 `impl_ref` 一律写 `public/app.js:行号`，数据层事实写在 `evidence` 中）。
- 判定口径：以「当前默认启动、无 URL 开关」为准；`?xxx=1` 才生效写 OPTIN；默认行为与规范相反、或默认启用了规范明确标为拟合/无依据的参数写 CONFLICT。
- 规范版本：
  - 镜头：`work/p1-spec/p1-camera/SPEC.md`（含第二/三/四轮补证，CAM-01..CAM-23，编号连续）。
  - 状态：`work/p1-spec/p1-state/SPEC-FINAL.md`（实际出现 ST-01..14、ST-20..26、ST-30..38、ST-40..42，共 33 条；ST-15..19、ST-27..29、ST-39 在该文件不出现）。
  - 操作反馈：`work/p1-spec/p1-controls/SPEC-FINAL.md`（CTL-01..CTL-14，连续）。
  - 引擎：`work/p1-spec/p1-engine/SPEC.md` 并合 `CONTINUATION.md`、`THIRD.md`（ENG-01..ENG-21，连续）。
- 规范文件路径说明：任务书写的是 `work/p1-spec/...`，实际位于仓库根 `work/p1-spec/...`（不在 `playback/` 下），本次按实际路径读取。
- 限制：未启动浏览器/游戏，未修改 `public/` 下任何文件；「规范本身未解」写 UNPROVEN 并在 gap 注「规范未解」；实现缺失写 ABSENT。

## 2. 各类计数统计

总计 **91** 条（CAM 23 + ST 33 + CTL 14 + ENG 21）。其中与 `rule-inventory.json` 的 85 条基线（CAM 23 + ST 33 + CTL 14 + ENG 15：ENG-01..12、16、17、21）逐条对应；另有 6 条 ENG 补充行（ENG-13、14、15、18、19、20，由 `p1-engine/CONTINUATION.md`、`THIRD.md` 定义并在 `SPEC.md` §7/§8 被引用，不在 rule-inventory 的 engine 列表内），其 note 已标注「补充行」。若按 85 条基线统计，扣除下列 6 条补充行：ALIGNED 5（ENG-14、19 为 ALIGNED；另 ENG-13/15/18/20 分别为 ABSENT×4、UNPROVEN×1）——即 85 条基线为 ALIGNED 34、PARTIAL 16、ABSENT 22、CONFLICT 2、UNPROVEN 8、OPTIN 3（34+16+22+2+8+3=85）；补充 6 条为 ENG-13 ABSENT、ENG-14 ALIGNED、ENG-15 ABSENT、ENG-18 ABSENT、ENG-19 ALIGNED、ENG-20 UNPROVEN。全 91 条计数见下表。

| 状态 | 合计 | CAM | ST | CTL | ENG |
|---|---:|---:|---:|---:|---:|
| ALIGNED | 36 | 7 | 23 | 0 | 6 |
| PARTIAL | 16 | 4 | 4 | 7 | 1 |
| ABSENT | 25 | 7 | 2 | 3 | 13 |
| CONFLICT | 2 | 1 | 0 | 1 | 0 |
| UNPROVEN | 9 | 4 | 3 | 1 | 1 |
| OPTIN | 3 | 0 | 1 | 2 | 0 |

说明：
- ENG 的 13 条 ABSENT 中有 6 条（ENG-01、02、09、11、14、19）是规范对原版程序/资源/对照数据的描述性条目，本无实现对象；其余 7 条（ENG-03、04、05、06、07、08、12、13、15、16、17、18、21 等）对应原版多段管线的真实缺失段。规范 §0 明确「结构差距不判缺陷」，故台账按「未实现」记 ABSENT，并在 note 注明不判缺陷。
- CAM 的 7 条 ABSENT 中 CAM-02/04/05/07/09 是原版脚本/状态机/对象布局（网页无脚本层）；CAM-19/21 是可见格裁剪循环。

## 3. CONFLICT 清单（按严重度，2 条）

1. **CAM-06 — 默认以无依据的帧间线性插值替代原版 S 形平滑缓动**
   - 规范 CAM-06（已证实，指令级）：推进用对称进度 p=min(progress, d0−progress)，T>0 时增量=(p/T)·dt；T≤0 时增量=(3p/d0+0.5)·d0·dt；位置=起点+比例×位移。CAM-23 终版第 8 项明确要求去掉「回放帧间对镜头位置线性插值」。
   - 代码：`public/app.js:3895` 把 `ST.interpEnabled` 默认设为 true（`interpParam === null ? true : ...`）；`public/app.js:815` `const k = interpActive() ? clamp(t, 0, 1) : 0;`；`public/app.js:817-818` `cam.u = fr[0] + ((nx ? nx[0] : fr[0]) - fr[0]) * k;` 与 v 同式。播放时镜头位置在 f 与 f+1 之间按同一系数线性插值（默认启动即生效，无需开关）。
   - 判定：CONFLICT（默认启用了规范标注为无原版依据的实现方式）；gap：原版 S 形缓动未实现。
2. **CTL-12 — 默认使用像素拟合的年龄升级窗口驱动时代文本**
   - 规范 CTL-12（已证实）：`AgeTextLabel` 文本取 `idx = trunc(min(+0x294 + (progress!=0 ? 1 : 0), 3))`，进度来自 `" MIR"` 消息 +0x58 等；AGENTS.md §9 之二与规范 §0 规定「凡无原版依据的参数……不得进入正式版本」。
   - 代码：`public/app.js:2554-2561` `ageBarState(ms, p1, extra)`，`public/app.js:2557` 读 `extra.players['1'].ageUps`，`public/app.js:2558-2559` 在 `ms>=startMs && ms<endMs` 时返回 `mode:'progress'`、`label: AGE[up.to]`、`p: clamp((ms-startMs)/(endMs-startMs),0,1)`；`public/app.js:2522-2523` 与 `2577-2578` 默认把该 label 画到 `#hud-age`。数据 `data/hud-extra.json` 的 ageUpFit 自述 `fit: shots-pixel-fit`、仅 P1、仅 gameSpeed=2&&turboEnabled=true、误差 ±0.5s；`app.js:2549-2553` 注释也承认是像素拟合窗口。
   - 判定：CONFLICT（默认启用了拟合参数，驱动原版有字段来源的时代标签）；gap：应以 `" MIR"` +0x54/+0x58 的实现替代；AgeBar 红条、AgeUp 按钮未实现。

## 4. PARTIAL 重点清单（16 条，择要）

- **CAM-15 精灵高程通道**：`worldToScreen` 有 z 项（`app.js:766`，−58.79·z·s），地形按高度场上移（`app.js:1511-1513`）；但精灵调用 `worldToScreen(r.x, r.y)` 不传 z（`app.js:1572`、`1631`），只有 assetpack 精灵另减 `24 * (r.z || 0) * s`（`app.js:1654`）——24 为规范未给出的常数（与 CAM-15 的 58.79 不一致）。gap：多数精灵无 z 输入，且 24px/单位无依据。
- **CAM-17 实心地形系数**：高度场 TER_HZ=0.4082483 已用（`app.js:1481`、`1511`），但 grep 无 `0.8426971`，实心地形顶点用同一高度场（`app.js:1500`），未单列「实心顶点 z=角点掩码×0.8426971」。gap：实心地形顶点系数未实现。
- **CAM-20 / CAM-23 终版 11 项清单**：已实现 z 项、实际视口中心（`app.js:760-761`）、0.75–1.25 夹取（`675`）、档位映射（`684-690`）、1250ms 过渡（`825-840`）、反变换（`778`）；**未实现**位置边界夹取（CAM-04/05）、10 条历史与三档平滑（CAM-06/07）、事件驱动镜头（仍帧间线性插值，`815-818`）、可见格循环（CAM-21）。默认已启用 VIEWLOCK 轨道（`app.js:3801`），CAM-23 第 8 项「默认是否启用属产品决策」已由 AGENTS.md §11 定为跟随轨道，记录在案。
- **ST-14 缺省值语义**：age 缺省取 0（`app.js:2556`）、built 以 `r.b===1/0/缺失` 区分（`app.js:1840`、`2705`），`ResearchState.state` 缺失与显式 −1 的区分不在 `app.js`（在派生层）。gap：app 未逐字段区分缺失与显式值。
- **ST-31 / ST-36**：`server.mjs:119` 把 derive `maxHp` 放进行 `mh`，`app.js:2292` 用 `ctlHpState(row.hp,row.mh)`；但 derive 未纳入 `hitpointsMaxPowerUp/Stinger/NHe` 修正（`formula.go:348` 自述未纳入，本样例修正项为 0）。derive 已算 `buildProgress`（`formula.go:303-308`）并经 `server.mjs:123` 给 `bp`，但 `app.js` 无 `r.bp` 消费，默认不显示；生产/研究进度只有 `?selcard=1` 的旧卡片对 objId 293 校准（`app.js:2475-2476`）。
- **ST-37 文明名称**：默认得分/记录表用 8 项硬编码 `RT_CIV` slug（`app.js:2106`）画图标，未取 `names.json civs[].name_zh`；`ST.names.civs` 只在默认关闭的旧卡片（`?selcard=1`，`app.js:2440-2442`）里作为所属方括号后缀使用。颜色枚举（`p.c`→PCOL）、gameStatus（`st==='lost'||res`，`app.js:2222`）、facet 原值（`app.js:903`、`1214`）已一致。
- **CTL-02/03**：默认 CTL 卡片画名称（`app.js:2289`）、图标（`2284`、`2307`）、HP 文本 trunc/trunc 与红条 clamp 且 max>0（`2292-2313`）；无蓄力条、无回血/掉血速率图标（+0x44/+0x48 回放行不携带）；所属方取 `player.n`（`2294`、`2309`），无外交姿态。
- **CTL-08 回放按钮**：`index.html:84-104` 有 14 个回放控制与素材脸；`app.js:2894-2897` 只切换 checked 状态与图标；点击音规则 `audio-voice.js:116` 仅覆盖 `.rg-btn`，`.rg-check` 未列入 `?button_ui`；WatchPlayer 下拉无 handler。
- **CTL-09/10 资源栏**：默认只有四资源+人口数字（`app.js:2519-2523`、`2570-2576`）与静态 Idle 图（`index.html:33`）；`ctlMirMessage` 纯函数（`app.js:2379-2389`）无调用，显示值来自派生 `f/w/g/s/pop/cap` 而非 `" MIR"` 消息；IdleWorkers、Workers、AgeProgress 未显示。
- **CTL-13 小地图**：默认画地形、玩家点（`MM_PCOL_UI`，`app.js:1913`）、雾遮罩、相机框；无 underAttack/constructionProgress、三模式分层、RM2 选型、0.6 线宽聚焦框（代码为 2D 描边 3/1.25px 双色，`app.js:2025-2026`）；颜色表为候选取自 UIColors、无调用点实证（`app.js:1908-1915` 自述）。
- **ENG-10**：规范称网页无 WebGL 着色程序，实际已有 WebGL2 光照/调色两趟（`colorlight.js:171`、`app.js:1876`），但无原版 9 表面、AA、泛光段。规范描述已过时，结构差距仍在（不判缺陷）。

## 5. ABSENT 重点清单（25 条，择要）

- **CAM-04/05/07、CAM-19/21**：位置边界两套夹取、10 条历史、三档跟随、可见格范围循环均未在 `app.js` 找到（grep 无 `positionClamp`/`clampCam`/`followTarget`/`cameraHistory`/可见格字段）；只有屏幕边距过滤（地形 `1526`、精灵 `1573`）。
- **ST-33 速度显示**：derive 已有 `speed`（`formula.go:152-160`），但 `server.mjs` 的 `compactRow` 未放 `speed`，`app.js` 亦无读取；默认无显示。
- **ST-34 市场价**：`hud-players.json` 每帧带 `w.prices`，但 `app.js` grep 无 `prices`/`market`/`tradeVig` 引用，无市场价显示。
- **CTL-04/07/11**：无多选/StatusLabel；`CTL_BUTTONS`/`ctlButtonGrid` 纯函数（`app.js:2418-2423`）无绘制调用；`ctlResourceEvent`/`ctlResourceBlink`（`2393-2404`）无调用，Idle 按钮固定 Normal 图、无人口闪烁。
- **ENG-03~08、12、13、15~18、21**：无原版帧函数分段、9 张中间表面、Combine 合成着色器（约 60 常量）、AA/边缘模糊/锐化段、泛光段（抽头/高斯核）、选项→渲染字段映射、硬写距离雾常量。网页主绘制为 Canvas 2D（`app.js:1447`），world 光照/调色为独立 WebGL2 两趟（`colorlight.js`），不等价于原版多段管线；规范 §0 明确「只是结构对照，不判缺陷」。

## 6. UNPROVEN 清单（9 条，规范本身未解）

- CAM-08（仅 CA 对照值，后由 CAM-12 证实）、CAM-10、CAM-11、CAM-16（CAM-10/11/16 为第一轮未解，后被 CAM-15/17/19/21 修订）、CTL-14（0x22 事件消费方 U-4/U-8 未定位）、ENG-20（出厂画质预设初值 U-08/U-12 缺）、ST-04（长录像观察值非本样例）、ST-09、ST-12。
- 其中 CAM-08/10/11/16 已在台账 note 注明「规范未解/已被后续轮次修订」，对应已闭合的复核结论见 CAM-12/15/17/19/21。

## 7. OPTIN 清单（3 条）

- **ST-42**：`?refcam=01..18|early|mid|late|auto` 才启用 18 张参考截图的相机位姿（`app.js:794-808`、`3794`），默认不读；符合规范「仅逐张对照」。
- **CTL-05**：生产/研究进度默认不可见；只有 `?selcard=1`（`2318`、`2429`）的旧 `drawSelectionCard`，且仅 objId 293 一个 work=61 校准（`2244`、`2475-2476`），非通用 W。
- **CTL-06**：队列按钮默认不可见；`?selcard=1` 旧卡片画 5×3 暗格与已证图标（`2495-2507`），`ctlQueueLayout`（`2342`）仅自检/API；规范 U-1（滚动偏移/可见判据）未解。

## 8. 典型核对：camera 默认到底是跟随轨道还是 opt-in

- R30 注释 `app.js:792` 说的「opt-in」指 `referenceCameraFor` 的参考截图拟合路线（`?refcam`），不是 VIEWLOCK 轨道；`app.js:787-792` 明确把两者分开。
- 实际分支：`app.js:670` ST 初值 `cameraEnabled:true, cameraManual:false`；`app.js:3794-3801` boot 时 `camOff` 仅在 `?cam=0|false|off|no|free|manual` 时为真，`ST.cameraEnabled = !!ST.cameraRefQuery || !camOff` → 无参数时为 **true**；`app.js:809-820` `applyFrameCamera` 在 `!cameraEnabled || cameraManual` 时返回 false，否则取 `cameraTrack.frames[f]`；`app.js:1450` 每帧 draw 先调用 `applyFrameCamera`。`fitCamera`（`app.js:2775-2788`）仅启动 `showFrame(0,{fitCamera:true})`（`4011`）时把 cameraManual 置 false 并走轨道分支；`?cam=off` 才回退地图中心占位机位。
- 结论：**默认跟随 VIEWLOCK 轨道（cameraEnabled=true、cameraManual=false）**；R30 旧报告「跟随轨道为默认」与代码一致，`792` 的 opt-in 注释只针对参考相机，不构成 CONFLICT。已记入 CAM-01、CAM-23、ST-41 的依据。

## 9. 未核对规则说明

- 无未核对规则：CAM-01..23（23）、ST 实际出现的 33 条（01..14、20..26、30..38、40..42）、CTL-01..14（14）、ENG-01..21（21）全部各有一行。
- ST 编号不连续处（ST-15..19、ST-27..29、ST-39）在 SPEC-FINAL.md 中不出现，未补造。
- 规范中「规范本身未解」项（CAM-08/10/11/16、CTL-14、ENG-20、ST-04/09/12）按 UNPROVEN 记录，未判实现缺失。
- 原版引擎内存/反汇编结论（指令地址、常量）未复核，只按规范等级引用；`app.js` 行号均经本次 grep/read 实看，未转述旧报告。行号基于 sha256 `b4812c6d…`（4,387 行）。
