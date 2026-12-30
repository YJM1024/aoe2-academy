# R36-HUD 候选 C 门禁交付说明

候选目录：`playback/game-ui/work/r36/hud/results/candC/`
快照目录：`playback/game-ui/work/r36/hud/snap/cand/`（逐字节相同）

进入默认版本的文件（仅以下三个文件相对 snap/base 有改动，其余文件与 snap/base 相同）：
- `app.js`  sha256 `cb10be6da5d2b3fd86b9d1fc4016033547ace53128d60d3d2f8c1a249d9e3562`
- `app.css` sha256 `8c4cb97c2218f3e5850efe8592699e51938e2b36e0f2912df4767b57b92ee392`
- `index.html` sha256 `8e24cd990906c81f531f1257d84c64d3c3ac69789ddbeea7a1959eff6d434340`

基线（snap/base）：app.js `9350b540a50dd72c55ac373b267f5a53fc410e43b3de286e669cd11c837d0202`，app.css `5308ad1fddcc70888447fd634d093bd25cf0bbd1dd241b3471b395f79cb0c1ac`，index.html `9c92e39a100cf2b5dc4fef5ff5c1c029989423003f724bdccd71a29266ce0ba1`。
补丁（相对基线）：`app.js.diff`、`app.css.diff`、`index.html.diff`。
汇总哈希清单：`../sha256-manifest.txt`。

证据：
- 18 帧评分：`../r36-score-candBC.json`（old / candB / candC 同环境）；抓图：`../r36-capture-candC.json`（18 条，0 失败/异常/控制台错误）。
- 功能自测：`../r36-smoke-candC.json`（10/10 断言通过）。
- 报告：`../../REPORT.md`。
