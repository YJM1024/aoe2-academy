# R44 指标账本 v2.20（终版默认 c377afee）— 执行报告

## 1. 结论

- 把严格加权指标账本从 v2.19（默认 494cd0d5）重钉到 R44 晋升后的终版默认 app.js c377afee（419,757 B，HUD-F-10-04 古典五文明时代盾牌并入），产出 `playback/engine-spec/metrics/replica-metrics-v2.20.json`（sha256 5c1f2be8…，615,660 B）。
- 指数 **24.05 / 100**（v2.19 11.79，Δ +12.26）。增量来自对终版默认补齐证据与按固定门槛重新裁定，不是能力跃升，也不是完成度或通过率。
- 硬门 **5 PASS / 1 FAIL / 16 NOT_RUN**；叶 **9 PASS（B6、C2、C3、D1–D5、E6）/ 1 FAIL（C1）/ 23 NOT_RUN**。不可签收。
- 维度：画面 0.00/35（未在终版默认重测）；音频 3.00/25（仅 B6 电子信号）；状态与交互 9.26/10；性能 11.29/15；验收与覆盖 0.50/15。
- verify_v220.py 独立复核 **409/409 项通过**（原始证据重算 + 哈希清单），写出 `v220-consistency-audit.json`。

## 2. 当前默认哈希（R44 晋升 14:01）

| 文件 | 短哈希 | 字节 |
|---|---|---|
| public/app.js（494cd0d5 → c377afee，+21 行） | c377afee | 419,757 |
| public/app.css | 868f40f1 | 29,308 |
| public/index.html | 68584084 | 21,839 |
| public/colorcompose.js | 3f190494 | 15,618 |
| public/colorlight.js | 8a22c920 | 32,653 |
| public/ui-fonts.js | 10f6f4ed | 14,378 |
| public/audio-music.js / audio-game-music.js / audio-volume.js | 7f28509e / 82b0f20e / 599f8baf | 16,073 / 23,454 / 10,781 |
| public/audio-ui-sounds.js / audio-voice.js | b6b728db / ba5b8f1c | 16,747 / 21,332 |
| mainmenu/options/options.js | ebb508e6 | 46,929 |
| server.mjs | a3062f4e | 20,432 |
| data/ui-afri/manifest.json（新增 20 张盾牌） | bf6e03e4 | — |

相对 R43 默认，只有 app.js 与 data/ui-afri 变化：app.js 仅 3 处改动 + r44ShieldSrc，`?classicshield=0` 回退。旧默认 494cd0d5 备份与候选快照保留在 work/r44/merge-hud/ 下。晋升后 verify-hashes exit 0：evidence 159 条 + deliverables 3,475 条（登记 3,316 行，目录展开后 3,475）合计 3,634 条，0 坏 / 0 缺 / 未覆盖 0；实服 54420 34 文件与盘一致（`v220-verify-hashes.log`）。

## 3. 计分口径（不改权重/公式/门槛）

- 权重 35/25/10/15/15；33 叶 / 22 硬门结构不变；threshold_changes 空。
- 只计在终版默认 c377afee 上实测的证据。v2.19 及更早读数只留在各叶 boundary 作参考。
- **C1（FAIL，部分分 4.25926）**：run29 macOS 适配清单在 c377afee 上 0 FAIL、0 控制台错误；总 73 项 = 65 PASS / 0 FAIL / 8 N/A；主线 54 项 = 46 PASS / 0 FAIL / 8 N/A；补充组（新引擎/画布行为替代覆盖）19/19 PASS。门槛文字仍为「49/49 通过（0 失败）」，字面不可达：原 49 项中 9 项是对已移除 HTMLAudioElement 预览的断言（由 14 项新引擎检查替代，全 PASS），另 8 项 N/A 为画布计分板/时钟形态。按 v2.17 先例（N/A 与无对象项按样本计比例），ratio = 46/54 = 0.851852，5 × 0.851852 = 4.259259 → 记 FAIL 部分分；**无功能失败或回归**。若账本认为异口径样本不可替代，C1 应为 NOT_RUN 0（指数 −4.26）。
- **C2（PASS，2.0）**：c377afee 上完整门禁集 21 项全 ok，517 项检查 516 PASS / 0 FAIL / 1 N/A。r1 三条失败均为旧脚本写死的晋升前默认行为（地形 UV 实验关、近似精灵层关、主菜单默认关），r2 把这三条断言改为当前已晋升默认并保留回退检查后复跑 0 FAIL，r1 旧脚本旧结果原样存档。
- **C3（PASS，3.0）**：统一交互状态探针 113/113（13 分区全 ok、errors=[]）+ 顺序控制 11/11（0 异常）；逐项与首轮 494cd0d5 一致，20 张抓图逐字节同。
- **D1–D5（PASS 3.286212 / 1.0 / 1.0 / 5.0 / 1.0）**：N=5 可用运行（headless Chrome GPU ANGLE Metal、1920×1080、40 s 播放窗），trueDraw 7.256/7.204/7.172/7.233/7.247 ms，中位 7.233 → D1 余量分 33.3/(33.3+7.233)=0.821553×4=3.286212；每轮 6 个完整 6 s 窗口最低绘制 360 次（D2）；activePaintRate 最小 0.9158（D3）；rAF p50/p90 均 16.7 ms（D4/D5）。
- **E6（PASS，0.5）**：清单独立复核 exit 0，3,634 条 0 坏 0 缺，未覆盖 0。
- **B6（PASS，3.0）**：c377afee 上运行期探针 18/18：无手势 AudioContext 时钟推进 1.2053 s；真实点击起播 map 配乐 tap 27 分块全部有信号（RMS −29.03 dBFS、峰值 0.1968）；界面点击非静音；六事件帧 18 条派发全 playing、24 次播放 24 个非静音 tap、四键全覆盖；7 档音量实时增益与预测逐点一致（|差|<0.01 dB）。但证据是 headless `--disable-audio-output` 空接收端电子信号，不是声卡输出，不是听感签收 → E3 听感门仍 NOT_RUN 0。若要求有头/有声输出，B6 应记 NOT_RUN 0（指数 −3.0）。
- **B1–B5b 仍 NOT_RUN 0**：B1 口径不符（默认路径只播 map 配乐与语音事件，不逐个播 324 候选；v4 网络 844 响应中 /audio/sfx/ 0、/audio-web/ 0）；B2/B3a/B3b/B5a/B5b 未测；B4a 的 4/4 只是预览配乐非默认路径 4 首 BGM；B4b 是旧默认上候选级全时长非静音（v3），非事件触发链路、非当前默认。
- **A1–A7 全部 NOT_RUN 0**：未在 c377afee 上重测参考 SSIM；18 帧抓图相对上一默认逐字节同（样本不含古典文明），不等于与参考图对照。

## 4. 维度得分

| 维度 | v2.19 | v2.20 | 说明 |
|---|---|---|---|
| 画面 | 0.00 | 0.00 | A1/A3/A4/A5/A6/A7 未在终版默认重测 |
| 音频 | 0.00 | 3.00 | 仅 B6 电子信号 PASS 3.0；其余 NOT_RUN |
| 状态与交互 | 0.00 | 9.26 | C1 4.25926 FAIL 部分分 + C2 2.0 + C3 3.0 |
| 性能 | 11.29 | 11.29 | D1 3.286212 + D2 1 + D3 1 + D4 5 + D5 1 |
| 验收与覆盖 | 0.50 | 0.50 | E6 0.5 |
| 合计 | 11.79 | **24.05** | Δ +12.26 |

## 5. 逻辑台账更新（单独记录在 logic_consistency_r44，不折合数值叶）

- 351 条重基到 c377afee：ALIGNED 93 / PARTIAL 131 / ABSENT 76 / UNPROVEN 40 / OPTIN 9 / CONFLICT 2；577 处 public 行号引用有效。第一步逻辑验收仍不能整体通过。
- 本轮改判：SP-21 PARTIAL→ALIGNED（lite 主图页无非 0/255 alpha，硬切逐像素等价）；HUD-F-10-03 ABSENT→ALIGNED（六古风文明时代名按原版数据表，静止/升级同源）；COL-22 ABSENT→PARTIAL（19 套预设 0 差异，默认只取 Default，无切换规则）；TER-18 ABSENT→PARTIAL（134 条地形表，75 张贴图仍缺）。
- HUD-F-10-04 由「缺失」改为「逻辑依据已证 + 已接入默认 14:01」：盾牌材质名 = 界面风格 + 该风格所属时代的盾牌材质 + 状态；五古典风格 20 张原版 Normal 图入 data/ui-afri；边界：未做含古典文明录像的页面实看，属第二步对照。
- HUD-F-08-10（命令面板收拢链路）与 HUD-F-09-06（速度档倍率表）已定位函数与字段，仍缺运行期常量；SP-17/SP-19/SP-31 只取证未接默认；COL-14 水高光公式修正；COL-01/TER-01 仍 CONFLICT（?compose=1 才开）；MUS/VOI/SFX 相关条目补运行期首轮电子信号实测（null sink，非听感）。

## 6. 未完成 / 后续

- 与参考图的 SSIM 对照（A1/A6/A3/A4/A5/A7）与统计页重拍；含古典文明的页面实看。
- 全量 9,487 帧顺序遍历 E1a、逐帧像素 E4、逐像素全片 E1b、E2 音画全链、E3 听感签章、E5 参考素材审计、D6 真机签章、D7 golden。
- 音频 B1–B5b：默认路径候选播放、44 事件全量触发时刻与候选对拍、有头 4 首 BGM、混音能量。
- COL-01/TER-01 统一合成候选仍默认关闭，需运行期 FrameCapture 证实混合索引。
- 账本是证据强度加权和，不可签收；v2.19 及以前读数已全部退出计分。

## 7. 产出

- `playback/engine-spec/metrics/replica-metrics-v2.20.json`（sha256 5c1f2be8…）
- `playback/engine-spec/metrics/apply_r44_overlay_v220.py`（sha256 68279de2…）
- `playback/engine-spec/metrics/verify_v220.py`（sha256 9da7f0a9…）
- `playback/engine-spec/metrics/v220-consistency-audit.json`（409/409）
- `playback/engine-spec/metrics/v220-verify-hashes.log`（exit 0）
