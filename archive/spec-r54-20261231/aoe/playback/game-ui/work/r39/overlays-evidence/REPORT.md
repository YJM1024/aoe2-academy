# r39-overlays-evidence · R39 叠加层未证项取证结论

- 日期：2026-12-27（CST）
- 范围：血条 256 项色表来源与取值；outline（OV-08）、damage 强度写入（OV-10）、range circle / gather point（OV-12）的定位结果。
- 性质：只读静态分析。分析对象为 Mac 版《帝国时代 II：决定版》主程序（基础地址 0x100000000）与游戏数据资源，未启动游戏。
- 改版：未改 `playback/game-ui/public/`，未提交 git，未产出新的应用代码候选（本轮只产出颜色表数据候选 `cand/hp-color-tables.json` 与证据）。

## 1. 结论

血条颜色的来源已经查清：填充色与底槽色并不是运行时临时合成的表，而是两张固定的「索引表」加上游戏自带的 `original.pal` 调色板。填充索引、底槽索引、外框索引由设置项和玩家编号经 `SetHealthBarColors`（0x10340b2a4）写入实体的三个字段，再由 `SubmitStatusBar` 用 256 项运行时颜色表查出实际颜色。因此「血条颜色无原版依据」这一未证项已经可以关闭；原网页里的三色写法只有玩家 1、2、7 与默认表偶合，不可作为依据。

其余三项本轮没有取得可以写成规范的新证据：遮挡描边的触发条件、受损强度的写入者、射程圈与集结点的几何仍然未证。已复查确认的边界写在 §4。

## 2. 血条颜色（OV-04）已证部分

### 2.1 查找链条

1. `[0x105695e20]` → `[obj+0x318]` → `+0xc`：一张 256 项的 u32 表，长度 0x410（头 0xc 字节 + 256×4）。
2. 表项值 = 传入索引的低 8 位查表后的 u32；若传入索引的高 8 位（alpha）非 0，则用传入的 alpha 覆盖表项 alpha（`orr w8,w8,w9` 处，见 `evidence/orig_SubmitStatusBar_1029145c4.asm` 0x1029145f0–0x102914604）。
3. 表项字节序为 `0xAARRGGBB`（r 在 #16、g 在 #8、b 在 #0、a 在 #24）。

### 2.2 三张索引表的实际值

表地址 | 用途（`SetHealthBarColors` 0x10340b2a4）
---|---
0x104654590（A） | 默认：按玩家编号（`[obj+0x1e0]+4` 的玩家号，无玩家对象时为 -1 → 槽 0）
0x1046545d0（B） | 颜色下拉值 2（同样按玩家编号取槽：`x8 + x9*4 + 4`）
0x104654610（C） | 颜色下拉值 1（同上）
0x104654650（D） | 颜色下拉值 3（同上）

指针表 0x104a0b590 三项依次指向 C、B、D（下拉值 1..3，代码 `sub w8,w0,#1; cmp w8,#2; … ldr x8,[x9,w8,uxtw#3]`）。取槽统一为 `ldrsw x9,[x9,#4]; add x8,x8,x9,lsl#2; ldr w8,[x8,#4]`，即玩家号 1..8 读槽 1..8，无玩家读槽 0（255 白）。

各表 16 个 u32 的完整值与 `original.pal` RGB 见 `evidence/hp-color-tables.txt`；JSON 版见 `cand/hp-color-tables.json`。

表 A 的玩家 1..8 索引：20, 36, 241, 243, 251, 252, 13, 85；对应 `original.pal` 颜色：
`#4a79d0, #ff0000, #00ff00, #ffff00, #00ffff, #ff00ff, #575757, #ffb415`。
表 A 槽 0 为 255（白）。槽 9..15 为填位值（255/13/255…）。

### 2.3 经典模式与常量

`SetHealthBarColors`：可见性设置键 0x49 的值 w20；当 w20==1（经典）时填充=字节 `0x104d38000+0x164`=0xf1=241（#00ff00），底槽=`+0x163`=0x24=36（#ff0000）；否则按表取。字节 `+0x160`=0xff（白，受击闪条填充索引），`+0x161`=0x85（#dfdfdf），`+0x162`=0xf2（蓝），`+0x163`=0x24，`+0x164`=0xf1。

字段写入：[obj+0x638]=填充索引（getter 0x10340b3fc），[obj+0x63c]=底槽索引（getter 0x10340b404；来源全局字节 0x1059ef8f0），[obj+0x640]=第三索引（getter 0x10340b40c）。

### 2.4 `HealthBarDraw` 的提交（0x1030cb434 起，见 `evidence/orig_HealthBarDraw_1030cae38.asm` 370–436 行）

- 主条：读填充索引（`[obj+0x20]` 的实体经 getter）到 w20，读底槽（0x10340b404）到 w0；调用 `SubmitStatusBar`（0x1029145c4）时 w1=w20|0x80000000、w2=w0|0x80000000、w3=0x80000000。即填充与底槽的顶点 alpha 都是 0x80，第三索引为 0（配 0x80 alpha）。
- 闪条：w1 = 字节 `0x104d38000+0x160`（255）|0x80000000，w2 = 0x80000082（索引 0x82=130），w3 = 0x80000000。
- 闪条条件与几何属 OV-05，本轮未复核。

### 2.5 运行时 256 项表的生成

- GUI 对象构造函数 0x102908b20：`mov w0,#0x410; bl new` 新建 0x410 字节对象并挂到 `[obj+0x318]`；循环 w23=0xc..0x40c 步长 4 逐项清零；随后 256 次从 0x105698114（全局颜色结构，__bss，初值 0）读 r/g/b 并以「标志=0 时 alpha 0xff、标志=1 时 alpha 0」装入表项；结尾 `str x22,[x21]`（写 `[obj+0x318]`）。
- 调色板装载器 0x102909b00：读 `.pal` 文本（JASC-PAL 头），每行经 0x1029094e8 解析成 `0xAARRGGBB` 写入 `[obj+0x3a0]`，并测试 +0x318 与 +0x3a0 两张表的间距（`sub x9,x8,x10; sub x9,x9,#0xc; cmp x9,#0x3f`）。若接近（同一对象）则对 0x3a0 表每项 `orr #0xff000000` 强制 alpha=0xff 后复制到 +0x318 表；否则只走向量化拷贝路径。`[obj+0x5a2]=1` 置已加载标志。
- 装载器调用者 0x10378d6e0：先拼出 `.conf` 路径（0x104121f5a=「.conf」），再调 0x102909b00（`ldr x0,[0x105695e20]; bl 0x102909b00`）。另有 0x1033155f8、0x103a29e70、0x103b1316c 三处调用。
- `palettes.conf` 首行 `0,original.pal`；`original.pal`（sha256 08251deb…）256 项，JASC-PAL 头 `0100`，与上表索引逐项核对全部一致（脚本 `scripts/gen_table_evidence.py` 校验）。

**已证边界**：索引→颜色对照和 alpha 归一是代码直读；『装载器确实读取 original.pal 并写入 +0x318 表』由 `.conf` 字符串、`palettes.conf` 内容与调用链共同支持，但本轮没有运行期内存快照，表内容与 pal 文件一致属静态推断。

## 3. 候选数据（未接应用）

`cand/hp-color-tables.json`：含四张索引表的下标、索引、hex 与来源 sha256（主程序 e63b9b09…、original.pal 08251deb…）。本轮未修改 `public/app.js`。若后续接管，可据此替换 `HP_R30.COLORS` 与 `colorUnverified` 跳过逻辑；alpha 0x80 的混合方式仍需与 HUDStatusBars 的混合状态对照后再定。

## 4. 其余未证项的检查结果

- **OV-08 遮挡描边触发**：仍无结论。Mac 程序只有 `OUTLINE_STATE` 断言字符串（0x104e534ee 等）和 RTTI 名，没有可用的符号表；Gi 的扫描（`evidence/str318-all.txt`）只定位颜色表读写。本轮确认 `0x104d38000` 附近的常量与 `0x1059ef8f0` 引用（`evidence/refs-1059ef8f0.txt`，8 处：0x10302f540、0x10305928c、0x1030cbf80、0x1030cc000、0x103400400、0x1034004cc、0x10340b2f0、0x10340b3bc），均为颜色取用，与描边无关。
- **OV-10 受损强度写入者**：未定位。
- **OV-12 射程圈/集结点**：未定位；仅有字符串 0x5246073（DoDrawRangeIndicator）、0x524675e（SetGatherPointForSelected）与 CA 参照反汇编，仍在 `work/p1-spec/p1-overlays/evidence/native/`。

## 5. 文件清单

- `evidence/hp-color-tables.txt`：四表完整值与 `original.pal` 对照。
- `evidence/orig_SetHealthBarColors_10340b2a4.asm`、`orig_SubmitStatusBar_1029145c4.asm`、`orig_HealthBarDraw_1030cae38.asm`：关键函数反汇编（自 p1-overlays 证据复制）。
- `evidence/healthbar-color-constants.txt`：前期常量摘录。
- `evidence/loader-102909b00.asm`、`pal-parse-102909500.asm`、`palette-loader-102909500.asm`：调色板装载与解析。
- `evidence/str318-all.txt`、`xref-guiobj.txt`、`refs-1059ef8f0.txt`：引用点清单。
- `scripts/`：`disa2.py`、`ref89f0.py`、`gen_table_evidence.py` 等复算脚本。
