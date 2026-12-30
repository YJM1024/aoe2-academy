# R34-FOGFIX 报告：现行默认路径的可见度通道核对与注释订正

## 结论

现行默认路径没有通道错误，不需要改行为；本轮不改任何正式文件。默认画面里根本没有启用可见度纹理或迷雾着色：默认关闭的不只是「迷雾着色层」，而是整个可见度取数与过滤入口（`?fog=engine` 才打开），因此「读错字节通道」在默认下不会发生，也不存在默认相对参考图的像素变化可报（本轮默认前后逐字节相同，参考对照无新差异可归因）。真正写反通道归属的是**规范文本与实验入口的注释**，而不是默认运行行为；本轮把注释订正做成独立候选，并用实验入口（`?fog=engine`）确认了代码路径对「当前可见 / 已探索」两个码的读取方向正确。

- 默认路径：`R30_FOG.state.enabled = FOG_ENGINE = (fog query === 'engine')`，默认 false；`requestFrame`、三处 `entityVisible` 过滤、`MM_FOG`（另一个默认关的 `?mmfog=on` 试验）都只在显式开关下才工作。
- 实验 `?fog=engine` 路径：取数来自服务端对原始可见度块的逐格解码（低 15 位=当前可见、高 15 位=已探索），`classToCode` 把 2/1/0 映射为 0xF/0x80/0x00，`encodePair` 得到字节 1=可见码、字节 2=已探索码——方向正确；但注释把它写成了「调色表」。
- 小地图 `?mmfog=on` 路径：只判断「已探索」（低 2 行位取或），方向正确；默认关。

## 依据（可核对）

1. **默认基线（无查询串）**：三个锚点帧 1441 / 6316 / 7419，`getFogState()` 均为 `mode:null, live:false, fetched:0, entityHidden:0`；网络记录里 `/api/visibility` 请求数为 0；控制台错误、页面异常、失败请求均为 0。截图 `shots/base-default-f<帧>.png`（1920×1080）。
2. **默认不做任何可见度读取**：`app.js` 里 `R30_FOG` 只在 `R30_FOG.state.enabled` 时被调用（第 451、1392、1559、1866 行）；`?fog=engine` 打开后同一批锚点帧 `fetched` 10/15/20、`entityHidden` 1160/1820/2501，截图与默认相差 6.9% / 5.2% / 6.0% 的像素（`evidence/default_before_after.json`），证明该开关路径确实会改变画面（仅实体隐藏，无颜色层——`tableReady:false`，`layerDrawn:0`）。
3. **服务端解码与原始数据一致**：用 `playback/scene/scripts/scene_reader.py` 直接解同一批帧的可见度块，按三种玩家策略（p1 / team1 / union）分别数「低 15 位可见」「高 15 位已探索」；再用私有 server 的 `/api/visibility` 取同一帧同一策略的 2 位类别网格，数 0/1/2 三类的格数，两者逐项完全相等（`evidence/vis_decode.json` 对比 `evidence/api_visibility.json`；例如帧 1441 union：可见 6041、已探索未可见 5445、未探索 2914）。同时「可见但未探索」的格数在所有帧、所有策略下均为 0（可见必有已探索，符合 FOG-02 的包含关系）。
4. **旧映射若是真的读错会怎样**：把低/高 15 位对调后，帧 1441 union 的「已探索未可见」格数会从 5445 变成 0、其余格全被当成可见（11486）——即旧规范所说「R 是可见、G 是已探索」的读法会让整个视野全亮、没有「已探索未可见」中间态，显然与参考图的大片变暗不符。这反证了服务端现在的读法（低=当前可见、高=已探索）才是对的方向。
5. **注释错在哪里**（本轮候选只改这些行，见 `out/comments.diff`，50 行上下文差异；去掉注释后与现行逐 token 相同）：`app.js` 第 204、252、255–257、265、1865 行把水体类型记录称作「调色表 / 状态→颜色表 / 运行期堆数据，静态读不到」，把属性着色器两个输入通道的归属写成了旧说法。订正后的注释写明：字节 0 反射率、字节 1 可见码、字节 2 已探索码、字节 3 高度倍率；调色表其实是 `water_def.json` 里的水体类型（21 种 × 7 档），无 RGB；属性着色器输入 R=字节 0、G=字节 1。
6. **注释订正候选的像素证据**：`snap-comments/app.js`（sha `237b1ffc…`）在同样三个帧、同样默认路径下截图与现行 `shots/base-default-f*.png` **PNG 逐字节相同**（`evidence/comments_before_after.json`）；`?fog=engine` 下帧 1441/6316 也逐字节相同；无控制台错误/异常。说明本轮注释改动零像素影响、零行为变化，正式版可按需采纳这些注释文字。注：`?fog=engine` 下 `entityChecked/entityHidden` 计数随每次渲染累积，两次运行的渲染次数不同会让计数不同（例如 1441 帧 1160 与 985）；截图逐字节相同，说明稳定后的绘制结果一致，计数差来自异步取数与重绘次数的时序，不是行为差异。

## 判定

| 问题 | 判定 |
|---|---|
| 默认路径是否读错字节通道（如把字节 0 当可见标志） | **否**。默认不读可见度纹理，也不调用任何迷雾着色；连取数都不发生。 |
| 默认是否需要修复并做像素级前后对照 | **不需要**。硬改只会引入无依据的变化；本轮默认候选 `snap/app.js` 与现行 `public/app.js` 逐字节相同，差异文件为空。 |
| 「当前可见 vs 已探索」用低 15 位/高 15 位还是字节 1/字节 2 是否正确 | **正确**：服务端低 15 位→当前可见、高 15 位→已探索；客户端 `classToCode` 2→0xF（字节 1=0xFF）、1→0x80（字节 1=0x00、字节 2=0xFF）、0→0（均为 0）；`encodePair(0x40)` 两字节同为 0x70。与 r33 round5 的复核一致。 |
| 仅剩的错 | 规范与注释文字（通道归属、把水体记录称作调色表）；另 `?fog=engine` 仍只是实验入口，没有颜色层（需等合成着色器权重逐行复核）。 |

## 交付物

- `snap/app.js`：默认路径候选，与 `public/app.js` 逐字节相同（sha `2a1092c7…`，338149 B），`out/app.diff` 为空（0 字节）。
- `snap-comments/app.js`：仅注释订正的候选（sha `237b1ffc…`），`out/comments.diff` 为相对 `public/app.js` 的完整 unified diff，可整体审阅后手工并入；它不改变任何代码逻辑。
- `out/SPEC-corrections.md`：对 `work/p1-spec/p1-fog/SPEC.md` 的 8 条逐行订正建议（行 15/22/84/90/117/223/241/286），本轮**未改规范文件**。
- `out/sha256.txt`：本轮涉及的各文件哈希。
- `evidence/vis_decode.json`、`evidence/api_visibility.json`：原始可见度块与服务端输出的逐策略计数对照。
- `evidence/default_before_after.json`、`evidence/comments_before_after.json`、`evidence/fogengine_vs_default_bbox.json`：前后截图比较数据。
- `evidence/wrong_attribution_lines.txt`：规范与注释中每一处旧归属/旧命名的行号清单。
- `results/*.json`（4 次截图的完整记录：默认基线、默认注释候选、`?fog=engine` 基线、`?fog=engine` 注释候选），`shots/*.png` 截图。
- `scripts/`：`capture.mjs`（单实例无头 Chrome，私有 server，截图+记录错误）、`decode_vis.py`（解原始可见度块计数）、`check_api.mjs`（私有 server 取 `/api/visibility` 计数）、`r30_lib.mjs`/`transport.mjs`（只读复制自 r33 merge 的 harness）。

## 运行环境与清理

- 全程只写了 `playback/game-ui/work/r34/fogfix/`；未改 `public/`、`server.mjs`、`work/p1-spec/`，未删除任何文件，未执行 git 写操作。
- 单实例无头 Chrome：顺序跑了 4 次 capture（base-default、base-fogengine、cand-comments-default、cand-comments-fogengine；另有与基线相同的默认候选 `cand-default` 一次），每次结束由 harness 关闭 Chrome 与私有 server；`check_api.mjs` 的私有 server 以 SIGKILL 结束。结束后核对：无本线残留的 headless Chrome 或 `server.mjs --port 0` 进程（宿主近旁其他线的进程未动）。

## 未决与下一步（给 lead）

1. 默认仍无任何迷雾颜色/实体过滤——不是通道 bug，而是整块功能默认关；若要让默认显示迷雾，需按规范补齐颜色层（待合成着色器权重分量的逐行复核）和实体过滤后再切换默认，不能靠改默认开关了事。
2. 规范文字订正：`out/SPEC-corrections.md` 可直接交 p1-fog 线采纳；其中 §3.3 末句通道归属与 FOG-04/05「调色表」定性必须改，否则后来者仍会按错话写代码。
3. 注释候选 `snap-comments/app.js` 可按 PI 决定是否并入正式版（零像素影响）；不并入也不影响正确性。
4. 合成着色器最终两路权重到底取自属性纹理哪个分量仍未定（r33 留的 U-2 残留），这决定颜色层能否开始写。
