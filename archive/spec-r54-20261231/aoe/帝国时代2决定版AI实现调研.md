# 《帝国时代 II：决定版》AI 实现调研

## 结论

《决定版》的内置电脑对手是一套由文本规则驱动的专家系统。游戏程序读取 `.per` 文件中的规则，按对局状态反复检查条件，再修改目标值、引擎参数或发出建造、训练、研究、攻击等命令。寻路、移动、碰撞、资源结算、建筑落点检查和战斗结算仍由游戏内核完成，脚本负责在这些能力之上作选择和调度。

本次检查的目标是本机安装的 Steam build `26272505`。`resources/_common/ai/Promisory` 下有 38 个 `.per` 文件，共 119,160 行文本；去掉注释后可以数到 7,884 个 `defrule` 声明。这个数量包含被条件编译排除、不会在当前对局加载的规则，仍足以说明内置 AI 是一个持续维护的大型规则库。它的主要优势来自大量针对文明、地图、时代、资源余量和敌我兵种的专门规则，不来自机器学习模型。

## 从一个规则看执行方式

一个规则由条件和动作两部分组成。下面这段代码来自内置 AI 的 [`units.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/units.per#L12800-L12818>)，略有删节：

```lisp
(defrule
    (goal trainvillager yes)
    (up-can-train escrow-state c: villager)
    =>
    (enable-timer FDrop ffdrop)
    (up-train escrow-state c: villager)
    (up-jump-rule 1))
```

条件是“训练村民的标记已打开”并且“引擎判断当前可以训练村民”。条件成立时，脚本启动一个计时器，请求训练一个村民，然后跳过紧跟的一条规则。这个规则没有在第一轮执行后自动失效，下一轮还会继续检查；计时器和其他条件控制它多久真正再下一次命令。

官方随游戏附带的 [`AoK CP Strategy Builder.doc`](<E:/Steam/steamapps/common/AoE2DE/Docs/All/AoK%20CP%20Strategy%20Builder.doc>) 把一次从头到尾检查当前规则表的过程称为一次“规则轮次”，并说明规则可能每秒检查多次。只有条件成立的规则才执行动作，动作按书写顺序立即生效。只要没有被 `disable-self` 禁用或被跳转指令跳过，规则即使某一轮条件不成立，也会继续在后续轮次接受检查。因此，编写脚本时要特别留意一次性初始化和每轮重复执行之间的区别。

## 脚本里的四类状态

脚本常用 `goal`、常量和战略编号保存信息，它们的作用并不相同。

| 名称 | 性质 | 在脚本中的用途 |
|---|---|---|
| `defconst` | 载入时求值的固定整数或文本别名 | 给目标槽位、数值、单位类型和开关取值起名字 |
| `goal` | 可修改的整数槽位 | 保存计划开关、计数器、临时结果、坐标、单位编号和跳转目标 |
| 战略编号 | 游戏内核已经定义好的行为参数 | 控制采集比例、建筑密度、目标评分、攻击编组、撤退和微操倾向 |
| 计时器和事实 | 对当前对局状态的查询结果 | 检查资源、人口、时代、单位数量、计时是否到点或城镇是否受攻击 |

`goal` 最容易和“任务目标”混淆。在脚本里它只是一个整数变量，`yes` 和 `no` 也只是值为 1 和 0 的常量。[`customConstants.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/customConstants.per#L932-L933>) 定义了这两个取值，同一文件的[第 1318 行](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/customConstants.per#L1318>)又把 152 命名为 `trainvillager`：

```lisp
(defconst yes 1)
(defconst no 0)
(defconst trainvillager 152)
```

因此 `(set-goal trainvillager yes)` 的实际意思是“把 152 号目标槽写成 1”，`(goal trainvillager yes)` 是“读取 152 号槽，判断是否等于 1”。它也常被当作计数器，例如 `up-modify-goal` 可以加一、减一、复制另一个槽位、取最大值或计算坐标。内置 AI 的大量临时槽都以 `temporary-goal` 命名，说明这是一种显式的全局寄存器式写法，缺少现代语言中的局部变量和函数调用。

`defconst` 只是给整数起名字，不能在运行中改变。可变状态要放进 `goal`；需要控制引擎行为时使用战略编号，例如 `sn-food-gatherer-percentage`、`sn-maximum-town-size`、`sn-target-evaluation-distance`、`sn-number-attack-groups` 和 `sn-wall-targeting-mode`。这些编号的名称以 `sn-` 开头，含义取决于游戏内核中对应的战术逻辑。内置 AI 的文本中 `set-strategic-number` 出现约 1,623 次，说明它除了写规则，也大量调整引擎自带的战术行为。

## 解释器、扩展命令和原生战术层

可以把运行中的 AI 分成三层理解。最上层是规则表、目标槽位和脚本控制流；中间层是规则解释器提供的查询与命令接口；下层是游戏内核的寻路、单位移动、资源、建造、训练队列、战斗和原生战术系统。三者共同决定一个电脑玩家的行为。

经典规则语言提供 `and`、`or`、`not`、`defrule`、`defconst`、`load`、计时器和大量 facts、actions。它没有常规的函数、局部变量和 `for` 循环。脚本把多个文件通过 `(load "...")` 合并成规则表，把可复用行为写成规则块，再用目标槽位和跳转指令模拟状态机和循环。`up-jump-rule` 按相对规则条数向前跳过一块规则，负值可以向后跳回，从而重复执行一段规则。内置 [`general.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/general.per#L32-L74>) 就用计数器和多次回跳，逐一比较自己村民的坐标，寻找离城镇中心最远的村民。这种循环靠规则重入完成，不会在单次动作调用里阻塞游戏。

《决定版》和社区扩展补丁 UserPatch 的脚本还支持一组 `up-` 开头的扩展命令，内置 AI 大量使用了它们。它们提供目标运算、更丰富的比较、计时器状态、对象数据读取、对象搜索、直接指定建造或训练位置等功能。例如 `up-find-local` 把己方符合类型的对象放进本地搜索列表，`up-find-remote` 把对方目标放进远程列表，随后可以用 `up-set-target-object`、`up-get-object-data`、`up-clean-search` 和带动作参数的 `up-target-point` 选择对象并下命令。这套方式通常称为直接单位控制，能让脚本绕过原生战术 AI，逐个给单位选目标、安排走位或指定建筑位置。

脚本控制流里有两类容易出错的写法。`#load-if-defined`、`#load-if-not-defined`、`#else` 和 `#end-if` 在载入阶段决定规则是否进入规则表，因此同一个文件可以同时维护不同难度、文明、地图和人口上限的规则。跳转则依赖规则在当前规则表中的相对位置或绝对编号，修改或插入规则可能改变所有后续编号。内置脚本在文件末尾用 `up-get-rule-id` 把某个规则编号写进目标槽，再用 `up-jump-direct` 跳到该槽保存的规则地址，以降低直接数规则条数带来的维护风险。

## 一局游戏中的决策循环

一局对局开始时，引擎先按当前设置载入和筛选规则，脚本执行初始化规则。初始化规则会设置大量战略编号、初始目标值、计时器、采集比例和难度相关常量。随后 AI 进入反复运行的规则轮次。

每一轮中，解释器按规则表顺序检查当前活跃规则。一个规则的全部事实（fact）在当前状态下成立，解释器就按顺序执行动作（action）。动作可以改变目标槽、战略编号和计时器，也可以查询对象、发出训练或研究请求、选择建造点、调整集合点、转移资源、发送聊天消息或改变外交立场。有些动作只更新脚本自己的状态，有些动作直到后续的游戏逻辑步（tick）才真正影响世界。

游戏内核收到命令后继续完成路径寻找、队列占用、资源扣除、单位生成、攻击判定和动画播放。原生战术系统还会根据脚本设置的战略编号，自行决定村民去采哪种资源、在哪里放建筑、哪些士兵组成攻击队、先攻击哪个目标。下一轮规则读到新的世界状态，再修正计划。回放和联机中的同步校验也作用于这个共享世界，AI 并没有独立于模拟之外运行。

内置 AI 的开局和兵种选择因此表现为一个有反馈的规则系统。它读取当前资源、人口、时代、已建成建筑、已训练单位、科技状态和敌情，进入某个策略分支，再在后续轮次里根据资源是否足够、人口是否卡住、城镇是否受攻击以及军队是否领先来切换分支。它不会在每轮重新搜索整棵游戏树，也没有显式的长期计划器；长线计划由目标值、计时器和多个模块之间的规则交接共同表示。

## 内置 AI 的模块分工

`Promisory` 的规则集中维护在若干主题文件里。下面的行数和 `defrule` 数量来自对当前安装文件的统计，数量包含注释掉的口径和未启用分支，适合观察模块规模，不能直接当作每局实际执行的规则数。

| 文件 | 行数 | 规则声明数 | 主要职责 |
|---|---:|---:|---|
| [`units.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/units.per>) | 14,531 | 1,109 | 村民、经济单位、军事单位的训练选择和兵种构成 |
| [`buildings.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/buildings.per>) | 13,523 | 1,079 | 房屋、资源营地、军事建筑、防御建筑和城墙的建造与选址 |
| [`tsa.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/tsa.per>) | 12,860 | 967 | 选择攻击系统、集结攻击队、目标处理和战斗微操入口 |
| [`init.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/init.per>) | 10,954 | 928 | 全局初始化、战略编号、难度、目标玩家和开局方向 |
| [`researches.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/researches.per>) | 7,184 | 646 | 升时代、经济科技、军事科技和研发前提的判断 |
| [`general.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/general.per>) | 7,393 | 559 | 通用辅助逻辑、特定地图处理、维修和村民调度等 |
| [`gatherers.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/gatherers.per>) | 5,356 | 453 | 根据时代、资源余量和策略设置各资源采集人数比例 |
| [`interaction.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/interaction.per>) | 4,503 | 406 | 聊天、嘲弄信号、贡品、外交和与玩家互动的规则 |

其余文件也各自承担完整功能。`escrow.per` 通过预留资源防止村民把升时代或关键科技的钱花掉；`threats.per` 统计敌方兵种和威胁，为兵种选择和撤退判断提供输入；`boarhunting.per` 和 `scoutcontrol.per` 处理前期引野猪、侦察和探路；`trade.per` 处理贸易；`watercontrol.per` 管理水上经济、船坞和战舰；`resign.per` 汇总人口、军队和资源损失来决定是否投降。`extremebuildings2.per`、`extremebuildings3.per`、`extremebuildings4.per` 等规则只在最高难度分支中更多参与，承担额外建造和布局行为。

经济部分最典型的做法是周期性写入采集比例。内置 AI 会在封建、城堡、帝王等不同阶段，按村民数量、食物余量、已建市场和铁匠铺、兵营或靶场等条件，把木材、食物、黄金、石料比例写成不同的组合。[`gatherers.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/gatherers.per#L21-L76>) 中的多组规则正是这种“先识别局面，再改原生分配参数”的写法。预留资源则通过 `set-escrow-percentage` 和 `up-modify-escrow` 完成，脚本可以在目标正在攒钱时把一部分收入视为不可花，达到目标后再释放或恢复比例。

侦查、战斗和地图处理也以同样的条件分支表达。`init.per` 会在开局根据文明、地图类型、队伍位置和对手情况设置 `strategy` 等目标；`units.per` 的大量规则按对方已有的兵种和数量选择长矛兵、弩手、骑士等克制单位，也会在缺金或地图与经济受压制时切换到替代兵种；`threats.per` 评估敌军的总体威胁。`tsa.per` 负责决定使用原生攻击编组还是更细的逐单位控制，并设置攻城目标、城墙处理、撤退和集火等参数。原生引擎继续承担寻路、碰撞和多数近战、远程单位的基础执行，所以这些规则的重点是决定“练什么、何时攻、打谁、在哪个区域集结和何时退”。

## 难度如何改变同一个 AI

内置 AI 的六档难度主要共用同一套规则文件。载入器根据 `DIFFICULTY-EASIEST`、`DIFFICULTY-MODERATE`、`DIFFICULTY-HARD` 等符号只纳入对应分支，从而改变 `civilian-percent`、`military-percent`、`ability-to-dodge`、`ability-to-kite`、`max-delay`、城堡和市场数量等常量。[`customConstants.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/customConstants.per#L7383-L7567>) 中，低难度分支的村民比例和军队比例更低，最高两档为 100；最高难度把投射物躲避和风筝能力的内部数值调得更严格。

低难度还会主动削弱自己。规则在检测到玩家领先且满足时间条件时，用 `fe-cc-effect-percent` 修改村民、防御建筑和攻城单位的参数，并增加 `difficulty-adjustment` 计数，避免同一局无限叠加。[`init.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/init.per#L2113-L2153>) 明确让 Extreme 不进入这段自我削弱逻辑。社区对相邻版本的逐文件分析也指出，Hardest 和 Extreme 的经济、军队上限相同，Extreme 的差异主要是更积极的躲避和风筝参数，以及 `diff-fp` 控制的额外规则，例如更细的微操、早期民兵骚扰、侦察兵操作、关键建筑维修和城墙布局。普通难度和低难度则会在村民上限、军队上限、额外建筑延迟和自己领先时的削弱次数上依次放宽。

大厅里的让分设置（handicap）与 AI 难度是两套机制。`handicap` 会在开局时由 [`Effects.xs`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/xs/Effects.xs#L140-L177>) 对指定玩家的建筑和村民生命值、村民工作效率、采集加成、军事单位训练时间等按倍率修改。AI 脚本读取的是难度常量，大厅 handicap 则直接改单位或玩家的属性；两者同时存在时会叠加。

“默认不作弊”也需要拆开看。当前内置脚本把资源作弊目标设为 `no`，相关加资源规则被放在未启用的条件块中，所以默认对局没有凭空加资源。不过脚本能查询的事实并不都遵守战争迷雾。官方指南在 `players-unit-count` 等按玩家统计的事实下明确写着 fog is ignored，而内置的兵种判断确实使用了 `players-unit-type-count`，例如 [`units.per`](<E:/Steam/steamapps/common/AoE2DE/resources/_common/ai/Promisory/units.per#L2929-L2943>) 中按对方弓箭手、长矛兵和骑射手的数量选择训练方案。也就是说，它可以在未看到敌方单位时读取全局的兵种数量统计，靠规则库反制兵种；这与直接给资源或忽略科技、人口限制是两回事。

## 能力边界与工程启示

这套实现的能力边界主要来自规则轮次和手写知识。规则每秒运行多次，但世界状态只在 tick 中变化，脚本往往要等到下一轮才能对新情况作出反应。大型规则库每次轮次要扫描大量规则，内置脚本使用 `up-jump-rule`、`up-jump-direct`、计时器和按需加载的分支降低开销。规则是确定性文字和整数运算，结果主要由当前状态、加载分支和脚本顺序决定；它没有可学习的权重，跨对局的新知识主要靠作者改脚本和改游戏数据。

脚本可以访问和命令游戏内核已经实现的行为，因此它不需要自己计算完整寻路。原生系统提供了稳定的采集、建造、编队和基础战斗能力，脚本通过战略编号影响这些系统，必要时才逐单位接管。这个分工让内置 AI 能覆盖大量文明、地图和规则组合，也限制了它的精细程度。社区制作的高水平 AI 往往把更多资源交给脚本直接控制，例如逐村民分配任务、逐单位选目标、根据射程和地形计算走位，同时付出更高的规则数量和 CPU 开销。

如果要实现一套类似系统，核心组件包括可查询且区分信息权限的世界接口、保存计划状态的规则运行时、能接收命令的游戏内核、稳定的寻路和基础战斗执行层，以及能显示规则位置、目标值、战略编号和搜索列表的调试器。游戏数据的文明、单位、科技、护甲和建造限制也必须是规则可查询的正式接口，否则脚本无法写出可靠的克制与生产逻辑。用现代编程语言重做时，可以用明确的结构体、函数和协程替代目标槽与跳转，但仍需要保留同样清晰的分层：脚本作决策，引擎负责执行，状态查询受规则约束。

## 资料与验证范围

本次工作读取了本机安装文件、官方随包的《Computer Player Strategy Builder Guide》以及社区整理的 AI 脚本参考，没有运行游戏或运行基准脚本测试。[AI Scripting Encyclopedia](https://airef.github.io/) 收录了命令、参数、战略编号和直接单位控制说明；[Leif 的 DUC 教程](https://airef.github.io/resources/articles/leif-duc-tutorial-1.html) 解释了本地搜索、远程搜索和选中对象后下命令的流程；[How the AoE2 DE AI scripts work](https://github.com/daominah/age_of_empires_ror_hd/blob/master/data2_daominah/aoe2de_ai/how_ai_scripts_work.md) 对当前决定版的难度、模块、微操和社区 AI 做了逐文件核对。最后一篇的版本号比本机安装版本旧，因此本文只把它用于交叉验证行为模式，模块规模、规则数量和本机实例均以当前安装文件为准。

脚本的存在和命令名称可以由文件直接确认，规则在具体局面下的强度则不能仅靠静态读取判断。本文没有对 Extreme 的胜率、各文明对局的平衡性、社区 AI 的强弱或规则轮次的精确频率作实测结论。
