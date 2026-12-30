# R48-HUD-NEXT2 给 Lead 的汇要

- 任务：接 R47 建议，追 `0x103554188` 的 `x19` 对象 `[+0x464]` 记录类型与 `+0x38` 是否 xoffset，续 HUD-F-08-10；有完整依据才出候选（默认关）。
- 结论：**未出候选**。已闭合 R47 第 1 条的「对象类型」一半，未闭合「坐标进入对齐调用链」一半。
  1. **纠错**：R44–R47 日志中的 `#464/#56/#850/#848/#1844` 是十进制打印，十六进制应为 `0x1d0/#0x38/#0x352/#0x350/#0x734`。R47 的 `[x19+0x464]` 实为 `[x19+0x1d0]`，即 R45 已认定的 `BackgroundRight` 控件指针（构造函数 `0x103551314` 存 `+0x1d0`，名字查找 `0x102a8b4ac`，字符串 `0x104241a9c`）。
  2. **`+0x38` 语义已证**：是控件运行时位置 float2 的横坐标（`+0x3c` 纵坐标），不是 JSON 的 `xoffset`。证据：初始化 `0x102a6c324–0x102a6c34c` 拷入参位置对；布局 `0x102a836b0–0x102a8378c` 写 `+0x38` 与 `+0x40/+0x44`、置 `+0x2e8=1`；变更检测 `0x102a728ec–0x102a7295c` 比较 `+0x38..+0x44` 与缓存 `+0x4c..+0x58`；`xoffset` 字符串 `0x1041895ef` 只被序列化器 `0x102a709bc` 一族引用，命令面板 JSON 里仅 `TextOffset` 有该键。动画 `0x103554304` 写回 `(x,y)` 即控件位置。
  3. vtable `0x1049cfae8` 的 `+0x58` 槽是设置器 `0x102a6e73c`（`str s0,[x0,#0x270]; ret`），`+0x20` 为返回 "Anchor" 的 `0x102a6a994`。`0x102a6a760` 无直接调用者，其 vtable 引用点未定位；因此「位置→对齐→屏幕坐标」调用链仍未证，R47 的 xopen/xclosed 数值吻合仍是吻合。`xclip` 的 `+0x54/+0x58` 的绘制期作用点仍未追。
- 交付：`playback/game-ui/work/r48/hud-next2/REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`results/panel-pos-facts.json`、`logs/*.txt`（52 个切片）、`scripts/`（disarm/findref/scan_off）。
- 建议台账：HUD-F-08-10 维持 PARTIAL，note 补「对象=BackgroundRight、`+0x38`=运行时位置浮点对、`+0x464` 为十进制笔误」；未证项同 R47 第 1 条后半与第 2、3 条。
- 环境：纯静态，未启浏览器、未占 `.chrome-lock`、未启原版游戏或 Capture Age、未改 public/账本、未碰 `.git`。
