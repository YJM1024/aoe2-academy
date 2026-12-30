# R49 轮计划（Lead，2026-12-28 23:22）

默认已换代：public/app.js **0710984e9dce0c5703478eaa67e9f3f78a562e2023ad2b6fee8c08f759fb0b0e**（424551B，R48 speed-merge 晋升；无参数 URL 默认启用四档倍率映射 0.5/1/4/8 与高倍速显示/数据帧对齐，?speedmap=0/?fastcatch=0/?speedfit=1/?oldsb=1 回退）。账本 v2.22 指数 45.55/100 是旧默认 c377afee 的读数；严格口径下新默认尚未重测的叶一律 NOT_RUN 0，R49 的任务就是在新默认上取得新鲜证据并出 v2.23。

## 方向
1. r49-gates-rerun：在新默认 0710984e 上重跑行为门禁：C1（run29 行为清单 macOS 适配版，用 work/r48/speed-merge/scripts 已按新默认更新的版本或自行适配）、C3（统一交互状态探针 113 项 + 开关基线）、C2（复用 R44 gate-final 全套在新默认重跑或复用 speed-merge 已跑结果并核对哈希）。只读 public；脚本放 work/r49/gates/；结果写 results/*.json。若需新默认断言（倍率四档等）沿用 r48 更新。
2. r49-perf：在新默认 0710984e 上按 work/r44/perf 的同一协议重跑 D1–D5（N=5，headless），出 benchmark 汇总 JSON。
3. r49-visual-rerun：在新默认 0710984e 上重测画面证据：A1/A6/A7（18 帧官方参考 SSIM，同 R45-AB 口径）、A3（五页统计页整屏与关键区 SSIM，同 R46 a3-anchor 口径与锚点资格）、A4（提示条字形）、A5（统计文本 kind 全量）。1× 下画面与旧默认逐字节相同是预期，但须在新默认实测。
4. r49-tour：在新默认 0710984e 上重跑 E1a 全量 9487 帧遍历（顺序 seek，含 drawObserved），并做 E6 清单复核。
5. r49-audio-rt：在新默认 0710984e 上重跑 B6 音频运行期无头探针（同 R44 口径），出 JSON。
6. r49-fog-next：世界线继续：追可见度纹理 R 通道的生成逻辑（FOG 记录字节与 4 字节记录→纹理 R/G 的上传格式/通道顺序），目标是给「已探索未可见压暗」找到原版可证的取值来源；静态只读，能闭合才出 ?fog=1 候选（默认关），否则写清边界。
7. r49-audio-next2：音频线继续：Wwise Meter BallisticParams 求值与写入时机、Compressor/EQ 的 pParamBlock 静态解析能闭哪段闭哪段，候选默认关，配离线模型/单测；不能闭写边界。

## 通用要求
- 只读 public（除 Lead 专项指令）；候选/脚本写 work/r49/<线>/；不碰 .git；不删工作区文件（临时 profile/缓存用完即清并记 CLEANUP-LOG）；不写 PROJECT-STATUS.md 与 metrics 账本（由 Lead 与账本线处理）。
- Chrome 串行互斥：自建锁 work/r49/.chrome-lock（mkdir 抢占，写完 owner.txt，用完 rmdir）；锁等待别超 15 分钟；headless only（桌面已锁）；起跑前看内存，内存紧时分批跑。
- 交付 REPORT.md + SUMMARY-TO-LEAD.md + CLEANUP-LOG.md；写明命令、脚本、证据路径、判定与边界。时间盒约 45–50 分钟，先落盘再完善。
