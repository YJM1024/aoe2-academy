# R40 HUD 计数组件候选报告（r40-hud-counters）

日期：2026-12-28。工作目录：`playback/game-ui/work/r40/hud-counters/`。

## 1. 结论

**部分交付，按证据上线的小改动。** 候选目录 `cand/` 相对当前 public 只改 `app.js` 与 `index.html` 各一处范围，`app.css` 与 public 逐字节相同。已交付三项有明确反汇编或界面定义依据的内容：资源条事件状态机的位与周期更正（CTL-11）、资源条显示契约的纯函数（CTL-10，仅在存在 MIR 报文时产出显示数据）、人口图标顶边按界面定义归位。**核心的「村民数 / 闲置村民数 / 闲置按钮四态切换」未做成界面数值**：原版引擎的显示数据来自「 MIR」消息，而本录像不记录这条消息，复刻端没有任何原版来源可以还原这些数字；按规范不以实体枚举或其他界面推算替代。详见 §3。

- `app.js` SHA256 `41f3d9725f3b9a7543d7612f611d22082bd68aa916e8fcdb87ec217a9f1ddebd`（398,602 B）
- `index.html` SHA256 `8c43948ac41ee4dfbcd4ed5a9bc195ee464dbc2a64a0b2a02125debf95444a21`（19,652 B）
- `app.css` SHA256 `097e7f91480112ed1890b1776ba0c79cdd59b0f279ef74ca89bfabe77094706d`（与 public 相同）
- 完整补丁：`results/r40-hud-counters.patch`（98 行）

自测：`node --check cand/app.js` 通过；`scripts/unit_counters.mjs` 纯函数单测 14/14 通过（`results/unit-counters.json`）。**未跑**浏览器 36 项冒烟与截图对照（时间预算用于证据核对，见 §4）。

## 2. 逐项规则与依据

### 2.1 CTL-11 资源条事件状态机（已改，依据反汇编）

依据 `work/p1-spec/p1-controls/evidence/disasm_resourcepanel_queue.txt`：

- 0x10362b574（ctor）：`orr x1, x8, #8` —— Idle 按钮（对象 +0x250）状态字常态为 8。原实现把常态写成 0，错。
- 0x10362b8d4（StopPopFlash 分支）：`str wzr,[x19,#0x2d0]` 清闪烁到期，并对 Idle 状态字 `orr x1,x8,#8` 回收至 8。原实现清成 0，错。
- 0x10362c6cc..0x10362c6d4：`mov w9,#0x1f4; mov w10,#0xc8; csel w9,w10,w9,gt` —— 未到期（flashUntil−now > 0）周期 200 ms，到期后 500 ms。周期方向原实现正确。
- 0x10362c6f4..0x10362c6f8：`and x9,x9,#~8; ubfiz w8,w8,#3,#1; orr x1,x9,x8` —— 先清状态字第 3 位，再只把商的最低位放到第 3 位；即闪烁只翻转 bit3，且是「替换」不是保留常态的「或」。原实现 `(n & 3) << 3` 会带出第 4 位，错，已改为 `(n & 1) << 3`；`ctlResourceBlink` 无闪烁时返回 8（常态），与引擎无闪烁时不改写状态字一致。
- StartPopFlash（0x10362bb74）：`add w8,w0,#0x4b0` → now+1200 ms，原实现正确。
- LowPopWhileBuildingFlash（0x10362b9b0 / 0x10362c0ec）：`(ms % 2000) < 1000` 得颜色 2，否则 0，写入 PopulationCount 子控件的 +0x88（仅在字节 +0xc0 == 1 时）。纯函数 `ctlResourceEvent` 保留该字段；**颜色 2 对应的材质未证**，不渲染。

对应代码 `cand/app.js:2883-2905`（`CTL_IDLE_BASE_BITS`、`ctlResourceEvent`、`ctlResourceBlink`）；`ctlSelfTest` 增补三组断言（`cand/app.js:2958`）。

### 2.2 CTL-10 资源条显示契约（新增纯函数，未接到渲染）

依据 `playback/ui/work/resourcepanel.json`（BOM）与引擎显示表（0x104a1a668，12 项）：

- 8 个标签：FoodStorage / FoodWorkers / WoodStorage / WoodWorkers / StoneStorage / StoneWorkers / GoldStorage / GoldWorkers / IdleWorkers；Worker 标签与 IdleWorkers 均为 Font0 / PointSize 32 → 16 px、白色、黑描边（Storage 为 17 px）。几何：各资源 Base 的 ViewPort 原点为图标左上角；Workers Label 是 Base 子控件，TopLeft(16,55) 60×32、TextAnchor TopRight → 文字框右缘 = 图标左+76、上缘 = 图标上+55。IdleWorkers 标签 TopLeft(1044,56) 60×32 TopRight → (522,28) 宽 30。
- 显示表 12 项读取的字段偏移与标签顺序一致：偶数项读 +0x258+idx*4（Storage），奇数项读 +0x274+idx*4（Workers）；第 11 项 IdleWorkers 读 +0x274+5*4=+0x288。第 9 项 Population/Workers 是隐藏重复项（更新循环里 `setState 0`）；第 10 项名称指针是空串（占位、从不显示）。**所以界面只该有 4 个资源 Worker 数 + 1 个 IdleWorkers，不存在「人口/工人」那个框。**

新增 `CTL_IDLE_FACES`（四态材质名 IdleVillager{Normal,Hover,Active,Disabled}）、`CTL_RESOURCE_LABELS`（9 个标签几何）、`ctlResourceBarDisplay(mir, st, now)`：无 MIR 返回 null；有则产出 9 个标签文本与 Idle 状态位。`getControlRules()` 增加 `resourceBar / resourceLabels / idleFaces`。对应 `cand/app.js:2906-2936`、`:4960`。

**为什么不画数**：`grep ' MIR'` 扫全部捕获分块无命中；oracle 只有 13 条控件消息，帧流只含帧数据。当前无 MIR 数据源，契约函数返回 null，界面保持原样（不画任何村民/闲置数）——这与原版「无值则状态位 0、控件隐藏」的引擎行为一致，也满足「未证不渲染」。一旦上游接入 MIR 报文解码，调用本函数即可得到显示数据；接入后无需改本函数结构。

### 2.3 人口图标位置（已改，依据界面定义）

`resourcepanel.json` Population Base ViewPort (856,57,86,84) CentreCentre → 左上 (406.5,7.5)；旧 HTML 写 top:9px，改为 7.5px（`cand/index.html:24`）。其余四个资源图标原已正确。

### 2.4 未完成 / 未证清单

| 条目 | 状态 | 缺什么 |
|---|---|---|
| HUD-F-02-03 Workers 四个资源工人数界面显示 | 未显示 | 无 MIR 报文来源；显示契约已备（2.2） |
| HUD-F-02-05 IdleWorkers 数字与 Idle 按钮四态/点亮 | 未显示 | 同上；且「状态位 → 四态材质」映射无证据（JSON 只列 StateMaterials 表），`ctlResourceBarDisplay` 如实返回 `idleFaceUnproven:true` |
| Idle 状态字写入哪一位触发哪张图 | 未实现 | 反汇编只见写位，未见材质选择分支 |
| LowPop 颜色 2 对应材质 | 不渲染 | 颜色状态 -> 材质未证 |
| 资源条闪烁视觉（按钮明暗） | 不渲染 | 同上，状态字已按引擎修正 |
| 浏览器冒烟 36 项、18 帧截图 diff | 未跑 | 本轮预算用尽；改动只触及未被默认渲染路径调用的纯函数与人口图标 1.5 像素上移 |
| AgeTextLabel / AgeUp / AgeBar 的 MIR 来源 `+0x294/+0x298/+0x29c` | 不在本次范围 | 仍按 R39 由研究行进度替代 |

## 3. 对未完成项的判断依据（为什么不用实体枚举）

`replay-format/semantics`：PlayerAttributes 有 `villagerIdlePeriodsTotal / villagerIdleSecondsTotal`（累计统计，非当前值），`civilianPop / militaryPop / population`（无职业分布）。逐帧实体表可按单位状态枚举「当前闲置的村民数」，但原版资源条的这些数字由引擎从内部 MIR 报文填 Label，两者数据来源不同（参考站 Capture Age 的 idleVillager 也是自己算的），按总体原则不得以推算值冒充实测值。故本候选不显示这些数字。

## 4. 文件与复核方式

- `cand/app.js`、`cand/index.html`、`cand/app.css`（`cand/` 是 public 全量副本，除两文件外逐字节同 public）
- `scripts/unit_counters.mjs`：从候选 app.js 抽取 CTL 纯函数块到 vm 执行 14 项断言（含无 MIR 返回 null、MIR 有值时 9 标签文本/几何/隐藏重复项不出现）。运行：`/Users/yangjunmin/.local/opt/node-v26.13.1-darwin-arm64/bin/node scripts/unit_counters.mjs`
- `results/unit-counters.json`、`results/r40-hud-counters.patch`
- 复核：`node --check cand/app.js`；`diff -u public/app.js cand/app.js`；`diff -u public/index.html cand/index.html`
- 清理：已删除 277 MB 的 public 副本 `snap/` 与复制的脚本，无 Chrome 进程启动，无 profile 缓存；已在 `work/r40/CLEANUP-LOG.md` 追加记录。public/ 未改动。
