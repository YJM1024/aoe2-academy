# R49-fog-next：可见度纹理是 16 位/像素，上传格式与通道顺序仍未由静态证据闭合

日期：2026-12-28（Asia/Shanghai，跨到 12-29 00:04）。工作目录：`playback/game-ui/work/r49/fog-next/`。
性质：只读 macOS 版 `Age Of Empires II` 可执行文件与既有规范/证据；未改 `public/`、未碰 `.git`、未写 `PROJECT-STATUS` 与 metrics 账本、未启动浏览器或原版游戏。**本轮未出候选**（`cand/README.md`），未做 18 帧 A/B。

## 1. 结论

1. **新证：名为 `Terrain visibility texture` 的可见度纹理是 16 位/像素（格式 7），不是 32 位。** 创建于 `0x10295f6a0`（W×H，format=7，flags=0x17）；上传经 `0x1029618e0 → 0x103441268`。`0x103441268` 先调 `0x10296c134` 取每像素位数：该函数读表 `0x1046177e8[format-1]`，**format 7 → 16 bpp**；行距 `w5 = (16 × [tex+0x60]) >> 3 = 2·[tex+0x60]` 字节。
2. **因此「4 字节记录 → 纹理 R/G」不是逐字节直拷。** 逐格记录缓冲 `[obj+0x308]` 每像素 4 字节（`0x10323ab48` 里 `x20 += 4`），上传调用 `0x103441268(..., x5=[obj+0x308], w6=4)` 把整块 4 字节内存原样作为 `data` 交给设备层；但设备层按 16 bpp、2 字节步长消费。究竟是 4 字节里的哪 2 个字节（是前两字节 1/2，还是 R/G 取自别的排列）、以何通道顺序成为纹理 R/G，**取决于设备虚函数 `vtable+0x180` 的实现，不在 Mach-O 文本段内**，静态读不到。旁证：shader `t1` 采样出的 `attr.x=R`、`attr.y=G` 是浮点分量，16 位纹理若是 R8G8 类格式则每个分量 8 位，与记录字节 1/2 的 8 位值吻合，但这只是格式自洽性，不能定论字节序。
3. **着色器侧与上传调用点复核一致（沿用并补强 R47/R48）：**
   - `TerrainAttributes_ps`（9–13 行）：`attr.x = sat(2·(R−0.5)+0.5)`、`attr.y = sat(5·(G−0.5)+0.5)`（边界关）；`o0.zw` 来自另一张光照贴图。
   - `CombineTerrainSpriteSMP_ps`（20、47–53、545–549 行）：`t1` 采样进 `r2`，`r2.x=attr.x`、`r2.w=attr.y`；`else` 分支（参考机 Fog/FogBorder 均为 0）`factor = attr.x · ( w + (1−w)·attr.y )`，`w = cb0[4].z = g_FogWeakness`。
   - 编码 `0x10295f0d8` 起：0→(0,0)、0xF→(0xFF,0xFF)、其它非零→(0x00,0xFF)、0x40→(0x70,0x70)，写记录字节 1 与 2；上传 `0x10323ab48` 只用记录字节 0（reflectivity 低字节）、字节 3（height_mult 低字节）与另一块类别缓冲（opacity），**不改字节 1/2**。
4. **仍不能闭合 0.698 的来源，两种字节序都与静态可得的 w=1.515 对不上（纯代数，非拟合）：**
   - 若 R←记录字节 2、G←记录字节 1：码 0x80（b1=0,b2=0xFF）得 `attr.x=1`、`attr.y=0` → `factor = w` → 要 0.698 需运行期 w=0.698，与静态唯一写点 1.515 矛盾；码 0x40 得 `attr.x=0.378`、`attr.y=0.196`，w=1.515 时 factor=0.535（与 0.698 也不符）。
   - 若 R←字节 1、G←字节 2：码 0x80 得 `attr.x=0` → 纯黑，与参考不符；码 0x40 同为 0.535。
   - 码 0xF 两种序都给 1.0；码 0 两种都给 0。所以 0.698 既不是 w=1.515 的直接结果，也不能由 0x40 行（0.535）解释；**只能来自运行期 w、或字节序之外的未读设备层转换（如 16 位打包时做了重排/插值）**，两者都须运行期取证。按「不以试凑代替依据」，不出 `?fog=1`。
5. 其它静态细节：纹理创建器 `0x103440488` 把 driver 返回的 desc 低字拷到 `+0x60`（`0x10343ff6c`），`0x103441268` 的 `0x10296c15c` 判断 `format & ~3 == 0x10`（不是这些纹理），行距走 `2·[tex+0x60]` 分支；`0x103441268` 组 box `{0,0,0,W,H,1}` 调 `vtable+0x180(driver, tex, mip=0, box*, data, pitch, 0)`。兄弟纹理：`Terrain lighting texture` 3W×3H format 7 flags 0x17、`Terrain Water Type texture` W×H format 7 flags 0x16（`0x10295f6a0` 0x10295f6a0–0x10295f7xx）。

## 2. 逐项依据（脚本/日志）

| 事实 | 指令位置 | 日志 |
|---|---|---|
| 可见度纹理创建 W×H format 7 flags 0x17 | `0x10295f69c–0x10295f6c8` | `logs/d_tex_10295f5c0.txt`、`logs/d_texctor_10296bf2c.txt` |
| 上传包装：`[+0x350]==1` 时 `0x103441268(tex,0,0,W,H,[+0x308],4)` | `0x102961920–0x102961940` | `logs/d_wrap_102961800.txt:71–84` |
| 上传函数：`0x10296c134`→bpp；`w21=(bpp·[tex+0x60])>>3`；`w5=w21`（else `w21<<2`） | `0x10344129c–0x1034412c0` | `logs/d_texupload_103441268.txt:14–24` |
| bpp 表 `0x1046177e8[fmt-1]`：fmt7=16 | 表内容 | `logs/fmt_probe.txt`、`scripts/fmt_probe.py` |
| `vtable+0x180(driver, tex, 0, box*, data, pitch, 0)` | `0x1034412c4–0x1034412e8` | `logs/d_texupload_103441268.txt:25–36` |
| 纹理 `+0x60` 来自 driver desc（GetDesc 虚调用输出到 `+0xb4`，低字拷到 `+0x60`） | `0x10343ff6c–0x10343ff70` | `logs/d_texinit_tail.txt:96–97` |
| 着色器 attr 曲线 / else 公式 | 见 §1.3 | `work/p1-spec/p1-fog/evidence/TerrainAttributes_ps.asm`、`CombineTerrainSpriteSMP_ps.asm` |
| 两种字节序的 factor 代数 | — | `logs/channel_algebra.txt`、`scripts/channel_algebra.py` |

## 3. 已排除 / 仍缺

已排除：
- 「可见度纹理会是 32 位 RGBA8，4 字节记录逐字节进 R/G/B/A」——bpp 表 fmt7=16 直接否定；行距 2 字节/像素。
- 「记录字节 0/3 是雾色」——R48 已定：它们是水类型 reflectivity / height_mult 的低字节；本轮确认上传后它们仍在记录缓冲里，但 16 bpp 上传是否把它们当 R/G 仍未知。
- 「0x40 行能解释 0.698」——两种字节序下 factor 都=0.535（w=1.515）。

仍缺（只能原版运行期取证）：
1. 设备虚函数 `vtable+0x180` 在 format 7 + pitch=2W 时如何把 4 字节步长的源内存映射成 16 位像素（哪两字节 → R/G，序如何）。Mac 静态读不到；可在运行期读纹理 `[+0x2f0]`/`[+0x2f8]` 或抓设备层。
2. `cb0[4].z`（g_FogWeakness）播放/暂停两态的实际值——静态仍只有重置 1.515（R47）。
3. 暂停态 0.986 的语义（R47 §2.4 未闭合）。
4. 如设备层是 R8G8 且 R=字节2、G=字节1，则「已探索未可见」应该由运行期 w≈0.698 给出——这一步必须运行期读 `cb0[4].z` 坐实，不能反推。

## 4. 运行期一次性取证清单（建议）

- 在 `0x10323ad98` 之后读 `[obj+0x308]` 一格 4 字节（码 0x80 的已探索未可见格）；
- 在 `0x1034412e8` 调用前读 `x5`（data 指针）、`w5`（pitch 实参）、`[tex+0x60]`；
- 读该格在纹理 `[obj+0x2f0]` 的像素（16 位打包值，解出 R/G）；
- 在 `CombineTerrainSpriteSMP` 常量缓冲上传后读 `cb0[4].z`（播放/暂停各一次）；
- 三组数到齐即可判定 0.698 是 `w` 还是别的东西，并决定是否出 `?fog=1`。

## 5. 产出

- `REPORT.md`、`SUMMARY-TO-LEAD.md`、`CLEANUP-LOG.md`、`results/findings.json`、`cand/README.md`。
- `scripts/`：`disasm_range.py`、`read_va.py`、`find_bl.py`、`raw_refs.py`、`scan_offsets.py`（沿用 R47/R48）、新增 `fmt_probe.py`（读 bpp 表）、`channel_algebra.py`（两种字节序 factor 代数）、`scan_field54.py`（纹理对象 +0x50..0x54 写点扫描，辅助定位 desc 拷入）。
- `logs/`：`d_tex_10295f5c0.txt`、`d_texctor_10296bf2c.txt`、`d_texctor_103440488.txt`、`d_texctor_tail.txt`、`d_texinit_tail.txt`、`d_texupload_103441268.txt`、`d_wrap_102961800.txt`、`d_texupload_103441268.txt`、`d_init_10343faa0.txt`、`d_desc_10296b988.txt`、`d_fmtdesc_10296b390.txt`、`d_setfmt_10296bdd0.txt`、`d_texupload` 相关、`fmt_probe.txt`、`channel_algebra.txt`。
- 无浏览器、无 Chrome profile、无临时文件。
