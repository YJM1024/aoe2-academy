# R39 颜色作用范围（color-scope）：COL-09 / COL-21 证据纠偏与零像素改动候选

> 日期：2026-12-27（CST）· 轨道：`r39-color-scope`（父：`lead`，树 `tree-6ea798a7a5b603dd`）· 性质：只读复核 + 抓帧回归；**候选无功能改动**，`playback/game-ui/public/` 未改，未提交 git，未启动原版游戏。

## 0. 结论

1. **R38 审计所记的两条硬冲突 COL-09 / COL-21 不成立，按引擎证据改判。** 规范自己的 COL-01 / COL-06 写明五步后处理位于合成程序内、在「场景色（精灵）混合」之后对混合后的整帧执行；本轮又补上了原审计缺的一环直接证据：帧函数在调世界入口之前把渲染目标设为 `+0x698`（Scene RGB Surface），世界入口把这张表面交给精灵渲染器，合成程序再把它当 t2 场景色采样后执行五步。精灵像素**确实**经过五步后处理；所谓「常量名扫描命中只在合成程序」只能说明精灵程序不读 `gPost*` 常量，推不出精灵像素不过后处理。
2. **因此默认行为不改。** 当前 `public/app.js` 把地形+精灵+阴影的整幅世界画布一起送进 `window.R33_LIGHT.applyPost`，之后才画血条/小地图与 DOM 界面，在**像素作用范围**上与引擎一致；不要按旧审计字面把精灵移出后处理或改成「先地形后处理再叠精灵」。**本轨候选 = `public/app.js` 的逐字节副本，零功能改动、零像素变化。**
3. 真实且仍开的缺陷是**统一合成结构缺失（COL-01 / TER-01）**：引擎在一个合成着色器里按固定次序一次输出，网页仍是 Canvas 2D 分层 + 一次后处理。此差距已在 COL-01「与当前实现的关系」与 p1-engine ENG-10 登记，归「统一合成结构」条，不由本轨（颜色作用范围）处理。另有精灵着色阶段自己的 `g_optionColorCorrection`/`g_terrainTintColor`（小写拼写、真实被使用）网页未实现（见 `EVIDENCE-CORRECTION.md` §3.1/§5）。

## 1. 依据（详见 `EVIDENCE-CORRECTION.md`）

- `work/p1-spec/p1-color/SPEC-FINAL.md`：COL-01（37–61 行）、COL-06（84–91 行）、COL-07/08（94–122 行）、COL-09（115 行）、COL-18（206–224 行，表面-偏移表）、COL-21（277–284 行）。
- 合成字节码 `work/p1-spec/p1-color/evidence/asm/CombineTerrainSpriteSMP_ps.asm`：第 37 行 `24: sample r3, r1.yzyy, t2.xyzw, s1`（场景色）；第 76–77 行 `63/64` 场景 α 混合；第 579–589 行 `566–576` 五步；第 590–593 行 `577–580` 伽马。
- 帧函数反汇编 `work/p1-spec/p1-engine/evidence/disasm-0x10290c5c0.txt` 第 54–69 行：`10290c694 ldr x1,[x20,#0x698]` → `10290c69c bl 0x1034372c0`（设 RT）→ `10290c6a4 bl 0x102957910`（世界入口）→ `10290c6c8 ldr x1,[x20,#0x6b0]` → `10290c6d0 bl 0x1034372c0`（改 RT 到 Scene Surface）；第 80–98 行 `10290c724/730` 绑 `+0x698 → g_SceneRGBTexture`。
- 表面创建 `work/p1-spec/p1-color/evidence/surface-create-0x10290ad10.txt` 第 69/72 行（名称串 `+0x1b1` → `str [x19,#0x698]` = Scene RGB Surface）、第 85/88 行（`+0x1c3` → `+0x6a0` = Shadow Surface）、第 13/16 行（`+0x13e` → `+0x6b0` = Scene Surface）。
- 精灵交接 `work/p1-spec/p1-sprites/SPEC.md` SP-28（333–334 行）；`p1-sprites/evidence/round2/sprite-uniform-sites-0x102957e94.txt` 第 338/341 行（精灵常量读 `[x24+0x1f8]`）与第 446–461 行（世界入口 `str x8,[x0,#0x1f8]`）。
- 反证：`p1-color/evidence/disasm/SpritesSLD_ps.refl.txt` 第 12–13 行与 `Sprites_ps.refl.txt` 第 10–11 行含小写 `g_terrainTintColor`、`g_optionColorCorrection`；`asm/SpritesSLD_ps.asm` 第 201–205 行（指令 183–187）、`asm/Sprites_ps.asm` 第 191–197 行（指令 173–177）真实使用它们。复现扫描：`scripts/scan-shader-constants.py`，结果 `evidence/shader-constant-scan.json`（89 个 `.so`；大写只命中合成一对，小写命中精灵四文件）。
- R38 审计引用的代码行号已过期：当前 `public/app.js` 的 1875–1897 行是另一段 canvas 调色代码，默认后处理调用在 **`app.js:2034–2036`**（定义 `colorlight.js:468` 的 `applyPost`，GL 路径交互见 `colorlight.js:442/456/479/490`；`R33_LIGHT_ON` 在 `app.js:37` 默认 true）；血条 `app.js:2049`、小地图 `app.js:2054` 在其后；DOM HUD 不在画布。

## 2. 改法

- **无功能改动**：`cand/app.js` 与 `public/app.js` 逐字节相同，sha256 `b666a33df8fd5a9f3cad39913dbef9f889328b207b8f13b479b5e032cdd46c2a`（372426 字节）。`diff/app.js.patch` 为空（0 字节）。
- 没有新增任何常量、阈值、颜色、偏移或滤镜；没有改绘制顺序、没有动 `applyPost`、`colorlight.js`、`colorpipe.js`。
- 理由与「如果真按旧审计字面改会错在哪」见 `EVIDENCE-CORRECTION.md` §1/§4；COL-09/COL-21 建议在审计台账改判为「作用范围一致，原冲突撤销；结构差距另记 COL-01/TER-01」。

## 3. 验证

| 项 | 方法 | 结果 |
|---|---|---|
| 语法 | `node --check cand/app.js`（v26.13.1） | 通过 |
| 帧抓取与像素 | `scripts/capture.mjs`（R38 promote 的 18 帧状态正确抓取，headless Chrome `--headless=new` 1920×1080 @1，基准=`public`，候选=`cand`；临时私有 server + loopback gzip 传输） | 36 张图（base 18 + cand 18）；18/18 对逐字节相同（sha256 相等） |
| 控制台 / 网络 | 同一抓取记录的 `network` | base：792 请求 / 0 失败 / 0 HTTP≥400 / 0 异常 / 0 console error；cand：753 请求 / 全部 0；`logEntries` 无 error |
| 界面不受影响 | 18 帧中 8 帧为播放态（hd-01..08，经真实 `#btn-play` 点击冻结时钟）、10 帧为暂停态（hd-09..18）；候选与基准逐字节相同，故 HUD/血条/小地图区域自然一致 | 满足 |
| 状态补充 | 另跑 `--ids hd-09,hd-13,hd-18` 状态复核（`results/capture-state-check.json`） | ok，6 张，0 网络错误/异常/console error |
| 未做 | 原版游戏动态对照、精灵/地形分区像素差（因候选逐字节等同基准，差分为 0，无需再量） | 未证 |

验证文件：`results/capture-base-cand.json`（36 条记录，含哈希、状态、DOM 快照、网络计数）、`results/compare-summary.json`（18 对 sha256 与 byteEqual）、`results/capture-state-check.json`、`logs/capture-run.log`、`logs/capture-state-check.log`、`logs/r39-capture-server.log`、`shots/base/` 与 `shots/cand/`（各 18 张，前缀 `r39-`）。

## 4. 剩余未证边界与结构差距

1. **COL-01 / TER-01 统一合成结构缺失**（真实缺陷，属结构条）：没有单一合成着色器一次完成「地形预修正→光照→场景混合→阴影→距离雾→视野雾/边界→晕影→五步→伽马」；网页按 Canvas 2D 分层再整幅后处理，作用范围对，但阶段次序、纹理采样（双线性/点采样）、精灵光照 COL-03、雾/晕影/泛光/抗锯齿（COL-10/11、ENG-06/07）均未对齐。
2. **精灵自身着色**：`Sprites_ps` / `SpritesSLD_ps` 的 `g_optionColorCorrection`（小写）门控的 `g_terrainTintColor` 乘尚未在网页实现；网页只有 `r34SpriteLight`（COL-03 系数）。
3. **界面内部是否有独立处理**：COL-09/21 原文即注明未读界面着色程序常量表，本轨未新增结论。
4. **证据局限**：全部为静态证据（规范、DXBC 字节码、反射表、可执行文件反汇编）与网页默认抓帧回归；未启动原版游戏；着色器缓存来自本机 `p1-tools/cache/win-shaders-d3d11`（89 个 `.so`），与规范写的 87 个计数差 2（规范按配对口径），扫描只做常量名命中，不代替指令级语义。
5. **动态未证**：精灵是否经过后处理是由「世界绘制期间 RT=Scene RGB + 合成程序对 t2 混合后执行五步」推出的；未做原版实机抓帧对照（本轨禁止启动原版，属授权内留白）。

## 5. 交付物清单（`work/r39/color-scope/`）

- `cand/app.js`：与 public 逐字节相同的候选（sha256 `b666a33d…`，372426 B）。
- `diff/app.js.patch`：空补丁（0 B）。
- `EVIDENCE-CORRECTION.md`：COL-01/06/09/21 原文、RT 链路、精灵常量读点、反射表反证、逐项判定、结构差距。
- `REPORT.md`：本文件。
- `evidence/shader-constant-scan.json`、`scripts/scan-shader-constants.py`：89 个着色器精确字节扫描复现（含小写拼写反证）。
- `scripts/capture.mjs`、`scripts/capture.orig.mjs`、`scripts/transport.mjs`、`scripts/specs18.json`：R38 promote 抓取脚手架，仅改路径（`SNAPS.cand` 指向本轨 `cand/`，缺省文件回退 `public/`，日志名改 r39）。
- `results/`、`shots/`、`logs/`：抓帧证据。
- `tmp/`：已清理（见 `work/CLEANUP-LOG.md` 本轮条目）。
