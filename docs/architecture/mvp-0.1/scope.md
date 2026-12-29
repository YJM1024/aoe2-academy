# r12 · 按原末项定位开发任务

[开发交接](handoff.md) · [优先级基线](../../capabilities/mvp-0.1.md) · [完整原表](../../capabilities/entity-map.csv)

每项只归一个主任务，直接层为原表口径，协作关系仍按原映射。点编号可回查原定义、上下文和对端。H 编号只用于本次交接。验收路径列在组标题和汇总表，代码为本文件内的适用说明。

| 主任务 | 首次步骤 | 优先级 | 功能点 | 技术点 | 验收 |
| --- | --- | --- | ---: | ---: | --- |
| [H01 单局接入、授权与重开](#h01) | 1 | P0 | 5 | 21 | A1 |
| [H02 事件、状态与特征定义](#h02) | 2 | P0 | 18 | 21 | A2 |
| [H03 统计、行为和模式](#h03) | 2 | P0 | 50 | 54 | A2 |
| [H04 阶段与终局、事实定版](#h04) | 2 | P0 | 9 | 8 | A2 |
| [H05 任务、模板、复用和费用](#h05) | 3 | P0 | 14 | 28 | A3、A5 |
| [H06 线索、行为和全量初判](#h06) | 3 | P0 | 13 | 10 | A2、A3 |
| [H07 独立战术点与机会](#h07) | 3 | P0 | 28 | 21 | A2、A3 |
| [H08 组合、波次、阶段和全局](#h08) | 3 | P0 | 23 | 17 | A2、A3 |
| [H09 独立检漏和交付质量](#h09) | 3 | P0 | 1 | 7 | A3、A4 |
| [H10 离线报告对与证据回查](#h10) | 4 | P0 | 12 | 12 | A4、A5 |
| [H11 可选网站](#h11) | 5 | P0.1 | 3 | 3 | A6 |

## 适用说明

- 适01　单局，按批准的支持范围核对
- 适02　从首步登记，分阶段核到双塔文档
- 适03　限导出轨道，原件解码另计
- 适04　单局及其材料，批量操作留后续
- 适05　按当时可知证据，缺视角须标未知
- 适06　实局结算，缺证保留未决
- 适07　按实调与外账区分估算及未核
- 适08　团队条件适用时核对，单挑不适用
- 适09　按实局核多线或多波，无命中保留原因
- 适10　核独立点及组合条件，不限战线数
- 适11　按阶段与整局核对，无多波仍可分析
- 适12　网站启用时验收
- 适13　按独立参考或工程实测核验
- 适14　评测已输出的可见结论，无需网站上线
- 适15　先核数据与定位，播放器交互留后续

<a id="h01"></a>
## H01　单局接入、授权与重开 · A1

[主任务与前置](handoff.md#h01) · 26 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F01.02](../../capabilities/mapping.md#f01-02) | 识别状态导出 | M0 | P0 | 适01 |
| [F01.04](../../capabilities/mapping.md#f01-04) | 重开已导入的对局 | M0 | P0 | 适01 |
| [F01.05](../../capabilities/mapping.md#f01-05) | 提交单局分析 | M0 | P0 | 适02 |
| [F02.02](../../capabilities/mapping.md#f02-02) | 查轨道覆盖 | M0 | P0 | 适03 |
| [F06.01.a](../../capabilities/mapping.md#f06-01-a) | 清点每份材料 | 支撑 | P0 | 适04 |
| [D1.01](../../capabilities/mapping.md#d1-01) | 绑定原始坐标 | M0 M1 | P0 | 适01 |
| [D1.02](../../capabilities/mapping.md#d1-02) | 保留事件偏序 | M1 | P0 | 适01 |
| [D1.03](../../capabilities/mapping.md#d1-03) | 划定对象代次 | M1 M2 | P0 | 适01 |
| [D1.04](../../capabilities/mapping.md#d1-04) | 统一空间基准 | M2 | P0 | 适01 |
| [D2.03](../../capabilities/mapping.md#d2-03) | 复核归档守恒 | M1 | P0 | 适01 |
| [D7.01](../../capabilities/mapping.md#d7-01) | 归一实局清单 | M0 | P0 | 适01 |
| [D7.02](../../capabilities/mapping.md#d7-02) | 重开持久化清单 | M0 | P0 | 适01 |
| [D7.03](../../capabilities/mapping.md#d7-03) | 编排单局分析 | M0 | P0 | 适02 |
| [I1.01](../../capabilities/mapping.md#i1-01) | 计算材料指纹 | M0 | P0 | 适01 |
| [I1.02](../../capabilities/mapping.md#i1-02) | 登记唯一版本 | M0 | P0 | 适01 |
| [I1.03](../../capabilities/mapping.md#i1-03) | 隔离同局来源 | M0 | P0 | 适01 |
| [I3.01](../../capabilities/mapping.md#i3-01) | 核定表集来源 | M0 | P0 | 适01 |
| [I3.02](../../capabilities/mapping.md#i3-02) | 保存物理行序 | M1 | P0 | 适01 |
| [I3.03](../../capabilities/mapping.md#i3-03) | 标注缺列缺值 | M2 | P0 | 适01 |
| [I4.03](../../capabilities/mapping.md#i4-03) | 界定轨道能力 | M0 | P0 | 适01 |
| [S2.01](../../capabilities/mapping.md#s2-01) | 锁定验收身份 | 支撑 | P0 | 适13 |
| [S2.02](../../capabilities/mapping.md#s2-02) | 清点实际命中 | 支撑 | P0 | 适13 |
| [S2.03](../../capabilities/mapping.md#s2-03) | 重算交付证据 | 支撑 | P0 | 适13 |
| [S4.03](../../capabilities/mapping.md#s4-03) | 核算空间代价 | 支撑 | P0 | 适13 |
| [S6.01.a](../../capabilities/mapping.md#s6-01-a) | 固定批次清单 | 支撑 | P0 | 适04 |
| [S6.01.b](../../capabilities/mapping.md#s6-01-b) | 恢复作业状态 | 支撑 | P0 | 适04 |

<a id="h02"></a>
## H02　事件、状态与特征定义 · A2

[主任务与前置](handoff.md#h02) · 39 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F09.01.a](../../capabilities/mapping.md#f09-01-a) | 查轨内次序 | M1 | P0 | 适01 |
| [F09.01.b](../../capabilities/mapping.md#f09-01-b) | 对齐多轨时刻 | M1 | P0 | 适01 |
| [F09.02.a](../../capabilities/mapping.md#f09-02-a) | 追到升级事件 | M1 | P0 | 适01 |
| [F09.03.a](../../capabilities/mapping.md#f09-03-a) | 查看双方读数 | M2 | P0 | 适01 |
| [F10.01.a](../../capabilities/mapping.md#f10-01-a) | 选定采集口径 | M2 | P0 | 适01 |
| [F10.01.f](../../capabilities/mapping.md#f10-01-f) | 查在采人数 | M2 | P0 | 适01 |
| [F10.02.a](../../capabilities/mapping.md#f10-02-a) | 回查人口上限 | M2 | P0 | 适01 |
| [F11.01.a](../../capabilities/mapping.md#f11-01-a) | 查看生产指令 | M1 L0 | P0 | 适01 |
| [F11.02.a](../../capabilities/mapping.md#f11-02-a) | 找出短命对象 | M1 L0 | P0 | 适01 |
| [F11.03.a](../../capabilities/mapping.md#f11-03-a) | 追踪队列改动 | M1 | P0 | 适01 |
| [F11.04.a](../../capabilities/mapping.md#f11-04-a) | 查设施工作状态 | M2 | P0 | 适01 |
| [F13.03.a](../../capabilities/mapping.md#f13-03-a) | 定位异地响应 | M1 | P0 | 适01 |
| [F13.04.a](../../capabilities/mapping.md#f13-04-a) | 查对象去向 | M2 | P0 | 适01 |
| [F14.01.a](../../capabilities/mapping.md#f14-01-a) | 切换观察方 | M2 | P0 | 适05 |
| [F14.01.b](../../capabilities/mapping.md#f14-01-b) | 区分末见与现况 | M2 | P0 | 适05 |
| [F14.03.a](../../capabilities/mapping.md#f14-03-a) | 查控制证据 | M2 | P0 | 适01 |
| [F14.04.a](../../capabilities/mapping.md#f14-04-a) | 看资源点余量 | M2 | P0 | 适01 |
| [F15.01.a](../../capabilities/mapping.md#f15-01-a) | 找出重复点击 | M1 L0 | P0 | 适01 |
| [D2.01](../../capabilities/mapping.md#d2-01) | 保存短命对象 | M1 | P0 | 适01 |
| [D2.02](../../capabilities/mapping.md#d2-02) | 关联取消命令 | M1 | P0 | 适01 |
| [D3.01](../../capabilities/mapping.md#d3-01) | 清点原生读数 | M2 | P0 | 适01 |
| [D3.02](../../capabilities/mapping.md#d3-02) | 切断失效区间 | M2 | P0 | 适01 |
| [D3.03](../../capabilities/mapping.md#d3-03) | 界定状态变化 | M2 | P0 | 适01 |
| [D4.01.b](../../capabilities/mapping.md#d4-01-b) | 验证瞬态生灭 | M1 M2 L0 | P0 | 适01 |
| [D4.02.a](../../capabilities/mapping.md#d4-02-a) | 选择局部采样点 | M2 M3 | P0 | 适01 |
| [D4.02.b](../../capabilities/mapping.md#d4-02-b) | 度量降采样误差 | M2 M3 | P0 | 适01 |
| [D4.03.a](../../capabilities/mapping.md#d4-03-a) | 隔离展示精度 | M2 M3 | P0 | 适01 |
| [D4.03.b](../../capabilities/mapping.md#d4-03-b) | 保全超预算读数 | M2 M3 | P0 | 适01 |
| [D6.01](../../capabilities/mapping.md#d6-01) | 计算当刻可见性 | M2 | P0 | 适05 |
| [D6.02](../../capabilities/mapping.md#d6-02) | 维持失视记忆 | M2 | P0 | 适05 |
| [G3.04.a](../../capabilities/mapping.md#g3-04-a) | 统一特征定义 | M2 M3 | P0 | 适01 |
| [G7.01](../../capabilities/mapping.md#g7-01) | 校验特征依赖 | 支撑 | P0 | 适01 |
| [I5.02](../../capabilities/mapping.md#i5-02) | 配对校时锚点 | M1 | P0 | 适01 |
| [I5.03](../../capabilities/mapping.md#i5-03) | 检测中途漂移 | M1 | P0 | 适01 |
| [M1.01.e](../../capabilities/mapping.md#m1-01-e) | 统计在采人数 | M2 | P0 | 适01 |
| [M1.01.j](../../capabilities/mapping.md#m1-01-j) | 选定采集来源 | M2 | P0 | 适01 |
| [M5.01.a](../../capabilities/mapping.md#m5-01-a) | 判定当前可见 | M2 | P0 | 适05 |
| [M5.01.b](../../capabilities/mapping.md#m5-01-b) | 更新失视记忆 | M2 | P0 | 适05 |
| [V1.01](../../capabilities/mapping.md#v1-01) | 定位原始事件 | M0 M1 M4 L0 L1 | P0 | 适15 |

<a id="h03"></a>
## H03　统计、行为和模式 · A2

[主任务与前置](handoff.md#h03) · 104 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F09.03.b](../../capabilities/mapping.md#f09-03-b) | 比较有效时长 | M3 | P0 | 适01 |
| [F09.04.a](../../capabilities/mapping.md#f09-04-a) | 量出投入空档 | M3 | P0 | 适01 |
| [F10.01.b](../../capabilities/mapping.md#f10-01-b) | 查库存净变 | M2 M3 | P0 | 适01 |
| [F10.01.c](../../capabilities/mapping.md#f10-01-c) | 查实际交付 | M3 | P0 | 适01 |
| [F10.01.d](../../capabilities/mapping.md#f10-01-d) | 区分资源来源 | M3 | P0 | 适01 |
| [F10.01.e](../../capabilities/mapping.md#f10-01-e) | 对账库存 | M3 | P0 | 适01 |
| [F10.01.g](../../capabilities/mapping.md#f10-01-g) | 核实换工人数 | M3 | P0 | 适01 |
| [F10.01.h](../../capabilities/mapping.md#f10-01-h) | 累计有效人时 | M3 | P0 | 适01 |
| [F10.01.i](../../capabilities/mapping.md#f10-01-i) | 算平均采集人数 | M3 | P0 | 适01 |
| [F10.01.j](../../capabilities/mapping.md#f10-01-j) | 算每分钟交付量 | M3 | P0 | 适01 |
| [F10.01.k](../../capabilities/mapping.md#f10-01-k) | 比较人均效率 | M3 | P0 | 适01 |
| [F10.01.l](../../capabilities/mapping.md#f10-01-l) | 解释采集下降 | M3 | P0 | 适01 |
| [F10.01.m](../../capabilities/mapping.md#f10-01-m) | 查看有效覆盖 | M3 | P0 | 适01 |
| [F10.01.n](../../capabilities/mapping.md#f10-01-n) | 核对平均库存 | M3 | P0 | 适01 |
| [F10.02.b](../../capabilities/mapping.md#f10-02-b) | 定位受限区间 | M3 | P0 | 适01 |
| [F10.03.a](../../capabilities/mapping.md#f10-03-a) | 找回短时波动 | M2 M3 | P0 | 适01 |
| [F10.03.b](../../capabilities/mapping.md#f10-03-b) | 核对统计不变 | M3 | P0 | 适01 |
| [F10.04.a](../../capabilities/mapping.md#f10-04-a) | 核算人口触顶 | M3 | P0 | 适01 |
| [F10.04.b](../../capabilities/mapping.md#f10-04-b) | 核算队列阻塞 | M3 | P0 | 适01 |
| [F10.04.c](../../capabilities/mapping.md#f10-04-c) | 给出时长边界 | M3 | P0 | 适01 |
| [F11.01.b](../../capabilities/mapping.md#f11-01-b) | 查实生产开始 | M4 L1 | P0 | 适01 |
| [F11.01.c](../../capabilities/mapping.md#f11-01-c) | 区分完成和首达 | M4 L1 | P0 | 适01 |
| [F11.02.b](../../capabilities/mapping.md#f11-02-b) | 核对取消后果 | M4 L1 | P0 | 适01 |
| [F11.02.c](../../capabilities/mapping.md#f11-02-c) | 核算建筑工期 | M3 | P0 | 适01 |
| [F11.02.d](../../capabilities/mapping.md#f11-02-d) | 复算施工取消率 | M3 | P0 | 适01 |
| [F11.03.b](../../capabilities/mapping.md#f11-03-b) | 判定最终去向 | M4 L1 | P0 | 适01 |
| [F11.03.c](../../capabilities/mapping.md#f11-03-c) | 查科技生效延迟 | M3 | P0 | 适01 |
| [F11.04.b](../../capabilities/mapping.md#f11-04-b) | 核算生产时长 | M3 | P0 | 适01 |
| [F11.04.c](../../capabilities/mapping.md#f11-04-c) | 查闲置时长 | M3 | P0 | 适01 |
| [F11.04.d](../../capabilities/mapping.md#f11-04-d) | 查受阻时长 | M3 | P0 | 适01 |
| [F11.04.e](../../capabilities/mapping.md#f11-04-e) | 查缺测时长 | M3 | P0 | 适01 |
| [F11.04.f](../../capabilities/mapping.md#f11-04-f) | 定位首次产出 | M2 M3 | P0 | 适01 |
| [F11.04.g](../../capabilities/mapping.md#f11-04-g) | 定位进度首达 | M2 M3 | P0 | 适01 |
| [F13.01.a](../../capabilities/mapping.md#f13-01-a) | 识别实际参与者 | M4 L1 | P0 | 适01 |
| [F13.01.b](../../capabilities/mapping.md#f13-01-b) | 追踪脱离时刻 | M4 L1 | P0 | 适01 |
| [F13.02.a](../../capabilities/mapping.md#f13-02-a) | 核对双方损失 | M3 | P0 | 适01 |
| [F13.02.b](../../capabilities/mapping.md#f13-02-b) | 合并重叠战区 | M3 | P0 | 适01 |
| [F13.03.b](../../capabilities/mapping.md#f13-03-b) | 量出交互时差 | M3 | P0 | 适01 |
| [F13.04.b](../../capabilities/mapping.md#f13-04-b) | 判定损伤结果 | M4 L1 | P0 | 适01 |
| [F14.01.c](../../capabilities/mapping.md#f14-01-c) | 量出当前可见区域 | M2 M3 | P0 | 适05 |
| [F14.01.d](../../capabilities/mapping.md#f14-01-d) | 量出累计探索区域 | M2 M3 | P0 | 适05 |
| [F14.02.a](../../capabilities/mapping.md#f14-02-a) | 查可达路径 | M2 M3 | P0 | 适01 |
| [F14.02.b](../../capabilities/mapping.md#f14-02-b) | 查威胁范围 | M2 M3 | P0 | 适01 |
| [F14.03.b](../../capabilities/mapping.md#f14-03-b) | 量出控制变化 | M3 | P0 | 适01 |
| [F14.04.b](../../capabilities/mapping.md#f14-04-b) | 评估采集中断 | M3 | P0 | 适01 |
| [F15.01.b](../../capabilities/mapping.md#f15-01-b) | 核改派是否生效 | M4 L1 | P0 | 适01 |
| [F15.02.a](../../capabilities/mapping.md#f15-02-a) | 计算分段操作率 | M3 | P0 | 适01 |
| [F15.02.b](../../capabilities/mapping.md#f15-02-b) | 比较有效负荷 | M3 | P0 | 适01 |
| [F87.01](../../capabilities/mapping.md#f87-01) | 核对行为区段 | M4 | P0 | 适01 |
| [F87.02](../../capabilities/mapping.md#f87-02) | 清点模式成员 | M5 | P0 | 适01 |
| [M1.01.a](../../capabilities/mapping.md#m1-01-a) | 计算库存净变 | M2 M3 | P0 | 适01 |
| [M1.01.b](../../capabilities/mapping.md#m1-01-b) | 核算采集交付 | M2 M3 | P0 | 适01 |
| [M1.01.c](../../capabilities/mapping.md#m1-01-c) | 分列非采集收支 | M2 M3 | P0 | 适01 |
| [M1.01.d](../../capabilities/mapping.md#m1-01-d) | 累计有效人时 | M2 M3 | P0 | 适01 |
| [M1.01.f](../../capabilities/mapping.md#m1-01-f) | 测算分资源效率 | M2 M3 | P0 | 适01 |
| [M1.01.g](../../capabilities/mapping.md#m1-01-g) | 核对采集覆盖 | M2 M3 | P0 | 适01 |
| [M1.01.h](../../capabilities/mapping.md#m1-01-h) | 计算时间加权库存 | M2 M3 | P0 | 适01 |
| [M1.01.i](../../capabilities/mapping.md#m1-01-i) | 平衡资源账目 | M2 M3 | P0 | 适01 |
| [M1.01.k](../../capabilities/mapping.md#m1-01-k) | 核实换工人数 | M2 M3 | P0 | 适01 |
| [M1.01.l](../../capabilities/mapping.md#m1-01-l) | 求平均采集人数 | M2 M3 | P0 | 适01 |
| [M1.01.m](../../capabilities/mapping.md#m1-01-m) | 换算分钟交付量 | M2 M3 | P0 | 适01 |
| [M1.01.n](../../capabilities/mapping.md#m1-01-n) | 核查采集下降 | M2 M3 | P0 | 适01 |
| [M1.02.a](../../capabilities/mapping.md#m1-02-a) | 计算人口余量 | M2 M3 | P0 | 适01 |
| [M1.02.b](../../capabilities/mapping.md#m1-02-b) | 核算人口阻塞 | M2 M3 | P0 | 适01 |
| [M1.02.c](../../capabilities/mapping.md#m1-02-c) | 累计触顶时长 | M2 M3 | P0 | 适01 |
| [M1.02.d](../../capabilities/mapping.md#m1-02-d) | 约束触顶时界 | M2 M3 | P0 | 适01 |
| [M2.01.a](../../capabilities/mapping.md#m2-01-a) | 串接施工实例 | M1 M4 L0 L1 | P0 | 适01 |
| [M2.01.b](../../capabilities/mapping.md#m2-01-b) | 核算建筑工期 | M1 M3 M4 L0 L1 | P0 | 适01 |
| [M2.01.c](../../capabilities/mapping.md#m2-01-c) | 核算施工取消率 | M1 M3 M4 L0 L1 | P0 | 适01 |
| [M2.02.a](../../capabilities/mapping.md#m2-02-a) | 切分设施队列 | M1 M2 M4 L0 L1 | P0 | 适01 |
| [M2.02.b](../../capabilities/mapping.md#m2-02-b) | 计算科技延迟 | M1 M3 M4 L0 L1 | P0 | 适01 |
| [M2.02.c](../../capabilities/mapping.md#m2-02-c) | 核算生产利用率 | M2 M3 M4 L1 | P0 | 适01 |
| [M2.02.d](../../capabilities/mapping.md#m2-02-d) | 确认任务完成 | M1 M2 M3 M4 L0 L1 | P0 | 适01 |
| [M2.02.e](../../capabilities/mapping.md#m2-02-e) | 界定进度首达 | M1 M2 M3 M4 L0 L1 | P0 | 适01 |
| [M2.02.f](../../capabilities/mapping.md#m2-02-f) | 划分生产时间 | M2 M3 M4 L1 | P0 | 适01 |
| [M2.02.g](../../capabilities/mapping.md#m2-02-g) | 定位首次产出 | M1 M2 M3 M4 L0 L1 | P0 | 适01 |
| [M4.01.a](../../capabilities/mapping.md#m4-01-a) | 切分交战片段 | M1 M2 M4 L1 | P0 | 适01 |
| [M4.01.b](../../capabilities/mapping.md#m4-01-b) | 清点实际兵力 | M2 M3 M4 L1 | P0 | 适01 |
| [M4.02.a](../../capabilities/mapping.md#m4-02-a) | 判定实际损失 | M1 M3 M4 L1 | P0 | 适01 |
| [M4.02.b](../../capabilities/mapping.md#m4-02-b) | 合并多线贡献 | M1 M3 M4 L1 | P0 | 适01 |
| [M5.01.c](../../capabilities/mapping.md#m5-01-c) | 计算当前可见面积占比 | M2 M3 | P0 | 适05 |
| [M5.01.e](../../capabilities/mapping.md#m5-01-e) | 计算累计探索面积占比 | M2 M3 | P0 | 适05 |
| [M5.02](../../capabilities/mapping.md#m5-02) | 计算通行时间界 | M2 M3 | P0 | 适01 |
| [M5.03](../../capabilities/mapping.md#m5-03) | 确定有效威胁 | M2 M3 | P0 | 适01 |
| [M5.04](../../capabilities/mapping.md#m5-04) | 判断实际控制 | M2 M3 M4 L1 | P0 | 适01 |
| [M5.05.a](../../capabilities/mapping.md#m5-05-a) | 追踪资源点余量 | M2 M3 | P0 | 适01 |
| [M5.05.b](../../capabilities/mapping.md#m5-05-b) | 验证采集中断 | M2 M3 | P0 | 适01 |
| [M5.05.c](../../capabilities/mapping.md#m5-05-c) | 检验替代资源点 | M2 M3 | P0 | 适01 |
| [M5.06](../../capabilities/mapping.md#m5-06) | 量化控制时段 | M3 | P0 | 适01 |
| [M6.01.a](../../capabilities/mapping.md#m6-01-a) | 去重操作记录 | M1 M3 L0 | P0 | 适01 |
| [M6.01.b](../../capabilities/mapping.md#m6-01-b) | 核验任务切换 | M1 M4 L0 L1 | P0 | 适01 |
| [M6.02.a](../../capabilities/mapping.md#m6-02-a) | 统计并发负荷 | M3 M4 M6 L1 | P0 | 适01 |
| [M6.02.b](../../capabilities/mapping.md#m6-02-b) | 核验响应节奏 | M3 M4 M6 L1 | P0 | 适01 |
| [M9.01](../../capabilities/mapping.md#m9-01) | 归并执行区段 | M1 M2 M4 | P0 | 适01 |
| [M9.02](../../capabilities/mapping.md#m9-02) | 核对行为分类覆盖 | M4 | P0 | 适01 |
| [T1.01](../../capabilities/mapping.md#t1-01) | 生成模式实例 | M1 M4 M5 L0 L1 L2 | P0 | 适01 |
| [T1.02](../../capabilities/mapping.md#t1-02) | 评估规则条件 | M4 M5 L1 L2 | P0 | 适01 |
| [T1.03.a](../../capabilities/mapping.md#t1-03-a) | 生成模式规则 | M5 L2 | P0 | 适01 |
| [T1.04.a](../../capabilities/mapping.md#t1-04-a) | 区分尝试与完成 | M4 L1 L2 | P0 | 适01 |
| [T2.01.a](../../capabilities/mapping.md#t2-01-a) | 提取未命名活动 | M2 M3 M4 M5 L1 L2 | P0 | 适01 |
| [T6.01.a](../../capabilities/mapping.md#t6-01-a) | 重建跨线接力 | M1 M4 M5 L2 L3 L4 | P0 | 适09 |
| [V6.01.a](../../capabilities/mapping.md#v6-01-a) | 联动多轨读数 | M1 M2 M3 L0 L1 | P0 | 适15 |
| [V6.01.b](../../capabilities/mapping.md#v6-01-b) | 清理旧视角结果 | M1 M2 M3 L0 L1 | P0 | 适15 |
| [V6.02](../../capabilities/mapping.md#v6-02) | 复原跨线时差 | M3 M4 L1 L3 L4 L5 | P0 | 适15 |

<a id="h04"></a>
## H04　阶段与终局、事实定版 · A2

[主任务与前置](handoff.md#h04) · 17 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F09.02.b](../../capabilities/mapping.md#f09-02-b) | 识别各方阶段 | M6 | P0 | 适01 |
| [F09.03.c](../../capabilities/mapping.md#f09-03-c) | 概览各线态势 | M6 | P0 | 适01 |
| [F09.04.b](../../capabilities/mapping.md#f09-04-b) | 查实阶段转折 | M6 | P0 | 适01 |
| [F16.01.a](../../capabilities/mapping.md#f16-01-a) | 整理各方阶段 | M6 | P0 | 适01 |
| [F16.02.a](../../capabilities/mapping.md#f16-02-a) | 找到转折窗口 | M3 M6 | P0 | 适01 |
| [F16.05.a](../../capabilities/mapping.md#f16-05-a) | 对照真实终局 | M7 | P0 | 适06 |
| [F81.01](../../capabilities/mapping.md#f81-01) | 辨别赛果通道 | M7 | P0 | 适06 |
| [F81.02](../../capabilities/mapping.md#f81-02) | 核实各方结局 | M7 | P0 | 适06 |
| [F81.03](../../capabilities/mapping.md#f81-03) | 核对终值与时长 | M7 | P0 | 适06 |
| [D7.04](../../capabilities/mapping.md#d7-04) | 保存双塔分析修订 | 支撑 | P0 | 适02 |
| [M3.01](../../capabilities/mapping.md#m3-01) | 确定逐席时代界限 | M1 M6 | P0 | 适01 |
| [M3.02.a](../../capabilities/mapping.md#m3-02-a) | 检测分线转折 | M2 M3 M6 | P0 | 适01 |
| [M3.02.b](../../capabilities/mapping.md#m3-02-b) | 比较同窗局势 | M2 M3 M6 | P0 | 适01 |
| [M3.03.a](../../capabilities/mapping.md#m3-03-a) | 核全阶段覆盖 | M2 M3 M6 | P0 | 适01 |
| [M8.01](../../capabilities/mapping.md#m8-01) | 分离结算通道 | M0 M7 | P0 | 适06 |
| [M8.02](../../capabilities/mapping.md#m8-02) | 核对逐方赛果 | M7 | P0 | 适06 |
| [M8.03](../../capabilities/mapping.md#m8-03) | 界定终值有效性 | M2 M7 | P0 | 适06 |

<a id="h05"></a>
## H05　任务、模板、复用和费用 · A3、A5

[主任务与前置](handoff.md#h05) · 42 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F12.02.a](../../capabilities/mapping.md#f12-02-a) | 对齐特征读数 | M3 | P0 | 适01 |
| [F23.06.a](../../capabilities/mapping.md#f23-06-a) | 查调用预留 | 支撑 | P0 | 适07 |
| [F23.06.b](../../capabilities/mapping.md#f23-06-b) | 拆分实际用量 | 支撑 | P0 | 适07 |
| [F23.06.c](../../capabilities/mapping.md#f23-06-c) | 对照账单 | 支撑 | P0 | 适07 |
| [F23.06.d](../../capabilities/mapping.md#f23-06-d) | 处理受理不明 | 支撑 | P0 | 适07 |
| [F23.07.a](../../capabilities/mapping.md#f23-07-a) | 查看增量复用 | 支撑 | P0 | 适01 |
| [F23.07.b](../../capabilities/mapping.md#f23-07-b) | 认清缓存来源 | 支撑 | P0 | 适01 |
| [F23.08.a](../../capabilities/mapping.md#f23-08-a) | 取消在途解释 | 支撑 | P0 | 适01 |
| [F23.08.b](../../capabilities/mapping.md#f23-08-b) | 撤回查阅许可 | 支撑 | P0 | 适01 |
| [F79.02](../../capabilities/mapping.md#f79-02) | 拆分成本记录 | 支撑 | P0 | 适07 |
| [F82.01](../../capabilities/mapping.md#f82-01) | 查看适用模板 | L3 | P0 | 适01 |
| [F82.02](../../capabilities/mapping.md#f82-02) | 查清每问状态 | L3 | P0 | 适01 |
| [F86.01](../../capabilities/mapping.md#f86-01) | 查看首版范围 | 支撑 | P0 | 适01 |
| [F86.02](../../capabilities/mapping.md#f86-02) | 归集疑难样本 | 支撑 | P0 | 适01 |
| [D5.01.b](../../capabilities/mapping.md#d5-01-b) | 重验回取授权 | M1 M2 M3 L0 L1 L2 | P0 | 适01 |
| [D5.02.a](../../capabilities/mapping.md#d5-02-a) | 登记空窗依赖 | M2 M3 M4 M5 L2 L3 | P0 | 适01 |
| [D5.02.b](../../capabilities/mapping.md#d5-02-b) | 传播修订失效 | M4 M5 M6 L2 L3 L4 L5 L6 L7 | P0 | 适01 |
| [D5.03.a](../../capabilities/mapping.md#d5-03-a) | 校验局部重算 | M2 M3 M4 M5 M6 L2 L3 L4 L5 L6 L7 | P0 | 适01 |
| [D5.03.b](../../capabilities/mapping.md#d5-03-b) | 控制未变复用 | M2 M3 M4 M5 M6 L2 L3 L4 L5 L6 L7 | P0 | 适01 |
| [G2.02.b](../../capabilities/mapping.md#g2-02-b) | 隔离模拟账目 | 支撑 | P0 | 适01 |
| [G3.01.a](../../capabilities/mapping.md#g3-01-a) | 验证引用身份 | M1 M2 M3 M4 L0 L1 L2 L3 | P0 | 适01 |
| [G3.01.b](../../capabilities/mapping.md#g3-01-b) | 核对引用数值 | M1 M2 M3 M4 L0 L1 L2 L3 | P0 | 适01 |
| [G3.02](../../capabilities/mapping.md#g3-02) | 审核解释依据 | M3 M6 L3 L4 L5 L6 L7 | P0 | 适01 |
| [G3.03](../../capabilities/mapping.md#g3-03) | 隔离事后信息 | M1 M6 L0 L3 L6 L7 | P0 | 适01 |
| [G3.04.b](../../capabilities/mapping.md#g3-04-b) | 复算标准化特征 | M2 M3 | P0 | 适01 |
| [G3.05.a](../../capabilities/mapping.md#g3-05-a) | 证明局部等价 | 支撑 | P0 | 适01 |
| [G3.05.b](../../capabilities/mapping.md#g3-05-b) | 重绑证据引用 | 支撑 | P0 | 适01 |
| [G5.01.a](../../capabilities/mapping.md#g5-01-a) | 预留任务预算 | 支撑 | P0 | 适01 |
| [G5.01.b](../../capabilities/mapping.md#g5-01-b) | 复验发送许可 | 支撑 | P0 | 适01 |
| [G5.02.a](../../capabilities/mapping.md#g5-02-a) | 登记每次尝试 | 支撑 | P0 | 适07 |
| [G5.02.b](../../capabilities/mapping.md#g5-02-b) | 复核实际费用 | 支撑 | P0 | 适07 |
| [G5.03.a](../../capabilities/mapping.md#g5-03-a) | 按点恢复调用 | 支撑 | P0 | 适01 |
| [G5.03.b](../../capabilities/mapping.md#g5-03-b) | 中断失效任务 | 支撑 | P0 | 适01 |
| [G7.02](../../capabilities/mapping.md#g7-02) | 绑定分析模板 | 支撑 | P0 | 适01 |
| [G7.03](../../capabilities/mapping.md#g7-03) | 登记逐问结果 | L3 | P0 | 适01 |
| [G7.04](../../capabilities/mapping.md#g7-04) | 固定日常分析版本 | 支撑 | P0 | 适01 |
| [G8.02](../../capabilities/mapping.md#g8-02) | 逐层清点分析范围 | L3 L4 L5 L6 L7 | P0 | 适01 |
| [G8.03](../../capabilities/mapping.md#g8-03) | 隔离不同时间视角 | L3 L4 L5 L6 L7 | P0 | 适01 |
| [G9.01](../../capabilities/mapping.md#g9-01) | 聚合分析问题 | 支撑 | P0 | 适01 |
| [S5.03](../../capabilities/mapping.md#s5-03) | 执行撤权检查 | 支撑 | P0 | 适01 |
| [T1.03.b](../../capabilities/mapping.md#t1-03-b) | 登记战术判据 | L2 L3 | P0 | 适01 |
| [T1.03.c](../../capabilities/mapping.md#t1-03-c) | 回退规则版本 | M5 L2 L3 | P0 | 适01 |

<a id="h06"></a>
## H06　线索、行为和全量初判 · A2、A3

[主任务与前置](handoff.md#h06) · 23 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F19.01.a](../../capabilities/mapping.md#f19-01-a) | 定位触发记录 | M1 L0 | P0 | 适01 |
| [F19.01.b](../../capabilities/mapping.md#f19-01-b) | 区分同刻多项 | M1 L0 | P0 | 适01 |
| [F19.02.a](../../capabilities/mapping.md#f19-02-a) | 接续跨窗行为 | M4 L1 | P0 | 适01 |
| [F19.02.b](../../capabilities/mapping.md#f19-02-b) | 检查并行模式 | M5 L2 | P0 | 适01 |
| [F19.03.a](../../capabilities/mapping.md#f19-03-a) | 找全模式 | L2 | P0 | 适01 |
| [F19.04.a](../../capabilities/mapping.md#f19-04-a) | 查没有命中的窗口 | M1 L0 | P0 | 适01 |
| [F19.04.b](../../capabilities/mapping.md#f19-04-b) | 找未命名活动 | M5 L2 | P0 | 适01 |
| [F19.04.c](../../capabilities/mapping.md#f19-04-c) | 复查发现盲区 | M5 L2 | P0 | 适01 |
| [F19.05.a](../../capabilities/mapping.md#f19-05-a) | 核对模式去向 | M5 L2 | P0 | 适01 |
| [F20.01.a](../../capabilities/mapping.md#f20-01-a) | 识别尝试 | M1 L0 | P0 | 适01 |
| [F20.01.b](../../capabilities/mapping.md#f20-01-b) | 确认执行 | M4 L1 | P0 | 适01 |
| [F23.01.a](../../capabilities/mapping.md#f23-01-a) | 查预读分母 | L2 | P0 | 适01 |
| [F23.01.b](../../capabilities/mapping.md#f23-01-b) | 核预读真实性 | L2 | P0 | 适01 |
| [D4.01.a](../../capabilities/mapping.md#d4-01-a) | 保全全部事件 | M1 L0 | P0 | 适01 |
| [G1.01](../../capabilities/mapping.md#g1-01) | 生成最小证据卡 | M1 M2 M3 L0 L1 L2 | P0 | 适01 |
| [G4.01.a](../../capabilities/mapping.md#g4-01-a) | 分发轻量预读 | M5 L2 | P0 | 适01 |
| [G4.01.b](../../capabilities/mapping.md#g4-01-b) | 核对预读覆盖 | M5 L2 | P0 | 适01 |
| [I2.03](../../capabilities/mapping.md#i2-03) | 保留未知区间 | M1 | P0 | 适03 |
| [M2.03.a](../../capabilities/mapping.md#m2-03-a) | 识别多设施重叠 | M2 M4 M5 L1 L2 | P0 | 适01 |
| [M2.03.b](../../capabilities/mapping.md#m2-03-b) | 核验持续生产 | M2 M4 M5 L1 L2 | P0 | 适01 |
| [M5.01.d](../../capabilities/mapping.md#m5-01-d) | 核定首次看见 | M2 | P0 | 适05 |
| [T2.01.b](../../capabilities/mapping.md#t2-01-b) | 核查零候选原因 | M2 M3 M4 M5 L1 L2 | P0 | 适01 |
| [T2.02](../../capabilities/mapping.md#t2-02) | 索引全部活动 | M1 M4 M5 L0 L1 L2 | P0 | 适01 |

<a id="h07"></a>
## H07　独立战术点与机会 · A2、A3

[主任务与前置](handoff.md#h07) · 49 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F18.01.a](../../capabilities/mapping.md#f18-01-a) | 查报点是否送达 | M1 L1 | P0 | 适08 |
| [F18.01.b](../../capabilities/mapping.md#f18-01-b) | 核支援抵达 | M4 L1 | P0 | 适08 |
| [F18.01.c](../../capabilities/mapping.md#f18-01-c) | 判断是否赶上 | L4 | P0 | 适08 |
| [F18.02.a](../../capabilities/mapping.md#f18-02-a) | 查资源归属 | M3 | P0 | 适08 |
| [F18.02.b](../../capabilities/mapping.md#f18-02-b) | 识别并发冲突 | L4 | P0 | 适08 |
| [F18.02.c](../../capabilities/mapping.md#f18-02-c) | 试算互斥备选 | L4 | P0 | 适08 |
| [F18.02.d](../../capabilities/mapping.md#f18-02-d) | 隔离独立库存 | M3 L4 | P0 | 适08 |
| [F19.03.b](../../capabilities/mapping.md#f19-03-b) | 取回全部战术点 | L3 | P0 | 适01 |
| [F19.05.b](../../capabilities/mapping.md#f19-05-b) | 打开独立战术点 | L3 | P0 | 适01 |
| [F19.05.c](../../capabilities/mapping.md#f19-05-c) | 核对判断依据 | L3 | P0 | 适01 |
| [F19.05.d](../../capabilities/mapping.md#f19-05-d) | 合并等价判断 | L3 | P0 | 适01 |
| [F19.05.e](../../capabilities/mapping.md#f19-05-e) | 区分同时两问 | L3 | P0 | 适01 |
| [F19.05.f](../../capabilities/mapping.md#f19-05-f) | 复核结论变化 | L3 | P0 | 适01 |
| [F20.02.a](../../capabilities/mapping.md#f20-02-a) | 核定目标阈值 | M3 | P0 | 适01 |
| [F20.02.b](../../capabilities/mapping.md#f20-02-b) | 判断是否达标 | M4 L1 | P0 | 适01 |
| [F20.03.a](../../capabilities/mapping.md#f20-03-a) | 量出实际后效 | M3 | P0 | 适01 |
| [F21.01.a](../../capabilities/mapping.md#f21-01-a) | 解释优先级 | L3 | P0 | 适01 |
| [F21.01.b](../../capabilities/mapping.md#f21-01-b) | 检查排名变化 | L3 | P0 | 适01 |
| [F21.02.a](../../capabilities/mapping.md#f21-02-a) | 找回低分判断 | L3 | P0 | 适01 |
| [F21.02.b](../../capabilities/mapping.md#f21-02-b) | 追溯去重结果 | L3 | P0 | 适01 |
| [F21.03.a](../../capabilities/mapping.md#f21-03-a) | 打开近似失败 | L3 | P0 | 适01 |
| [F21.03.b](../../capabilities/mapping.md#f21-03-b) | 复查排序反转 | L3 | P0 | 适01 |
| [F24.01.a](../../capabilities/mapping.md#f24-01-a) | 核实信号送达 | M1 M2 L0 | P0 | 适05 |
| [F24.01.b](../../capabilities/mapping.md#f24-01-b) | 重现事前判断 | M2 L3 | P0 | 适05 |
| [F24.02.a](../../capabilities/mapping.md#f24-02-a) | 核最早可行动时刻 | M2 L3 | P0 | 适05 |
| [F24.02.b](../../capabilities/mapping.md#f24-02-b) | 倒推最晚出发时刻 | M3 L3 | P0 | 适05 |
| [F24.03.a](../../capabilities/mapping.md#f24-03-a) | 清点独立机会 | M2 M4 L1 | P0 | 适05 |
| [F24.03.b](../../capabilities/mapping.md#f24-03-b) | 判断是否错失 | M4 L3 | P0 | 适05 |
| [B3.01.a](../../capabilities/mapping.md#b3-01-a) | 结算共享库存 | M2 M3 L3 L4 | P0 | 适01 |
| [B3.01.b](../../capabilities/mapping.md#b3-01-b) | 隔离互斥选择 | M2 M3 L3 L4 | P0 | 适01 |
| [B3.01.c](../../capabilities/mapping.md#b3-01-c) | 分开独立库存 | M2 M3 L3 L4 | P0 | 适08 |
| [B3.02.a](../../capabilities/mapping.md#b3-02-a) | 检查占用冲突 | M2 M3 M4 L3 L4 L5 | P0 | 适01 |
| [G8.01](../../capabilities/mapping.md#g8-01) | 核查单点语义 | L2 L3 | P0 | 适01 |
| [K5.01](../../capabilities/mapping.md#k5-01) | 归类正反机会 | M0 M5 L2 L3 | P0 | 适01 |
| [T1.04.b](../../capabilities/mapping.md#t1-04-b) | 判定目标达标 | L2 L3 | P0 | 适01 |
| [T1.04.c](../../capabilities/mapping.md#t1-04-c) | 评估独立后效 | L2 L3 | P0 | 适01 |
| [T2.03.a](../../capabilities/mapping.md#t2-03-a) | 展开战术追问 | M5 L2 L3 | P0 | 适01 |
| [T2.03.b](../../capabilities/mapping.md#t2-03-b) | 核对问题状态 | M5 L2 L3 | P0 | 适01 |
| [T3.01.a](../../capabilities/mapping.md#t3-01-a) | 构建战术点 | M4 M5 L1 L2 L3 | P0 | 适01 |
| [T3.01.b](../../capabilities/mapping.md#t3-01-b) | 合并等价问题 | M5 L2 L3 | P0 | 适01 |
| [T3.02.a](../../capabilities/mapping.md#t3-02-a) | 拆分冲突判断 | M5 L2 L3 | P0 | 适01 |
| [T4.01.a](../../capabilities/mapping.md#t4-01-a) | 排列复盘价值 | L2 L3 | P0 | 适01 |
| [T4.01.b](../../capabilities/mapping.md#t4-01-b) | 排列补证紧迫度 | L2 L3 | P0 | 适01 |
| [T4.02](../../capabilities/mapping.md#t4-02) | 清点待判队列 | L2 L3 | P0 | 适01 |
| [T5.01](../../capabilities/mapping.md#t5-01) | 冻结可知信号 | M1 M2 M3 L0 L3 | P0 | 适05 |
| [T5.02.a](../../capabilities/mapping.md#t5-02-a) | 求机会可行窗 | M2 M3 L3 | P0 | 适05 |
| [T5.02.b](../../capabilities/mapping.md#t5-02-b) | 反算最晚响应 | M2 M3 L3 | P0 | 适05 |
| [T5.02.c](../../capabilities/mapping.md#t5-02-c) | 枚举独立决策机会 | M2 M3 L3 | P0 | 适05 |
| [T5.03](../../capabilities/mapping.md#t5-03) | 判定机会响应 | M3 M4 L1 L3 | P0 | 适05 |

<a id="h08"></a>
## H08　组合、波次、阶段和全局 · A2、A3

[主任务与前置](handoff.md#h08) · 40 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F16.01.b](../../capabilities/mapping.md#f16-01-b) | 提出阶段目标 | L6 | P0 | 适01 |
| [F16.02.b](../../capabilities/mapping.md#f16-02-b) | 区分主动与被迫 | L6 | P0 | 适01 |
| [F16.03.a](../../capabilities/mapping.md#f16-03-a) | 核实持续行动 | L5 | P0 | 适01 |
| [F16.03.b](../../capabilities/mapping.md#f16-03-b) | 查转型兑现 | M6 L6 | P0 | 适01 |
| [F16.03.c](../../capabilities/mapping.md#f16-03-c) | 查对手是否抵消 | L7 | P0 | 适01 |
| [F16.04.a](../../capabilities/mapping.md#f16-04-a) | 比较全局解释 | L7 | P0 | 适01 |
| [F16.05.b](../../capabilities/mapping.md#f16-05-b) | 隔离事后偏见 | L7 | P0 | 适01 |
| [F18.03.a](../../capabilities/mapping.md#f18-03-a) | 核实支援净代价 | M3 M4 | P0 | 适08 |
| [F18.03.b](../../capabilities/mapping.md#f18-03-b) | 比较无支援情形 | L4 | P0 | 适08 |
| [F19.06.a](../../capabilities/mapping.md#f19-06-a) | 查每批转移 | M4 L1 | P0 | 适01 |
| [F19.06.b](../../capabilities/mapping.md#f19-06-b) | 判断是否接续 | M5 L2 | P0 | 适01 |
| [F25.01.a](../../capabilities/mapping.md#f25-01-a) | 对齐跨线信号 | M1 L4 | P0 | 适09 |
| [F25.01.b](../../capabilities/mapping.md#f25-01-b) | 核对响应到场 | M4 L4 | P0 | 适09 |
| [F25.02.a](../../capabilities/mapping.md#f25-02-a) | 查协作顺序 | M4 L4 | P0 | 适10 |
| [F25.02.b](../../capabilities/mapping.md#f25-02-b) | 算原线代价 | M3 L4 | P0 | 适09 |
| [F25.03.a](../../capabilities/mapping.md#f25-03-a) | 串联多波行动 | M4 L5 | P0 | 适09 |
| [F25.03.b](../../capabilities/mapping.md#f25-03-b) | 合并重复投入 | M4 L5 | P0 | 适09 |
| [F25.04.a](../../capabilities/mapping.md#f25-04-a) | 找出接力断点 | L5 | P0 | 适09 |
| [F25.04.b](../../capabilities/mapping.md#f25-04-b) | 复查阶段转向 | M6 L6 | P0 | 适11 |
| [F25.05.a](../../capabilities/mapping.md#f25-05-a) | 核逐波恢复 | M3 L5 | P0 | 适09 |
| [F25.05.b](../../capabilities/mapping.md#f25-05-b) | 定位退出条件 | M4 L5 | P0 | 适09 |
| [F82.03](../../capabilities/mapping.md#f82-03) | 检查上层覆盖 | L4 L5 L6 L7 | P0 | 适01 |
| [F82.04](../../capabilities/mapping.md#f82-04) | 区分当时与赛后 | L3 L7 | P0 | 适01 |
| [G4.02](../../capabilities/mapping.md#g4-02) | 生成全局比较 | M6 L4 L5 L6 L7 | P0 | 适01 |
| [G8.04](../../capabilities/mapping.md#g8-04) | 比较跨点目标假说 | L4 L5 L6 | P0 | 适11 |
| [M3.03.b](../../capabilities/mapping.md#m3-03-b) | 合并团队局势 | M2 M3 M6 | P0 | 适08 |
| [M4.02.c](../../capabilities/mapping.md#m4-02-c) | 核算支援净代价 | M3 M4 | P0 | 适01 |
| [M4.03.a](../../capabilities/mapping.md#m4-03-a) | 测量恢复间隔 | M2 M3 M4 L1 | P0 | 适09 |
| [M4.03.b](../../capabilities/mapping.md#m4-03-b) | 核计重复投入 | M2 M3 M4 L1 | P0 | 适09 |
| [T1.05](../../capabilities/mapping.md#t1-05) | 配对分波转移 | M4 M5 L1 L2 | P0 | 适01 |
| [T3.02.b](../../capabilities/mapping.md#t3-02-b) | 核对组合并集 | L3 L4 | P0 | 适01 |
| [T6.01.b](../../capabilities/mapping.md#t6-01-b) | 验证组合依赖 | M4 M5 L2 L3 L4 | P0 | 适10 |
| [T6.01.c](../../capabilities/mapping.md#t6-01-c) | 对照未支援机会 | L4 | P0 | 适08 |
| [T6.02.a](../../capabilities/mapping.md#t6-02-a) | 连接长程行动 | M3 M4 L4 L5 | P0 | 适09 |
| [T6.02.b](../../capabilities/mapping.md#t6-02-b) | 结算分波投入 | M3 M4 L4 L5 | P0 | 适09 |
| [T6.03.a](../../capabilities/mapping.md#t6-03-a) | 检验阶段目标 | M3 M6 L5 L6 | P0 | 适11 |
| [T6.03.b](../../capabilities/mapping.md#t6-03-b) | 比较阶段替代路线 | M3 M6 L5 L6 | P0 | 适11 |
| [T6.03.c](../../capabilities/mapping.md#t6-03-c) | 区分主动与被迫改线 | L6 | P0 | 适11 |
| [T6.04.a](../../capabilities/mapping.md#t6-04-a) | 重建全局竞争路径 | M6 L6 L7 | P0 | 适11 |
| [T6.04.b](../../capabilities/mapping.md#t6-04-b) | 挑战全局解释 | M6 L6 L7 | P0 | 适11 |

<a id="h09"></a>
## H09　独立检漏和交付质量 · A3、A4

[主任务与前置](handoff.md#h09) · 8 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F79.01](../../capabilities/mapping.md#f79-01) | 核对漏报抽检 | 支撑 | P0 | 适13 |
| [G6.01.a](../../capabilities/mapping.md#g6-01-a) | 锁定独立参考 | M1 M4 L0 L1 | P0 | 适13 |
| [G6.01.b](../../capabilities/mapping.md#g6-01-b) | 筛选同题配对 | M4 M5 L1 L2 L3 | P0 | 适13 |
| [G6.01.c](../../capabilities/mapping.md#g6-01-c) | 核对时空锚点 | M1 M4 M5 L0 L1 L2 L3 | P0 | 适13 |
| [G6.01.d](../../capabilities/mapping.md#g6-01-d) | 求最优一对一匹配 | M4 M5 L1 L2 L3 | P0 | 适13 |
| [G6.01.e](../../capabilities/mapping.md#g6-01-e) | 计算候选召回 | M4 M5 L1 L2 L3 | P0 | 适13 |
| [G6.01.f](../../capabilities/mapping.md#g6-01-f) | 核算发布召回 | M4 M5 L1 L2 L3 | P0 | 适14 |
| [G6.01.g](../../capabilities/mapping.md#g6-01-g) | 核算发布精度与重复误报 | M4 M5 L1 L2 L3 | P0 | 适14 |

<a id="h10"></a>
## H10　离线报告对与证据回查 · A4、A5

[主任务与前置](handoff.md#h10) · 24 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F12.01.a](../../capabilities/mapping.md#f12-01-a) | 回到原始证据 | M0 M1 L0 | P0 | 适01 |
| [F12.01.b](../../capabilities/mapping.md#f12-01-b) | 核实对象身份 | M1 L0 | P0 | 适01 |
| [F12.02.b](../../capabilities/mapping.md#f12-02-b) | 区分证据精度 | M3 | P0 | 适01 |
| [F74.02](../../capabilities/mapping.md#f74-02) | 阅读文字事件表 | 支撑 | P0 | 适01 |
| [F83.01](../../capabilities/mapping.md#f83-01) | 阅读比赛报告 | M0 M1 M2 M3 M4 M5 M6 M7 | P0 | 适01 |
| [F83.02](../../capabilities/mapping.md#f83-02) | 阅读战术报告 | L0 L1 L2 L3 L4 L5 L6 L7 | P0 | 适01 |
| [F83.03](../../capabilities/mapping.md#f83-03) | 交叉核对两份报告 | 支撑 | P0 | 适01 |
| [F88.01](../../capabilities/mapping.md#f88-01) | 核对层级目录 | 支撑 | P0 | 适01 |
| [F88.02](../../capabilities/mapping.md#f88-02) | 阅读分层摘要 | 支撑 | P0 | 适01 |
| [F88.03](../../capabilities/mapping.md#f88-03) | 定位大层明细 | 支撑 | P0 | 适01 |
| [F88.04](../../capabilities/mapping.md#f88-04) | 查阅实体与特征 | 支撑 | P0 | 适01 |
| [F88.05](../../capabilities/mapping.md#f88-05) | 沿层级追查依据 | 支撑 | P0 | 适01 |
| [D5.01.a](../../capabilities/mapping.md#d5-01-a) | 回取局部证据 | M1 M2 M3 L0 L1 L2 | P0 | 适01 |
| [S3.01](../../capabilities/mapping.md#s3-01) | 生成文本替代 | 支撑 | P0 | 适01 |
| [S3.03](../../capabilities/mapping.md#s3-03) | 验证缩放可读性 | 支撑 | P0 | 适01 |
| [S8.01](../../capabilities/mapping.md#s8-01) | 生成比赛报告 | M0 M1 M2 M3 M4 M5 M6 M7 | P0 | 适01 |
| [S8.02](../../capabilities/mapping.md#s8-02) | 生成战术报告 | L0 L1 L2 L3 L4 L5 L6 L7 | P0 | 适01 |
| [S8.03](../../capabilities/mapping.md#s8-03) | 核对同局报告对 | 支撑 | P0 | 适01 |
| [S9.01](../../capabilities/mapping.md#s9-01) | 建立逐层目录 | 支撑 | P0 | 适01 |
| [S9.02](../../capabilities/mapping.md#s9-02) | 计算分层摘要 | 支撑 | P0 | 适01 |
| [S9.03](../../capabilities/mapping.md#s9-03) | 分段读取稳定明细 | 支撑 | P0 | 适01 |
| [S9.04](../../capabilities/mapping.md#s9-04) | 投影实体与特征 | 支撑 | P0 | 适01 |
| [S9.05](../../capabilities/mapping.md#s9-05) | 校验跨层引用 | 支撑 | P0 | 适01 |
| [S9.06](../../capabilities/mapping.md#s9-06) | 从固定修订重建文档 | 支撑 | P0 | 适01 |

<a id="h11"></a>
## H11　可选网站 · A6

[主任务与前置](handoff.md#h11) · 6 项

| 原末项 | 末项含义 | 直接层 | 优先级 | 条件 |
| --- | --- | --- | --- | --- |
| [F89.01](../../capabilities/mapping.md#f89-01) | 在网页切换两塔 | 支撑 | P0.1 | 适12 |
| [F89.02](../../capabilities/mapping.md#f89-02) | 筛选并逐页浏览 | 支撑 | P0.1 | 适12 |
| [F89.03](../../capabilities/mapping.md#f89-03) | 返回原查看位置 | 支撑 | P0.1 | 适12 |
| [S10.01](../../capabilities/mapping.md#s10-01) | 呈现同版双塔 | 支撑 | P0.1 | 适12 |
| [S10.02](../../capabilities/mapping.md#s10-02) | 按条件分页取数 | 支撑 | P0.1 | 适12 |
| [S10.03](../../capabilities/mapping.md#s10-03) | 恢复浏览位置 | 支撑 | P0.1 | 适12 |
