# 017 r1 · H 状态演练作者自查

T015、T017 · FR11、SC04 · 2027-01-01  
检查对象 [sim.js](../prototype/sim.js) · SHA-256 `eca0c82c70f93f5754ea00b182fb37ebf6642167c799939c80b1fa7f34b451bb`。

**结论**　Node v26.13.1 语法与状态演练通过。只用进程内合成值，未访问网络或本地存储。八页共读一份状态，读回是副本。每次有效操作或演练拒绝给出原因，禁用、未知或错误顺序的动作不能推进业务。刷新由脚本初载建立新会话。浏览器刷新、焦点和双宽实测归 [T017 走查](../proof/walk.cjs)，此处不代签。

## 已核对的分支

| 对照来源 | 操作与观察 |
|---|---|
| [定位](../contracts/navigation.json)、[J1](../examples/journeys.json) | 从比赛进入六层，返回录像时与进入时的整个数据页投影相等，含原局、实例、席位、截止、双镜及焦点。异局题面使用单独截止。同刻送达序 3、同号换代均拒，原锚仍可返回。 |
| [许可](../contracts/access.json) | 在录像中撤 gr1，跨八页及事件搜索，不再出现对象、镜头、原局截止。旧回程拒，u2 可新开。重签后撤原代不伤新授权。改撤共同源，两方均拒。先切 u2 再撤 gr1，u2 保留。只给摘录的新读者不继承原导航。 |
| [排队与接管](../contracts/jobs.json)、[账务](../contracts/models.json) | 配置四槽，按 queue 的四组占用核让位、排空与续跑。逐项对照 M1.timeline 的 12 个时点及 entries。不重复实发，超时后程序可继续，旧写入拒，a2 核验后选 1 件。600 MU 先占 400，结 300，异额补占 100 并冻结，裁定仅补 50，余 250。三次重放均无重复分录。另从超时取消，迟到件不选，实结 300。 |
| [四域](../contracts/core.json)、[恢复](../contracts/recovery.json) | 缺图谱清单索引仍为四个 2，补齐后四个 4，每人 4 条，重放不增加。独立热恢复缺 41 拒绝。补齐后再缺 part-2，实读仍拒。补块重建后拒 u1、允 u2。独立冷恢复旧权过期，另授 N37/gr-cold@1 追平 44，禁止线仍为 41。 |
| [五档](../examples/loads.json)、[容量口径](../capacity.md) | 逐档读取原参数并独立按 MiB 换算。local、100k、1m、10m、multi 的基准库月费为 5、1356550、13565500、135654995、13565500 MU。10m 改 30 / 32 / 40 秒，导入槽积压 160 / 180 / 240 件，清回 600 秒 / 900 秒 / 无法清回。改档未加载、超量保留、零槽、缺价、负数、小数、非数值、指数及超时限均保留上次结果。零单价合法。 |

另用内存脚本从初始值执行 20 轮各 30 次混合动作。每轮复位，按页面与控件顺序筛可用的非容量动作，用初值 1、每步乘 48271 对 2147483647 取余，再对可选数取余选择。600 步共走到 33 种动作。检查分录守恒、事件序号、共同来源撤权清场、单节至多一个推荐动作及表格值类型。容量输入另外按上表专测。两组测试中反复核对读回与应答相等、复位等于初始值。

## 最小复跑

在 017 目录运行。先核摘要，再按下面一条完整路径复跑。其他分支可按上表从 `sim.reset()` 重新开始。

```sh
shasum -a 256 prototype/sim.js
node --check prototype/sim.js
node <<'NODE'
global.window = {};
require('./prototype/sim.js');
const sim = window.Sim20;
const assert = require('node:assert/strict');
const {timeline} = require('./contracts/models.json').M1;
const actions = [null,'models.send','models.timeout','jobs.takeover','jobs.late',
  'jobs.select','models.settle','models.settle','models.dispute','models.dispute',
  'models.resolve','models.resolve'];
const start = sim.read();
for (const [i, [t, , sends, held, posted, free, , frozen, selected]] of timeline.entries()) {
  if (i) assert.equal(sim.dispatch(actions[i]).ok, i!==4 && i!==8);
  const v = sim.read().views.models;
  assert.equal(v.metrics[0].detail, '+'+t+' 秒');
  assert.equal(v.metrics[0].value==='争议冻结', frozen);
  assert.deepEqual(v.metrics.slice(1).map(m=>parseFloat(m.value)), [held,posted,free]);
  assert(v.sections[0].note.includes('实发 '+sends+' 次 · 选定 '+selected+' 件'));
}
assert.deepEqual(sim.reset(), start);
NODE
```

**未覆盖**　状态转换使用预置身份、授权、实物核验和时钟证明。未实现在线认证、真实密钥流转、数据库事务、付费请求或备份读写。容量只计算纯导入槽和基准库月费，整链另用 [容量脚本](../proof/capacity.py) 核对。以上均为作者自查。
