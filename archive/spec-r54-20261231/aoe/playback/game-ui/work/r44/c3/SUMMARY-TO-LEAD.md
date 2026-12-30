# R44-C3 摘要（给 lead）

结论：当前默认构建（app.js 494cd0d5…、app.css 868f40f1…、index.html 68584084…，与现 public 逐字节一致）在 R44 统一口径下，C3 113/113 通过、顺序控制 11/11 通过。无失败项、无测试异常；public 未改动、未 git 提交、未启动原版游戏。

- C3：work/r44/c3/results/report.json（pass=true，13 节合计 113 项）；13 节分别为默认开机清点 13、时代条 4、选择态 11、小地图 12、小地图按钮 6、结束提示 14、还原开关 7、主菜单 5、原生小地图 3、选项 12、重开确认 11、统计页脚 10、卫生 5。
- 顺序控制：work/r44/c3/order/results/r44-order-control.json（11/11，exceptions 0，consoleErrors 0）。
- 口径更新（因 R39–R43 已晋升默认，非改判）：主菜单默认开启（惰性、默认开机不发主菜单图片、首次 Esc 打开、`?mainmenu=0` 可还原）；时代条以 DOM 为默认并按原始回放数据算进度 oracle（24 边界帧全过，三处升级：封建 495–1533、城堡 5934–6436、帝王 7725–8464 进度帧；0 与升级后为静态；盾牌按当前时代）；画布计分板默认（#score-panel 可见、0 个 DOM 行）；CTL 选择卡默认开（我方城镇中心 2751 与敌方兵营 3822 的 getCtlSelectionState 字段正确；旧拟合卡回滚改为 `?ctl=0&selcard=1`，仅 `?selcard=1` 仍绘 CTL 卡）；小地图按钮装饰态 pointer-events auto。
- 探针缺陷修正（仅探针，非产品）：waitFor 回调误引 document；静态帧填充宽度把 CSSOM 的 `0px` 误判（app.js 写 `'0'`）；oracle 分离断言把 495 误写为静态（原始数据 p=0.0014）。
- 清理：work/r44/c3/tmp 与 order/tmp 共约 500 MB 已删（快照副本 277 MB、Chrome 用户数据 4+2 个约 152 MB、18 个原始帧 JSON 13 MB）；哈希与证据保留在 results/snapshot-hashes.json 与 report.json。已记入 work/CLEANUP-LOG.md「r44-c3 收尾清理」。
- 报告：work/r44/c3/REPORT.md；本摘要同目录。未证边界：未覆盖 Windows / 原版实机对照 / 听感；R39–R43 各自逻辑依据见各自报告。
