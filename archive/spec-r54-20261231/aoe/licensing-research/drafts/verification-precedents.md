# 微软其他系列付费创作先例及 Riot、Valve 行业参照事实验收

验收基准日为 2026-12-18。验收对象是 `licensing-research/drafts/report-v1.md`（下称初稿）中与 Minecraft、Microsoft Flight Simulator、Bethesda、Halo、Riot Games、Valve 有关的事实、日期、适用范围、金额及证据局限；比对底稿为 `licensing-research/evidence/ms-precedents.md`（下称微软卷宗）和 `licensing-research/evidence/industry-precedents.md`（下称行业卷宗）。本次没有修改初稿，也没有删除、移动文件或接触 `.git`。

初稿对三条微软付费渠道的主要描述和总体判断与卷宗基本一致，未发现把“在官方市场内获准出售特定插件或模组”写成“开放原版素材权”，也未发现虚构官方分成百分比、审批周期或当前获批名单。需要修订的主要问题是 Riot 变现条件写得过于完整、确定：初稿遗漏了 2013 年 API Terms 对收费访问 Game Information 另行要求事先书面批准的规定，也没有保留它与 2025 年、2026 年政策并行适用关系未获说明这一证据局限。该项列为阻断项。另有 **8 项非阻断建议**，其中 Bethesda 对生成式人工智能内容的禁令完全未进入初稿，属于应优先补入的范围遗漏。抽查通过或部分通过 **15 项**，其中 1 项只是已列具体条件准确，整体受阻断项限制。总体判断是“存在 1 项阻断，修订并复核前不签发这一部分；其余主体结论可用”。

## 阻断项

### B-1 Riot 附条件变现阶段遗漏 2013 年 API Terms 的事先书面批准要求及并行未决

- **初稿短引：**“公开产品须在 Developer Portal 注册并取得 Production Key，只有状态达到 Approved 或 Acknowledged 的产品才可附条件收费；条件包括保留免费层级、收费内容须增加新信息、新审美、新见解或新理解，允许订阅、捐赠、众筹、赛事报名费等……”（初稿第 87 行）。后文仅依据 API Terms 写“API 许可被明示为可撤销，官方可随时终止”（同段），未提该条款还另有收费审批要求。
- **URL 与卷宗行：**[Riot General Policies](https://developer.riotgames.com/policies/general)（页面标示 LAST UPDATED: MAY 29, 2025）在 Monetization 下确实写“You may monetize your product as long as your product is registered on the Developer Portal and your product status is either Approved or Acknowledged”；[Riot API Terms & Conditions](https://developer.riotgames.com/terms)（LAST UPDATED: DECEMBER 9, 2013）在 Licensed Uses and Restrictions 下同时写：为访问 Game Information 收费等，须通知 Riot 并取得 prior written approval，未取得可终止 API 权利；[Game Specific Policies](https://developer.riotgames.com/policies/game-specific) 标示 LAST UPDATED: AUGUST 21, 2026。对应行业卷宗第 27、30、33、58、104 行；第 58 行明确说两份现行可访问文本并存、页面没有说明适用关系，第 104 行把这种关系列为未验证。
- **核实结果：**初稿所列免费层级、新增价值、允许的收费形式和禁止事项本身有官方依据，遗漏发生在“允许变现的全部前置条件”这一层。2013 年条款针对转售、许可应用、对访问 Game Information 收费或要求付款，附加了通知与事先书面批准义务；2025 年通用政策和 2026 年游戏专属政策则按注册状态及行为条件放行。现有证据没有说明后者取代前者、状态获批即等于书面批准，或两项要求如何合并适用。本次直接抽查 Riot 官方三个页面，确认日期、原文和并存状态均与卷宗一致，无法从公开页面消解该问题。
- **建议：**在第 87 行“允许订阅、捐赠……”之后补一段限定：现行通用政策列出状态制和实体条件，但 2013 年 API Terms 对收费访问 Game Information 另要求通知并取得事先书面批准，且 Riot 的政策页面没有解释二者如何并行；收费前应把“按现行政策获得批准状态是否同时满足 API Terms 的书面批准”列为向 Riot 取得的书面确认事项。把“只有状态达到……才可附条件收费”改为“通用政策规定，已注册且状态为 Approved 或 Acknowledged 的产品可在下列条件下变现；API Terms 另有如下要求”，避免被读成唯一或完整条件。这是对 Riot 规则确定性的重大限定，必须在定稿中保留。该问题只影响 Riot 参照的准确性，不改变初稿“Riot 规则不约束微软或《帝国时代》”的结论。

## 非阻断建议

### N-1 Minecraft 使用指南的“明确不得当作其他平台素材出售”是卷宗未支持的加强表述

- **初稿短引：**“使用指南对商业利用另设严格限制，并明确不得把游戏内容当作其他平台的素材出售。”（初稿第 75 行）
- **URL 与卷宗行：**[Minecraft Usage Guidelines for Fans and Creators](https://www.minecraft.net/en-us/usage-guidelines)；微软卷宗第 26、28、42 行。卷宗只记录宽泛的商业使用定义、未明确允许即不得使用、不得再分发游戏或游戏文件以及具体收费例外，没有记录上述原句或同义明示条款。
- **核实结果：**本次经渲染阅读重新取得现行官方页面。页面明确写商业使用包括与他人分享使用 Minecraft 名称、品牌或资产，即使不收费；“不得商业使用或商业化利用任何我们制作的内容，除非指南明确允许”“不得再分发游戏、游戏的任何改动或游戏文件”。本次读取的页面没有“不得把游戏内容当作其他平台的素材出售”这一具体表述，卷宗也不支持“明确”二字。报告的整体结论仍由更宽泛的限制支撑，所以列为非阻断。
- **建议：**改为“使用指南把商业使用定义得很宽，未获明确允许的商业利用不在宽免内，并禁止再分发游戏及游戏文件；指南没有授予把原版游戏素材或游戏文件当作其他平台产品素材出售的权利”。报告结论可以建立在宽泛限制和未授权之上，不必把它写成一条原文不存在的具体禁令。如果团队确实见过该具体原句，应补原始 URL、段落和日期；否则删除“明确不得”所暗示的直接依据。

### N-2 Minecraft 付费 Bedrock 内容的渠道排他说得过满

- **初稿短引：**“Bedrock 的精选地图、皮肤和材质则要经官方审核进入 Marketplace 才能按市场规则销售。”（初稿第 75 行）
- **URL 与卷宗行：**微软卷宗第 30、32、34、42、92、94、124 行。[Minecraft Partner Program](https://www.minecraft.net/en-us/partner) 与 [Provider Agreement](https://partner.microsoft.com/en-us/AccountStaticRes/GetHtml?htmlPath=minecraftagreement.html) 的卷宗摘录。
- **核实结果：**审核后经 Marketplace 销售、Microsoft 结算有依据；卷宗同时反复限定提供者协议只部分核实，且只说“未找到”独立出售 Minecraft Mod、附加内容或材质包的一般公开许可。未检得许可不等于已经证明所有场外销售均被明文禁止，“才能”比证据更强。该加强只会让读者更保守，不改变不要把 Minecraft 资格用于《帝国时代》的结论。
- **建议：**改为“已核实的付费 Bedrock 创作销售走官方审核的 Marketplace 并由 Microsoft 结算；本次未检得在站外独立出售此类付费内容的公开一般许可”。保留“未检得”的证据边界。

### N-3 MSFS SDK 禁令的主语、对象和强度被写得过宽

- **初稿短引：**表内写 SDK“禁止竞争性模拟产品、基准测试、竞争分析、人工智能或机器学习及情报收集”（第 71 行）；正文写“SDK 对分析、基准测试和人工智能用途的限制直接切断了把它拿来开发通用复盘工具的解释”（第 77 行）。
- **URL 与卷宗行：**[MSFS 2024 SDK EULA](https://docs.flightsimulator.com/msfs2024/retail/introduction/sdk-eula/) 第 1(a)、1(g) 条；微软卷宗第 48、56、58、101 行。第 56 行记录原文为将“SDK 及其组件”用于“competitive benchmarking, competitive analysis, AI or machine learning, or intelligence gathering”；第 58 行明确只记录许可文字，不对具体产品是否构成竞争分析作结论。本次抽查官方检索摘要复现了第 1(g) 条同一原句，但官方全页超过阅读器返回上限，完整段落核读仍以卷宗为准。
- **核实结果：**条款禁止的是把 Software 包括其组件用于开发竞争性飞行模拟产品，或用于竞争性基准测试、竞争分析、AI 或机器学习、情报收集。初稿把“竞争性”只放在基准测试之前，后面的“分析、基准测试和人工智能”读起来像泛指所有此类活动。“直接切断”是对具体产品许可结论的断言，强于卷宗“不在明文授予用途内、对若干分析用途有明示限制、不对具体产品下定论”的审慎表述。SDK 的 Purpose 仅限开发 MSFS 2024 Add-Ons，这一核心限定初稿已写出，故总体不可外推的结论成立，列为非阻断。
- **建议：**第 71 行改为“禁止将 SDK 及其组件用于开发竞争性飞行模拟产品，或用于竞争性基准测试、竞争分析、AI 或机器学习、情报收集”；第 77 行改为“其许可目的仅限开发 MSFS 2024 Add-Ons，且对上述分析、AI 等用途另有明示限制，因此不能把 SDK 许可当作通用复盘分析工具的授权依据”。移除“直接切断”的绝对化结论，保留客体限定即可。

### N-4 MSFS“官方认可的站外卖插件”容易被读成官方背书

- **初稿短引：**“官方同时明确保留作者在自有网站卖插件的能力，因此这里确实存在官方认可的站外商业销售”（第 77 行）。
- **URL 与卷宗行：**[Marketplace Partner Program](https://www.flightsimulator.com/partner-program/) 原话“Becoming a partner doesn’t alter your ability to sell your content on your own websites and storefronts”；微软卷宗第 9、50、52、105 行。
- **核实结果：**官方承诺的是加入官方市场不改变既有站外销售能力，并没有说对每个站外插件作出认可、认证或背书。初稿前一句已经用“不影响”准确表达，后一句的“官方认可”却提高了确定性，可能被营销或产品同事误引。“保留站外渠道”本身有依据，因此不阻断。
- **建议：**改为“官方明确保留作者在自有网站和店面销售为模拟器制作的插件这一渠道，加入官方市场不改变该能力；这不等于微软认可每一件站外插件，更不授权使用模拟器本体、引擎或原版素材”。后面紧接的 SDK 与客体限定应保留。

### N-5 表头“权利方”对 Asobo、Bethesda Game Studios 的法律定性没有卷宗支持

- **初稿短引：**表格列头“项目与权利方”（第 68 行）；Flight Simulator 行标“Microsoft、Asobo”（第 71 行），Bethesda 行标“ZeniMax（微软全资子公司）、Bethesda Game Studios”（第 72 行）。
- **URL 与卷宗行：**微软卷宗第 48、56、62、66、103 行；[MSFS SDK EULA](https://docs.flightsimulator.com/msfs2024/retail/introduction/sdk-eula/) 以 Microsoft Corporation 为协议相对方，[Bethesda Provider Agreement v3](https://bethesda.net/data/bethesdagames-partner-agreement-v3/en.html) 以 ZeniMax Media Inc. 为相对方。
- **核实结果：**卷宗能证明 Asobo 是官方列出的开发方或项目参与方，BGS 是协议所述游戏开发工作室；没有核读其权利归属合同。把开发商名称与 Microsoft、ZeniMax 一并置于“权利方”列，可能让读者误以为已确认其共同许可权或签约主体地位。正文后续对 Microsoft、ZeniMax 的合同主体区分准确，故只是表头与列项精度问题。
- **建议：**列头改为“项目与相关主体”；若保留“权利方”列头，则只列已由协议或权属规则证明的主体，Asobo、BGS 仅在正文称为开发方，除非补充权属或授权链证据。

### N-6 Bethesda 付费作品的生成式 AI 禁令未写入初稿

- **初稿短引：**表内列出申请条件“申请要有作品集、Creation Kit、指定游戏、Bethesda.net 与 Xbox 账户、多因素认证及 Discord”（第 72 行）；正文称“作者用官方工具制作，逐件提交审核”（第 79 行），两处均未写生成式 AI 限制。
- **URL 与卷宗行：**[Bethesda Game Studios Creations 申请页与 FAQ](https://creations.bethesda.net/en/creators/bethesdagamestudios)；微软卷宗第 68、70、72、76、78 行。第 72 行明确记录 FAQ：“不得包含任何由生成式人工智能制作的内容。”
- **核实结果：**本次经渲染阅读官方 FAQ，原文为“Creations cannot contain anything produced through generative AI.”属实；同页还说明作品须独立运行、使用其他作者内容须事先获合同或许可。初稿只写作品须拥有或取得权利，未提生成式 AI 绝对禁令，读者可能以为只要原创、权利清晰即可提交任何制作方式的作品。遗漏不会使现有先例结论反转，但关系到能否把 AI 辅助制作的内容用于该渠道，属于重要范围遗漏。
- **建议：**在第 72 行商业化边界或第 79 行 Bethesda 段补明“官方 FAQ 规定付费与免费 Creations 均不得包含任何由生成式人工智能制作的内容”，并注明这是 Bethesda 当前 FAQ 的规则而非所有微软渠道通例。可同时补“作品须能独立运行，不依赖其他社区作品”，但不影响初稿现有结论。

### N-7 把 LoL 专属的数据经纪禁令写成了 Riot 全生态规则

- **初稿短引：**“同时禁止博彩、在 Riot 游戏内投放广告、数据经纪和提供不公平竞技优势。”（第 87 行）
- **URL 与卷宗行：**[Riot General Policies](https://developer.riotgames.com/policies/general)、[League of Legends Developer API Policy](https://developer.riotgames.com/docs/lol)、[Game Specific Policies](https://developer.riotgames.com/policies/game-specific)；行业卷宗第 27、28、33、58 行。
- **核实结果：**博彩、免费层级、不得给玩家不公平优势等见于通用政策；不得做 API 与另一家公司之间的“data broker”只见于 LoL 游戏专属文档，并非通用政策逐字规则。通用政策禁止在 Riot properties 投放广告，范围包括游戏内、加载画面和 Riot Client；初稿只写游戏内，范围写得偏窄。Game Specific 页面按不同游戏分别列规则，初稿没有交代这项数据经纪禁令的适用层级。这种泛化会让读者高估通用政策的覆盖范围，属于适用范围和出处不准确，但没有扩大可用于商业产品的权利，故列为非阻断。
- **建议：**改为“通用政策禁止博彩、不公平竞技优势及在 Riot 资产（包括游戏内、加载屏和 Riot Client）投放广告；以 LoL 为例，其开发者政策还禁止数据经纪，具体游戏还须逐项核对 Game Specific Policies”。保留游戏专属性质，不把 LoL 的限制无条件套到 Riot 全部游戏。

### N-8 Steam Web API 的“没有批准名册”没有说到免费自助不等于明确商业批准

- **初稿短引：**“Steam Web API……免费提供，通过 API Key 与使用条款自助接入；许可允许为终端用户个人使用分发 Steam Data……”以及“条款没有给出商业回放产品的批准名册，也没有授予原始整场回放数据或全部游戏素材。”（第 93 行）
- **URL 与卷宗行：**[Steam Web API Terms of Use](https://steamcommunity.com/dev/apiterms)（Last updated July 2010）第 1、2、9、11 条；行业卷宗第 41、66、68、70、72、74 行。
- **核实结果：**初稿对免费、API Key、条款许可、个人使用分发及各项限制的表述正确。官方条款只明确免费提供 API，并允许为终端用户个人使用经应用分发 Steam Data，没有明确商业产品许可、订阅收费条件或专门商业审批路径。初稿用“没有批准名册”描述缺少某一名单，既不是条款的核心限制，也可能让读者把注意力放错，误以为只要不在名单就有商业资格。初稿已经写出个人使用目的且后文说不能推断批准商业回放产品，因此只列为非阻断的清晰度建议。
- **建议：**改为“API 免费、凭 Key 并接受标准条款即可接入，但许可将分发限于终端用户个人使用；条款没有明确授予商业回放或商业分析授权，也没有专门商业审批、订阅收费或分成安排。免费自助接入不等于 Valve 已批准某个商业产品”。如需展开限制，可补每日 100,000 次上限，并继续注明 OpenDota、GSI、Dota 2 GC 或第三方解析器不是 Valve 授权证据。

## 抽查通过项

以下各项的“初稿短引”均来自 `licensing-research/drafts/report-v1.md`，行号随引文标出；“卷宗”指两份证据文件的行号。建议均为“保留现有表述”，已另有非阻断措辞建议的除外。

### Minecraft

**P-A1 Marketplace 的审核、资格与当日申请状态（通过）。** 初稿短引：“申请人须有原创作品集和企业化运营能力，每次提交都审质量与适宜性……伙伴页在取证日表示暂不接受直接申请，可登记通知或联系官方出版伙伴。”（第 70 行）来源：[Minecraft Partner Program](https://www.minecraft.net/en-us/partner)、[Becoming a Minecraft Marketplace Partner](https://help.minecraft.net/hc/en-us/articles/360058530652-Becoming-a-Minecraft-Marketplace-Partner)；微软卷宗第 24、30、32、125 行。核实结果：官方伙伴页要求高质量原创作品集、以企业方式运营并提交主视觉、截图、预告等，每次新提交审质量与适宜性；本次渲染读取也直接看到“Even if we aren't accepting applications at this time”及邮件更新、官方 publisher 路径。初稿没有把登记通知写成可立即申请或保证获批，准确。建议：保留；不必补最低营收、员工数或审批周期，因为官方页面没有公开。

**P-A2 Java 原创 Mod、付费服务器、免费实况的边界（通过）。** 初稿短引：“Java 原创 Mod 不得出售或借其牟利。符合条件的正版服务器可以收费，须只服务购买正版游戏的用户、同收一价等并受规则约束；免费实况视频另不得设付费墙或向观看者收费。”以及“收费对象是 Minecraft 内的获批创作或合规服务器；不是……可把原版素材用于独立回放软件的权利。”（第 70 行，另见第 75、83 行）来源：[Minecraft EULA](https://www.minecraft.net/en-us/eula)、[Minecraft Usage Guidelines](https://www.minecraft.net/en-us/usage-guidelines)；微软卷宗第 28、38、40、42、44、93、119 行。核实结果：EULA 将原创 Java Mod 的出售、试图据此赚钱列为条件反面，并禁止分发 Modded Versions；使用指南允许服务器收费，条件包括只能是持有正版付费游戏的用户、每人同价、可使用全部启用的 Mod、运营者全程拥有或控制服务器；视频须整段免费、无付费墙及其他观看收费。初稿把服务器收费对象写成“合规服务器”而非“可售卖游戏素材或客户端”，并反复排除向独立游戏移植，未发现该项误写。建议：保留，尤其保留“收费对象是访问或获批内容、不是素材权”的限定。

**P-A3 Minecraft 费率与部分核实状态（通过）。** 初稿短引：“Minecraft 的提供者协议仅从搜索索引读到部分条款，未取得全文，本报告未据此给出完整费率表。”（第 115 行）来源：[Minecraft Online Durables Provider Agreement](https://partner.microsoft.com/en-us/AccountStaticRes/GetHtml?htmlPath=minecraftagreement.html) 的卷宗摘录；微软卷宗第 19、24、34、36、124 行。核实结果：卷宗确认全文未取得，索引仅显示部分固定美元档位且摘录有截断，不能据此给全表、百分比或创作者实收；初稿披露了访问限制且没有引用 70/30 或补造档位。建议：保留该证据局限；如以后取得全文，再补完整档位并区分 25 美元顺延与 Learn 的 50 美元门槛适用关系。

### Microsoft Flight Simulator

**P-B1 申请、协议、代理模式与官方未公布百分比（通过）。** 初稿短引：“报名免费，但必须申请并经审核批准，之后签 Marketplace Provider Agreement、提交税务及银行资料，发布后自动收款；采用代理销售模式，由创作者为插件定价。”以及“官方未公布分成百分比，不能引用未经证实的70/30说法。”（第 71 行）来源：[Marketplace Partner Program](https://www.flightsimulator.com/partner-program/)、[Marketplace Partner Program FAQ](https://flightsimulator.zendesk.com/hc/en-us/articles/360015914839-Marketplace-Partner-Program-FAQ)；微软卷宗第 48、50、52、54、123 行。核实结果：官方现行页面确认参与不收费但须申请并获批，获批后接受协议、提交税务银行资料，发布后按付款资料自动收款；采用 Agency model，创作者自定内容价格。页面没有公布分成比例或计算公式，卷宗中的 70/30 仅为第三方估算且未采用。建议：保留；无需补任何未经官方确认的百分比。

**P-B2 站外销售先例的客体限定与 SDK 提示已写入（实质通过）。** 初稿短引：“官方同时明确保留作者在自有网站卖插件的能力，因此这里确实存在官方认可的站外商业销售；客体仍是经 SDK 制作、为模拟器运行服务的插件”（第 77 行），表内也写“这是最明确保留站外销售的插件先例，但客体仍是为该模拟器制作的 Add-Ons。”（第 71 行）来源：微软卷宗第 9、50、52、56、58、105、107 行及官方伙伴页、SDK EULA。核实结果：官方确实明确加入伙伴不改变自有网站和店面销售；卷宗将其许可客体限定为为 Flight Simulator 制作的插件，并指出并未扩展到模拟器本体、引擎、原版素材或数据。初稿没有把站外销售写成可以独立复制模拟器素材，也写入 SDK 的用途限制，因此就“是否忽略 SDK/EULA 限制”这一实质问题通过。建议：保留客体限定和 SDK 提示，并按 N-3、N-4 收紧“禁止全部分析、AI”“直接切断”“官方认可”的措辞。

### Bethesda 与 Halo

**P-C1 Verified Creator 门槛、三款游戏和平台独家（通过）。** 初稿短引：“只有获批的 Verified Creators 才能出售付费内容；申请要有作品集、Creation Kit、指定游戏、Bethesda.net 与 Xbox 账户、多因素认证及 Discord，团队须用注册企业并加入 Microsoft Partner Center。”以及“仅限 Starfield、Skyrim Special Edition、Fallout 4；付费作品须每个过审，由 ZeniMax 定终端价并独家销售，不得在第三方网站分发。”（第 72 行）来源：[Bethesda Game Studios Creations 申请与 FAQ](https://creations.bethesda.net/en/creators/bethesdagamestudios)、[BGS Creations Provider Agreement v3](https://bethesda.net/data/bethesdagames-partner-agreement-v3/en.html)；微软卷宗第 62、66、68、70、72、76 行。核实结果：此次渲染读取 FAQ 与本次官方协议全文相互印证。所有人可免费发布，只有获批 Verified Creator 可销售并获每笔版税；申请需经验或学习意愿、作品集、最新版三款游戏之一的 Creation Kit、关联 Xbox 的 Bethesda.net 账户、MFA、网络及 Discord；以团队申请须为收款用途的注册企业，获批后加入 Partner Center。协议约定逐一书面批准 Offering，ZeniMax 定终端售价且为排他分销销售方，禁止第三方网站分发。初稿没有把它写成无门槛或可脱离官方渠道销售。建议：保留；另按 N-6 补生成式 AI 禁令。

**P-C2 2025 年 v3 协议的固定美元档位、数量和版本限定（通过）。** 初稿短引：“2025年 v3 协议列每笔成交 **0.37至18.75美元、共16档**固定版税，并非销售额百分比。”（第 72 行），并在第 115 行提醒协议标题日期、网页修改日与实际生效日不同。来源：Bethesda Provider Agreement v3 官方全文的 Exhibit A；微软卷宗第 62、76、126 行。核实结果：本次直接读取官方页面，文件标题为“BGS Creations Online Durables Provider Agreement_Confidential_March_2025- Final Version”，URL 为 v3。Exhibit A 列 Approved Offerings 的 Royalty Tier Fees，Tier 1 至 Tier 16 依次为 0.37、0.75、1.12、1.50、1.87、2.25、2.62、3.00、3.37、3.75、5.62、7.50、9.37、11.25、15.00、18.75 美元；第 9.1 条按已完成销售的份数乘对应 Royalty Fee，并排除退款、违约、退货、重新下载；第 5.3 条说明提供者从档位中选定 Royalty Fee，终端售价由 ZeniMax 决定。第 1.1 条明确协议须经 ZeniMax 在提交材料并点击接受后书面确认才生效。初稿的区间、16 档、固定按件、2025 v3 与第 115 行日期提醒均准确。建议：保留数字和日期限定，不把它改写成分成率、普遍版税或任意游戏适用。

**P-C3 Halo 2021 年电竞商店交易的主体、历史状态与 Forge 界限（通过）。** 初稿短引：“2021年公告显示，战队与赛事运营方经过申请、遴选、制作游戏内内容和签约；赛事运营方的地区套装收入也分给相应运营方。”以及“官方只说获选伙伴取得‘significant share’的游戏内销售收入，未公布费率；这是历史安排，2026年是否延续未核实。没有公开证据表明普通 Forge 作者可付费上架。”（第 73 行，另见第 81 行）来源：[August 2021](https://www.halowaypoint.com/news/designing-the-halo-esports-ecosystem-august)、[November 2021](https://www.halowaypoint.com/news/designing-the-halo-esports-ecosystem-november)、[Forge Beta FAQ](https://www.halowaypoint.com/news/halo-infinite-forge-beta-faq)；微软卷宗第 80 至 86、97、107、127 行。核实结果：卷宗中的官方原文显示对象是申请、遴选、制作内容并签约的战队与赛事运营方；8 月说获选战队取得 significant share，11 月说首日 Esports Store 全部物品分享收入，地区套装也分给相应赛事运营方。Forge Beta FAQ 只介绍免费社区地图进入社区或经识别、协作、性能检查后进匹配池，无付费上架或作者分成规则。初稿没有把电竞合作写成普通 Forge UGC 商店，也写明历史状态与费率未核实。建议：保留历史措辞和“不适用于普通 Forge 作者”的边界。

### Riot Games

**P-D1 注册、审核状态及已列出的收费行为条件本身准确（部分通过，整体受 B-1 限制）。** 初稿短引：“公开产品须在 Developer Portal 注册并取得 Production Key，只有状态达到 Approved 或 Acknowledged 的产品才可附条件收费；条件包括保留免费层级、收费内容须增加新信息、新审美、新见解或新理解，允许订阅、捐赠、众筹、赛事报名费等……”（第 87 行）来源：[General Policies](https://developer.riotgames.com/policies/general)、[LoL Developer API Policy](https://developer.riotgames.com/docs/lol)、[Getting Started](https://developer.riotgames.com/docs/portal)；行业卷宗第 27 至 29、50、58 行。核实结果：General Policies 标示 2025-05-29，确实以注册且状态为 Approved 或 Acknowledged 为可收费条件，要求免费层级、收费内容具有新增信息或理解等性质，允许订阅、捐赠、众筹、赛事报名费、不可兑回法币的货币；LoL 文档同样列明。公开产品需要 Production Key、Development/Personal Key 不得用于公开产品也有 Getting Started 与安全规则支持。这里的各项本身与原文相符，整体不完整之处及数据经纪范围问题分别见 B-1、N-7。建议：保留这些具体条件，但必须与 B-1 补充一同出现，不能单独作为 Riot 收费合规清单。

**P-D2 2026 年内存访问变更、过渡期与申请积压（通过）。** 初稿短引：“官方支持文章称自2026年10月6日起默认阻止未知第三方应用访问游戏内存，已知获批工具有到2027年4月的迁移期，并把官方 API 描述为获取游戏数据的唯一获准机制。”以及“2026年12月的更新中自述 API Key 申请存在大量积压，部分等待超过12个月，并预告政策页面将改版”（第 89 行）。来源：[Riot Support — Game Memory Access Removed for Third Party Apps](https://support.riotgames.com/en-us/riot/performance/game-memory-access-removed-for-third-party-apps)、[Riot DevRel — Hello from Riot DevRel](https://developer.riotgames.com/devrel-update-december-2026.html)；行业卷宗第 31、34、60、89 行。核实结果：支持文章写明自 2026-10-06 起对所有未知第三方应用默认阻止游戏内存访问，适用于 League、TFT、VALORANT 等；对已知且当前获批工具延长宽限至 2027 年 4 月以迁移到获批 API；原文称其是“the only allowed mechanism for retrieving game data”。DevRel 2026 年 12 月页面写有四位数 API Key 申请积压、一些等待超过 12 个月，并称正与法务和游戏团队沟通更新政策，未发布新政策文本。日期、范围与“并非即时或确定”的推论有据。建议：保留；不要把这篇文章当新许可条款或声称 Riot 已公开完整审批时限。

**P-D3 Replay API 是本地客户端控制而非原始回放批量下载（通过）。** 初稿短引：“Replay API 只提供本地回放客户端的相机、播放、渲染与录制控制，未显示批量下载原始回放的接口。”（第 87 行）来源：[Riot LoL Developer API Policy — Replay API](https://developer.riotgames.com/docs/lol#game-client-api_replay-api)；行业卷宗第 54、56、90、106 行。核实结果：官方文档称 Replay API 用于调整游戏内回放相机，默认关闭，启用后在本地 `127.0.0.1:2999` 提供 replay/game、replay/playback、replay/render、replay/recording、replay/sequence，作用为进程信息、读取修改播放状态与时间、渲染属性、录制状态与输出路径、镜头序列。文档没有列出下载原始回放文件、完整逐帧事件流或批量导出。初稿说“只提供”时未逐一列镜头序列控制，但列举的相机、播放、渲染、录制和“本地控制、未见批量下载”实质准确。建议：保留；若要穷尽列举，可把“镜头序列”补入，不改变结论。

**P-D4 Mobalytics 的 2019 年 LoR 合作被正确限缩，未写成微软承诺或当前名单（通过）。** 初稿短引：“可以核实的是2019年 DevRel 与 Mobalytics 合作制作 Legends of Runeterra 图鉴等工具，不能据此把它写成当前获批的商业回放案例。”以及“这些规则只约束 Riot 的生态，不能当作微软已有同等计划的证据。”（第 91 行，另见第 16、95、115 行）来源：[Legends of Runeterra Developer Challenge Announcement](https://www.riotgames.com/en/DevRel/legends-of-runeterra-developer-challenge-announcement)；行业卷宗第 35、62、100、104、110 行。核实结果：卷宗记录官方 DevRel 2019-11-04 公告说与 Mobalytics 合作多月制作 LoR 卡牌图鉴、构筑器、Twitch 扩展，仅此而已；没有其当前 Approved 或 Acknowledged、是否收费或其他 Riot 游戏的批准记录。初稿只引用过去合作并明确不能外推，第 115 行也把 Mobalytics 当前状态列为未核实；没有把 Riot 模式写成微软承诺或有利保证。建议：保留，后续不要在摘要表中把 Mobalytics 列为当前获批商业回放案例。

### Valve

**P-E1 Steam Web API 的免费、条款许可、个人使用、限速与可终止性（核心通过）。** 初稿短引：“Steam Web API……免费提供，通过 API Key 与使用条款自助接入；许可允许为终端用户个人使用分发 Steam Data，同时要求隐私保护、密钥保密、每日调用上限、不得制造不公平竞技优势、不得暗示 Valve 背书，且可随时终止。”（第 93 行）来源：[Steam Web API Terms of Use](https://steamcommunity.com/dev/apiterms)；[Steam Web API Documentation](https://steamcommunity.com/dev)；行业卷宗第 41、42、66、68、70、72 行。核实结果：本次直接读取官方条款（Last updated July 2010），第 1 条称 API 免费提供；第 2 条许可访问、在应用中实现并向终端用户个人使用分发 Steam Data，条件含隐私政策、仅按用户请求取数、密钥保密、不暗示 Valve 或 Steam 背书或关联、不制造或协助不公平竞技优势、每日 100,000 次调用上限；第 11 条允许随时以任何理由终止，第 9 条保留未明示权利。初稿没有给出商业分成或官方批准名单，且保留个人使用限制，核心准确。建议：保留，并按 N-8 明确免费自助与商业批准的区别；可在“每日调用上限”后写 100,000 次，但并非必需。

**P-E2 赛事许可独立、免费但范围特定，并披露点播表述差异（通过）。** 初稿短引：“赛事则走独立的 Limited Game Tournament License，免费申请并经审核，针对特定 Valve 游戏和赛事允许制作、直播或点播赛事视频，排除付费墙，也不得暗示官方认可；介绍页对点播的摘要与完整协议表述不完全一致，实际范围须向 Valve 确认。”（第 93 行，另见第 95 行）来源：[Valve Game Tournaments](https://store.steampowered.com/tourney)、[Limited Game Tournament License](https://store.steampowered.com/tourney/limited_license)；行业卷宗第 43、44、46、76、78、80、108 行。核实结果：本次直接读取两页。介绍页称赛事须签独立协议，零售许可和 Steam Subscriber Agreement 不允许自行举办，协议免费，提交后符合要求即获注册批准；可用游戏包括 Dota 2、Counter-Strike 2 等。完整协议第 2.1 条授予赛事运营、推广、赛事视频制作、通过在线直播及点播平台或线性电视公开传播四项许可，明确不含 paywalled offerings，不得用 official、authorized 暗示 Valve 背书。介绍页摘要写录制可分发和转许可“for private linear viewing only”，与第 2.1(d) 的公开点播不一致，页面未标版本日期。初稿称独立许可、范围针对赛事视频、排除付费墙并注明差异未决，准确且没有把赛事许可扩张为通用回放数据或第三方平台认证。建议：保留；点播范围只写成“官方文本有差异，需向 Valve 确认”，不要自行择一当定论。

### 一般性问题

**P-F1 未把平台内销售资格等同开放素材权，费率、周期、名单未超越证据（通过）。** 初稿短引：“交易标的都是‘为指定游戏制作、在指定游戏内使用或消费的扩展内容’……申请成功只取得该市场规则下的资格，并不附带微软其他游戏或独立软件的授权。”（第 66 行）。对 Riot、Valve，初稿第 16、95 行写两家的规则“不约束微软，也不代表微软会采用相同政策”“不能直接移植到微软”。来源：微软卷宗第 9、30、42、44、52、56、62、74、76、78、84、86、101、105、107、123、127 行；行业卷宗第 3、7、9、11、13、62、72、80、96、104、108 行。核实结果：初稿第 7、14、66、70 至 77、83、91、95 行反复区分官方市场资格、站外自营插件、竞赛视频许可和素材权；没有把 Riot 的附条件变现或 Valve 的免费 API 写成微软承诺，也没有从第三方解析器、社区工具或商业站点推导 Valve 或 Riot 批准。本次验收范围内，初稿给出的具体版税档位只有经官方全文核实的 Bethesda 16 档固定美元；Riot 的“部分等待超过 12 个月”是官方自述的已观察积压，不是审批周期承诺；Mobalytics 限为 2019 年 LoR 合作，Halo 与 Forge 分列，MSFS 明确拒绝未经证实的 70/30，Minecraft 只采用部分核实的协议索引并声明未给全表。总体结论落在证据局限内。建议：保留第 115 行的限定，并补入 B-1 未涵盖的 Riot 规则冲突；N-1 至 N-8 修订后可保持现有总体判断。

## 未完成与核实边界

- 本次是独立验收，不是重新开展全量检索。除抽查的官方页外，对 Halo 历史公告、Age 章节、GCUR、Capture Age 等没有重做全文核验；其中 Age、GCUR 及一般公司授权信息的产品结论不在本次“其他系列先例与行业参照”的签发范围。初稿未修改，也没有签为整体通过。
- Minecraft Provider Agreement 全文仍未取得，本次只核对卷宗的部分索引摘录与初稿是否如实披露。完整费率表、全部终止条款、版本历史和 Learn 50 美元与协议 25 美元安排的适用关系未完成；后续取得全文前不应补写。
- 微软当前动态页面、MSFS SDK 完整正文的本次直接重取受页面长度或网络限制。MSFS 本次通过官方检索摘要复现第 1(g) 条，与卷宗一致；未独立完整重读所有 SDK 条款，其他 SDK 限制依赖卷宗直接核读记录。
- Halo 2021 年安排到 2026 年是否延续、普通 Forge 作者是否有付费上架或提现规则仍未核实；卷宗及初稿均未把历史安排写成现行制度。Bethesda 每个现有提供者实际签署版本与生效日、申请页逐条修订历史未核实；初稿第 115 行已有日期限定。Mobalytics 的当前 API 状态、是否收费以及 Riot 未具名的 Tier 1 Partners 名单未获公开核实，不应在后续摘要新增。
- Riot 2013 API Terms 对收费访问 Game Information 的事先书面批准与 2025 General Policies、2026 Game Specific Policies 的关系，公开页面未说明，本次无法判定何者优先、是否可视为自动批准或实务上如何执行。该未决已作为 B-1 要求初稿披露；若团队实际要按 Riot 模式设计收费，应向 Riot 取得书面确认。Valve 赛事介绍页“private linear viewing only”与完整协议公开点播的差异同样未决，初稿已披露，本次只确认两页继续并存。
- 本次只读官方公开页面和两份指定卷宗，没有登录门户、提交申请、测试 API、联系 Microsoft、Mojang、ZeniMax、Bethesda、Riot、Valve 或任何第三方，也没有查阅合同全文、法院裁判或作法律效力判断。
