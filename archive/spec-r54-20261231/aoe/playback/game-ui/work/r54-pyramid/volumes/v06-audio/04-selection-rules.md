<!-- r54:nav:start -->
# P07 §5 游戏本体的选择规则

> r54 金字塔篇文件 · **V06-C04** · 所属卷：[V06　声音：配乐、音效、语音与混音](README.md)
> 原文逐字保留、未改写：src 载荷块内为源文件原始字节；导航、来源指纹与篇尾链接由 `scripts/build_pyramid.py` 生成。

**来源指纹**

| 项 | 值 |
|---|---|
| 源文件 | `playback/game-ui/work/r53/console/SPEC-FULL.md` |
| 源文件 sha256 | `f32b2e4c427f540d4b0496b1af370d0c96f8296defab58f1ebf76730b531a5e4` |
| 源行区间 | L1953–L1976（24 行） |
| 原文字节 | 8,836 |
| 本篇原文 sha256 | `cb049ca8114b7ff89c38fd920428108c2cd81fcd8b4ddd1124814bd89b3261f7` |

**定位**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C03](03-soundbank-data.md) · 下一篇：[V06-C05](05-music-voice-ui.md)

**本篇小目录**（按源文标题行；行号为源文件行号，正文见下方 src 载荷块）

- L1953　5. 阶段四：游戏本体的选择规则（变体抽取、随机源、标志、白名单）

<!-- r54:nav:end -->
<!-- r54:src:start -->
### 5. 阶段四：游戏本体的选择规则（变体抽取、随机源、标志、白名单）

这一阶段是「游戏逻辑自己决定播哪个声音」的唯一一段代码，逐指令已证。

| 编号 | 规则 | 依据 | 等级 |
|---|---|---|---|
| AUD-40 | 变体抽取核心 `0x10320cbb0`（入口 `0x10320cd7c`）输入「变体表对象 + 上下文（文明）号」，流程：① 调 RNG 得 15 位 `rand15`；② `roll = rand15 % total_probability`（表头 s16，本机 930 张表全为 100，有符号取模）；③ **第一轮**按文明号取文明专属子表（表头 `+0x28` 起 0x20 字节/组的组表，元素 0x78 字节），遍历累加每项 `percent`（+0x18 s16），`roll < 累计` 命中；④ 未命中则**第二轮**遍历通用列表，**不重置累计和**继续累加、`roll < 累计` 命中；⑤ 命中后若项 `+0x70` 字节==0 → 返回 2（走旧表兜底），==1 → 返回 0 并拷贝项（resource/sound id 在 +0x24，名字等 +0x28..+0x40）；⑥ 两轮不中：奇数→1（停止不播），偶数→2（兜底）。**不得把权重和归一化**：累加的是每项原值、除数是表头。 | `0x10320cbb0` 反汇编（p1-sfx SFX-21；sub/sfx §3.2） | [引擎] |
| AUD-41 | 随机源是游戏自制 RNG `0x102864728`，不是 MT19937：入参指向状态对象（全局 `0x105707000+0xf98`）；`[x0+0x18]` 调用计数 +1；`[x0+0x64]` 是 0..15 的环索引，从 16 字状态数组（`x0+0x24` 起）取 4 个字做移位/异或组合写回两处，返回 `and w20, w9, #0x7fff`（15 位 0..32767）。全程序 240 处调用，不专属于声音；同源也用于「按名随机轮换」（`0x102b0e438`）。**种子/初值写入 code 未定位；是否随回放重置未证。** | `0x102864728` 反汇编（p1-sfx SFX-23/24；sub/sfx §3.2） | [引擎]+[未证] |
| AUD-42 | 变体表数据（DAT `sound_list`，经 `dat-sounds.tsv` 复核）：全表 930 行；有变体项的 439 张、共 5,210 项；352 张各项和 == 表头 100、87 张不等（所以只能按 `roll<累计` 走、不能按比例归一）；文明字段 -1（通用）1,144 项、64 种文明取值（1..63）；`play_delay` 全 0、`cache_time` 全 300000、`total_probability` 全 100。`cache_time`/`play_delay` 是否被消费未证。 | `playback/audio/evidence/dat-sounds.tsv`；sub/sfx §3.2 | [数据] |
| AUD-43 | sound entry 的 flags 字（结构 `+0x10`，32 位；状态里是 u8，两者是否逐位等价未证）：bit0（0x1）= 调用对象类型 `'F'`（0x46）；bit2（0x4）= 事件号在白名单 `0x102b0516c`；bit3（0x8）= 调用方传入非 0；**bit1（0x2）在全文段找不到置位点**。调用方 `0x1030be1a8`/`0x10340e648` 等用 `(flags&6)==2` 判定走 UI/2D 通道（`0x102b07af8(…,7,0)`）。 | p1-sfx SFX-29 / THIRD §1；`0x1034ce5a4`、`0x103399f4c` 等 | [引擎]+[未证] |
| AUD-44 | 模板选择 `0x10320cd7c` 读同一 flags 字：`tst w9,#0xa`（bit1 与 bit3）→ 置位选 0xc56602c8 / source 0xd6736941，清零选 0x62d4b3ec / source 0x7eee6ca3；结果写回输出结构（w9=模板事件号、w10/w9=source id、项 id），交 `0x102b07994` 外源投递。由于 bit1 无置位者，实际只有 bit3 这一路能把模板切到 2D 路。 | p1-sfx SFX-22/29；sub/sfx §2.4 | [引擎] |
| AUD-45 | 白名单 `0x102b0516c`：输入事件号返回 0/1 的树状二分判定（常量上/下界表，`0xb0516c–0xb0528c`），被 17 处游戏逻辑调用，模式是「返回非 0 就置 flag 0x4」。短录像的 44 个事件号全部返回 0。 | p1-sfx SFX-26；`/tmp/sfx-probe-classify.asm`（子线留档） | [引擎] |
| AUD-46 | 实体触发入口 `0x1034ce5a4`（函数名按行为命名，**未获调用点证实**）：w1 = 玩家/作者 id（-1 不限，非 -1 时先比对玩家状态，不等返回 0）；从全局表取对象；`0x102b04e50` FNV-1 → `0x10320cf18` 构造 sound entry；读对象类型字节，==`0x46`('F') 走 `0x1034ce760`（置 bit0；白名单非 0 置 bit2；w20 非 0 置 bit3），否则走 `0x102b0ee90` 构造参数、事件 `0x4f097d24`（或 `0x50097eb7`）→ `0x102b04914`。**该函数与 `0x10320cd7c` 都没有直接 BL 调用者、无 8 字节指针**；已知的调用者是观察者/回调式结构（`0x1030be19c`、`0x1030d92b8`、`0x10340e63c`、`0x102940c50/d50/dc0`、`0x10292fb28`、`0x1032d1e88`），同一类 sound entry 的另一组使用者。**触发时机未证，不得写成「动画帧到点即播」。** | p1-sfx SFX-27/30；sub/sfx §3.3 | [引擎]+[未证] |
| AUD-47 | 投递通道：`0x102b07af8` 是 `0x102b07994` 的跳板（w3=0）；`(flags&6)==2` 的调用方走 UI/2D 通道 7。哪些 flags 组合走 3D 定位、哪些走 2D —— 从选择器看是 bit3 决定模板（3D 占位 vs 2D 占位，AUD-36），但入口到选择器之间的 flags 传递链未完全闭合。 | p1-sfx THIRD §1；sub/sfx §2.4 | [引擎]+[未证] |
| AUD-48 | 事件触发来源（数据面）：图形级 `Sprite.mainSoundEvent`（`wwise_sound_id`）与 `Sprite.soundList.frame0/1/2 → event0/1/2`（动画帧位至多 3 个）；对象（DAT）`sound_event` 字段（selected / created / damage / death / command / move / gather / deposit / construction / openClose …），每个为三字段 `SoundEvent{eventId u32, flags u8, soundNum i32}`。短录像 9,487 帧统计：44 个事件号、419,313 条原始槽位、52,649 条去重（25 个仅 soundList、11 个仅 mainSoundEvent、6 个两者皆有、2 个对象字段），flags 全为 1。**这些字段只能说明「状态上可触发」，真正调用入口的时机未证。** | p1-sfx SFX-10/11/14/31；sub/sfx §3.4 | [数据]+[未证] |
| AUD-49 | 变体文件名（DAT sound_list 项的 filename 去 `.wav`）→ 外部源实例（`sourceID`）：直接算 FNV-1（小写、带/不带 .wav 各 4,416 个）对 36 个外源 sourceID 命中 0 → **不是哈希映射**，是运行时按名字查表/命名对象，机制未证。 | sub/sfx §2.4 | [未证] |
| AUD-50 | 文明 Switch（组 `1977672554` = FNV1("Civilization")）：Base_SFX 有 40 个用该组的 SwitchCntr（64 个开关值、默认 229411992=britons），经 Play 可达，其中 7 个是 DAT 的选中/训练声音事件（如 349416654、594398359、813167782）→ **单位选中语音按文明切换变体**；Base_Civilization_Music 的 `Play_Civilization_Jingle` 也走该组。全库 41 个用该组的容器（40 + 1 jingle）。 | `sub/voice/evidence/switch-containers.json`、`switch-group-reach.json`、`unit-voice-map.json` | [数据] |
| AUD-51 | InputType Switch（组 `0xd6c13b27` = FNV1("InputType")）：在 `en_Base__fc7a7907`（Base_Scenario_VO）有 342 个 SwitchCntr，3 个开关值：Keyboard 1403540682、Controller 1720438449、第三值 639509795 未命名；默认 Keyboard 174 个、Controller 168 个。该 bank 2,464 个事件中 355 个经 Play 可达此开关，2,109 个直连。Base_SFX 无输入类型开关（只有文明组 40 个 + 组 0 一个）；Pompeii_SFX 有 1 个组 812013758。 | `sub/voice/evidence/switch-*.json`；本稿 FNV 复算（0xd6c13b27=InputType） | [数据] |
| AUD-52 | 引擎的「通道」是用途编号 1..11，每条通道有一个在播计数：派发成功 +1、结束回调 −1；查询接口 `IsChannelPlaying` 只供界面刷新使用，**不是限流或优先级**。 | p1-sfx 旧 CONTINUATION §1（指令级）；本轮未重验 | [引擎] |
| AUD-53 | 通道默认事件表 `0x10461cdf4`（11 项 u32，索引夹到 1..11，越界回落到 `0x4f097d24`）存 11 个事件号（第 7、8 项相同）。逐个查 32 个 bank：10 个存在（0x7239f16b、0xf9296ba5、0x66903231、0xfde03cc8、0x979aaec、0xee8a8dbc、0xa1ef52dc、0x4f097d24、0xfc40521 等）；1 个 `0xfb338bb8` 在 Base_SFX 有 1 个 Play 指向 RanSeq 容器但 0 声音叶（idExt=123289202 不在任何 bank）；越界值 `0x4f0d7d24` 不在任何 bank。**该表的触发时机与语义未证。** | `sub/voice/evidence/channel-default-event-table.json`；p1-music MUS-06 | [数据]+[未证] |
| AUD-54 | 语义键入口 `0x102b0580c` 的拼名方式是给传入的语义键加 `Play_` 前缀（6 处 `Play_%s`），拼好后的完整事件名即 `sounds.json` 的 `name` 值（如 `button_select` → `Play_Button_Select`）；表中 name 已含 `Play_` 前缀是拼接结果的存法。 | flow §3.1；`0x102b0580c`；`sounds-json-53.json` | [引擎]+[数据] |
| AUD-56 | 开关组名与键：Init STMG 登记的 4 个 Switch 组 = ambience 85412153、812013758（未反查名）、1977672554="Civilization"、2568714709（未反查名）；InputType `0xd6c13b27` 由代码常量出现（AUD-07）而不在 STMG 表里。组名都用 FNV-1 小写；未反查出的组名不得臆测。 | `results/init-mix-graph.json` STMG；本稿 FNV 复算 | [数据]+[未证] |


<!-- r54:src:end -->
<!-- r54:nav:start -->
---

**导航**：[顶层 INDEX](../../INDEX.md) · [卷 README](README.md) · 上一篇：[V06-C03](03-soundbank-data.md) · 下一篇：[V06-C05](05-music-voice-ui.md)
<!-- r54:nav:end -->
