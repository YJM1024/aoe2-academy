# 20E 作者自查 · 017 r1

T009、T013 · FR07、SC02 · [调度设计](../jobs.md) · [执行端口和测试向量](../contracts/jobs.json) · [F 同源对照](../contracts/models.json)

**检查对象。** 调度设计及向量的 SHA-256 前十二位为 dccd7c0826e3、c75627d59cf9。服务端点和 worker 尚未实现。以下分别报告自写判据的结果、实际内存 SQL 约束和人工对读，均不作独立验收。

## 合成复算

| 检查 | 本次结果 |
|---|---|
| IPC | Python 按 Worker/v1 的 Complete 样例构造请求，核 op、pin、正文与同一清单。原例返回 selected。逐条独立施加 11 项变更，得到 stale 5、invalid 3、blocked 1、recorded 1、conflict 1。包括恰到期、换启动修订、错持有代、错控制、裸步骤码、自填服务时间、负用量、错域、回包丢失及同号改文。判据仅覆盖该清单及这批变体 |
| 份额和迟到 | 逐键核 F 的任务、计划、工作、项、端、尝试、提供方、账户、发送、占号与分录。7 个时点的实发、选定、占用、实结及可用逐一相等。2 次尝试，1 次实发，产自 a1，由 a2 核验。第 36 秒选定一次，仍占 400，余 200。第 40 秒解占 400，实结 300，余 300。第 20 秒取消、第 35.5 秒撤依赖委托、第 35.999 秒取消三条独立分支均零选件且核账 300 |
| 调度 | 从四槽起态按请求池取最大号的应让位槽，得到 B2、A2。让位完成时 sA、sB 各二，暂停 B 批后第 3 槽空，续跑 B1 回第 3 槽。普通写 224 加保留 32 等于 256。未模拟持续多域计时和每个槽的全部资源 |
| 切片 | 两片按主窗裁交各 1000 ms，合 2000。8000、9000、10000 三个点的归片依次为左、右、不计。独立的结算口径为不计、左、右。人工对读前态缺失和末端证据必须另验 |
| 批次 | W02 逐项清点从 1 完成、2 失败、1 重复变成 2 完成、1 失败、1 重复，x4 仍指 x2 的第一代。W03 原批改输入拒绝。按 007 复算两次已收费尝试 2＋5＝7，账户 10 余 3 |

以下是最短的跨件复算。在 017 目录执行，取前七个时点和三个独立分支。F 的后续争议不属于 E 的重复发送。

```sh
python3 -B - <<'PY'
import json
from pathlib import Path
def load(name):
    return json.loads(Path('contracts/'+name+'.json').read_text())['M1']
m, f = load('jobs'), load('models')
step = json.dumps(['M1','SM','classify',1,0], separators=(',',':'))
assert step == m['work']['step'] == f['key']['step']
assert m['base_utc'] == f['start']
assert len(m['events']) == 7 and len(f['timeline']) >= 7
for e, row in zip(m['events'], f['timeline']):
    r = dict(zip(f['columns'], row))
    assert e['at_ms'] == r['t']*1000
    assert (e['sends'], e['selected']) == (r['N25'], r['selected'])
    assert (e['held'], e['spent'], e['available']) == (r['held'], r['posted'], r['available'])
    assert e['held']+e['spent']+e['available'] == m['cap']
branches = {x[0]: dict(zip(f['branchColumns'], x)) for x in f['branches']}
names = ['CANCEL_AT_20','REVOKE_DELEGATION_AT_35_500','CANCEL_AT_35_999']
assert len(m['branches']) == len(names)
for b, key in zip(m['branches'], names):
    assert b['selected'] == branches[key]['selected'] == b['published'] == 0
    assert b['spent_at_40000'] == branches[key]['posted'] == 300
print('M1 7 + 3')
PY
```

## 内存约束及失败处置

用 Python sqlite3 3.53.1 加载 [B 参考结构](../contracts/schema.sql) 至内存库，开外键、递归触发器。造首版 N23、N21、67、两次尝试、竞争尝试及两个候选件的最少关系。输入为上述完整 step 字符串。独立分支以保存点还原。

- 第 29.999 秒 a1 选择可入，回滚该分支。第 30 秒按旧状态、原代及到期条件争一次提升，第一次命中 1 行，第二次 0 行。关 a1 后插 a2。第 36 秒选择写入后模拟中断回滚，表中 0 行。重新选择成功，关闭尝试后读取恰有 1 行，指向 a2 和原合格件。
- 8 次预期拒绝全部命中。并存持有人拒 1 次，a1 等时、a1 迟到、a2 等时、取消后、已关闭后交件共拒 5 次。复用核验尝试创建新发送意向拒 1 次，已选键换件再插拒 1 次。外键检查空，完整性检查 ok。
- 以上在同一连接串行模拟竞争顺序，服务时钟和操作主体由用例指定。SQL 约束没有验当前人、业务内容、跨账意图或真实时间。真实并发、退出回收、暂停与丢包、受管落盘、受限网络、授权竞态、账务真值及灾难恢复须由后续工程联测。

**初稿问题及修复。** 已将步骤短名换成 016 的完整路径再跑，补入裸码拒绝。补明 Stage 丢回包查原块、排空切序丢包按原名单查当前指令。原项分母与每次实际收费分列，旧代未清不释放。重查 B 的选件键、D 的撤权顺序、F 的先建意向再分份额和 G 的恢复隔离。未改上游定稿或旧版验收。
