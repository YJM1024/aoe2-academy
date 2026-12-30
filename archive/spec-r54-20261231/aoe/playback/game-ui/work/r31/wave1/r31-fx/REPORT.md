# R31-FX 动态效果（粒子 / 火星）实现报告

## 1. 结论

本轮把第一阶段规范里**已证实、可直接照做**的粒子与火星规则，全部落成一份可离线核对、可被页面只读查询的规则层；但因规范明确标为「未解」的关键环节（特别是渲染混合方式、粒子由什么单位事件生成、状态与挂点绑定、方向索引）尚未拿到引擎依据，且本机页面数据中目前没有任何粒子定义或图集资源，所以**默认画面保持不变，不接入渲染路径，也没有为任何特效加入未经证实的参数或开关**。已实现的规则以纯函数形式存在，并通过了离线自测（node 语法检查 + 14 组断言全真）。

这项工作对最终目标的意义：它把「原版逻辑已在程序中证实的那部分」固化为网页端可直接复用的唯一规范实现，后续补到未解项后只需在它上面接数据流与绘制，不需要重写规则；同时它明确划出了「现在不能做」的边界，避免用近似观感代替原版依据。

## 2. 依据范围

- 规范唯一有效终版：`work/p1-spec/p1-fx/SPEC-FINAL.md`（FX-01 … FX-23 与 FX-U-01 … FX-U-07）。
- 证据：`work/p1-spec/p1-fx/evidence/`（4 个着色器反汇编、反射表、183 份粒子定义统计、10 个生成调用点）。
- 现状：基线快照复制自 `playback/game-ui/work/r31/base/`（即 R30 晋升后的 `public/app.js` 一致版本，sha256 以基线为准），本目录只在 `snap/app.js` 上做增量修改。

## 3. 规则 → 实现映射

所有实现都在 `snap/app.js` 的一段独立区块内（注释标记 `R31-FX`），并以 `api.getFxRules()` 只读暴露 `{ rules, selfTest }`；不调用任何绘制 API，不改任何默认状态位。

| 规范项 | 内容 | 实现 |
|---|---|---|
| FX-01 | 粒子顶点着色：位置由四行常量缓冲线性组合（x、y、w 三路），输出 (x, y, 0, w)，并把变换后的 x、y 作为第二组贴图坐标 | `fxParticleClip(v, cb)` |
| FX-02 | 片元：先按深度纹理坐标与解码公式做深度比较（保留条件 `v3.y >= 解码深度`），再以图集色乘顶点色（掩码整通道开/关） | `fxParticleDepthUV`、`fxParticleDepthDecode`、`fxParticleDepthPass`、`fxParticleColor` |
| FX-03 | 定义是 53 字段的 JSON（183 份） | 仅以 `FX_RULES` 与注释记录结构事实，不做缺省推断 |
| FX-04 | 帧来源两种：规则图集（AtlasFile + ImageFirst + ImageCount）与散图模板（AtlasImagesRaw 的 Format/First/Last）；ImageAngles/ImageRepeat 属方向与往返语义 | `fxParticleFrameSource(def)`（缺字段返回 `null`、不补默认）；`fxParticleRawName(format, index)` 按 `%0Nd` 零填充；`ImageAngles>1` / `ImageRepeat>1` 不计算（见未解项） |
| FX-05 | 血迹类 5 份用 Sprites 三段 + Emitter；Sprite1/2 是否闭区间、三段如何过渡未证 | `fxParticleStageSummary(def)` 只做原样汇总，不给区间语义 |
| FX-06 | 场景精灵按粒子效果名挂接；回放状态粒子段计数全 0，粒子须由渲染端按定义 + 时间推算 | 文档结论：本轮不消费回放粒子数据；页面暂无定义/图集资源，故不渲染 |
| FX-11 | 火星 VS：`(v1.y·aspect, v1.y)·v1.zw + v0.xy`，方向 = normalize(v0.z, v0.w/aspect)；PS：`t = (a·b)/(b·b)`（分母 0 取 -1）、t 夹到 [0,1] 取最近点、`fade = 1 − (d/(1−v1.x))²`、输出 `fade·v3` | `fxEmberVS(v0, v1, aspect)`、`fxEmberFade(v1, v2)`、`fxEmberColor(v1, v2, v3)`（按指令原样，不做额外钳制） |
| FX-12 | 实例池 16,384、图集 4096²、顶点 65,536×48 字节、索引 0x18000（0x40 成块） | `FX_RULES` 常量 |
| FX-13 | 每帧构建顶点前短路：两指针为空则两计数按 0，均为 0 即不绑定不绘制 | `fxParticleDrawGate(ptrA, countA, ptrB, countB)` |
| FX-15 | 实例池按槽号寻址（步长 0x140），越界无效 | `fxParticleSlotOffset(slot)`（越界 `null`） |
| FX-16 | 每实例每帧两个有效位都为 1 才推进 | `fxParticleAdvanceGate(b24, b25)` |
| FX-17 | 轨迹步三型：等待型倒计时、随机取帧、型 1 回退起始 tick；活动型 `elapsedMs = (tick−start)·1000`、按总时长归一化、寿命/相位两种归一化量 | `fxTrajElapsedMs`、`fxTrajDurationProgress`、`fxTrajWaitCountdown`、`fxTrajPickFrame`、`fxTrajType1StartTick`、`fxTrajLife`（速度 sin/cos 累加、当前帧号等属运行期状态机，本轮只实现已给出的数值公式，不建模整个状态机） |
| FX-18 | 两端着色器逐字节一致 | 文档结论，无代码 |
| FX-19 | 定义表按名线性查找，引用计数 +1；释放 −1，归零摘除 | `fxDefTableFind(table, name)`、`fxDefTableRelease(table, entry)` |
| FX-20 | Spawn 位置边界钳制 `0≤x<宽 && 0≤y<高`，越界返回已有实例 | `fxSpawnInBounds(x, y, sceneW, sceneH)` |
| FX-21 | Timer 三态 0=Real、1=Game、2=Pausable；按选择子索引整数 tick 表与浮点 dt 表（同代码只换索引） | `fxTimerSelector(name)`、`fxTimerSample(selector, tickTable, dtTable)` |
| FX-22/23 | 火星逐帧 spawn 普通粒子；10 个生成调用点（2 读入、1 火星、1 删除同步、6 未归类） | 仅记录于 `FX_RULES.spawnCallSites` 与注释，无代码 |

### 未纳入实现的未解项（未解即不做，不以近似替代）

| 编号 | 缺口 | 影响 |
|---|---|---|
| FX-U-01 | 单位/实体在什么事件（攻击、死亡、火焰、施工）调用生成入口 | 决定粒子何时出现 |
| FX-U-02 | 粒子与精灵/单位状态绑定（触发时刻、受损火焰、初始相位、朝向来源、挂点） | 决定粒子挂在哪、何时挂 |
| FX-U-03 | 混合方式与渲染目标（是否写深度、是否预乘） | 决定画面观感与颜色，网页端为 2D 画布，需先确定混合规则再接入 |
| FX-U-04b | 暂停时哪组时间停、Duration1/2 交替、StartDelay 语义 | 决定暂停与循环时序 |
| FX-U-05 | 火星外层触发与顶点数据来源 | 决定火星生成数量与位置 |
| FX-U-06 | 雾中规则（DisplayInFog/DimInFog/PauseInFog/DisplayInHidden） | 决定迷雾下的显示 |
| FX-U-07 | ImageAngles 逐指令索引公式、图集 rotated 运行时处理 | 决定方向帧选择，不能正确选帧前不应绘制带方向的特效 |

获取途径沿用规范 §4：符号阅读 + Windows 同构/运行时断点（已授权）；不拟合、不猜测。

## 4. 决策记录

1. **默认画面不变、不加开关**：规范未解的混合/触发/绑定项无法保证观感与原版一致，且页面缺少粒子图集与定义数据；按「无引擎依据不得进入正式版本」原则，本轮只提供规则函数与只读接口。R30 的 `?flm=1` 火焰层保持默认关闭，不做任何改动。
2. **只读接口 `api.getFxRules()`**：返回 `FX_RULES`（闭合后的只读常量对象）与 `fxSelfTest()` 结果，便于后续轨道/自测核对；不引入副作用。
3. **缺字段返回 `null` 而非补缺省值**：`fxParticleFrameSource` 对缺少 ImageFirst/ImageCount 的定义（血迹 5 份、ground_strike）返回 `null`，`fxParticleStageSummary` 对非 Sprites 定义返回 `null`，`fxTrajLife` 对未知 mode 返回 `null`。依据：规范未给出这些字段的默认值，补默认值等同猜测。
4. **火星片元不做额外钳制**：按反汇编逐指令实现（含分母为 0 取 −1、与 t 夹到 [0,1] 对应的三段 `movc`，以及 `fade` 不截断），返回负数与原版一致地留给下游混合；混合规则未解（FX-U-03），因此只返回公式值、不决定颜色截断或 alpha 处理。
5. **状态机不整体建模**：FX-17 中速度累积到位置、当前帧号写入绘制列表、活动标记等属于运行期循环，必须与 FX-U-01/02/03 一起才能成为可运行的粒子系统；本轮只实现已逐字证实的数值公式，避免在没有触发与绑定规则时写出看似可跑、实无依据的模拟。
6. **着色器/图集资源核对**：本机原版资源中 173 份带图集帧区间的定义全部能在图集描述中找到对应帧（未发现越界）；4 份散图模板与 5 份血迹 Sprites 定义、1 份 ground_strike 按规范原有结论记录。该项只是为后续资源接入做的只读核对，不改变实现。

## 5. 文件变更（仅本目录）

- `snap/app.js`：在 `drawFlmOverlay` 之后（常量区之前）新增 `R31-FX` 规则区块（`FX_RULES` + 25 个纯规则函数 + `fxSelfTest`）；在 `api` 对象中新增 `getFxRules()`。其余文件与基线一致。
- `tools/fxcheck.mjs`：离线自测脚本，提取该区块在 Node 中执行 `fxSelfTest()`，结果写入 `tools/fxcheck.out.json`。
- 未改动 `public/`、未启动浏览器/游戏、未删除任何文件、未提交 git。

## 6. 自测记录

- `node --check snap/app.js`：通过（无语法错误）。
- `node tools/fxcheck.mjs`：14 组断言全部为 `true`（`fx01`、`fx02`、`fx04`、`fx05`、`fx11`、`fx11body`、`fx12`、`fx13`、`fx15`、`fx16`、`fx17`、`fx19`、`fx20`、`fx21`），`ok = true`（所有断言由结果自身计算，非写死）。
- 火星片元按反汇编三段 `movc` 复核：`v1.x=0.5` 时，`v1.z=−3` 得 t>1、最近点取 −c=−0.5、d=2.5、fade=−24；`v1.z=2` 得 t<0、最近点取 c=0.5、d=1.5、fade=−8；`v1.z=0.5` 得 t=0、d=0、fade=1；`v1.z=0、v1.w=0.25` 得 t=0.5、最近点 0、fade=0.75、乘顶点色 2 后为 1.5。自测最初按「不夹 t」写错边界期望值，复核后已按真实公式改正为 −24 / −8 / −8。
- 深度比较边界：`v3.y=0.8` 通过、`0.78` 不通过（解码值 0.78759…）。
- 边缘值：`fxParticleSlotOffset(16384)` 与 `(−1)` 返回 `null`；`fxParticleFrameSource({AtlasFile:'a.dds', Type:'Once'})` 返回 `null`；`fxDefTableRelease(table, null)` 返回 `−1`；`fxSpawnInBounds(10,0,10,10)` 为 `false`、`(0,9.999,10,10)` 为 `true`。
- 对照基线：`diff` 后仅新增 171 行（规则区块与 `getFxRules` 一处），无删除或改写原有代码。

## 7. 下一步与交接

- 交给后续轨道/审核：规则区块位置在 `snap/app.js`（`drawFlmOverlay` 之后、`const ST` 之前），`api.getFxRules()` 在 `api` 对象末尾附近。
- 待未解项（FX-U-01 … FX-U-07）补证后再接入：先补 FX-U-03 混合与渲染目标（决定网页 2D 画布如何合成）、FX-U-01/02（生成事件与挂点）、FX-U-07（方向帧），再把 183 份定义与图集资源接入页面数据；届时本区块的纯函数可直接复用，无需改规则本身。
- 本轮不产生任何对用户可见的画面变化，故不需要对照实验。
