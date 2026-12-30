# R40 四候选合并报告（r40-merge）

日期：2026-12-28（CST）。工作目录：`playback/game-ui/work/r40/merge/`。
基线：`playback/game-ui/public/`（R39 晋升后的正式默认，本次合并期间未改动）。

## 0. 结论

**建议 Lead 晋升合并候选 `cand/`。** 四个候选（A 精确精灵路径默认化、B 指挥面板折叠按钮与指令网格更正、C 音量选项与界面点击音、D 资源条状态机更正与人口图标归位）已按「以 public 为基线、按文件三方合并」完成合并。合并结果通过全部回归门禁：36 项真实交互冒烟、13 项交互探针、27 项声音浏览器冒烟、37 项声音单元、14 项资源条单元、16 项时代条单元、18 项开关矩阵，全部通过且零控制台错误/异常/失败请求；18 帧像素对照显示世界区与 public 的精确精灵路径逐像素一致，其余差异全部落在三处预期改动（人口图标上移 1.5 像素、折叠按钮出现、合并引入 HUD 后底部面板一列单像素的抗锯齿舍入差）；交错两轮性能对照候选稳态 58.05/58.13 帧/秒、单次绘制 7.02/7.20 毫秒，public 为 58.83/58.13 帧/秒、7.96/8.08 毫秒，候选不慢于 public、未引入回退。合并只做了一处语义修正（在 C 的界面点击音控件表里为 B 新增的两个按钮补上 widgetui 绑定），有完整原版依据，其余文件内容等于四份候选的并集。

风险与未证边界见 §6。听感仍由用户确认（声音候选本身未在合并中改变判断）。

## 1. 候选组成与最终哈希

合并候选目录 `cand/` 共 8 个文件（其余静态资源沿用 public 原文件）：

| 文件 | 字节 | SHA-256 前 16 位 | 来源 |
|---|---:|---|---|
| `app.js` | 400086 | `dc5121da984c3cff` | public + A + B + C + D 五路合并（见 §2） |
| `app.css` | 29308 | `868f40f1c0d7f4b9` | B（与其余候选同 public） |
| `index.html` | 20687 | `cb6193d9a2af76d6` | public + B 两按钮 + C 两 script 标签 + D 图标 top:7.5px |
| `audio-voice.js` | 21332 | `ba5b8f1cb4a4ff0e` | C 版 + 合并修正（见 §2.3） |
| `audio-game-music.js` | 22773 | `d9be66b7172c37a4` | C |
| `audio-ui-sounds.js` | 16747 | `b6b728dbcef88316` | C（新增文件） |
| `audio-volume.js` | 10688 | `7673b6de3ee000fc` | C（新增文件） |
| `mainmenu/options/options.js` | 46929 | `ebb508e631f1c7e6` | C |

完整哈希见 `cand.sha256`；相对 public 的统一补丁见 `cand.patch`（726 行，含两个新增文件；已在 public 副本上以 `patch -p1` 干净应用并逐文件 `cmp` 等于 `cand/`）。

对照物：`work/r40/merge/` 内各脚本用的 `tmp/snap-*` 均由 public 副本 + `cand/` 覆盖生成；收工已按清理规则删除（见 §7），`cand/` 与 `cand.patch` 可随时重建快照。

来源候选哈希（与各自 REPORT.md 一致，本次合并时逐一核对）：A `sprites-default/cand/app.js` 09bedd17…；B `ctl-interaction/cand/{app.js bd173ff4…, app.css 868f40f1…, index.html 58b3619d…}`；C `audio-volume/cand/{app.js 302cb475…, index.html 1f79ef6d…, audio-voice.js 0bc123a0…, audio-game-music.js d9be66b7…, audio-volume.js 7673b6de…, audio-ui-sounds.js b6b728db…, options.js ebb508e6…}`；D `hud-counters/cand/{app.js 41f3d972…, index.html 8c43948a…, app.css 097e7f91…}`。public 基线：app.js 0e12652b…、app.css 097e7f91…、index.html cda778cb…、audio-voice.js 088d3b4b…、audio-game-music.js 2ed40c3e…、options.js 36510189…。

## 2. 合并方式、冲突与解决

### 2.1 `app.js`（四个候选的 hunk 逐处核对）

以 public `app.js` 为基线，把四份输出的补丁应用到同一结果，逐 hunk 人工比对。四处区域在 public 中位置相邻但互不重叠，只有两处「同一行不同追加」需要合成：

1. **~2880–2954 区（candidate D 的 CTL-11 更正 + B 的 CTL-07 网格函数）**：两候选都在 public 同一中部块内改动；D 重写 `ctlResourceEvent`/`ctlResourceBlink` 并新增 `CTL_IDLE_FACES`/`CTL_RESOURCE_LABELS`/`ctlResourceBarDisplay`；B 重写 `CTL_BUTTONS`/`ctlButtonGrid`。二者在 public 中只隔着 `CTL_MAPVIEW` 与 `ctlInMinimap`（未改动），合并方法为先后取 D 的替换 hunk 与 B 的替换 hunk，语义各归各。
2. **~4445 区（A）**：`ST.r38Exact` 默认开启，`?r38=0` 回退旧路径；独立于其他三路，原样取 A。
3. **~4860 区（C）**：`window.__GAME_UI__.api` 上补 4 个音量 API；独立，原样取 C。
4. **末尾 API 区（B 的 ~4924 `getControlRules` 与 D 的 ~4956 `getControlRules`）**：两候选都向 `getControlRules()` 的返回对象追加一个键（B 追加 `buttonGrid: ctlButtonGrid()`；D 追加 `resourceBar: ctlResourceBarDisplay(null), resourceLabels: CTL_RESOURCE_LABELS, idleFaces: CTL_IDLE_FACES`）。这是唯一真正的「同一行」冲突，解决方式为两者都保留：合并后该行依次含 `buttonGrid: ctlButtonGrid(), mirFields: CTL_MIR_FIELDS, resourceBar: ctlResourceBarDisplay(null), resourceLabels: CTL_RESOURCE_LABELS, idleFaces: CTL_IDLE_FACES, selfTest: ctlSelfTest()`。因 B 同时改了 `ctlSelfTest` 的期望值（新增网格断言），合并保留了 B 的 `ctlSelfTest` 版本；D 的 `ctlSelfTest` 未改，无冲突。

逐行核对脚本（按 `diff -u public cand` 的每个「+」行检查是否原样出现在合并结果）结果：A 2 行全部在；C 5 行全部在；B 10 行中 9 行原样在，余 1 行即上面的 `getControlRules` 合并行（含 B 的 `buttonGrid` 键）；D 47 行中 46 行原样在，余 1 行同为该合并行（含 D 三个键）。`node --check` 通过。

### 2.2 `app.css` / `index.html`

- `app.css`：只有 B 改了（新增 `.rg-collapse` 三行，含按钮 19×25.5 与 `[hidden]` 隐藏态），取 B 版；D 的 `app.css` 与 public 相同。
- `index.html`：三路改动互不相邻，直接共存——D 的人口图标 `top:9px` → `top:7.5px`（约 21 行）；B 的两个按钮 `#btn-collapse`（(884.5,897)，19×25.5 显示）与 `#btn-expand`（(886,897)，19×25 默认 `hidden`）及其中文无障碍名（约 104–107 行）；C 的两个 `<script>`（`audio-ui-sounds.js` 普通脚本在 `audio-voice.js` 之前；`audio-volume.js` 模块在 `audio-game-music.js` 之后、`app.js` 之前）。

### 2.3 唯一的人工修正：界面点击音绑定补两个按钮（`audio-voice.js`）

**现象**：合并后 ctl 交互探针的「折叠按钮点击音」两项失败——点击折叠按钮无声音事件。原因是两个候选各自成立但叠加后不成立：B 在 `index.html` 新增了 `#btn-collapse`/`#btn-expand`（原版 `commandpanel.json` 的 ButtonCollapse/ButtonExpand）；C 把 public 原有的 CSS 规则兜底 `#replay-chrome .rg-btn → ?button_ui` 换成了按原版 widgetui 表逐控件绑定的 `WIDGET_CONTROLS`，表里没有这两个新按钮。B 单独快照上探针 13/13 通过，证明问题由合并叠加产生，不是任一候选的缺陷。

**解决**：在合并后的 `audio-voice.js` 的 `WIDGET_CONTROLS` 中（`#btn-statview` 之后）补两行绑定：

- `#btn-collapse` → `commandpanel.json:ButtonCollapse`
- `#btn-expand` → `commandpanel.json:ButtonExpand`

依据：原版随游戏安装的 `widgetui/commandpanel.json` 中这两个控件的 ClickSound 字段值均为 `?button_ui`（C 的 `audio-ui-sounds.js` 已从该表生成并包含这两条，探针实际读到 `source:"field", widgetSource:"widgetui", key:"?button_ui"`）；不是新参数、新颜色或推断值，只是把 B 新增的两个原版控件接回 C 的原版表取值链路。此处是合并层唯一改动，除此之外 `audio-voice.js` 与 C 版逐字节相同（差异仅上述 2 行代码 + 3 行注释；C 原版备份在 `tmp/audio-voice.C.js`）。修正后 `audio-voice.js` 哈希由 `0bc123a0…` 变为 `ba5b8f1c…`，`cand.sha256` 已按最终文件重算。

**未证边界**：`?button_ui` 的来源是 widgetui 表字段，原版「Sound 事件到音频资源」的完整判定仍沿用 C 报告的范围；合并未新增任何依据假设。

### 2.4 其余文件

`audio-volume.js`、`audio-ui-sounds.js`、`audio-game-music.js`、`mainmenu/options/options.js` 原样取 C；其余 public 文件不动。

## 3. 门禁结果（全部在合并候选快照上重跑）

| 门禁 | 结果 | 证据（`results/`、`logs/`） |
|---|---|---|
| `node --check` 全部改动 JS | 通过（app.js、audio-volume.js、audio-ui-sounds.js、audio-voice.js、audio-game-music.js、options.js） | — |
| R39 真实交互冒烟 | **36/36 PASS**，0 控制台错误/异常/HTTP 错误 | `r39-smoke-merge.json`、`r39-smoke-merge.log` |
| ctl 交互探针（B） | **13/13 PASS**（含折叠按钮点击音 `?button_ui` 与 voice 日志） | `r40-ctl-probe-merge.json`、`probe_r40_ctl-merge.log` |
| 声音浏览器冒烟（C） | **27/27 PASS**，0 失败 | `r40-av-smoke-merge.json`、`r40_av_smoke-merge.log` |
| 声音单元（C） | **37/37 PASS** | `unit.json`、`unit-audio.log` |
| 资源条单元（D） | **14/14 PASS** | `unit-counters.json` |
| 时代条单元 | **16/16 PASS** | `unit-report.json` |
| 开关/回退矩阵 | **18/18 PASS**：默认 r38Exact 开，`?r38=0` 回退，`?r38=1`、`?r38=1&r39cache=0`、`?hpcolor=fit`、`?hpclassic=1`、`?camlin=1`、`?rtfit=1`、`?clockfit=1`、`?camlegacy=1`、`?mainmenu=0`、`?hudfix=all`、`?agefit=1`、`?speedfit=1` 全部有效；所有页面 0 控制台错误/异常/日志错误/HTTP 错误/网络失败 | `merge-flags.json`、`probe_merge_flags.log`（旧预期版结果另存 `r40-flags-before-probe-adjust.json`） |
| 18 帧抓图（候选默认） | 18/18 帧抓取成功，ok=true，0 异常；请求/响应全部 2xx，0 HTTP 错误/网络失败 | `capture-merge-default.json`、`logs/capture-merge-default.log` |
| 隐藏验证：候选重复抓图 | 候选第 1 帧重抓与首轮逐像素 0 差异（稳定可重复） | `capture-merge-repeat.json` |

注：开关矩阵探针原来按「默认 r38Exact 关」断言，R40-A 把默认改为开后该断言属预期翻转；合并副本 `scripts/probe_merge_flags.mjs` 仅把这一默认期望及其描述改为「默认开、?r38=0 回退」，其余 17 项断言未动，18/18 通过。

## 4. 像素对照（18 帧，1920×1080）

抓图：`shots/cand/cand-hd-*.png`（合并候选默认）、`shots/base/base-hd-*.png`（public 默认）、`shots/base/r38on-base-hd-*.png`（public `?r38=1`）、`shots/cand/r38off-cand-hd-*.png`（合并候选 `?r38=0`）。差异统计 `results/diff-merge-default.json`、`diff-merge-cand-vs-public-r38on.json`、`diff-merge-r38off-vs-public.json`。

1. **合并候选默认 vs public `?r38=1`（同一条精确精灵路径）**：每帧仅 1443–1445 个像素（0.0697%），18 帧同构，全部落在三处预期/可归因区域：
   - **人口图标**（行 8–50，列 407–448）：1307 像素、最大通道差 205——D 的图标顶边上移 1.5 像素（按界面定义归位），预期。
   - **折叠按钮**（行 897–922，列 885–903）：52 像素、最大通道差 114——B 新增的 `#btn-collapse` 按界面定义出现（另在 (274,898)、(290,898) 两处各 1 像素属按钮文字/纹理抗锯齿舍入），预期。
   - **底部面板 x=297 单列**（行 933–1060，84 行连续 1 像素宽）：通道差最大 9 级（多数 1–6 级，肉眼不可辨）。**归因实验**：以 public 为基线只换 B 的 `index.html`（其余同 public、`?r38=1`）抓第 1 帧，差异 716 像素中该列 84 像素完整复现；只换 B 的 `app.css` 则 0 差异。可见该列由新增两个按钮元素及其注释参与 HTML 解析/字体度量后，底部面板某元素的亚像素抗锯齿舍入改变所致（按钮本身几何按 JSON 精确计算，唯有该列 1 像素舍入随之变化）。它属「合并引入 B 的按钮后出现的单像素舍入差」，不是独立改动、无参数无滤镜，归入精确对比第二步记录；不影响逻辑一致性验收。证据 `capture-merge-attr-ctlhtml.json`、`capture-merge-attr-ctlcss.json`、`capture-merge-attr-ctlhtmlcss.json` 与 `shots/attr/attr-ctlhtml-r38on-hd-01.png`。
   - 世界区（行 57–896）0 差异；血条、时间、资源数值区域 0 差异。
2. **合并候选 `?r38=0` vs public 默认（同一条回退路径）**：每帧 1444–1445 像素，与上一项同样的三处（人口图标 1307、按钮 52、x=297 列 84 加按钮文字 2），世界区 0 差异 ⇒ A 的回退开关在合并后仍完整有效，回退路径与 public 默认逐像素一致（除 B/D 的 HUD 预期改动）。
3. **合并候选默认 vs public 默认**：18/18 帧，每帧 233,187–386,276 像素（11.25%–18.63%），世界区因默认切入精确精灵路径而改变，属 R40-A 的预期变化；与 public `?r38=1` 的对照（第 1 项）才是同路径差异口径。

## 5. 性能（交错 2 轮，各 30 秒播放，headless，一 Chrome 一次）

| 轮次 | 候选 fps / 稳态帧间隔 p50,p90 / 单次绘制 ms / 小地图 ms | public fps / p50,p90 / 单次绘制 ms / 小地图 ms |
|---|---|---|
| 第 1 轮（先候选后 public） | 58.05 / 16.7,16.7 / 7.02 / 1.84 | 58.83 / 16.7,16.7 / 7.96 / 1.86 |
| 第 2 轮（先 public 后候选） | 58.13 / 16.7,16.7 / 7.20 / 1.92 | 58.13 / 16.7,16.7 / 8.08 / 1.87 |

两臂稳态帧率同一量级（58.05–58.83 对 58.13–58.83），帧间隔 p50/p90 均 16.7 ms，候选单次绘制比 public 低约 0.9 毫秒，无新回退；报告零控制台错误、无 fatal。样本 `results/merge-cand-r{1,2}.json`、`merge-base-r{1,2}.json` 与 `logs/`。注：该轮主机负载 4–5、非空闲基线，绝对值偏低；比较口径为同轮交错对照。长时（60 秒以上、多轮）与 9487 帧全量遍历沿用门禁流程，不在本次合并范围。

## 6. 风险与未证边界（供 Lead 决定）

1. **合并不改候选的依据边界**：A 的「精确默认路径」性能证据、B 的按钮几何/材质/无障碍名与「Expand 默认隐藏」依据、C 的音量链路与 widgetui 表生成依据、D 的 CTL-11 反汇编更正与展示契约「仅当存在 MIR 报文时才输出」的边界，均以各候选 REPORT.md 为准；本次只验证四者在同一候选上共存且各自探针通过。D 的「无 MIR 报文时不绘制」行为已由默认抓图（无计数显示）与 14 项单元覆盖；C 的听感、音量曲线内点未证实仍按 C 报告。
2. **x=297 单列单像素差**：已定位由 B 的 `index.html` 按钮元素引入（仅 HTML 换入即复现，与消息/时序无关，重复抓图稳定；属底部面板边缘抗锯齿舍入），无原版参数含义，不进入逻辑验收；记录进精确对比第二步台账。若 Lead 要求「同路径逐像素零差」，需要另行排查该列所属 DOM 元素的走位/字体重排（超出合并范围，且追零差属第二步口径）。
3. **开关矩阵默认翻转**：R40-A 把默认 `r38Exact` 改为开，旧探针默认期望已同步修改为「默认开、`?r38=0` 回退」；其他脚本/规范如仍假定「默认关」需同步更新（已在本报告说明，未改动其他目录）。
4. **性能样本量**：2 轮×30 秒，足够判「无新回退」，不构成长期稳定性结论；候选在 headless 下两者均未达 60 fps 的绝对值，与上一轮 gate 相同环境负载下较低，不可直接与 gate 的空闲基线 59.98–60.00 比较绝对数。
5. `?agefit=1` 等旧开关在 R39 后已是「不改变默认行为」的兼容开关；合并未改其行为，探针已验证默认与开关态一致（沿用 gate 报告的已知注意点）。

## 7. 复现与清理

- 重跑任何浏览器门禁先重建快照：`mkdir -p tmp/snap-cand && cp -cR ../../../public/. tmp/snap-cand/ && cp -R cand/. tmp/snap-cand/`（如需 public 对照另建 `tmp/snap-public` 为 public 原样副本）。各脚本 `--snap` 按需指定。`scripts/capture_merge.mjs`、`scripts/bench_ab_merge.sh`、`scripts/probe_merge_flags.mjs` 已把路径指向本目录/mkdir 约定。
- 重建候选补丁：`patch -p1 < cand.patch` 在 public 副本得到与 `cand/` 相同的 8 个文件。
- 清理（已记入 `work/r40/CLEANUP-LOG.md`）：删除本轮 Chrome profile/缓存三个目录（`tmp/chrome`、`tmp/chrome-r30`、`tmp/bench`，约 830 MB）、临时全量快照副本（`tmp/snap-cand`、`tmp/snap-public`、`tmp/snap-attr`、根下 `snap/`，每份约 277 MB）与补丁试验目录；保留 `cand/`、`cand.sha256`、`cand.patch`、`scripts/`、`results/`、`logs/`、`shots/`（含归因抓图）、`tmp/*.patch` 与 `.C.js` 备份（记录用，非缓存）。`public/` 未改动；未 git 提交；未启动原版游戏或 Capture Age。收工时无归本目录的 Chrome/bench 进程遗留。
