# 微软旗下其他游戏系列的第三方商业化内容先例取证

取证基准日为 **2026-12-18（Asia/Shanghai）**。本报告只记录官方规则、公开合同文本和可追溯的执法通知，不判断是否侵权、是否需要取得许可或胜诉可能性。

## 结论摘要

在本次检得范围内，微软、Mojang 和 ZeniMax 为特定游戏内的内容销售建立了三条成熟商业渠道，分别是 Minecraft Marketplace、Microsoft Flight Simulator Marketplace 和 Bethesda Game Studios Creations 的 Verified Creator Program。它们授权创作者开发并向官方渠道提交地图、皮肤、载具或模组等可在指定游戏内使用的内容，没有给第三方一份把微软游戏原版美术、代码、音频或完整游戏用于独立商业回放产品的公开自助许可。

Minecraft 和 Bethesda 的付费内容销售都绑定官方市场。飞行模拟器的官方页面明确说，成为 Marketplace 伙伴不改变创作者在自有网站和店面销售其内容的能力，因此独立销售这条路径在飞行模拟器上确有官方依据。该项允许的客体仍是飞行模拟器的插件；其现行软件开发工具包（SDK）许可还把使用范围限定于开发模拟器插件，并明文禁止把 SDK 用于竞争分析、人工智能或机器学习、情报收集等用途。

已核实的具体金额只属于各自的官方市场计划。Bethesda 的公开协议给出每次成交 **0.37 至 18.75 美元**的 16 档版税，属于按件计费，并非按销售额百分比分成。Minecraft 的公开提供者协议在搜索索引中可见的正文也采用固定的美元档位；未能下载全文，因此不据此给出完整费率表。飞行模拟器的官方伙伴页只说采用代理模式、创作者定价、达标发布后自动付款，没有公开百分比；第三方论坛或商业博客的 70/30 等估算不作为本报告证据。

这些材料可以证明微软系公司愿意通过审核、合同、收入分成或版税让第三方在受控生态内商业化，不能证明 World's Edge 已对《帝国时代》回放产品开放同类许可。本次没有检得 World's Edge 或《帝国时代》的公开自助授权页面，也没有检得微软或法院针对“商业游戏回放分析产品”的最终判决。公开的执法通知针对的是破解付费客户端、盗版浏览器客户端及规避许可验证的工具，属于相邻边界，并非回放产品判例。

## 取证口径与访问限制

- 动态规则页和新闻页以取证日实际返回的正文为准。页面没有标发布或修订日的，不把服务器响应头中的时间当成内容修订日。
- `minecraft.net` 和 `help.minecraft.net` 的部分页面直接抓取超时，改由 Jina Reader 读取同一官方 URL 的正文后核对；`creators.bethesda.net` 的申请页也由该阅读器渲染取得。下文引用的是官方 URL、官方原文；阅读器只承担取得渲染文本的作用。
- `partner.microsoft.com/en-us/AccountStaticRes/GetHtml?htmlPath=minecraftagreement.html` 直接访问报证书错误，经阅读器访问返回 403，Python 直接请求返回 403。该协议的条款和档位仅来自搜索索引展示的官方页面正文片段，已明确标注为部分核实，没有用第三方文章补齐。
- 日期均按页面显示或文档标识记录。Minecraft 的几条规则链接属于持续更新页面，取证日有效不等于历史上或将来内容不变。

## 1. Minecraft（Microsoft、Mojang）

**官方材料、日期与版本。** [Minecraft Usage Guidelines for Fans and Creators](https://www.minecraft.net/en-us/usage-guidelines) 与 [Minecraft EULA](https://www.minecraft.net/en-us/eula) 正文未标发布或修订日，取证日 2026-12-18 读取，页脚为 © 2026 Mojang AB。 [Minecraft Partner Program](https://www.minecraft.net/en-us/partner) 同样未标日期，取证日内容明确写着目前不接受申请。 [Becoming a Minecraft Marketplace Partner](https://help.minecraft.net/hc/en-us/articles/360058530652-Becoming-a-Minecraft-Marketplace-Partner) 的页面元数据显示发布日 2021-03-24，取证日仍可读，内容较旧。 [Minecraft Online Durables Provider Agreement](https://partner.microsoft.com/en-us/AccountStaticRes/GetHtml?htmlPath=minecraftagreement.html) 仅部分核实，未检索到可读的版本号或生效日。Microsoft Learn 的 [Payment thresholds, methods, and time frames](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/payment-thresholds-methods-timeframes) 标 Last updated 2025-10-23；[Understand IRS tax forms issued by Microsoft](https://learn.microsoft.com/en-us/partner-center/marketplace-offers/understand-irs-tax-forms) 标 Last updated 2025-02-06。

**官方原话。** 使用指南把商业使用定义得很宽：“commercial use means any uses of our name, brand, or assets that you use and share with others (regardless of whether you receive payment or provide it for free)”。它把自己定位为给玩家和粉丝社区的额外许可，并写明这些宽免“do not authorize commercial companies, corporate brands, advertising agencies, non-profits, politicians, political action committees, governments to use or exploit Minecraft for promoting products, services, or agendas unrelated to Minecraft”。所有权利仍归 Mojang 和 Microsoft，所有许可由公司自行决定，“may be revoked at any time”; 未被规则明确允许的用途，“you may not do things that aren't specifically permitted”。页面为正式合作提供 partnership proposal 入口，为违规举报提供 help form。

EULA 的摘要写明：“You may develop tools, plug-ins and services as long as they do not seem official or approved by us, such as by using our logos.” 同一份 EULA 又写明：“Do not distribute or make commercial use of anything we've made without our permission.” 对 Java 版原创 Mod，EULA 说创作者拥有自己从零编写的部分，但条件包括“as long as you don't sell them for money / try to make money from them and so long as you don't distribute Modded Versions of the game.”

**官方 Marketplace 是审核后的付费渠道。** 伙伴页把可售内容列为 skin packs、maps、adventures、textures 等，并写明“Every new submission is reviewed for quality and suitability before it is made available to players”，玩家用 Minecoins 购买。申请标准包括已与社区分享的高质量原创作品集，例如地图、皮肤包、材质包、托管的服务器、附加内容或 Realms 内容；有商业思维，按企业方式运营，并提交主视觉、截图、预告和作品说明，这些也是申请所需材料。页面同时给出官方出版合作方 Pathway Studios、Waypoint Studios、Blocklab Studios 的入口。

**当前申请状态。** 伙伴页在 “Eager to Get Started?” 下写明：“Even if we aren't accepting applications at this time there are still other ways to get involved with the partner program.” 页面提供邮件更新登记和通过官方 publisher 参与的路径。帮助页仍说可登记申请通知，合适时 Marketplace 团队会联系，且提交后不能提供申请状态更新，合作事务由 Microsoft Partner Portal 支持。两页合读的当日事实是官网公告暂停接收直接申请，并未公告重开日期；不能把旧帮助页的申请通知登记写成现在可以立即提交并获批。公开页没有给出最低营收、员工人数或公司注册地门槛；它要求作品集和按企业方式运营的能力。没有官方材料证明提交作品集、登记通知或使用出版商会自动取得许可。

**Marketplace 收费与收入。** [公开提供者协议](https://partner.microsoft.com/en-us/AccountStaticRes/GetHtml?htmlPath=minecraftagreement.html) 的索引正文显示，其定义 “Marketplace” 包括 Microsoft 或其关联方宿主、向用户提供官方所称 MCO 内容的游戏内市场、Microsoft store、app store 或 portal；“Royalty Fee” 是 Microsoft 在 Marketplace 每售出一份 Approved Offering 应付给 Provider 的金额。第 5.3 条的可见文字说，Royalty Fee 由 Provider 自定，但必须选自 Exhibit A 的档位，Microsoft 可自行更新档位并通知 Provider，向用户收取的销售价格由 Microsoft 自行决定。第 9.1 条规定，对 Microsoft 收到用户全额付款的每笔成交，按成交份数乘对应 Royalty Fee 汇总 Net Royalty Fees，并排除退款、违约、退货和重新下载。第 10.1 条写明在每个日历月结束后 30 日内支付；索引还显示当月不足 25 美元且可通过 SEPA、ACH 或 PayPal 汇款时有顺延安排，但摘录在条件中间截断，完整机制未读到。Exhibit A 在可见摘录中列固定美元档位，Tier 1 为 **0.37 美元**，Tier 9 为 **3.37 美元**，更后面的档位及 Tier 3 数值没有完整显示，不据此声称全表仅有九档或补写其余数值。

Microsoft Learn 的现行付款说明在国家与地区表中单独列出 “Microsoft Store, Minecraft, and Flight Simulator” 一列，并写明 “The payment threshold in all cases is USD $50.” 这是 Microsoft 公开的付款门槛说明，与上述协议摘录的 25 美元顺延条件如何衔接、分别适用于哪个年代或哪种付款路径，本次没有核实，不能据此计算创作者实收。税务文档把 Minecraft、MS Flight Simulator 和 Bethesda Games 列为由 Microsoft Corporation 发出税表的相关业务组，说明这些生态存在由 Microsoft 处理的出版者付款及税务表格；该页不是费率表。

**官方平台外可以做什么。** 收费运营 Minecraft 服务器不需要在 Minecraft Marketplace 上架商品，指南直接给出条件：“You may even charge for access to the server as long as you follow the guidelines in this section.” 关键条件包括：只向持有正版付费 Minecraft 的用户提供访问；向所有付费者收同一价格；付费者能使用服务器启用的全部 Mod，管理员专用工具除外；运营者须在整个收费期间拥有或控制服务器。还允许不附带捐赠者独占权益的捐赠、不会破坏其他玩家体验或提供竞争性优势的玩法权益、除披风外的外观物品、符合规定的游戏内展示或视频广告，以及无现实价值、不可兑现、不可跨服转移、不会让人误认成 Mojang 官方或 Minecoins 的虚拟货币。服务器及收费内容须适合各年龄层、不得隐藏或更改 EULA 等提示、须事先告知内容与价格、向付费用户提供购买记录、不得托管恶意软件。微软保留判断服务器变现是否符合品牌的权利。上述收费由服务器运营者向玩家收取，官方规则没有写微软与这类独立服务器分账。

免费实况视频是另一条有限变现路径：指南允许制作、使用和分享游玩视频、直播和截图，并允许在平台投放广告获利，但要求整段视频免费观看，不得设置付费墙或向观看者收费，不得出售视频拷贝；创作者须加入足够多的自身内容，不得把整段未中断的实况搬到传统广播电视网，也不得用其宣传无关商品或服务。手工制品条项只给小规模爱好者例外，要求设计具有个人独创性且不以 Minecraft 品牌或素材为主要部分，不得使用软件、音乐或音频，不得量产或经大型零售商分销，同一设计最多 20 件、每年销售额不超过 5,000 美元，并通过能记录销量且可供核验的渠道销售。

**Mod、客户端和原版素材的边界。** 使用指南把 Mod 定义为扩展功能、但不含 Mojang 受版权保护代码或内容实质部分的原创插件，并保留对“什么算 Mod”的最终判断。可制作、使用或分发的条件是只分发 Mod 本身，不分发改过的游戏版本；不得含边玩边赚现实货币或可提现虚拟货币的机制；不得直接或间接验证玩家是否拥有游戏外内容以影响游戏内功能。EULA 进一步明确 Java 版原创 Mod 不得出售或试图借此赚钱，且禁止分发破解版或修改后的客户端、服务器软件。官方 Marketplace 是 Microsoft 审核并结算的 Bedrock 创作销售渠道；“在官方市场卖获批内容”与“可以独立收费出售 Mod、客户端或使用原版素材”是两件事。本次没有找到允许在 Marketplace 之外独立出售 Minecraft Mod、附加内容或材质包的一般公开许可，也未找到允许把原版游戏代码或素材用于独立商业产品的规则。

**与本案关系。** Minecraft 为其他 IP 提供了三项可核实事实：微软会用正式协议和固定版税档位采购创作者内容；会批准并结算官方市场内的付费用户生成内容（UGC）；会直接禁止某些付费客户端、Mod 销售和素材商业化。这些规则只针对 Minecraft 的名称、品牌、素材、游戏内市场与 Bedrock 版创作生态。把《帝国时代》素材、录像或游戏本体放进回放产品，不是向 Minecraft Marketplace 提交地图或附加内容，不能直接援引后者的伙伴资格、服务器收费条项或 Java Mod 条项。《我的世界》的粉丝宽免还明确不覆盖商业公司借游戏推广无关产品；回放产品是否属于正式合作机会需另向权利方申请，本报告不判断结果。

## 2. Microsoft Flight Simulator（Microsoft、Asobo）

**官方材料、日期与版本。** [Marketplace Partner Program](https://www.flightsimulator.com/partner-program/) 是取证日 2026-12-18 读取的现行官网页，页面未标日期，同时展示 Microsoft Flight Simulator 2020 与 2024。项目首次公告见 [July 16th, 2020 Development Update](https://www.flightsimulator.com/july-16th-2020-development-update/)，日期 2020-07-16；[Marketplace Partner Program FAQ](https://flightsimulator.zendesk.com/hc/en-us/articles/360015914839-Marketplace-Partner-Program-FAQ) 页面标 Updated 2026-05-28、原发布 2020-08-13，两处正文一致。[MSFS 2024 SDK EULA](https://docs.flightsimulator.com/msfs2024/retail/introduction/sdk-eula/) 是取证日读取的现行文档，官方 2020 SDK 的 [旧版 SDK EULA](https://docs.flightsimulator.com/html/Introduction/SDK_EULA.htm) 页脚为 © 2023；以下以现行 2024 版为准。[Export Window](https://docs.flightsimulator.com/msfs2024/retail/devmode/editors/project-editor/export-window/) 同属现行 MSFS 2024 文档。另核对 [旧版 SDK Marketplace Data](https://docs.flightsimulator.com/html/Developer_Mode/Project_Editor/Marketplace_Data.htm)。

**申请、审核和发布。** 现行伙伴页写明项目是让 “approved partners to sell their content directly to simmers” 的官方渠道。报名免费，但 “There is no cost to sign up for the program, but you need to apply and be approved in order to get started.” Marketplace 团队审核申请并通知是否批准；获批后还要接受 Marketplace Provider Agreement，提交税务和银行资料，再由 Marketplace Ingestion Team 协助内容进入上架流程。获批并已发布内容后，创作者可查看表现和收入，并按付款资料自动收款。实际市场包须通过导出验证。现行文档把 Community Publishing 与 Flight Simulator Marketplace 分开：社区发布导出 ZIP，由用户解压到 Community 文件夹，验证较宽松且不含市场数据；走市场选项须先是 Microsoft partner developer，再由已认可开发者经 Marketplace Content Portal 上传，Marketplace Requirements 对缩略图、文件数量和大小等有单独规定。

**可以独立销售。** 伙伴页与 2020 公告都明确：“Becoming a partner doesn’t alter your ability to sell your content on your own websites and storefronts. Just like with FSX, you can continue to sell your content outside of our Marketplace.” 官方把加入计划称为增加一个渠道。这里的“可以独立销售”指为飞行模拟器制作的第三方内容或插件；伙伴页没有把它扩展到把模拟器本体、原版素材或数据用于独立分析产品。现行导出文档介绍的是社区 ZIP 的分享方式，由用户放入 Community 文件夹，该段未写收费授权。

**收益安排能核到的程度。** 官方说 Marketplace 采用 Agency model，创作者为提交的内容定价，由 Microsoft 团队审核上架，获批发布后按付款资料自动收款。官方页没有给分成百分比，也没有公开分成计算公式；可核到的付款门槛只有 Microsoft Learn 现行通用说明中的 50 美元。公开材料能确认按创作者定价的代理销售和自动付款，不能支持“官方公开 70% 或 70/30”的说法。

**SDK 的许可客体、限制和终止。** 现行 SDK EULA 是用户与 Microsoft Corporation 的协议，把 Software 定义为 Microsoft Flight Simulator SDK，把 MSFS 2024 Add-Ons 定义为该游戏的 add-ons、modifications、plugins，把 Purpose 定义为 “to develop MSFS 2024 Add-Ons”。第 1(a) 条：“You may install and use the Software solely for the Purpose stated above.” 第 1(b) 条说 SDK 中的示例模型、网格、仪表、声音等只能为协助该目的在内部使用，明文禁止任何外部分发、展示或表演。第 1(c) 条在保留 Microsoft 对 SDK 既有权利的前提下，创作者保留自己对 Add-Ons 可能拥有的权利，并不得表示或暗示微软支持或认可。第 1(g) 条 “Competition” 禁止把 SDK 及其组件用于开发竞争性飞行模拟产品，或用于 “competitive benchmarking, competitive analysis, AI or machine learning, or intelligence gathering”；同条写明违反时 Microsoft 可寻求禁令救济。第 1(h) 条允许 Microsoft 以安全、声誉或兼容性等任何理由取消 Add-On 资格，并可公开劝阻用户使用。第 2 条为有限许可，未经法律允许或 Microsoft 书面批准不得规避技术限制、反向工程、反编译或反汇编，也不得独立分发 SDK；第 6 条规定不遵守许可时 Microsoft 可终止协议并要求销毁全部副本。

**与回放分析的关系。** 官方文本把 SDK 的合同用途限定于开发 MSFS 2024 插件，并单独列出对人工智能、机器学习、竞争分析和情报收集的限制。用该 SDK、示例内容或相关接口制作第三方回放分析、比赛分析或商业数据产品，不在这些条款明文授予的用途内；相反，文本对若干分析用途作了明示限制。这里记录的是许可文字，不对技术措施或具体回放产品是否构成竞争分析作结论。MSFS 计划可为“官方认可并分发的扩展内容以及创作者自营插件销售”提供先例，不能直接作为使用《帝国时代》IP 或提取其原版资源做独立产品的依据。

## 3. Bethesda：Creations 与 Verified Creator Program（ZeniMax、BGS）

**官方材料、日期与版本。** [Bethesda Game Studios Creations 创作者申请页](https://creations.bethesda.net/en/creators/bethesdagamestudios) 是当前带 FAQ 的官方申请入口；Jina Reader 元数据列 Published Time 2026-08-13，正文未另署修订日，取证日 2026-12-18 可通过其渲染读取。 [BGS Creations Online Durables Provider Agreement（v3）](https://bethesda.net/data/bethesdagames-partner-agreement-v3/en.html) 取证日直接读取全文，HTTP Last-Modified 为 2025-05-20 18:07:39 GMT，文件标题含 “March_2025- Final Version”。协议第 1.1 条规定它仅在 ZeniMax 于提供者提交全部资料并点击接受后给出书面接受确认时生效，因此标题月份和 HTTP 日期都不是每个提供者的实际生效日。

项目时间线有官方新闻可核对：[Build, share and find community-made content in Skyrim Special Edition with Bethesda Game Studios Creations](https://elderscrolls.bethesda.net/en-AU/news/52xMsb1fD2nTiNBkiWCbxq/build-share-and-find-creations-skyrim-special-edition)，2023-12-05；[First Starfield Shattered Space Trailer & Highlights from the June Update](https://bethesda.net/en-US/news/starfield-shattered-space-trailer-june-update-highlights)，2024-06-09；[Creations Come to Fallout 4](https://bethesda.net/en-EU/news/creations-come-to-fallout-4)，2025-11-10。三篇均把付费机会指向申请并获准加入 Verified Creator Program。

**谁与谁签约。** 协议第 1.1 条把提供者定义为所代表的实体，或未指定实体时的个人；相对方是 ZeniMax Media Inc.，协议称其为 Microsoft Corporation 的全资子公司。第 2 条说 ZeniMax 开发或通过子公司运营 BGS Creations，提供者希望 ZeniMax 销售并分发其内容。协议由提供者向 ZeniMax 授予列举的发行和推广许可，并不是 Microsoft 或 ZeniMax 在这份协议中向提供者授予使用游戏代码、美术或引擎做任意产品的许可。协议第 8.1 条要求提供者声明其是内容的创作者和所有人，或已取得必要的许可、权利、同意和准许。

**申请和资质。** 官方 FAQ 写明：“only admitted members of the Verified Creator Program may release content for sale and earn royalties on each Creation of theirs sold.” 所有人可发布免费 Creations，只有获准者可以发布付费内容。申请需有模组制作 Bethesda 游戏的经验或学习意愿、可供审核的作品集、最新版 Starfield、Skyrim Special Edition 或 Fallout 4 Creation Kit、与 Xbox 账户关联的 Bethesda.net 账户、在 Bethesda.net 开启多因素认证、可联网更新游戏和上传内容的连接，以及用于项目沟通的 Discord 账户。以团队申请时须为用于收款的注册企业；若获批，创始人须加入 Microsoft Partner Center 并提供注册实体名称、成立管辖地和办公地址。官方说个人模组经验不是硬性前提，但作品集必须提供；审批时间因人而异。旧 Creation Club 模式是聘用并以合同开发者身份付酬，官方 FAQ 明确把新的 Verified Creators 描述为按作品销售直接赚取版税。

**可售客体。** 协议第 3.9 条把 Content 定义为用 Creation Kit 制作的、面向参与活动的 BGS 游戏数字内容，例如 add-ons、skins、maps、mash-ups、cosmetics 以及 ZeniMax 自行批准的其他持久内容；第 3.11、3.13 条把它限定于已明确纳入 Creations 的 BGS 游戏和提交审批后在 Creations 上架的 Offerings。FAQ 举的编辑范围从服装、玩法微调到全新任务和遭遇，并说明付费内容须通过质量保证验证，修改或新增内容须重新提交验证。FAQ 现行的游戏范围为 Starfield、Skyrim Special Edition/Anniversary Edition、Fallout 4，并明确说只宣布这三个游戏的支持。列出的上架平台包括这些游戏的 PC Microsoft Store、Steam，部分还包括 Epic Games Store，以及列举的 Xbox 和 PlayStation 主机；不同游戏的可售平台清单并不完全相同。

**审批、内容条件和下架。** 协议第 5.2 条要求提供者通过 Creation Kit 提交每个拟售 Offering 样本供 ZeniMax 书面批准；第 5.5 条说 ZeniMax 可自行决定不批准，30 个工作日内未回应视为拒绝。第 5.3 条由 ZeniMax 决定终端售价。第 5.4 条允许 ZeniMax 移除违规、侵权、不适当或损害品牌的内容；第 6.5 条允许 ZeniMax 随时经书面通知从 Creations 移除已批准 Offering；第 4.1 条允许在资料失实、欺诈或账户状态不良等情况下撤销账户、终止协议并移除内容。第 6.7 条禁止提供者把 Offering 放在第三方网站、免费分发或向第三方提供副本；第 7.2 条称 ZeniMax 及其关联方是所有 Offering 的独家分销、销售和提供方。FAQ 还写明：可售 Creation 必须独立运行，不能依赖其他社区作品；使用其他作者的作品须已签约或事先获得明确批准；不得包含任何由生成式人工智能制作的内容。已获准成为 Verified Creator 的人可以在其他平台发布自己的免费内容，但这条 FAQ 没写付费 Offering 可以脱离 Creations 独立出售。

**授权期限和存续。** 第 6.4 条规定未通过 Creations 购买的提供者内容不能在 Creations 服务上使用。第 6.6 条要求提供者授予 ZeniMax 一项永久、全球、非排他、免版税的许可，在协议期内及期后为 Creations、其他 ZeniMax 关联游戏或服务及相应营销推广而使用、修改、复制、展示、销售、分发、支持和更新已批准 Offering，并可使用提供者名称、商标和标识。第 3.16 条规定初始期限为生效日起三年，除非任一方在原到期日前至少 60 日书面通知不续约，否则每次自动续一年。这套安排的对象是获批的 Creations Offering，不是一般性 IP 授权。

**钱怎么算。** 协议第 5.3 条的实际机制是：提供者可自定 Royalty Fee，但必须选 Exhibit A 的某档，ZeniMax 可自行更新档位并通知提供者；向用户收取的销售价格由 ZeniMax 自行决定。FAQ 的简写是创作者从限定选项中自设价格，两者共同说明定价受预设档位约束。Exhibit A 的 Royalty Fee (USD) 共 16 档，依次为 **0.37、0.75、1.12、1.50、1.87、2.25、2.62、3.00、3.37、3.75、5.62、7.50、9.37、11.25、15.00、18.75 美元**。这是每笔完成销售的固定金额，契约没有给出按销售额百分比计算的公式。第 9.1 条以 ZeniMax 收到用户全款并完成销售的份数乘对应档位计算，排除退款、违约、退货和重新下载。第 10.1 条要求月结束后 30 日内付款；若月款不足 25 美元且可用 SEPA、ACH 或 PayPal 汇款，ZeniMax 可选择累计到至少 25 美元再付；若只能电汇且不足 200 美元，可选择累计到 200 美元再付。提供者提供税务、银行资料并承担自身税费。协议没有承诺最低销量或固定收入，实际到手取决于成交档位、终端售价、退款和付款方式。

**与本案关系。** 这是最强的“官方收编付费模组并按件付版税”先例，同时边界很清楚：它只对获准的 Verified Creator、只对三家 BGS 游戏、只对通过 Creation Kit 制作并过审的 Creations 生效，付费作品还须走 ZeniMax 独家渠道。它不适用于《帝国时代》，不授权将 Bethesda 的原版模型、任务、代码或整套游戏用于独立回放分析产品，也没有允许把获批 Creation 搬到第三方商业平台独立收费。该先例能说明微软系愿意以合同和版税分配激励第三方创作，不能说明 World's Edge 已制定同类的《帝国时代》开放计划或回放工具许可。

## 4. 补充观察：Halo 的付费合作对象是获选电竞团队，不是 Forge 全体创作者

**官方材料和时间。** [Designing The Halo Esports Ecosystem – August](https://www.halowaypoint.com/news/designing-the-halo-esports-ecosystem-august) 的页面元数据日期为 2021-08-30；[November](https://www.halowaypoint.com/news/designing-the-halo-esports-ecosystem-november) 为 2021-11-05；[Halo Infinite Forge Beta FAQ](https://www.halowaypoint.com/news/halo-infinite-forge-beta-faq) 为 2022-11-04。前两篇是 Halo Infinite 上线前后的项目公告，取证日仍可访问，未验证该历史分成安排到 2026 年的延续范围或具体费率。

**官方原话和安排。** 2021 年 8 月文章说合作伙伴战队经历了申请、遴选、制作游戏内内容和签合同：“After getting tons of feedback on the Partnership Program, opening up applications, selecting the Teams, building the in-game content, and signing contracts...” 对获选战队的回报是：“the partnership with Teams starts with in-game content where they will receive a significant share of the revenue. Each partnered team will have multiple bundles released within Halo Infinite.” 11 月文章进一步说首日 Esports Store 的全部物品都分享收入，包括获选战队主题套装和代表四个赛区及赛事运营方的地区套装，后者的收入也分给相应 tournament operator。官方用了 significant share 和 share revenue，没有公开百分比或计算公式。两篇都把对象写成经过审核和合同的电竞组织、赛事运营方，并未称面向所有玩家、Forge 地图作者或第三方工具开发者开放。

**Forge 是免费社区内容工具，经核实范围内没有付费 UGC 计划。** Forge Beta FAQ 说，社区地图要进入匹配池，需 343 先识别内容、与作者协作、确保满足功能与性能要求、定稿后加入播放列表；自定义地图、模式、预制件可在 Community 内容浏览和游玩。它没有发布地图售价、作者分成、付费提交或提现规则。文章对 Forge 创作与使用规则只指向 Microsoft Services Agreement 和 Xbox Community Standards。因此 Halo 可补作“微软系通过正式合同让特定成熟商业伙伴分享游戏内销售收入”的明确合作先例，不能列为由普通 UGC 创作者自助加入并收费的模组项目，更不涉及回放工具。

## 横向比较

| 项目、合同双方 | 授权或交易客体 | 能否脱离官方平台独立收费 | 入口、审批与撤销 | 已核实的收入安排 | 与《帝国时代》或回放产品的关系 |
| --- | --- | --- | --- | --- | --- |
| Minecraft Marketplace；Microsoft、Mojang 与获批 Marketplace Partner。 | 以地图、皮肤包、材质包、附加内容、冒险等为主的原创作内容，在 Bedrock 的游戏内 Marketplace 上架。 | 付费 Marketplace 内容通过 Microsoft 结算，未见允许把这些获批 Offering 搬到站外独立收费的规则。 | 作品集和企业化运营能力；官网当日宣布不接直接申请，可登记通知或找官方 publisher；每次提交审核质量与适宜性；申请或入选不等于已获许可，须完成相应协议。 | 官方协议索引正文显示每笔成交按选定美元档位的固定 Royalty Fee 计酬，Microsoft 收款后按月结算；只部分核实，比例或全表未读到。Learn 页面另列 50 美元付款门槛。 | 特定 Minecraft UGC 渠道，不适用于《帝国时代》，不授权把原版素材用于独立产品。 |
| Minecraft 社区服务器、实况视频、手工制品；由 fans、creators、服务器运营者分别按规则行事，相对方是 Mojang 和 Microsoft。 | 自己运营的服务器访问与允许的服务端权益；自己加入独创内容的免费实况；限额内原创手工制品。 | 可以按规则直接收费或获广告收入，没有要求先进入 Marketplace；不属 Microsoft 分成计划，官方未描述向运营者付款。 | 条件多为直接规则，不需逐个产品报批；所有许可是裁量性的，官方明确可撤回，服务器收费还受品牌一致性最终判断。 | 没有微软与运营者的分账；收费归运营者或创作者，受价格、内容、正版用户、广告、手工制品数量与年收入等条件限制。 | 说明社区层面有限容忍。商业公司推广无关产品、付费墙看实况、出售 Java Mod 或分发改版客户端不在这套宽免里；也不能用来做《帝国时代》产品。 |
| Minecraft Java Mod、Bedrock 附加内容与原版素材的站外销售。 | 原创且不含 Mojang 实质受版权代码或内容的 Mod、工具、插件等。 | 没有检得独立收费出售的一般许可；Java EULA 明文禁止出售 Mod 或借此赚钱，Marketplace 付费 Bedrock 内容走审核渠道。 | Mod 须原创、只分发 Mod；不得绕过游戏外内容验证、不得提供可兑现的边玩边赚；EULA 可下架违规软件。 | 独立 Mod 无官方版税或分成；进入 Marketplace 才适用该渠道规则。 | 普通粉丝许可不授予把原版美术、代码、音频借给商业工具使用的权利。 |
| Microsoft Flight Simulator；申请人与 Microsoft Corporation 的伙伴/提供者协议及 SDK 许可，Asobo 参与开发。 | 经 SDK 制作的 MSFS 2024 Add-Ons，包括插件、飞行器等扩展内容；官方市场交易的是这些插件。 | 可以。官方明确成为伙伴不影响在自有网站和店面销售；SDK 另有 Community Publishing 导出方式。 | 免费申请，由 Marketplace 团队审核批准，接受 Provider Agreement、税务银行资料并过验证；SDK 可因不合规终止，Microsoft 可以任何理由取消 Add-On 资格。 | 官方称 Agency model，创作者定价，获批上架后按付款资料自动收款；未找到官方百分比。Learn 页面列 50 美元门槛。 | 可证明独立商业插件销售被明确保留。SDK 仅限开发插件，并限制人工智能或机器学习（AI/ML）、竞争分析等；不适用于《帝国时代》，也不是回放分析授权。 |
| Bethesda Creations Verified Creator Program；ZeniMax Media Inc. 与获准提供者个人或其注册实体，ZeniMax 为 Microsoft 全资子公司。 | 用 Creation Kit 为 Starfield、Skyrim、Fallout 4 制作、通过质量验证并在 Creations 菜单售卖的内容。 | 付费 Creations 不可；ZeniMax 及关联方是独家销售方，协议禁止第三方网站上分发或免费分发 Offering。免费 Creations 可在其他平台发布。 | 申请需作品集、工具、指定账户、MFA、Discord；团队须注册企业；仅获准者能卖。ZeniMax 书面批准 Offering 并通过质量验证；可拒绝、移除、撤销账户或终止。 | Exhibit A 固定每次销售 0.37 至 18.75 美元共 16 档，ZeniMax 定终端价；符合条件后月结，30 日内付，25/200 美元累计门槛。 | 明确的官方付费 UGC 与版税先例，只限三个 BGS 游戏和指定渠道，不能外推到《帝国时代》、BGS 原版素材或独立回放工具。 |
| Halo Infinite 电竞商店的团队与赛事运营方套装；Xbox/Halo 团队与获选商业伙伴，历史安排。 | 由合作方参与设计的游戏内主题外观套装和地区套装，用于 Esports Store。 | 未检得允许合作方自行搬出游戏销售的说明；安排是官方游戏内商店发行。 | 申请、遴选、游戏内内容制作及签合同；对象是成熟电竞组织或赛事运营者。 | 官方仅称 significant share、share revenue，首日全部 Esports Store 物品均分成；费率未公开。 | 经谈判的特定商业合作，不是 Forge UGC 商店或通用许可，对回放产品或《帝国时代》无直接适用性。 |

## 不能直接类比的理由

第一层差别在授权客体。三个成熟项目的标的都是“为指定游戏制作、在指定游戏里消费的扩展内容”：Minecraft 的地图和附加内容、飞行模拟器的插件、Bethesda 的 Creations。回放产品要把比赛过程呈现、分析或变现，通常涉及游戏运行、数据、影像、品牌或界面元素；这些使用并没有被任一 Marketplace 的创作者协议明确列为可授权内容。本次检得材料中，飞行模拟器 SDK 直接写到分析与机器学习限制，其禁令只约束该 SDK 的使用，不能扩张成所有微软游戏的一般规则；至少不能据该 SDK 许可推断可把它自由用于分析工具。

第二层差别在合同主体和产品范围。Minecraft 伙伴页、EULA 和协议指向 Microsoft、Mojang；飞行模拟器指向 Microsoft Corporation，官方页列 Asobo 为开发方；Bethesda 付费协议相对方是 ZeniMax，游戏范围由 BGS 和具体 Creations 资格界定。微软共同所有权或母子公司关系没有把这些计划写成跨工作室、跨 IP 的通用许可。《帝国时代》属于另一个系列，本次没有检得 World's Edge 的公开许可或允许回放商业化的页面。

第三层差别在商业化渠道。Minecraft 付费 Marketplace 创作和 Bethesda 付费 Creations 都在官方市场内审核、定价或结算，站外免费发布或社区服务器例外不能替换为站外售卖付费作品。飞行模拟器是已核实明确保留站外销售的一个，但官方讲的是开发者自己的插件业务，并且伙伴页说加入计划只是多一个渠道；它没有说第三方可用模拟器引擎、官方资产或数据另做独立产品。即使某项目允许站外收费，也不能推出另一个项目必须允许。

第四层差别在收益性质。Bethesda 的固定版税档位、Minecraft 协议索引中的固定档位，都是特定市场内每次成交的报酬，不是对外许可原版游戏内容的价格表。飞行模拟器的代理模式、创作者定价和自动付款属于分发渠道的商务安排，官方未公布可被外推到回放业务的百分比。Halo 电竞套装的 significant share 是对签约商业伙伴的个别安排，未公开费率，也不面向普通内容创作者。

这些材料支持的共同事实是：微软系对商业第三方使用其游戏内容采取分产品、分用途、经审核或签约的做法，已有付费市场、独立插件销售、按件版税、商定的收入分享等不同安排。公开的 partnership、publisher 或申请入口只表示可以提出合作或提交审核，不表示对方已同意某个回放产品，也不表示申请页面本身具有许可证效力。

## 反例、边界和公开执法

Minecraft 规则本身给出了明确的官方边界声明。使用指南要求商业使用须有明确允许，未覆盖的用途不要未获书面同意就做，并称发现违规可经官方表格举报；[How to Report a Minecraft Server](https://help.minecraft.net/hc/en-us/articles/4409161646989-How-to-Report-a-Minecraft-Server) 在取证日仍列有举报服务器流程，列举赌博、色情、冒充 Mojang 或 Microsoft、滥用行为、重新分发 Mojang 游戏或游戏文件、违法活动等，并说明会据提交信息采取行动。该页没有公布处罚数量或个案结果。EULA 还写明违反社区标准或 EULA 可被暂时或永久封禁，并称可下架违反使用指南的 Mod 或其他软件。这些是规则和救济保留，不等于已经发生的诉讼结果。

具体执行方面，GitHub 公开的 [DMCA 通知档案 2025-10-23 Minecraft](https://github.com/github/dmca/blob/master/2025/10/2025-10-23-minecraft.md) 与 [同日第二份通知](https://github.com/github/dmca/blob/master/2025/10/2025-10-23-minecraft-2.md) 收录了 Microsoft 代理人 Tracer 代表 Microsoft 发出的通知。通知点名 OpenM-Project 的 BlueSky、BEAMinject、BEAMinject_legacy，以及第二份的 reMCenters，指称它们设计用于绕过 Bedrock Windows 版的许可验证和数字版权管理（DRM），使用户在没有有效付费许可的情况下运行、修改游戏，并请求 GitHub 禁用和移除。Tracer 的原话包括 “software designed and distributed primarily to circumvent the technological measures” 和 “without a valid license (i.e., ‘cracking’)”。GitHub 在文首记录：它认为通知不足以确定有效的反规避主张，但认定包含其他有效版权主张，并已按禁止分享未授权产品许可证密钥、绕过许可验证的软件的政策处理。事实层面可以确认微软代理人发出了通知，GitHub 对相关仓库中的至少部分按政策作了处理；不能把 GitHub 的处理写成法院确认了反规避违法，亦不能把该案扩大成对回放产品的裁决。

[GitHub 收录的 2026-08-04 Minecraft 通知](https://github.com/github/dmca/blob/master/2026/08/2026-08-04-mojang.md) 指称 Eaglercraft 网页和移动壳客户端是 “unauthorized distribution framework that decompiles, clones, and hosts pirated instances”，称其加载并呈现原版纹理、模型、界面、声音等，还指称 AmpllerLauncher 汇集这些实例并绕过 Microsoft OAuth 许可检查，要求移除相关页面。GitHub 的公开页首说明在处理前曾联系部分受影响仓库给予修改机会，并告知反通知途径；通知中的违法、盗版、未经授权均是提交方主张，最终处理结果和司法认定未核实。这份通知至少表明，微软会对重新分发原版素材、披着浏览器或启动器外观提供未授权游戏访问的行为发出下架要求。

本次未检得足以核实的最终法院判决、罚金金额或监管裁定，也未见微软对“商业回放分析产品”的专门公开执法。Minecraft 规则允许符合条件地收费运营服务器，因此不能把一般的“打击盗版客户端”说成禁止所有付费服务器；同样，未检得针对这类回放产品的个案，也不能据此写微软默许。

## 未核实项和证据缺口

1. **MSFS 的官方费率、净收入口径和支付周期未核实。** 伙伴页只确认 Agency model、创作者定价、自动收款；官网和现行 FAQ 没有百分比，Microsoft Learn 只提供通用付款门槛和税务说明，不能从 30% 或 70/30 的论坛、媒体或第三方博客补写。
2. **Microsoft Minecraft Provider Agreement 未取得全文。** 直接请求被证书错误或 403 阻断，搜索索引只显示部分条款和 Exhibit A 的部分行。已核对与销售、审批、版税、付款、期限、账户用途有关的片段，不声称全表、全部终止条款或完整版本历史已读；Microsoft Learn 的 50 美元门槛与协议摘录的 25 美元顺延条件也未核实适用关系。
3. **Minecraft 申请窗口的时间点未核实。** 伙伴页取证日明确写目前不接受申请，旧帮助页仍保留申请通知说明。没有查到暂停从何时开始、预计何时重开、是否有地区差别或例外通道，也没有官方获批率或处理时限。
4. **Minecraft 动态规则和 Bethesda 申请页的修订日不是确定版本日。** 两套 Minecraft 规则正文没有可见修订日；Bethesda 申请页的 2026-08-13 来自阅读器元数据，不是逐条内容变更记录。Bethesda v3 文件标题、Last-Modified 和每个提供者的实际生效日是不同概念，未查到每个现有创作者当前签的版本。
5. **Halo 的现行状态和费率未核实。** 核到的是 2021 年电竞团队和赛事运营方套装的分成公告、2022 年 Forge Beta FAQ；没有查到 2026 年计划是否继续、是否还有新签约对象、具体比例或其合同全文。未检得开放给普通 Forge 作者的付费上架、分成或提现规则。
6. **执法结果和法律定性未核实。** GitHub 档案不是法院判决，通知多为单方主张；未取得相关案件的最终禁令、损害赔偿或判决书。检索摘要中出现过涉及 Minecraft 商标假冒商品的美国法院案件线索，但未取得可核对的法院原始文书，未将其列入已核实事实。本次也未找到微软官方对商业回放产品、收费统计工具或第三方比赛分析服务的公开许可或禁止声明。
7. **排除项。** Minecraft EULA 明确把 Minecraft Shop 和 Minecraft Education 排除在自身范围外，称其各有条款；本次没有把这两项或 Xbox Game Studios publishing partner 当作已核实的 UGC 分成先例，也没有据此推导《帝国时代》权利。
