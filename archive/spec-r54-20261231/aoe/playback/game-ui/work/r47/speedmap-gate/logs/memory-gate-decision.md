# 内存门槛调整记录（R47 speedmap-gate）

- 参考口径：r45/r46 等待 vm_stat Pages free ≥ 1700 MB（HARD_MIN 200）。本机 32 GB、桌面会话已锁、多个 DSH 进程常驻；20:35:15–20:40:15 实测 Pages free 仅 64–221 MB，Pages inactive 约 10 GB，memory_pressure 报告系统可用约 61%。首次按原口径等待 300 s 未达门槛，超时后（free_mb<HARD_MIN）不会开跑。
- 调整：门槛改为可用内存 = Pages free + Pages speculative + Pages purgeable + Pages inactive ≥ 1700 MB，同时 memory_pressure "System-wide memory free percentage" ≥ 30%，且无其它 r47 抓取进程（Chrome 串行仍由 work/r47/.chrome-lock 保证）。原 free_mb 一并记录在每份 run_gate 日志中。
- 理由：macOS 把空闲内存用作文件缓存，Pages free 低不等于内存紧张；以可用内存与系统内存压力为准才能反映真实余量。未使用 caffeinate，未杀任何其它进程。
