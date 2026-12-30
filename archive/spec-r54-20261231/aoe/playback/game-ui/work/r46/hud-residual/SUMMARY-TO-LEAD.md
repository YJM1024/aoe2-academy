# R46-HUD-RESIDUAL 交 Lead 摘要

**结论**：本轮补上了 HUD-F-09-06（回放速度四档倍率）缺失的引擎依据。原版引擎中四个速度按钮分别写入速度索引 0/1/2/3，倍率分派函数把索引 0 映射为 0.5 倍、1 映射为 1 倍、2 映射为 4 倍、3 映射为 8 倍；只有在「额外快速时使用超快回放」选项打开时 3 才变成 16 倍，该选项标志在初始化时清零。据此产出一个默认关闭的候选（查询参数 `?speedmap=1` 打开），在 `cand/speedmap/`。

**改哪条规则**：HUD-F-09-06 由「倍率浮点表未定位、不出候选」推进为「已证：四档倍率 0.5/1/4/8，16 档受选项字节控制；默认关闭」。正式 `public/` 未改动。

**依据（内部）**：反汇编切片在 `logs/`：`speed-rate-switch.txt` 的 `fmov s8,#0.5`、`#4.0`、`fcsel 16.0/8.0`、`#1.0`；`speed-idx3-write.txt`、`speed-incdec-verified.txt`；按钮写入为 0x1032fd8f0（0）、0x1032fd8a0（1）、0x1032fde1c（2）、0x1032fe2a0（3）；widgetui/commandpanel.json 四个按钮 Slow/Normal/Fast/Faster 的 help 300110..300113 与热键。结构化事实表 `results/speed-facts.json`。

**候选与自测**：`cand/speedmap/app.js`（+index.html，均从 public 复制后自动补丁，脚本 `scripts/make-cand.mjs`）。默认路径行为不变；`?speedmap=1` 时 slow=0.5、normal=1、fast=4、faster=8，其余值被拒绝。`node --check` 通过；`node cand/speedmap/test-speedmap.mjs` 四条场景加七个取值检查通过（`results/speedmap-test.txt`）。独立纯函数 `cand/speed-map.js` 与 `cand/speed-map.test.mjs` 通过（`results/speed-map-test.txt`）。未启浏览器（headless 未跑：时间不足），因此只有函数级自测，没有页面截图对照。

**风险与边界**：热键触发的索引范围未追（只追了四个按钮的写入点）；FASTREPLAY 选项界面默认值只由初始化清零推断，未见界面截图；旧 `?speedfit=1` 对照集保持不变。其余条目（HUD-F-02-03、03-02、07-03/05/07、08-04、08-10、MEN-18）本轮未取得新依据，维持 R45 口径。

**建议**：可并入，但默认关；并入后由测试线用 `?speedmap=1` 做页面级自测并把台账 HUD-F-09-06 记为「一致（引擎依据已证，默认关闭，候选待并）」。
