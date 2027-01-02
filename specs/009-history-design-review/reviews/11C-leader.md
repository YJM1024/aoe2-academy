# 11C 第三版 · 一级内审与联合件自查

SpecFlow AOE09-13 r1 Step 4，Spec Kit 009 r1 Phase 6 US4 T066～072。一级负责人 /root/knowledgec，负责撰写[同层对照与交接](../snapshot/specs/009-history-design-review/11-knowledge/11C-shared.md)和[跨组复算](../snapshot/specs/009-history-design-review/11-knowledge/11C-check.py)两件。本次沿用主卡，子线程 show 无独立记录。未转派，未更改各组或历史交件。模型和强度以主会话回执为准。**内部结论为可送本版独立专业复核。** 仅确认本层工作，T072 仍须主方另收专业复核、联审和子段全审。

## 依据与验法

按[原交接](../snapshot/specs/003-design-pyramids/history-review-handoff.md) §5～9、[规格](../spec.md) FR-005、007、008 和 SC-002、003、[计划](../plan.md)、[任务](../tasks.md)、[共同契约](../contracts/README.md)、原派单（本地存档）和[范围](../snapshot/specs/009-history-design-review/11-knowledge/scope.md)。先读试算（本地存档）与试读反馈（本地存档），再查 [11B 第二版](11B.md)同题。源根 outputs/design-pilot/kpx-01。原 003 US20、24 与 work 副本 US26 T101～103 分开核。按 FR-090、SC-036～037、data-model、phase-11、执行方案调整 11C 和实体 44～68 相关原位，读 knowledge-analysis、match-analysis、tactical-analysis 的实际供需列。逐轮回查 11/0001 与 0002 的 C-history、C1～6 意见、整段两项退回和 0002/out 的正式输出。未运行旧试点。

按 11B 清单（本地存档）核原包 419/419，另核 09、10、12 三份清单及原件。身份、研究、规则分域，演示许可仅限题内。自查全文覆盖三组共 12 个分片、三位牵头和主方出题人。按 §6.2 核作者、范围、依据、方法、判据、结果、修复、重测、局限和证据。分片摘要对交件，牵头摘要对本组和四份记录，以下再核每件。手工判题与程序演算分开计。

|交接与复验|本次结果与重点|
|---|---|
|/root/cdim，T066～067|原 32 与 H001～114 经 93 个主问接回，另 44 个依业务补问。K01、23、45、67 各 40、27、40、30。99 P 和 83 X 的 720 个候选按 60、52 查启停。保留 H088 的争用、P04.5 的坡向、P15.4 的设备和 P16.0 的所见边界。候选不保证可答|
|/root/cfeat，T068～069|同名主键 137 对 137，按原输入和反向下游复建 256 层内、52 跨层有向边。按原输出列核 166 键、430 处原位读取。逐片为 148、107、96、79。四片函数均实调。K01 核 146 组双序，K23 核 1512 组，另用 C2 入口比 672 组。K45 七窗采用 4/6、出现 3/5，差界 −1/10 至 5/12。K67 验双读、联合占用、授权与换代|
|/root/crun，T070～071|逐口反查 B2 与原受方，63、53、72、64 共 252 口，166 P、86 X。220 口列 280 个协作分量，109 键，221 次双方共列，其余 32 口另取实证。原未同列 17＋30，逐条去直读仍可达 9，交集仅 X18.d.4，排课须独取诊断。保留不同用途和实读。核各片修正的剩余槽、X11.c.3 直读、结算顺序、受理与实启、个人外增|
|/root，课堂第 1 修|重放 A 组 10 题、R 组 4 题、T 组 5 题、D 组 6 题共 25，另跑补充核验（本地存档）。324 组三路、343 组三支并列、8 案无退路、5 项空诊断与错形许可、4×3 到账均符合。按 11B2-X13 第 198 行，独立诊断必需，单次首错注释可缺。跨用途不互借，D3、D4 只答获准项|

## 首版退回后的逐项内审

第一轮汇总与十四份专业意见（本地存档）、首版内审（本地存档）及反例重现（本地存档）保留。已逐份阅读，撤回首版的内部通过判断。核首版清单与封包 497/497，原题同输入对照本版。首次内审把双线对照停在两处实现、只核固定收益和已知时长、用单题重试代同批比较，没发现第 407 行的相反拒绝条件，也漏了早启与组合缺证。原局部通过的 ccq01、ccq45、ccx07、ccx19 仍按修订件复验。以下八组的函数名指联合脚本复验入口。

|问题与责任接口|交叉重验与本次结果|
|---|---|
|C-01 · ccq01、ccf01、ccx13。partial_evidence|原迁移一格崩溃。两项九格任一已知失败即可判未达，仍保另一缺口。四题末题撤完成，恢复 5001 已迟，仍为 3/4，重减轻 −50 点。历史三项另测 27 格，缺实操且恢复失败为 U 并保留恢复失败。已到 8000 右界、合法起点穷尽为空，在延迟或释放未知时均排除，撤穷尽改待核。X18.c.3 与排课用途分开|
|C-02 · ccq23、ccf23、ccx01、ccjointcase。red_variants|原无报误选追击，查费后保 2。变 0～6 木、四种误报方向和无报开关，56 组跨 C1、K23、K45，含 3、5 时无报仍只发展、净保 1。另核 24 组有符号 64 位上界 U 与预算、退路。U−2000 加 2000 可判迟，多 1 改时限未知且独立否决仍留。四个起点各 1001 种行程及时 1001、1000、1、0。X03.a.3、d.1 在 763000 启动，只知上界失保，必须保证才受策略排除。另发现只给下界的确定否决在 C1、C3 漏判，交回补验，三路同题相符|
|C-03 · ccf23、ccjointcase。signal_order|原 8001 才辨清却在 8000 继续等，772000 不论次序均当已获报。现验 162 组首次应答与 9 组闭点交接。8000 未明即撤。772000 的三序查 visible、revise、revisit，只有先收才确认复工，另验实读和撤回|
|C-04 · ccq23。economy_vector|旧 129 行问句与答案反向。核修订 52 正问、方法和 X02 的甲 A、B 和乙三账。甲对 A 为金 −14、木 +4，反问 +14、−4。末开与重复回执另验。独立 6 秒测槽不作原题 7 秒前可到。X09 计量基线不参选，后悔 5、5。X14 同刻两笔各定序，四个可用差 −3、+1、+2、+6|
|C-05 · ccf45、ccq45。windows|原资格 150 格 22 处偏差。独算正耗时最乐观下界，现为 4 是、50 否、96 未判，缺值另留。七个实启点追 10A 与 10D。1753000 在任务内却早于收报，全扫判未及时采用，执行 5/5 含早 1、及时 3、迟 1。START_OUTSIDE，按期 3/5、差 1/2、补全界停发。窗洞、跨界另测。另验 Audit-1 单条重传和复抽、3125 抽等端点停发、调整至少 3000 和覆盖 4/9 的弱组。查 X17.b.1、X18.a.2 有权另问尝试统计才启用 k4.execution|
|C-06 · ccq67、ccf67、ccjointcase。autonomous|重核 407 取用条件、L3、P18.0、X19 和 K7。攻、守均已证可做，即使第三路未扫仍自主，两人中攻率、守转攻、均守相符率各为 1/2。撤甲的守路证明后分别 0/1、0/1、1/1，恢复重算。另核同效、唯一、无选择和案集欠证|
|C-07 · ccq67、ccjointcase。expansion|原 324 组中 10 组停后追开，200 组未能算。现以累计可付约束求最长新增连续前缀，同三路逐时交存、支付根、余额、停点、排程和件数对照，差异 0。预约 21 停于 4000，7000 余 29，31 则不建，仍保原线。新增 0、1、2 件各 282、15、27 组。另验联合占用、部署、木与槽约束、残缺和变目标一件。查法登记改为显式全集，station 额外查同值错名、漏局部读取|
|C-08 · ccopt。budgets|原单次重试流在总额 140、279、280 均发两次，未做同批比较。现单发无权重发，双发须 280 和 4100 毫秒均足。另试 32 个边界。新批 18 项 50 栏、四个开关共 16 路，独算预留、实发、退避、释放、实结、悬置、晚回和总耗时。下调各上限 1 的 48 个组合均未启动。开升级且未复用的四路符合模拟容差。关升级漏两项反例。四项全开虽实结 1470→970、耗时 3188→2860，本地组 P95 68→70，拒直接替换。旧补侦摘要 51 题未齐，条件明细 94 题 147 缺口，分别核算|

## 第二轮退回与近邻复核

逐份读第二轮十四岗意见（本地存档）、核原内审（本地存档）及同输入复现（本地存档）。四岗退回、十岗原范围通过。撤回第二版内部通过判断。上轮我先换成短码才比，时长只验到行程下界外一刻，余额只验普通整数和错型，漏掉以下反例。本次先以数学界或冻结登记独算，再对照实交。两版封存各验原件 497/497，本版重放两轮反例及同层三题。

|问题、岗位与函数|按原量、原接口复验|
|---|---|
|C-09 · ccq23、ccf23、ccopt。deadlines、rerank|归档 100 组中 15 组错。拟启 774001、查证只证上界 12000，三路均误判失保。已证令时 2000，余量有效界为 [−12001,−1]，原下界缺证另留。本版独算末限，逐毫秒验 760000～776000，三路均得保证 2001、失保 12000、必迟 2000。另验 1040 组合，含仅下界、全缺、错型、合计恰满或超过、硬性保证及独立否决。另设令时仅有上界不套定长，两段各缺一端仍验合计。六个修订下选择和重排由查变待核再变发展，撤权封答，旧凭证同值仍拒收。X04.d.3 在丁站题另核|
|C-10 · ccq23、ccjointcase。labels|第二版直接传“未获有效报告”给 C1 会追击，收益变参 3 或 5 时误保 2 或 4。本次独立登记两态、可达报文及许可，再原样传课堂长键给 C1、C3。K23 另按方向及漏报开关重建，K45 只取合规投影。56 组含无报 28 组，净保、首选集及换案相符，无报只发展、保 1。同义重传不增权，撤任一分支待核。另 18 组未登记、错型、方向冲突及同报异值均拒收，仍保留已证超支。重获有效版本恢复|
|C-11 · ccjointcase。balances、net|504 组原有 126 个预算缺口漏记、32 个裁决偏差。按 W/field.md 第 66～84 行，渡口 4000 只计补侦与送达，42000 行程含启动，后格选短另证可行。整秒练习另扣令时 2 秒。两时钟各验 1755 个变体，C3 全算、复用、分流各正逆序，六秒题另比课堂和 K23 定值入口。各得待核 511、不查 260、排除 975、候选 9。两合法极值、越界、布尔、误传区间及独立退路时差均相符。红方净额另验 45 组，−2⁶³ 再减 1 不给净额，已证超支不撤|

**交叉复核。** 两版按物理行比 C1-K23 第 12、14、22～24，C2-K23 第 14、22、23，边表 44、250、251、274，来源表 221、249，C3-X01 第 23、25、26、28、29、31～33 和 46，原键同位。另以本次教学函数做内存对照。令 U＝2⁶³−1，查时下界取缺、0、1、1000、2000、16000、U−2000、U−1999、布尔假，上界取缺、0、12000、16000、U−2000、U−1999，拟启取 760000、761999、762000、762001、774000、774001、776000，再交叉保证要求及预算 0、1。先查值域，再用下令耗时 2000 与非负查时算最早可完工，再用上界判断保证。1512 组逐项对时限、拒收、原始和有效界及预算否决，844 待核、364 必迟、204 失保、100 保证，符合预期。

**另核通过岗的适用边界。** ccf45 提出的原始概率格式先用 10C 的 unique_windows 和 joint_probability 验。W1 收 1/2、2/4，0.5 文本和数值、真值、零、零分母、越界及异版值均拒收。独立注册的 1/2 与 1/4 两路合为 5/8，重送不加权，非法路径和同号异值拒收。K45 只验已过登记的投影。主方补正六秒题的送达含义并重验 A 组，25 个课堂返回与第二版相同。

**作者和版本。** C1 的 K23 第二版起由牵头 /root/cdim 接手，另核 K23 与 X01 对应自查。三位牵头分别复验本组未改分片和原自查。本版对照第二版清单，34 件中改 17 件。16 份自查中更新 7 份，未改记录另核原字节。前两轮岗位记录均不作这次签字。

## 原问题和同层三题全量回归

- **生产。** 另设 @line-1，实存 80、未扣预约 20、未交 30。先释放交存再保原线。付款前缀、槽和忙段分别复核。交付窗 (4000,10000] 准时 4 件，末款晚 1 毫秒仅 3 件。实际不补开，10001 仅是放宽条件后的最早完工。撤末款证据，已开建且首批可行条件下新增下界 1。三路复算 324 个变体与未证末款，限 110 可选，109 维持。交接补明投资两案均查净流，支出只扣一次。
- **补侦。** 初接脚本时 K23 接口未齐，缺键中断。齐后比出两处错判。完备同选且只缺退路应保留缺口并判不查。并列相交不能据集合不同判两支必换。原作者修后实测 81 组同口径及三支例。甲乙、乙丙、甲丙无共同首选，但无可点名的互斥对，两个命题分别为真、待核。触发查法即把否决、未决、可选全部交选择端。红方 R1～4 保底 3、1、1、1，改判依次有、有、无、有。R3 只准停工报为假，两报都发展。R4 只准复工报为假，听到停工才追击。按 772000 新快照换证，同根去重、异代、查空、冲突、撤权、重获逐项查 P06.4 → X03.b.3 与 X02.a.4。丁站题另取 X04.d.3，k3.selection 与 k6.rank 按各自直接依据核修订，缺读、错席、错版停荐，恢复后确证丁空由维持改建。
- **回援。** 另起团队授权，接力余 −4000、4000、−1000 毫秒，重核 112016 组。乙的个人增量 +1 改 −1，团队 +8 改 +6 仍不得派。原 11B 整审、T 分批账和本题不串用。共核六轮历史问题、整段两处退回和 B-01～06 的变参与下游，逐项见联合交接末节。F1 另证首可动、拟启、实启、抵达。已修正 E1 辅算与 L3 T1.06 正式 E2 的范围。撤时长和撤即时通行按 09C D6、D7 分别处理。
- **同批。** 全算与正反序复用比 1050 组分题，路线另核 2628 组，160 合格、2066 否决、402 待核。C3 原 35 题 117 栏三路与预期均无错漏、误确或多答，18 题未齐、23 栏未知或待核，未命名组 6/7 未齐最弱。扩展侦察 121 组 242 栏另核混型。三路合成总耗时 1005、761、922 毫秒，总 P95 为 171、173、171，费用上界 1980、1460、1980 均含悬置 140。依各组零容差，两种复用均不能直接取代全算。

在项目根以 Python 3.12 标准库执行下列只读复验，九件脚本和主方交叉查漏均返回 0。阶段本地引用 669 处，外部依赖 80，缺 0。主方另作封版及隔离复验。

```sh
D=specs/009-history-design-review
for src in "$D"/11-knowledge/11C*.py "$D"/reviews/11/preflight/check-c.py
do
    python3.12 -IBS "$src" || exit 1
done
python3.12 -IBS "$D"/proof/links.py 11
python3.12 -IBS "$D"/reviews/11/9ff2874ab3dd0711/extra.py
python3.12 -IBS "$D"/reviews/11/9ff2874ab3dd0711/extra.py --live
python3.12 -IBS "$D"/reviews/11/f63914c760646e2d/extra.py
python3.12 -IBS "$D"/reviews/11/f63914c760646e2d/extra.py --live
```

**保留条件。** 历史教学种子实核 0/19，缺原件。真实授权、轨迹、账务、曝光与负荷须由相应供方补齐同版证据，再依实读重验受影响项。程序仅推演指定分量，未验正式生产、真实服务、性能或教学效果。11D 用同版输入重查动作、理由、退出与撤销，13 另核显示、回查和不可见性。未作独立或用户签收。

## 文件与原字节 SHA-256

校验 34 件 11C 交件。按文件名升序，将每件的小写十六进制摘要、两个半角空格、文件名、LF 逐行拼接后取 SHA-256，所得为 2f27f1237373e0da411a02d5d4d12ddf1bfe258cfc9b37968b1e1a5f297b71e9。

### 本版交件

|文件|SHA-256|
|---|---|
|[11C-check.py](../snapshot/specs/009-history-design-review/11-knowledge/11C-check.py)|89e1be47cc780f6dd0e3c4eecebd6b4acd9baaa4de9c1071d18f02870a076d75|
|[11C-shared.md](../snapshot/specs/009-history-design-review/11-knowledge/11C-shared.md)|50c0d6486560e1fb6eadb58231e7df20a8374fdc25c7178021dd75abed6ce04a|
|[11C-trial.md](../snapshot/specs/009-history-design-review/11-knowledge/11C-trial.md)|26dfe64f9301d005436d0cdf75f5b228f4ff4d3e0963340e76f73452cccccafc|
|[11C-trial.py](../snapshot/specs/009-history-design-review/11-knowledge/11C-trial.py)|e677e8136c39bf89b92aaa0c6fc1bdcb6b2c89fc74da2640208feed1f4c23ea6|
|[11C1-K01.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C1-K01.csv)|3d5810cee6c0e1a44167d4823673a62d4bcc40cb3fba01160b2e41a28bfd285c|
|[11C1-K23.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C1-K23.csv)|d90db32bf3b82df295b307473cbcca4b976fd9dedc4044a83913b84f8181a4b9|
|[11C1-K45.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C1-K45.csv)|a9bdfe0d65c08262e3a123e24a3780ae8db189b63d4364feeeb0752ca0bbc2b3|
|[11C1-K67.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C1-K67.csv)|9712485d3b67abf6ecb7e6abe0b72362e6faacd3879008ad1d45a8dc39a25075|
|[11C1-activation.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C1-activation.csv)|977277d976c3a321b660ff03bd279e558cbfb043604448add0a10a0dead12d61|
|[11C1-trace.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C1-trace.csv)|a38228a1e2d5c8877fbae79057068d702f2842eef5f46839f22229d469c930ff|
|[11C1.md](../snapshot/specs/009-history-design-review/11-knowledge/11C1.md)|8bdd69872e56dbb700f632080e8fa4301d42f8995c046e569a9708aa1955ec45|
|[11C1.py](../snapshot/specs/009-history-design-review/11-knowledge/11C1.py)|ad5cedcd7ca6a2276bb062407abca5a6e3766991815337e196d2ad57a0332dd0|
|[11C2-K01.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C2-K01.csv)|78b2d1201a1b23e2d20dd0bf27b1d92b64b8fc3c41eb0ab0f6a9bf17beed56f5|
|[11C2-K01.py](../snapshot/specs/009-history-design-review/11-knowledge/11C2-K01.py)|d15ea58a7514c1ce84f8008b5dedb593008607da473c6596f40ddd36c8e529a9|
|[11C2-K23.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C2-K23.csv)|284952cd4cca54c6f967b488a3438c504667bd4c26cbd6a53f135c22de42f58a|
|[11C2-K23.py](../snapshot/specs/009-history-design-review/11-knowledge/11C2-K23.py)|72b9546b331bbcbdf6a6ce6763ba4f794602e81735490eaebe3ddb36125bd56a|
|[11C2-K45.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C2-K45.csv)|e70cd9293d703cbf1f09bbb9fa094e07b993b5e66e4fdf7f923ac67226626e23|
|[11C2-K45.py](../snapshot/specs/009-history-design-review/11-knowledge/11C2-K45.py)|62caadebced50a3cc21599853d7865ce47fc03f601026a28443d7d0fd4804788|
|[11C2-K67.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C2-K67.csv)|365e6be57db3d00305c2b2d59c56466f1016b666f7baeac0af95201b91211435|
|[11C2-K67.py](../snapshot/specs/009-history-design-review/11-knowledge/11C2-K67.py)|ad546696ed7fa47f729f962d5bd8790cfb324754165a3dfd93ca370cda427107|
|[11C2-edges.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C2-edges.csv)|a1496f9c2b9b1b0d27db7f7809542eb8ad5f2e65e1965702d642eb4a1d06c3c1|
|[11C2-inputs.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C2-inputs.csv)|24513350afc68432ebbc316e03517fb6654452f91a4f69cbd1cccead2c8d9994|
|[11C2.md](../snapshot/specs/009-history-design-review/11-knowledge/11C2.md)|87e386fa5ef2a3cdb5d8e55f8d209d32295c847d2617b8edc7317d3ae376d916|
|[11C2.py](../snapshot/specs/009-history-design-review/11-knowledge/11C2.py)|15ba04360b0a1fab604da85cd60e7d84360d6eafa41ce141c03de91b6f6d9d0a|
|[11C3-X01.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C3-X01.csv)|0a385cf0187a88f8ef360fc65b681acb94d2c1a694ec416c702702b470c03564|
|[11C3-X01.md](../snapshot/specs/009-history-design-review/11-knowledge/11C3-X01.md)|4f83e9cc2a3765078872c06c7c8131ed2b5427cb86cfcf01193c906706a1bd73|
|[11C3-X07.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C3-X07.csv)|a598bfe6501951c32885010edeb467c9f7d7ba56d861ad0d947a70835ffc66d6|
|[11C3-X07.md](../snapshot/specs/009-history-design-review/11-knowledge/11C3-X07.md)|88b4fc7a315e792bfd6aadbf3582cdbf96453f0ca67c96a4e730a9bce8dc44c9|
|[11C3-X13.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C3-X13.csv)|838dbd39ce1a06b6c8f4e45a49d17e735811e28c62f46cca209c806d754211ab|
|[11C3-X13.md](../snapshot/specs/009-history-design-review/11-knowledge/11C3-X13.md)|28342c9b600e8aad43475bf3eebfdce27612ca64f356cff372930ec30da5cdbf|
|[11C3-X19.csv](../snapshot/specs/009-history-design-review/11-knowledge/11C3-X19.csv)|d81611e01c9458f9b76166b1a20fd70c86efb2c28953ac137a2dd14eef13e824|
|[11C3-X19.md](../snapshot/specs/009-history-design-review/11-knowledge/11C3-X19.md)|f8a74e2d74a4ca502510a847a567cf7041cf9240d7cfb275d0481d0a9cac7c7a|
|[11C3.md](../snapshot/specs/009-history-design-review/11-knowledge/11C3.md)|add15bd98689a95df6458345e9910a9e0cba6be818a7ad8309033651fdebf69e|
|[11C3.py](../snapshot/specs/009-history-design-review/11-knowledge/11C3.py)|b18bff68af0a9a00ea97f9c07462e16de30c374ce8b7a1dfc665b40bb37d907f|

### 已阅自查，另核摘要

|文件|SHA-256|
|---|---|
|[self-11C1-K01.md](self-11C1-K01.md)|65c8a669d234ee09c48b643c5294efc3108fd89e1dbf73f691870a62ede08186|
|[self-11C1-K23.md](self-11C1-K23.md)|e192c3a560f969d2b1452eb611c887396d9a660dc2f2dd1ead52aba1ec14d054|
|[self-11C1-K45.md](self-11C1-K45.md)|a3307e17f4e05f6057a961d95877d353f5cbe2294f3dd6bb2c0a3025e89ed126|
|[self-11C1-K67.md](self-11C1-K67.md)|808a294bbad0542f5f502e301ab0cf2adf4bc0861447b2678256b38ded2d4eae|
|[self-11C1.md](self-11C1.md)|0577a8998639c6508ac8e7b4a8911c7d94d1913f46f8d4ab4f84cd458cddef58|
|[self-11C2-K01.md](self-11C2-K01.md)|4c09037fb4d7de74f09291fedf5b6199f9ff848dd62c8bc9aebd7ec022971c23|
|[self-11C2-K23.md](self-11C2-K23.md)|357d8429e393a1a53b8b7a0f6516f9c8ef8c0a4aad046422866ea2cd27c7fb7a|
|[self-11C2-K45.md](self-11C2-K45.md)|d47c3ae363ff96423c86e639a9971a384103c4abafc042ef251fb914356a7585|
|[self-11C2-K67.md](self-11C2-K67.md)|ea85d2647945e6cd124b735e679090ec96654f52e83bd8c4fcb79a1ec7a09dbb|
|[self-11C2.md](self-11C2.md)|fdc498823e7fc13884c3f4fdcbdaa752523df0fc4a497ca8c926321387887cd5|
|[self-11C3-X01.md](self-11C3-X01.md)|8a15cde87816e2719420f265882c3f8ed06aaec4c2867af01d0e0796521d6274|
|[self-11C3-X07.md](self-11C3-X07.md)|d65987d9e1ed7a363ba7d077aa9e610ec9b2fa8a268b2b8eb13e7d2f5a5b6d0f|
|[self-11C3-X13.md](self-11C3-X13.md)|6971fe2f6d5136aa4a74bcf199f81fc2250b77a74782409cb995fd14eb901e48|
|[self-11C3-X19.md](self-11C3-X19.md)|a885533fdfc0ca41fd42b4194e96bed33020b3720b0e34a35a3a90ecb95c35ef|
|[self-11C3.md](self-11C3.md)|788773d2177bfdfd9f21acffafdd8a9df104195573ecda6196f38448e7a818b8|
|owner-c.md（本地存档）|30dc391c1cae2d32a48b88e214c2be4e1f260248580a8ea6e701a4068efd577a|
