# R30 第一波：按规范实现并晋升（2026-12-26）

## 结果
- 14 条开发线并行完成候选快照；lead 合并为 integrated/snap（app.js sha256 d4f90dd4…）。
- 门禁：静态检查通过；基本操作回归 25 PASS / 0 FAIL / 1 N/A；规则验收 34 PASS / 0 FAIL / 1 N/A；页面异常 0、控制台报错 0、非 200 响应 0。
- 已晋升至 playback/game-ui/public（app.js、app.css、index.html、colorpipe.js、colorpresets.json、audio-music*.js、audio-sfx.js、audio-voice.js、audio/voice、audio/music、audio 清单）。晋升前备份在 work/r30/backup。
- server.mjs 新增静态路由：顶层模块与新音频目录；MIME 增补 wav/flac/mp3/ogg。live 服务已重启，54420 返回新脚本哈希与 200。
- public 中字节与已验收快照逐文件一致。

## 实现要点（默认路径）
- 相机：默认跟随录像镜头（VIEWLOCK），手动拖动切自由；缩放 0.75–1.25，1250ms 过渡，滚轮一档 0.125。
- 默认开关清理：关闭地形世界坐标贴图、小地图拟合迷雾、暖色调、玩家色与阴影近似层、轻量页近似层等拟合项；保留原版开关实验入口。
- 时间：末帧 9486，9487 帧全部可达；暂停冻结、单 rAF 链、变速锚点用末帧时间。
- 界面：HUD 七项替换、速度按钮提示改按引擎用语；主菜单仍以开关开启（默认七项为实拍），F10 开关主菜单、S 打开统计。
- 菜单与统计：主菜单项可见性条件、原版提示文字、统计“社会”首列改为属性 12/34 分支。
- 血条：按原版函数重写可见性、两段几何、受击闪条；默认开；三模式开关保留。未验证项列在 r30-hp/REPORT.md。
- 地形：高程项、崖壁独立对象、世界坐标贴图仅实验开关。
- 声音：音效变体、配乐状态机、语音与界面音均以模块接入（音频资源 271MB 进 public）。
- 颜色：colorpipe 引擎色彩管线模块接入，预设默认关。
- 迷雾：R30_FOG 可见度过滤 + 表安装逻辑接入，拟合层关闭。
- 操作反馈：只新增纯规则函数与 getControlRules() 接口，不改默认画面。

## 已知未完成（第二波）
- 未验证/留待运行期取证项：粒子动态、描边触发、受损强度、画质出厂默认、贴图相位、若干状态字段。
- 生产队列滚动偏移、人口提示含义、资源栏消息发送方、小地图点击到相机的换算、选中面板图标绑定。
- 菜单：重新开始确认框、选项屏、时间表页、统计页脚按钮、终局提示未实现。
- 性能与稳定性复核、整场遍历与新账本未做。

## 文件
- 快照：work/r30/integrated/snap；合并工作目录：work/r30/mergework、merged/snap。
- 门禁：work/r30/gate/REPORT.md 与 results/*-integrated.json。
- 各线报告：work/r30/wave1/r30-*/REPORT.md（CONTROLS/HUD 等）。
- 备份：work/r30/backup/。
