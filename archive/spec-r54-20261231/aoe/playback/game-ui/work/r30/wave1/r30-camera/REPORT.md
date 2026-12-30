# R30-CAM 交付报告（镜头与投影 P0）

快照：`snap/app.js`（自 `work/r30/base` 复制后修改）；补丁：`patches/app.js.patch`（239 行）。
未修改 `playback/game-ui/public/`。未删除任何文件，未提交。
静态校验：`node --check snap/app.js` 通过；`node scripts/selftest.mjs` 全部通过（13 项）。

## 变更清单（每项对应规则与证据）

1. **投影高度项（CAM-12/15/17）** `worldToScreen(x,y,z)`、`screenToWorld(sx,sy,z)`（app.js 约 470-500 行）
   - 字号：屏幕竖直上移 `48·s·√1.5`（58.7878·s）像素每单位 z；`z` 缺省 0，旧调用不变。
   - `CAM_Z_LIFT = 48*Math.sqrt(1.5)`；`CAM_PX_PER_CELL=48`。屏幕平移 `−CAM_Z_LIFT*z*s`。
   - 调用侧：现有实体行无 z 字段（/api/frame 返回字段 i,ix,m,o,t,x,y,f,s,hp,mh,st,sp），所有现有调用保持 z=0；地形/雪碧图高度接入留给后续合并（地面 z 高度场、建筑 z 需由状态层提供）。第 1138 行既有的 `−24*(r.z||0)*s` 与 58.7878×0.4082483=24 一致（高度场单位），本次未改动该处，待合并时统一。
2. **屏幕中心取实际画布尺寸（CAM-12）** 新增 `viewW/viewH/viewCx/viewCy`，替换 `worldToScreen/screenToWorld`、地形贴图 UV 起点（约 1007）、雾层 setTransform、迷你图 legacy 视口包围盒中的硬编码 960/540、1920/1080。`#map` 画布 1920×1080 时结果与原值一致。
3. **缩放模型（CAM-03/13）**
   - 删除 `ST.cameraZoom=0.95` 默认；默认 `1.0`（z 的中值，由原版缩放区间 [0.75,1.25] 对称取中）。
   - `clampZoom` 夹在 [0.75,1.25]，滚轮与 API（`setCameraZoom`、`setCameraZoomAnimated`、`?zoom=`）共用同一夹取。
   - `zoomToScale(z)`：档位 2 → `2z−1`、倍率 1；档位非 2 → 倍率按渲染能力查询 2 或 1。查询结果未确认：`ST.zoomRenderQuery` 默认 `null` → 保守用 1（`?zoomcap=1|0`、`?zoomtier=1|2` 可探测）。
   - `applyFrameCamera` 改为 `cam.s = zoomToScale(ST.cameraZoom)`；`?zoom=` 用同一夹取。
4. **缩放过渡（CAM-14）** 新增 `setZoomRequest(z,durationSec,anchor)`、`zoomTransitionStep`、`scheduleZoomFrame`、`applyZoomAnchor`、`zoomTransitionState`（API）、`setCameraZoomAnimated(z,duration)`。
   - 固定 1250 ms 窗口（1,250,000 µs）；`t1=min(elapsed,360)/360`、`t2=(elapsed>360?(elapsed−360)/890:0)`、`p=0.5·t1+0.5·t2`、`ease=1−(1−p)^4`；`zoom=start+(target−start)·ease`；到 endUs 立即等于 target。start/target 取原版字段语义（起点=当前缩放，终点=夹取后目标）。
   - 滚轮：每次 ±0.125（依据 0x15b4700 的档位 0/1 分支），调用 1.25 s 定时过渡并锚定光标下的世界点（0xd68370 把锚点放在镜头对象 b9c/ba0，等效屏幕点保持不动）。
   - 画布 draw() 入口先 `zoomTransitionStep(now)`，再 `applyFrameCamera`。
   - 保留旧 `setCameraZoom(z)` 为立即生效（兼容外部脚本）；新 `setCameraZoomAnimated` 走过渡。
5. **默认相机（用户决定，AGENTS.md §11；CAM-01/ST-41）** 启动时 `ST.cameraEnabled` 默认 true（录像 VIEWLOCK 位置轨道为默认）；`?cam=0|false|off|no|free|manual` 关闭以便对照；`?refcam` 仍优先。`fitCamera` 的己方建筑均值 fallback 删除，改为地图中心 + `zoomToScale`（仅在轨道被关闭或缺失时用）。
   - 用户拖动（mousedown 后移动超过 4 逻辑像素）→ `ST.cameraManual=true`，切换自由视角；`resetCam`（R/Home/按钮）→ 回到录像轨道。`resetCam` 不再用静态 DEFAULT_CAM 覆盖，改为重新套用当前帧轨道。
   - 注：原版默认是否等价于录像轨道、以及拖动后原版怎么处理，规范未闭合（CAM-18/CAM-22 显示 ViewLock 开关不直写镜头）；由用户决定（§11）作为产品行为落地，且已记录在案。
6. **未实现（保持现状，如实标注）**
   - CAM-04/05 位置边界夹取：立即到位上界依赖 `[world+0x5b40]/[+0x5b44]` 未定义语义，限时边界依赖 mapDim 单位未与状态层对齐；本次不做，避免自造参数。
   - CAM-06 平滑移动与 CAM-07 三档跟随：无对应交互入口（网页无自动跟随/脚本接口），缓动公式已证实但无调用路径；未接线。
   - CAM-04 历史环（容量 10、大步长>3.0）：消费方未定位；不实现。
   - CAM-15 高程的调用侧接入：实体行无 z 数据；仅提供投影 z 通道与 z 常量，待状态/地形线给数据。CAM-19/21 可见格裁剪属 P2，未动。
   - 1920×1080 以外视口的投影闭式未逐一列出（通用化中心已覆盖，比例仍按 48·s）。

## 自测
`scripts/selftest.mjs` 从 snap/app.js 提取函数并在 Node 中执行：中心随画布（1920×1080→960/540；1280×720→640/360）；世界 +x → (+48,−24)；z=1 上移 58.7878·s；screenToWorld 与 worldToScreen 关于 z 互逆；缩放夹取；档位 2 映射 0.5–1.5；档位 1 保守倍率 1 与查询为真时倍率 2；过渡到端、elapsed=360 时 p=0.5 → ease=0.9375。
未运行无头 Chrome/GPU（按任务要求）。
