# winprobe 摘要（给 Lead）

**结论：Windows 主机当前在 192.168.0.102:2222 不可达，局域网内未发现新的 2222 端口地址；运行期取证条件未恢复。未改 ssh config，未做任何写入。**

探测证据（2026-12-29 01:08–01:11）：

- Mac en0：192.168.0.104/24，默认网关 192.168.0.1；网关 ping 2/2 通（~1.75 ms）。
- 192.168.0.102：ping 0 接收；`nc -v -z -w 2 192.168.0.102 2222` 3 次均 Operation timed out；`ssh -o BatchMode=yes -o ConnectTimeout=5 aoe-win "echo aoe_win_ok"` → `Operation timed out`，exit 255。ARP 仍有条目 `28:11:a8:83:ad:c4`（旧缓存，不能证明在线）。
- 全段 192.168.0.1–254 TCP 2222 扫描（Python socket，并发 64，超时 0.4 s 与 1.0 s 各一次，1.6 s / 4.0 s 完成）：**0 个开放**；253 个超时，1 个（本机 .104）connection refused。
- 全段 TCP 22：仅本机 192.168.0.104 开放。
- 全段 ICMP 存活：192.168.0.1、.100、.104、.106。对 .100/.106 探测 445/3389/5985/2222 等端口均关闭，无 Windows sshd 特征；未继续深挖。
- 判断边界：超时无法区分"主机关机/休眠/换网络"与"端口被单独阻断"；不是 Mac 换 IP 被白名单拒（当前 Mac .104 在旧的 192.168.0.0/24 白名单内，且连接未到认证阶段）。建议：需有人在 Windows 本机或路由器管理页（192.168.0.1:80）确认；本轮按主机不可用继续静态/本地/headless。

产物：`playback/game-ui/work/r50/winprobe/REPORT.md`、`SUMMARY-TO-LEAD.md`、`logs/`（ifconfig/route/arp/ping/nc/ssh 输出与三段扫描 json）、本地 `CLEANUP-LOG.md`。
