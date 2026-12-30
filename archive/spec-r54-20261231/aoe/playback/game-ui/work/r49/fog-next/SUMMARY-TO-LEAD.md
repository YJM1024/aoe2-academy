# r49-fog-next 交回 Lead

**结论：本轮没有产出候选 `?fog=1`，也没有做 18 帧 A/B。** 追到一条能定论的新静态事实：可见度纹理是 16 位/像素，不是 32 位，因此「4 字节记录逐字节进 RGBA」的直拷模型不成立；哪两个字节、何种通道顺序进 R/G 由设备层虚函数决定，不在可执行文件文本段。加之 `g_FogWeakness` 静态仍只有 1.515，两种字节序的代数结果都与观测 0.698 对不上，按「严禁猜参拟合」不出候选。

本轮新证（内部依据见 REPORT.md）：
1. `Terrain visibility texture` 由 `0x10295f6a0` 创建：W×H、format=7、flags=0x17。上传经 `0x1029618e0 → 0x103441268`。
2. `0x103441268` 调 `0x10296c134` 查表 `0x1046177e8[format-1]` 得 bpp：**format 7 = 16 bpp**；行距 `w5 = (bpp·[tex+0x60])>>3 = 2·[tex+0x60]` 字节。`[tex+0x60]` 来自 driver GetDesc 输出低字（`0x10343ff6c`）。
3. 上传调用把 `[obj+0x308]`（每像素 4 字节的记录缓冲）整块作 `data` 交给设备层 `vtable+0x180(driver, tex, mip=0, box*, data, pitch, 0)`；设备层按 16 bpp、2 字节步长消费，故 4 字节中哪 2 字节成为像素、通道序如何，需运行期或设备层实现，静态读不到。
4. 着色器链复核：`TerrainAttributes_ps` 9–13 行 `attr.x=sat(2(R−0.5)+0.5)`、`attr.y=sat(5(G−0.5)+0.5)`；`CombineTerrainSpriteSMP_ps` 20/47–53/546–549 行 `factor = attr.x·(w+(1−w)·attr.y)`，`w=cb0[4].z=g_FogWeakness`。编码 0→(0,0)、0xF→(FF,FF)、其它非零→(00,FF)、0x40→(70,70) 写记录字节 1/2；上传只改字节 0/3 与类别缓冲，不动 1/2。
5. 两种字节序代数（纯算术，非拟合）：若 R←字节2、G←字节1，码 0x80 给 factor=w（要 0.698 需运行期 w=0.698，与静态 1.515 矛盾）；若 R←字节1、G←字节2，码 0x80 给纯黑。码 0x40 两种序都得 0.535（w=1.515）。所以 0.698 既非 w=1.515 的直接结果，也非 0x40 行，只能来自运行期 w 或设备层未读转换——须运行期取证。

下一步（运行期一次性）：读一格码 0x80 的 4 字节记录 → 读 `[+0x2f0]` 对应像素的 16 位打包值 → 读 `cb0[4].z` 播放/暂停两态；在 `0x1034412e8` 前读 x5/w5/[tex+0x60]。三组数到齐即可定 0.698 来源并决定是否出 `?fog=1`。

产出：`playback/game-ui/work/r49/fog-next/` 下 REPORT.md、SUMMARY-TO-LEAD.md、CLEANUP-LOG.md、results/findings.json、cand/README.md、scripts/、logs/。无浏览器与临时文件。任务树/任务 ID 未在分派消息中给出，未认领共享任务。
