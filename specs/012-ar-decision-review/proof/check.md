# 012 r3 · 开发接手前的验证

[规格](../spec.md)　·　[功能和技术追溯](../trace.csv)　·　[验收卡](../tests.md)　·　[实走与浏览器限制](browser.md)

## 核对入口

从仓库根运行。公开示例只含教学假设与已列历史记录。程序失败即看首个不符的文件、断言或控件。先保留失败输入、桌面宽度和动作顺序，修复后用同一组输入全量重做。旧摘要不能替新版本签收。

```sh
python3 -B specs/008-browser-replay/proof/verify.py --complete
python3 -B specs/012-ar-decision-review/proof/verify.py --base
node specs/012-ar-decision-review/proof/model-test.js
node specs/012-ar-decision-review/proof/walk.js --smoke
node specs/012-ar-decision-review/proof/walk.js
python3 -B specs/012-ar-decision-review/proof/verify.py --complete
```

- 008 检查回放设计基线。012 使用 Python 3 标准库。基础模式核前四批，默认模式另核第五批材料并报候选摘要。完整模式还要求第六批接手、全局、评审记录齐备以及 24 项完成。静态核对不执行文档内代码，不代替浏览器、独立审查或框架结果。
- 演算测例只需 Node。网页无需 Node，自动走查另需 Playwright Core 和本机 Chrome，见[版本和命令](browser.md)。本机工具路径与临时截图不属于设计包。测试使用公开教学页，允许断网运行。受控场次需单独验证可信侧裁剪、账户与题目状态。
- [A](../reviews/self-A.md)、[B](../reviews/self-B.md)、[C](../reviews/self-C.md)、[D](../reviews/self-D.md)、[E](../reviews/self-E.md)、[G](../reviews/self-G.md) 的自查命令在仓库根执行。[F](../reviews/self-F.md) 在本功能目录运行。均只检验各自声明的输入域。H 的[自查](../reviews/self-H.md)按原型与测试逐项核实。

## 第二轮复验　原件完整性与业务结论

首轮框架复审发现三类实际误判，修订过程见[批一](../reviews/b1.md)、[批二](../reviews/b2.md)、[批三](../reviews/b3.md)和[批四](../reviews/b4.md)。以下区分两种验法。

1. **值如何判。** 删除命令的落点，不能用无令替代未知。T.past 旧行的误差完全在题外时保留四行，必要证据误差跨题界则撤同组。人数缺失时不要用 0 回填。sim1 反向主张、未受理重试、陈旧重绑不能获得有效依据。分别按 [T003](preflight.md) 和各岗自查运行。先做独立单项，再从 B 取 C 的投影，按 D 的 D08 反查 C，另跑 C 末段 75 项、F 末段逐字段检查。
2. **固定样例是否齐全。** 本版[整包检查](verify.py)从命令位置、任务、时间窗、人数、说明原句、比值及两次尝试重新比对证据。固定答案要求有人数读数，因此样例缺数必须拒收。只改试题中的后验人数时，单题程序仍应按上项判定。链接扫描只核正文链接，排除示例代码里的字典取值和函数调用。正文中故意加入的失效链接仍须被识别。

下段在本功能目录运行，先在内存改一个值再恢复。原十项扩为二十项，涉及九份契约、一个追溯关系。每项只认断言拒收，脚本异常或错误继续通过均失败。主会话本机复验二十项均拒绝。未使用真实服务，未写入任何原件。

```sh
python3 -B - <<'PY'
import runpy, io, contextlib
v=runpy.run_path('proof/verify.py')
def altered(fn,changes):
    scope=fn.__globals__
    saved={k:scope[k] for k in changes}
    scope.update(changes)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            fn()
    except AssertionError:return True
    finally:scope.update(saved)
    raise AssertionError("未识别偏差")
cases=[
('fixtures','exercise',['variants','T.empty','set','rows/t.signal/data','complete'],1),
('fixtures','exercise',['variants','T.empty','set','rows/t.signal/data','scope'],'other'),
('fixtures','exercise',['sources','TWR-01','rows','t.order','data','cell'],None),
('fixtures','exercise',['sources','TWR-01','rows','t.order','data','actor'],[-7,True]),
('fixtures','exercise',['sources','TWR-01','rows','t.seen','data','people'],None),
('fixtures','exercise',['sources','TWR-01','rows','t.seen','data','people'],False),
('commentary','exercise',['route','simulated','attempts',1,3],'notAccepted'),
('commentary','exercise',['route','simulated','reply'],'ratio<=2'),
('commentary','exercise',['provenanceProbe','task','assertion'],'比值小于 2'),
('commentary','exercise',['provenanceProbe','uses',0,3],'sim1/0/1'),
('fixtures','front',['sealed','T1','onTime'],47),
('decisions','front',['panel','rows',0,4],0),
('overlays','spatial',['cases','B07','gain'],[]),
('opportunities','spatial',['blindKit','faults','expected','discover','FN'],2),
('options','assess',['bench','T1','timedCellCount'],166047),
('evaluation','assess',['expect','V5','balancedRegret','K'],[29,6,0]),
('training','exercise',['projections','YV','options'],['stillHere','stillHere','unknown']),
('branches','exercise',['expect','E05','100'],[100,4,1]),
('commentary','exercise',['route','arithmeticOnly','calculated'],'5')]
original=v['data']
for name,test,keys,val in cases:
    def fault(n):
        d=original(n)
        if n==name:
            a=d
            for k in keys[:-1]: a=a[k]
            a[keys[-1]]=val
        return d
    altered(v[test],{'data':fault})
rows=v['csvrows']
def diff(n):
    data=rows(n)
    if n=='trace.csv': data[1]['专题']=data[1]['专题'].replace('16A|','')
    return data
altered(v['trace'],{'csvrows':diff})
print('rejected',len(cases)+1)
PY
```

**原型与正式行为的差别。** 公开教学页用本地数据模拟确认，待查时仍能展开已显示的冻结记录，不能实测正式教学动作白名单。正式实现只准查回执或退出。页面去除演示文本首尾空白，原始请求摘要和重交判定按 G 的契约另验。宽窄复走不用于判定真机性能，交接中手工取数与重新隔离的情况见[接手记录](../reviews/takeover.md)。

## 谁给输入，谁能看到什么

|材料|可复核内容|不可据此认定|
|---|---|---|
|[008](../../008-browser-replay/README.md) FG-01、SG-02|收报与动作同组、关系图、局部连续状态、独立片段、换代与失视|全局任意时刻的地图、真实状态供给|
|甲乙回跳|原表定位要求、许可起点和同毫秒四条顺序。乙 4944 首见位置用引用表示|没有取到的坐标、真人视野、真实比赛样本召回|
|[TWR-01](../contracts/fixtures.json)|9×7 完整教学格，按题设可复算布置、时限和四点讲评。第二题只可核时间。核卷答案和隐藏变体仅给验收侧|真实建造规则、视野覆盖、胜率、对玩家本人水平的推断|
|C 模拟双标、D 独立情景、E 账本、F 账单、G 试卷|误漏、重复、反应延迟、共同前缀、选择冲突、费用与迁移判据|真实模型质量、真实钱款、实战频率、正式盲测或教学提升|

## 按五项成功条件核验

|条件|同版检查和复验口径|如何拒收|
|---|---|---|
|SC-001|从原分派和逐项判据对照 19 项、SUP-05 与 8 专题。28 行表关联到 FR、US、SC、任务、验收卡及三树。原分派与专题正反各 71 对。追溯至现树 106 功能、133 技术、49 个主实体，226 条直连、239 条主对象关系|任一方向断链、原文或主对象错配、把提案冒充已入树|
|SC-002|从许可左界重建 6 个入口。35 项变体中 14 对要求受检题面等价。反向只改许可内条件应有变化。分别核隐藏、未知、冲突、空窗和真无令。首答、另授揭晓、内容许可与曝光必须分别确认|首问先说主金、仅凭游标前移就发未来行、上一题未许可就出现下一题、回执未明却能另交|
|SC-003|独立按曼哈顿作用域和四邻域通路重建 63 格掩码，48 个按时格与 166048 个格和毫秒组合。1 秒改变 6 格。四点反转、三线 8 种占用、SUP-05 的 5 项重算和 4 项复用分别核对。V5 候选响应逐个算，基准与投入的最大后悔为 29、19|用半径充当通路、移格带旧分、跨候选借用对手反应、同库存重复扣前缀、上一版本旧答重现|
|SC-004|网页实走见 [T020](browser.md)。分别核宽、窄、键盘、触控模拟、丢回执、揭晓和恢复。网页与规则程序分开取证|脚本只检查文字而无交互、只测一档、未检查恢复或声称完成真实教学|
|SC-005|按[计划](../plan.md)执行作者自查、主审、独审与联审、六岗接手、两名全审及框架验收。负责人统一终验。接手人从[独立卷](../handoff.md#独立接手卷)先提交观察结果，再核见答案后的差异|只给自评、未区分独立人员、旧摘要抵新稿、框架或负责人未签却标已签|

## 同版规则

[清单](../flow-contract.json) 的 artifacts 按任务顺序列 54 个文件。依次取前 12、18、23、32、46 件，累加 `spec.md`、`plan.md` 和清单本身。以本功能目录为根按相对路径排序，每件按原字节算 SHA-256。用小写十六进制摘要、两个空格、相对路径和换行拼成 UTF-8 清单，再算一次 SHA-256。前五批各自的记录绑定对应累计值。第六批、接手和全局均沿用第五批 49 件，避免回执引用自身。浏览器证据另按其说明绑定五件原型与走查脚本。

`tasks.md` 的任务正文单独固定，忽略进度勾选和框架追加记录，再以完整模式核 T001～024。另八份评审记录为过程证据，不进入上述内容摘要。核对记录中所引摘要只是必要条件。仍需人工检查非作者独立性和实际回执。若内容改变，应由最早受影响批次起重验。

## 复核记录

- 先运行 008 完整静态检查，人工验收和另期能力单列，退出值为 0。前四批各自原始记录中的失配已分别由非作者复核。静态核验工具对照原文与树表，再按独立公式复算。取内存副本逐一改变 9 份契约中的预期或输入，另从 F38 去掉 16A，10 个异常均使相应检查失败。未修改冻结材料。
- 首题前置验收。首次主审观察到 15e45c7eab20 四秒未由观看进入暂停。另一轮 5e3079c8ea77 在 (4,2) 未选中。保留两项首差，不把重跑本身当作原因判定。修订后主审与浏览器作者分别在 6e3e8beb2654、走查 9eaddfb25bec 上通过首题，点 (4,2)、填写依据和 70% 信心、提交、确认、揭晓、查看比较再回 12:04，才扩展第二题。主审另查 1360×900 和 390×850 实图。首题演算检查有一处测试原先要求对整数越界整包拒绝，按约束改为保留该行失败原因并撤结论。
- 两题演算。在 Node v26.13.1 对比 [model.js](../prototype/model.js) 与[独立期望](model-test.js)，使用两题当前授权及独立距离计算。首题 6 个前缀变体、1071 组格点与时刻、252 次移格、8 组目标及能力组合。第二题 2 个同前缀与 2 个可见变体，切换 0～16000 毫秒共 16001 项。10 个故意错误均被识别。第一题只考给定格图，第二题只核时间，原型不具备任意实局决策发现能力。
- 主审独立走另一条提交路径。第一题选保留、填 68%，核原始依据，切至条件推演选择多 1 毫秒，预计 12:20.001 未过时限检查，余额保持 80。另题右支改 20。第二题选先查，查看证据与未核实分支，再回 12:40 原局。1280×900、375×850 都能完成。该走查用于交互形成中的检查，最终绑定版按[浏览器记录](browser.md)验。
- 术语与视图调整。原型分开保存进入练习前的原局视图和进入讲评前的题面视图。负荷未知传值不匹配时旧建议未撤，改为明确传递 unknown。原局时间、讲评许可上界、证据发生时刻分别显示。页面撤权只代表模拟视图关闭，重开时仍核公开样例中的回执。
- 前版主审，已由以下复验替代。原型 1801dfb42c89 和走查 bd70364c3854。首次尝试第二题键盘选择时，旧脚本 52cae0b65b97 的下方向键后移焦读到空串。按原生文字匹配选中后，核提交和回执，未设置控件值冒充键盘输入。重跑通过 11 组。主审临时目录 `/private/tmp/aoe16-browser-cyuVIR`，键盘与宽屏 1440×960、窄屏触控模拟 390×844，实际每组仅请求 5 个本地资源。不同设备、原生系统菜单和实体输入法另验。
- 合同交接。六岗输入表和 28 张验收卡先于完整交接测试冻结。E02 观察结果为无人时，再查另一点属于可选分支，不能视作唯一正确答案。后续验收须按已知条件检查行动资格。
- 独审退回及有效版。原 11 组未检出跨题预算回退、12:36 暂停误进题面、重做或跨题回程丢镜头。新版本 4fc65c92574e 分开回退并恢复未选余额 80，初看和重看可停在 12:36，继续后进入 12:40，重开恢复本题 2 倍镜与焦点。中途走查由 02983b8f8efa 改为 280db8e76c67，版本比较拒收该次结果。最新脚本放宽无头操作等待，未放宽题面截止、像素比较或业务判据。整包复核曾同时读入前版和本版摘要，改为只认唯一的有效对象表。
- 按有效版在 Chrome 159.0.8154.113、Playwright Core 1.66.0 重跑，主审目录 `/private/tmp/aoe16-browser-ZyUHhu`，13 组全过，115 张全页图。测试环境下确认的操作和像素差异见[走查记录](browser.md)，键盘首字定位、长路径、软件光栅化及个别超时不能用作真机易用性或速度达标证明。可通过上述步骤重新生成证据，不依赖同一台电脑的临时目录。
