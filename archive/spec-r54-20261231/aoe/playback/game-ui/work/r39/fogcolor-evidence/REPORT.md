# r39-fogcolor-evidence 取证报告

日期：2026-12-27（CST）· 轨道：`r39-fogcolor-evidence`（树 `tree-6ea798a7a5b603dd`）
状态：只读取证（macOS 版可执行文件反汇编 + 游戏自带数据），未启动原版游戏，未做运行期抓取，未改 `public/`，未提交 git。范围按 lead 2026-12-27 22:24 的收敛指令：W-03、W-04、COL-16、W-75，每条给「已证 / 未证」与证据文件；候选按证据情况决定是否给出。

## 一、结论摘要

1. **W-03（迷雾颜色表）已从「调色表」改判为「水体类型记录」，已证的部分足以定论；七档类别名与三字段到通道的顺序已定，未证的只剩「这条记录在游戏里被称作什么」与「哪条水体类型被当前地图选中」两项语义命名。** `0x103245a00` 返回的不是 7 类颜色行，也不是什么迷雾调色表；它是 21 条、每条 `0x120` 字节的水体类型记录（索引取 `[地形对象+0xec]`，默认 0 即 `water_def.json` 的 `water_types[0]`），记录内 `+0x18` 起是 7 档（land / walkable / shallow / normal / deep / ocean / shoreless）× 3 个 32 位字段，分别是 reflectivity（反射率）、height_mult（高度倍率）、opacity（不透明度）。**表里没有任何 RGB 颜色值。** 真正决定迷雾颜色的是另一处：颜色校正预设 `Default` 的 `fog_tint_color = [0.25, 0.25, 0.25]` 等字段（着色器常量 `g_FogTintColor` 等，r33/r34 已证）。三字段到纹理通道的顺序已证：reflectivity → 字节 0（属性 R），height_mult → 字节 3（属性 A），opacity → 另一块类别缓冲（不在 RGBA 纹理内）；字节 1（属性 G）是可见码，由编码表写入。公开默认 `public/app.js` 的 `WATER_DEFAULT`（第 278–291 行）已按此订正并逐项等于游戏数据，无需新增候选。
   - 全部 21 条水体类型 × 7 档的静态数值已写入 `evidence/water_def_table.json`（来源 `water_def.json`，与指令读取路径逐项对应）。Default（索引 0）七档：land(0,25,0)、walkable(64,255,24)、shallow/normal/deep/ocean(144,255,32)、shoreless(64,255,10)，括号内为 reflectivity / height_mult / opacity。
   - 已证：取表函数返回 21 条 × `0x120` 字节、类别步长 `0xc`、字段偏移 `+0x18/+0x1c/+0x20`、写入路径（`ldp w9,w10,[x8,#0x18]` → 字节 0 与字节 3；`ldr w8,[x8,#0x20]` → 类别缓冲）；字段名来自解析函数旁的字符串 `reflectivity` / `height_mult` / `opacity` 与存储顺序对应（r33 round5，本轮复核指令）。
   - 未证：7 档名称的语义（游戏数据用 `water_types_def` 内嵌字段名给出，是数据侧命名）；哪一条水体类型会被某张地图选中（由 `[obj+0xec]` 决定，多数情况 0）。
   - 结论对 FOG-04/05 的影响：规范原措辞「状态→颜色表」不成立，应按 r33 订正；本轮不改规范文本。
2. **W-04（可见度返回码与标志字节）条件式已证，业务命名未证。** 四个返回码 0 / 0x40 / 0xF / 0x80 在 `0x10340e100` 与 `0x102fb2c04` 的判定已逐条核对（本轮取回反汇编），0x40 的唯一来源 `0x102fb2c04` 已核对：全局开关 `0x1033888d4` 非零且地图字节 `[map+0x5fdc]` 位 0 为 1 时返回 1，查询函数据此给 0x40 并绕过记录位。两个玩家掩码 `[world+0x1a8]`、`[world+0x1b0]` 与 64 位格记录的 50 位域交集条件已证（0x1b0 命中即 0xF，0x1a8 命中只到 0x80，两者不对称）；地图浮点 `[map+0x32c]` 截整 −2→0xF、−1→0x80 已证。**仍未证**：0x1a8 / 0x1b0 分别代表哪组玩家（谁是「本地玩家」、谁是「盟友/队伍」），`0x1a8/0x1b0` 的语义命名，`map+0x5b81/0x5b82` 两个强制旁路开关的业务含义（谁在什么时候写 1），`[map+0x32c]` 的 −1/−2 由谁写入，0x40 的分支运行期是否可达。这些只有运行期六态对照（自己视野 / 盟友视野 / 已探索不可见 / 从未看到 / 全图观战 / 回放观战）读同格返回值并对照掩码值才能定名。
   - 本轮静态扫描补充：全可执行文件里 `#0xb81/#0xb82/#0xfdc` 形式的访问只有 7 处；`0x10340e160/0x10340e184` 是查询函数的读（`x9 = map+0x5000` 后加 `#0xb81/#0xb82`，即等效 `map+0x5b81/0x5b82`），`0x102fb2c24` 是 `[map+0x5fdc]` 的读，未找到对应写点（写入可能通过寄存器基址或非立即偏移）。掩码写点集中在 `0x1020bda04` 一带等宽清零/初始化（`stp xzr,xzr,[x21,#0x1a8]`），语义未定。
3. **COL-16（19 套颜色预设的选择规则）规则已证，本录像用哪套未证。** 已证：19 套预设的顺序即 `colorcorrection.json` 的 `correction_types` 列表（Default、Autumn、Winter、Jungle、Desert、Night、Evening、Spring、Savannah、Arctic、Rainforest、Swamp、Steppes、Misty、Summer、Murky、Brumous、Twilight、Darkness），`colour.inc` 里 47 处 `COLOUR_MOOD n /* Name */` 的索引与该列表逐项同名（已用脚本核验，`evidence/colour_mood_map.json`），所以脚本里的「心情编号」就是预设下标。选择入口：地图脚本 `color_correction` 指令——`Seasons.rms` 第 258 行 `color_correction COLOUR_MOOD`，`F_ColorCorrection.inc` 按地图类型 PH_* 映射到 CC_* 常量（PH_DESERT / PH_AFRICAN / PH_AFRICAN_B→CC_DESERT(4)；PH_TROPHICALSOUTH / EAST→CC_JUNGLE(3)；PH_AUTUMN→CC_AUTUMN(1)；PH_FROZEN→CC_WINTER(2)），常量值在 `includes/constants.inc`。其余脚本按 `colour.inc` 的气候带与季节规则赋值。
   - 本录像的回放头（解压后的字符串）引用 `SUBSCRIBEDMODS:RANDOM_MAPS:ES_Seasons.rms:409484_Legacy ES Maps:true`；该脚本定义 `PALAEARCTIC_EUROPE_TEMPERATE` 并设 `SEASON_RANDOM`（四季各 25%），四季分别映射到 COLOUR_MOOD 7（Spring）14（Summer）1（Autumn）2（Winter）。因此**本录像的预设是这四套之一，由地图生成时的随机季节决定**；回放头里没有 `colorCorrectionType` 字段可读（实测无此 ASCII 串），静态无法确定具体哪一套。这是 COL-27 / COL-U-07 的残余；需运行期读当前预设索引（对象 `+0x2dc` 或 `0x102907008` 取项）或读对局结果文件的 `colorCorrectionType` 字段。
   - 已证：Default 的雾相关字段 `fog_tint_color [0.25,0.25,0.25]`、`fog_seen_land_mult 0.5`、`fog_default_resolution [1920,1080]`、`fog_cell_size 2`、`fog_anim_speed 7500.0`、`distance_fog_visible_intensity 0.25`、`distance_fog_color [0.25,0.25,0.25]`（`colorcorrection.json`，网页副本 `public/colorpresets.json` 同值）。
4. **W-75（lightMaps.dat 用途）仍未证。** 文件 73,800 字节 = 18 块 × (uint32 4096 + 4096 字节 64×64)，取值 0..8，直方图每块近似二项分布；本机可执行文件的字符串里没有 `lightMaps` / `lightMaps.dat` 文件名（ASCII 与 UTF-16 都查过），安装目录 `resources` 下二进制搜索也无引用。无法把它连到某个函数或预设，**不得作为光照输入写入规则**。可能的下一步只有运行期：在文件读取/资源加载层下断点，或在内存里搜索该 4096 字节块特征。

## 二、证据文件（均在本目录 `evidence/`）

| 文件 | 内容 |
|---|---|
| `water_def_table.json` | 21 条水体类型 × 7 档 × 3 字段的完整导出；`note` 写明取表含义 |
| `disasm_accessor_103245a00.txt` | 取表函数 `0x103245a00` 反汇编（返回 21 条 × `0x120`，−1 取末条） |
| `disasm_vis_upload_10323ab48.txt` | 逐格归类与写字节：类别 0..6 判定调用、`0x18/0x1c/0x20` 三字段写入 |
| `disasm_vis_encode_10295f024.txt` | 可见度编码：0x40→0x70/0x70，其余非零→0xFF/0x00，0xF→0xFF/0xFF，0→0/0 |
| `disasm_vis_query_10340e100.txt` | 查询函数完整反汇编（掩码、强制旁路、map+0x32c、0x40 分支） |
| `disasm_global_visibility_102fb2c04.txt` | 0x40 唯一来源：全局开关 + `[map+0x5fdc]` 位 0 |
| `colour_mood_map.json` | 47 处 COLOUR_MOOD↔预设名核对、19 套预设顺序、脚本指令与常量 |
| `lightmaps-dat-stats.txt` | lightMaps.dat 的 18 块统计（沿用 p1-color 的导出） |

## 三、候选与改动

`cand/` 为空。理由：W-03 的静态可证部分（水体表、字段命名、通道顺序）已经由 r38-fog 订正进入 `public/app.js`（`WATER_CLASS`、`WATER_DEFAULT`、`tableEntry` 字段名）；W-03 的迷雾颜色本身来自颜色校正预设常量，而本录像的预设（COL-16）尚未确定，此时写任何「默认颜色」候选都会变成无依据取舍，违反「不以试凑代替依据」。因此本轮只交证据，不出候选。

## 四、未证清单与建议获取途径

| 项 | 未证内容 | 建议获取方式 |
|---|---|---|
| W-03 余项 | 7 档名称的语义来源（现为数据侧字段名）；选中哪条水体类型 | 运行期读 `[obj+0xec]`；已可接受的数据证据 |
| W-04 | 0x1a8 / 0x1b0 的玩家归属、0x5b81 / 0x5b82 的业务含义、map+0x32c 的 −1/−2 写入者、0x40 可达性 | 在 `0x10340e100` 下断点，六态读同格返回值 + `[world+0x1a8]`/`[world+0x1b0]` 的值 |
| COL-16 本录像 | 实际选中的预设（四选一） | 运行期读当前预设索引（`+0x2dc` / `0x102907008`），或读对局结果文件的 `colorCorrectionType` / `targetColorCorrection` |
| W-75 | lightMaps.dat 的用途与读取者 | 运行期在文件读取/资源加载层下断点，或在内存中匹配该 64×64 数据块 |

## 五、清理记录

见 `playback/game-ui/work/CLEANUP-LOG.md` 的 r39-fogcolor-evidence 条目。
