# 受控实件与独立对照

2026-12-15，由 `v02samples` 只读核查，`v02lead` 代录脱敏结果。仅供授权复核者在本机重跑。四个输入均为开发或回归材料，不能充当未见局。原件、私有路径、指纹及原表内容不进入公开仓库。每次复测先按受控清单复核权限和各文件身份。缺件、错件或授权失效时停止受影响项。

- `AOE2_NEW_RECORDING` 和 `ACADEMY_E2E_ZIP` 分别为普通原件及单件 ZIP。解压后的成员与原件逐字节一致。独立读取小端头部长度 h，原始 DEFLATE 区间 [8,h)，解压头偏移 12、16 分别为原始存档码 `0x44e666`、构建 188329。日志版本 5，两槽。按包长复核 8056 包，累计 215878 次同步，431 个校验块，终局时钟 2812250 ms。补充运行 `go test -count=1 -v ./internal/recording -run '^TestLocalBuild188329$'`，另从原件独立复核字段与缺口。
- `AOE_PLAYBACK_KOTD4`、`ACADEMY_DES05_CANCEL` 分别对应甲、乙两份第三方导出。独立路径使用 DuckDB 2.0.1 直读原始 Parquet，按原始行序计算世界窗数、首末点、最小和最大正间隔以及玩家表行数。甲为 1893、4946、1909997、468、1018、5679。乙为 1801、1040、1802424、546、1040、5403。时钟单位为游戏毫秒。不同轨道按各自时间与原序读取，禁止按世界窗行号强接。
- 以上只能对照同一份已登记导出的转录一致性。没有证明甲或乙与这份普通录像为同一局。未获得真实重演运行时与封存局的同局独立连续参考，E2 与 R01 仍未签收。

独立复算在仓库根目录用已配置 DuckDB 的 Python 执行。SQL 按原始顺序读取，最后一项为非递增相邻时刻数，要求两份世界表均为零。核验时另按可疑原始行号寻回，不得先按时刻排序清洗。

```sh
.venv/bin/python -B - <<'PY'
import os
from pathlib import Path
import duckdb
for key in ("AOE_PLAYBACK_KOTD4", "ACADEMY_DES05_CANCEL"):
    root = Path(os.environ[key])
    print(key, duckdb.execute("""
        WITH w AS (
          SELECT time, time - lag(time) OVER (ORDER BY file_row_number) dt
          FROM read_parquet(?, file_row_number=true)
        )
        SELECT count(*), min(time), max(time), min(dt) FILTER (WHERE dt>0),
               max(dt), count(*) FILTER (WHERE dt<=0) FROM w
    """, [str(root / "world.parquet")]).fetchone())
    print(duckdb.execute("SELECT count(*) FROM read_parquet(?)",
                         [str(root / "players.parquet")]).fetchone())
PY
```
