# R50 hpwin-merge 晋升记录（Lead，2026-12-29 02:01–02:03）

决定：采纳 r50-hpwin-merge 建议，把「受伤显示窗口状态重建」并入正式默认。依据：原版 HealthBarDraw 规则（strict HP drop → expiry = clock + 3000；clock < expiry 才显示；不续期），R46 已证；R50 在默认 0710984e 之上重套补丁、重建完整掉落表（修正 R46 生成缺陷），候选上 E1b 6 锚点 6/6 逐字节一致（自然播放 vs 同帧 seek），rules 34P/0F/1NA、smoke 38P/0F、flags 21P/0F、HPWIN 探针 12/12、纯规则 14/14，0 异常。默认开，`?hpwin=legacy` / `?hpwin=off` 回退旧累计路径。

## 变更

| 文件 | 晋升前 sha256 | 晋升后 sha256 | 字节 |
|---|---|---|---|
| public/app.js | 0710984e…0b0e | 2ec6dd0a45c6f46efce2738a34ef2a70442e316843b036cfb33942cfd224449d | 424551 → 426255 |
| public/hp-window-drops.json | （无） | 518f32e5136aa2baf8345fc2461309c30cb8aa2510c447347975e58dfab64aca | 新增 1739994（47193 实体 / 88444 条） |
| evidence/deliverables-sha256.txt | b7b33b6c… | 9a99391020ffdb2577ee7a5163b84c19f7a8a4f0631f2157ff6d344d262667a6 | +app.js 行、+hp-window-drops.json 行 |
| evidence/SHA256SUMS | 686c84d1… | 977b56c38cec24aa1d27a29541b9baddbb2cf6d16b40730ec02935004955500f | deliverables 行更新 |

未动：public/app.css、public/index.html、server.mjs、data/、其余 public 文件。

## 备份

work/r50/promotion/backup/app.0710984e.pre-r50.js、deliverables-sha256.pre-r50.txt、SHA256SUMS.pre-r50.txt。

## 校验

node --check OK；在线服务 54420 实服 /app.js 200、426255 B、2ec6dd0a；node scripts/verify-hashes.mjs：evidence 159 条 0 bad/0 missing，deliverables checked 3476（listed 3317）、bad 0、missing 0、uncovered 0，coverage files 118866。

## 后续

- 严格口径：新默认 2ec6dd0a 上需重测全部计分叶，账本 v2.24。
- 已知边界：行数据 hpDisplay 四舍五入到 0.1、引擎内部整数 HP，表按 trunc(hpDisplay) 构建；6 锚点未出现差。
- 其它 R50 线：hpbar-geometry 未出候选（几何/不透明/位置需要新数据字段与管线混合语义）；world-fogpause 未出候选（R47「暂停不压暗」前提不成立：18 帧无原版暂停帧）；audio-musicstate 未出候选（胜负曲只在结果/统计屏初始化设置，回放结束是否打开未证）；d7 FAIL 0（新默认 9/9 自一致 14dd070b…，≠ 旧 golden 6ab53c21…）；winprobe Windows 不可达。

## 补遗（02:12，r51-visual 发现）：生产 server.mjs 路由遗漏修复

R50 晋升只更新了 public/app.js 与 hp-window-drops.json，未把 `/hp-window-drops.json` 加入 server.mjs 静态白名单，真实默认页面 404 → `hpwinDrops()` 返回 {}、血条窗口重建失效（R50 E1b 对齐用自带 transport 的 snapshot 覆盖，未暴露）。

修复：server.mjs 白名单追加 `p === '/hp-window-drops.json'`；sha256 a3062f4e… → **a235339dbf8238769d5f9a8995ba02bc92d978bcf4c210040185c0ddda6b0b8f（20,465 B）**；备份 work/r50/promotion/backup/server.a3062f4e.pre-r50.mjs；54420 已用新 server.mjs 重启（pid 见 work/r50/promotion/server-54420.pid，日志 server-54420.log），实测 /app.js 200 426255、/hp-window-drops.json 200 1,739,994、/index.html 200 21839。evidence/deliverables-sha256.txt → 0b38c1e8…，SHA256SUMS → c190bcd4…，verify-hashes OK（159 + 3476，0 坏 0 缺 0 未覆盖）。
