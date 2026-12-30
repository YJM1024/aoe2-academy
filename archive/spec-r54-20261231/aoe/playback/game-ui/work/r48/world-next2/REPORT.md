# R48-world-next2：可见度纹理上传用的「调色表」到底是什么——静态追到 water_def.json，仍未闭合运行期 w

日期：2026-12-28（Asia/Shanghai）。工作目录：`playback/game-ui/work/r48/world-next2/`。
性质：只读 macOS 版 `Age Of Empires II` 二进制与游戏数据；未改 `public/`、未碰 `.git`、未写 `PROJECT-STATUS` 与 metrics 账本；未启动浏览器或游戏。本轮未出候选（`cand/` 仅 `README.md`）。

## 1. 结论

1. **R47 遗留的「对象 +0xec 调色表」已追到源头：它不是战争迷雾的调色表，而是 `water_def.json` 的水类型表。** 上传函数 `0x10323ab48` 里 `ldr w0,[x21,#0xec]; bl 0x103245a00` 取的是「水类型」数组第 index 项；数组由 `0x1032429c4 → 0x103242c14` 解析 `water_json\water_def.json` 后 `push_back`（元素 0x120 字节），共 21 条（与文件 `water_types` 长度一致）。每项含 `water_type_name` 及 7 行 `water_types_def`（解析循环 `mov w21,#7`，每行 0x68 字节，字段 `height_mult`/`reflectivity`/`opacity`）。**因此 +0x18/+0x1c/+0x20 三处读到的是水类型条目的整数字段（疑似 7 行定义或其后紧随的子结构），不是「状态→颜色」的 RGB。**
2. **+0xec 是一个下标，不是指针。** 唯一写它的是一组自增器（`0x103236674`/`0x1032366dc`: `index+1`，等于 `0x1032459dc()` 返回的条目数时回 0，并顺带把全局 `[+0x88]` 脏位置 1）。`0x103245a00` 的边界检查是 `w8 == -1` 直接返回 base，`w8 >= count` 返回 base，正常返回 `base + w8*0x120`。
3. **4 字节记录的写入语义。** `0x10323ab48` 对每格先分类成 0..6（`w24`），再 `umaddl x8,w24,w27=0xc,x0`，`ldp w9,w10,[x8,#0x18]` → 写记录字节 0 与字节 3，`ldr w8,[x8,#0x20]` → 写第二块缓冲（类别缓冲）。可见度字节 1/2 由更新函数按四值表写入（0→(0,0)、0x40→(0x70,0x70)、0xF→(0xFF,0xFF)、0x80→(0x00,0xFF)），上传不改它们。上传后缓冲区按每像素 4 字节送进纹理 `+0x2f0`（`0x1029618e0` → `0x103441268`，`w6=4`）。
4. **静态仍不能闭合「播放帧为何压暗到 0.698」。** 三件事都依赖运行期取值：`g_FogWeakness`（`cb0[4].z`）唯一静态写点仍是重置 1.515；上传器使用的 `+0xec` 下标当时是多少、对应条目 +0x18/+0x1c/+0x20 的运行时数是多少；纹理通道顺序（字节 0..3 如何对应 R/G/B/A）未坐实。**这三项任何一项不改，?fog=1 的取值就只能靠猜——按总体原则 2 不出候选、不做 18 帧 A/B。**

## 2. 逐项依据

- 取表函数 `0x103245a00`（`logs/tbl_accessor.txt:1–11`）：`ldr x9,[x9,#0xaf8]; ldp x0,x9,[x9,#0x90]`，计数魔法数 `0x38e3_8e39`，步长 `mov w9,#0x120; smaddl x0,w8,w9,x0`；`w8==-1` → `0x103245a44 ret`。
- 上传读表（`work/p1-spec/p1-fog/evidence/disasm_vis_upload.txt:157–165`，`0x10323ad98–0x10323adb8`）：`ldr w0,[x21,#0xec]` → `bl 0x103245a00` → `umaddl x8,w24,w27,x0` → `ldp w9,w10,[x8,#0x18]; strb w9,[x20]; strb w10,[x20,#3]; ldr w8,[x8,#0x20]; strb w8,[x19,x23]`。
- 初始化调用链（`logs/tbl_init_1032429a0.txt`）：`0x1032429c4` 分配 0x438 对象 → `0x103240de0` 构造（`stp xzr,[x19,#0x90]!` 清零数组）→ `0x103242c14` 解析 → `0x103244dec` 读粮文件。`0x103242c14` 开头 `adrp x1,#0x10420c000; add x1,x1,#0x9dd` → 串 `water_json\water_def.json`（`scripts/raw_va_string.py` 读得）。
- 数组填充（`logs/d_103244000.txt` 末尾 `0x103244940–0x103244978`）：`push_back` 每次 `add x0,x19,#0x120`；`0x103245d3c` 扩容按 0x120 步长；拷贝构造 `0x103245e8c` 逐字段拷贝 0x120 字节（含 +0x18.. 的 16 字节原样拷贝）。
- 条目解析（`logs/d_103244600.txt`）：`0x10324465c–0x1032447c4` 依次读 `height_mult`、`reflectivity`、`opacity`（串地址 `0x10420cb94`/`0x10420cba0`/`0x1040fa6`→"opacity"），写入 `umull x8,w26,w25` 索引的数组。7 行循环在 `logs/watertype_parse2.txt:393` `mov w21,#7`。`0x103244600–0x103244654` 是 `water_types_def` 的 name 枚举（land/…/shoreless 等 7 类）。
- `+0xec` 写入者（`logs/scan_ec.txt:3389–3405`，全 .text 扫描，`md.skipdata=True`）：`0x103236674/7c` 与 `0x1032366dc/e4` 为 index 自增并取模，`0x1032368xx` 等为初始化/设置；其它 0xec 命中都是无关结构。
- 纹理上传尺寸与格式（R47 已记）：`0x10295f6a0` 创 建名为 `Terrain visibility texture`（w=W,h=H,format=7,flags=0x17）；`0x1029618e0` 在 `[+0x350]==1` 时把 `[+0x308]` 缓冲上传，传参 `w6=4`。

## 3. 已排除与未证

已排除：
- 「0xec 指向一张 7 类 × RGB 的雾调色表」——它指向水类型数组；类别索引 `w24*0xc` 是在该条目可变长字段区内的偏移，不是独立颜色表。这解释了为何该数组来自 `water_def.json` 而不是 colorcorrection.json。
- 「静态可读到 w 的第二个写点」——本轮未发现；仍只有重置 1.515（R47 结论不变）。

未证（须原版运行期取证）：
1. 上传时 `[terrain+0xec]` 的实际下标与所取 3 个字的值（断 `0x10323ad98`/`0x103245a00` 读寄存器）。
2. 4 字节记录 → 纹理 R/G/B/A 的通道顺序（`0x103441268` 的像素格式细节未逐位核）。
3. `cb0[4].z` 运行时值（播放/暂停两态）。
4. 暂停态参考不压暗的语义（R47 §2.4 未闭合）。

## 4. 本轮产出

- `REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`results/findings.json`、`cand/README.md`。
- `scripts/`：沿用 R47 的 `disasm_range.py`、`read_va.py`、`find_bl.py`；本轮新增 `raw_refs.py`、`scan_offsets.py`、`scan_ec.py`、`resolve_strs.py`、`sso.py`、`strings_fog.py`（均只读、可复跑，用 `aoe/.venv-mac/bin/python`）。
- `logs/`：`tbl_accessor.txt`、`tbl_init_1032429a0.txt`、`watertype_parse*.txt`、`d_103244000.txt`、`d_103244600.txt`、`d_1032450d4.txt`、`d_copy_120.txt`、`d_ctor_103240de0.txt`、`d_parse_typesdef.txt`、`scan_ec.txt`、`scan_offsets_338_308_2f0.txt`、`raw_refs_colortable.txt`、`strings_fog.txt`、`reg_*.txt`、`tex*.txt`（见目录清单）。
- 无浏览器运行、无 Chrome profile，未产生需清理的临时文件。

## 5. 下一步（运行期，一次性打包）

在原版回放（Windows 或 Mac）暂停/播放各取一帧，断 `0x10323ad98` 读 `[x21+0xec]`、返回值 `x0` 处 +0x18/+0x1c/+0x20 三字，同时读记录缓冲 4 字节和纹理 +0x2f0 的对应像素，并在 `0x10343b308`（名 `g_FogWeakness`）之后读 `cb0[4].z`。三组数到齐后即可判定 0.698 是 w 还是水类型条目数值，并决定是否出 `?fog=1`。

## 6. 补记（同一轮内续查，23:14）

- 条目内那三个字的来源已定位为「水类型的数值表」：解析器用 `0xc` 步长、`mov w21,#7`，把 `height_mult`（写 `sp+0x15c+row*12`）、`reflectivity`（`sp+0x158+row*12`）、`opacity`（`sp+0x160+row*12`）三个整数写进暂存结构 `sp+0x140` 的 `+0x18/+0x1c/+0x20` 起 0x54 字节区（7 行 × 12 字节）。证据：`logs/d_parse_a.txt:103242f44–f64`（三个基址）、`logs/d_103244600.txt:1032446cc–d4 / 744–74c / 7b8–7c0`（三处 `str w0,[x9,x8]`）。
- 拷贝构造 `0x103245e8c` 把 `+0x18..+0x6c` 整段原样拷入全局数组条目（`logs/d_copy_120.txt:103245f5c–103245ffc`）。因此上传读 `entry + 0x18 + class*0xc + {0,4,8}` 正好落在该 7 行表上（按写点顺序：偏移 0x18 处为 reflectivity 写入点，0x1c 处为 height_mult，0x20 处为 opacity）。三个字的正式命名对应仍建议运行期对一次表值，但「它们是水类型数值，不是雾 RGB」这一点静态已经自洽。
- 影响：R47/旧规范把这段称为「状态→颜色调色表（FOG-04/FOG-05）」的说法应作废——它读的是水类型的 reflectivity/height_mult/opacity，不应作为雾色来源；本轮据此把 `results/findings.json` 的对应条目改写为已验证项。
