# R50 轮计划（Lead，2026-12-29 01:10）

默认：public/app.js 0710984e…（424,551 B，R48 speed-merge 晋升）。账本 v2.23 指数 45.55/100，硬门 9P/6F/7NR，叶 16P/6F/11NR，未签收。Windows 主机（aoe-win 192.168.0.102:2222）本轮起始时 SSH 超时、ping 无响应，运行期原版取证暂不可用；全部线索为静态/本地/headless。

## 方向
1. **r50-hpwin-merge**（优先）：把 R46 已证的血条受伤显示窗口重建（?hpwin=rebuild，原版 HealthBarDraw 严格降血→clock+3000、clock<expiry 显示）合入当前默认 0710984e 的候选：从 public 复制全部文件，补丁 app.js + hp-window-drops.json；验证默认无参数即开启、回退开关可用；跑行为门禁（rules/smoke/ctl/flags 子集）与 R48 E1b 对齐法（6 锚点自然暂停 vs 同帧 seek，期望 6/6 逐字节一致）；若通过则输出候选与晋升建议。不得直接改 public。
2. **r50-hpbar-geometry**：按原版 HealthBarDraw 反汇编补血条几何/边框/颜色/偏移（OV-02/03/04）规则，尽量闭合到可出默认关候选；目标 A7 hp_bar 子项。未证不下结论、不拟合。
3. **r50-world-fogpause**：世界区差距继续——追暂停态是否关闭可见度压暗（可见度纹理上传/更新门控、全局覆盖 0x1033888d4、暂停标志），以及 0.698 亮度比的静态替代解释；能闭合才出默认关候选，否则写清边界。
4. **r50-audio-musicstate**：音乐状态机静态分析（MUS-U-01：胜/负/地图状态切换、bank 4dd01702/61a7d0be 的 state 组与 setState 调用点），目标 B4a 缺口；不得无依据接线。
5. **r50-d7**：在当前默认 0710984e 上重跑 frame1200 确定性回归 N=9（同 R26 口径，比较 golden 6ab53c212269… 与 console errors），给出 D7 实测结果（预期与旧 golden 不同即 FAIL 0，如实记录）。
6. **r50-winprobe**：轻量排查 Windows 主机是否经其他地址可达（局域网段端口 2222 探测、ARP 表），若可达则报告恢复运行期取证条件；不可达即如实记录。

## 通用要求
- 只读 public（除 Lead 指令）；候选/脚本写 work/r50/<线>/；不碰 .git；不删工作区文件（临时 profile/缓存用完即清并记 work/CLEANUP-LOG.md）；不写 PROJECT-STATUS.md 与 metrics。
- Chrome 串行互斥：自建锁 work/r50/.chrome-lock（mkdir 抢占，owner.txt，释放时删 owner.txt + rmdir）；等待不超 15 分钟；headless only，起跑前看内存。
- 交付 REPORT.md + SUMMARY-TO-LEAD.md + CLEANUP-LOG.md；时间盒约 50 分钟。
