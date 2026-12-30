# 非微软游戏公司第三方工具授权模式取证：Riot Games 与 Valve

取证日期：2026-12-18（Asia/Shanghai）。取证范围仅限 Riot Games 与 Valve 的官方开发者、政策、支持、公司开发者博客及赛事许可页面；本文件记录页面文本和可据此核对的事实，不判断条款效力，也不把任何一家公司的政策视为微软或《帝国时代》的承诺。

## 结论摘要

本次保留 Riot Games 与 Valve 两个样本，二者覆盖两种不同的官方安排。Riot 建立了公开的第三方产品注册、审核与附条件变现制度；Valve 以免费、自助式签约的 Steam Web API 许可开放部分 Steam 数据，并把第三方赛事录制与传播放在另一项独立的赛事许可中。所有直接核读的 Riot 与 Valve 页面都没有显示，这两家公司向第三方开放了完整的原始回放数据下载授权。两项都不属于游戏内用户生成内容的授权或变现计划，许可对象分别是 API 数据、指定静态资产与赛事视频。

Riot 的官方文本明确允许经注册审核的产品有条件商业化，包括订阅、捐赠、众筹、赛事报名费以及不可兑回法币的虚拟货币。适用条件包括产品已注册且状态为 Approved 或 Acknowledged、向玩家提供免费层级、收费内容须在原作基础上增加新信息、新审美、新见解或新理解（政策原文称 transformative）；产品不得含博彩功能，也不得在 Riot 的游戏内、加载屏或 Riot 客户端投放广告。其 API 许可的对象是 Riot 通过 API 提供的 Game Information，以及 Data Dragon、Press Kit 等指定资产；游戏客户端文件、完整回放的原始数据、全部游戏美术和商标不在该许可的明示范围内。自 2026-10-06 起，Riot 默认阻止未知第三方应用访问游戏内存，官方 API 被写成获取游戏数据的唯一获准机制，已知获批工具有到 2027 年 4 月的过渡期。

Valve 的 Steam Web API 条款授予的是访问 API、在应用中实现 API 并向终端用户个人使用分发 Steam Data 的有限许可。条款同时规定隐私政策、密钥保密、不得暗示 Valve 背书或关联、不得制造不公平竞技优势、每日调用上限以及可随时终止等条件。Valve 的赛事许可提供了另一项更直接的录制与传播先例：使用 Valve 游戏举办赛事的主办方须申请 Limited Game Tournament License，许可免费，覆盖赛事运营、推广、制作赛事视频以及通过在线直播、点播和线性电视传播赛事视频，明确不包含付费墙服务。该许可的对象是特定赛事及其赛事视频，未显示适用于通用回放分析工具或数据平台。

对《帝国时代》回放产品而言，首先要向微软及《帝国时代》团队确认三件事：微软是否为回放相关数据提供官方接口或开发者注册、审批计划，这些接口和计划覆盖哪些数据，以及其条款是否允许商业化和独立客户端。Riot 与 Valve 的公开材料只约束各自的服务和相对方，没有证据表明它们适用于微软或《帝国时代》。第三方解析器、商业数据网站或伴侣工具的存在，也不能用来证明 Valve、Riot 或微软批准了未公开的抓包、内存读取、逆向客户端或素材复制方式。

## 取证口径

所有 URL 均于 2026-12-18（Asia/Shanghai）直接抓取并核读。表中的“政策版本/日期”是页面自身显示的文字；页面没有显示的写“未标注”。原文短引保留英文原文及原页面的措辞，省略处用方括号或省略号标出。

本文件直接抓取并核读 Riot 与 Valve 官方页面 14 个；另有 Overwolf 开发者文档 1 个，仅作为第三方平台方的旁证，不计入 Riot 或 Valve 官方证据。直接抓取被反爬验证拦截的页面不计入核读清单，已列入末节未验证项。

## 事实证据表

Riot Games 的页面证据：

| 项目/文件 | 官方 URL | 政策版本/日期 | 原文短引 | 允许 | 禁止/边界 |
|---|---|---|---|---|---|
| Riot Games — General Policies | <https://developer.riotgames.com/policies/general> | LAST UPDATED: MAY 29, 2025 | “All products must be registered in, and audited by Riot Games through the Developer Portal.” “You may monetize your product as long as your product is registered ... and your product status is either Approved or Acknowledged.” | 经注册且状态为 Approved 或 Acknowledged 的产品可有条件收费；须有免费层级（可含广告）；收费内容须具 transformative 性质；列出的收费方式包括订阅、捐赠、众筹、赛事报名费及不可兑回法币的虚拟货币；可使用 Data Dragon、Press Kit 及指定的 TFT、LoR 资产。 | 不得含博彩功能，不得使用加密货币或区块链；不得在 Riot 资产包括游戏内、加载屏和 Riot 客户端投放广告；不得制作使用 Riot IP 的游戏或高度相似产品；Press Kit 的商标与标志仅限服务产品核心价值所必需；须在玩家易见位置放置 Riot 不背书的声明；所有产品及新增功能或变更须经 Developer Portal 审核；产品应使用 Riot 支持的数据摄取服务；不得提供 MMR、ELO 等排名替代品，不得去匿名化无法从可见信息合理识别的玩家。Developer Safety 另规定一个 Production Key 只能运行一个产品，不得把密钥写入代码或分发二进制，访问 API 须用 SSL/HTTPS。 |
| Riot Games — League of Legends Developer API Policy | <https://developer.riotgames.com/docs/lol> | 未标注更新日期 | “If your product serves players, you must register it with us regardless of whether or not your product uses official documented APIs.” “No apps serving as a ‘data broker’ between our API and another third-party company.” | 官方 API 的 Production Key 用例示例包括展示（本人）玩家数据、举办锦标赛、让玩家查看自己的对局历史与汇总统计的训练工具、组队工具、赛前静态数据覆盖层、无特定玩家的汇总统计、官方天梯榜；Data Dragon 的数据文件与游戏资产“can be used by third-party developers”；RSO 仅向 Production Level API Key 持有者开放。 | 禁止数据经纪；开发与营销仅可使用 Press Kit、游戏专属静态数据等指定的 Riot IP；明确不批准的用例包括展示强化符文或竞技场道具胜率、提供玩家原先未知的对局内信息、替玩家做决定、未经玩家专门选择即公开其自定义对局战绩；LCU 被写作“not officially supported for use with third party applications”，但使用 League Client 端点或同时使用 Riot API 与 LCU 仍须向门户登记所用端点及用途；不得使用会给玩家不公平优势的、游戏客户端中不存在的信息。 |
| Riot Games — Developer Portal, Getting Started | <https://developer.riotgames.com/docs/portal> | 未标注更新日期 | “You may not maintain a public product with a development API key.” “Once you’ve registered your product you can communicate with our team for approvals, increased access, and more.” | 登录即获 Development API Key，用于原型与测试；可申请 Personal API Key 供开发者本人或小型私人社群使用；面向公众或大型社群的产品可申请 Production API Key；获批产品可提高调用额度。 | Development Key 会每 24 小时失效；Personal Key 不得用于公开消费，包括公开的 alpha 或 beta 测试；公开产品不能依赖 Development Key；每个项目须单独注册并分别获批 Production Key；申请可能被拒；密钥未妥善保管很可能被撤销。 |
| Riot Games — API Terms & Conditions | <https://developer.riotgames.com/terms> | LAST UPDATED: DECEMBER 9, 2013 | “limited, non-exclusive, non-assignable, non-sublicensable, non-transferable, revocable right” “Riot may terminate the license at any time for any reason.” | 可按许可访问和使用 Materials，开发并分发包含、访问或使用 Game Information 的应用，向终端用户展示 Game Information，或用于规范、材料及 Riot 书面许可的用途；API Key 只能用于访问 Riot Games API，所有调用须携带适用的 Key。转售应用、许可应用、就访问 Game Information 收费或以其他方式要求付费的，须通知 Riot 并取得事先书面批准；合规前提下可投放广告而无需另行请求许可。 | 不得用 API 收集未作为 Game Information 提供或未获 API 许可的额外游戏及用户信息；不得未经授权使用、分发或传输 Game Information；不得逆向工程、反编译、反汇编或以其他方式试图发现或直接访问 API、游戏或其组件的源代码；不得修改 API 或游戏；不得向第三方分发、出售、转让、转许可、出租或出借 API 或访问权；不得披露、出售、转让或转许可 API Key；Riot 可随时暂停、停用或关闭密钥；终止后须停止使用 Materials 并删除持有的全部 Game Information。注册应用及发放 Production Key 不构成 Riot 的认可、认证或批准。 |
| Riot Games Support — Game Memory Access Removed for Third Party Apps | <https://support.riotgames.com/en-us/riot/performance/game-memory-access-removed-for-third-party-apps> | September 29, 2026 at 8:35 PM | “Starting October 6, 2026, Riot will begin proactively preventing game memory access by default for all unknown third-party applications, for all titles, including League, TFT, and VALORANT.” “...moving all remaining 3rd party applications onto the official API as the only allowed mechanism for retrieving game data.” | 官方 API 是获取游戏数据的渠道；已知且当前获批的工具可把受影响功能迁移到获批的 API 机制、正式申请新的 API 数据，或在没有合适替代时停止该功能；过渡期延至 2027 年 4 月。 | 自 2026-10-06 起，未知第三方应用默认被阻止访问游戏内存；已知获批工具须在 2027 年 4 月后切换到官方 API；页面称使用第三方工具本身不会触发封禁，该变化只是阻止未经授权的工具与游戏客户端交互。 |
| Riot Games Support — Third Party Applications | <https://support.riotgames.com/en-us/riot/events/third-party-applications> | February 10, 2025 at 4:52 PM | “If a third party application is approved and built using the official Riot API, players should rarely have an issue.” “...we can’t provide a full list of which ones are safe to use.” | 第三方应用可用于帮助新手上手、跟踪个人数据、寻找队友、举办或参加赛事。 | 反对给予可量化玩家优势的应用，例子包括暴露故意混淆的信息、替玩家执行操作（botting 或 scripting）、在对局中替玩家得出结论、改变信息范围（zoomhacks 或 global ult alerts）；Riot 明说不提供完整的安全应用清单；违规应用可能被下架，恶意应用可能带来账号暂停；对让用户免费使用 Riot 资产的应用（如 skin hacks）保留采取措施的权利。 |
| Riot Games — Game Specific Policies | <https://developer.riotgames.com/policies/game-specific> | LAST UPDATED: AUGUST 21, 2026 | “With the Riot Games ecosystem continuing to expand we have added game specific policies.” | 在通用政策之外，按 League of Legends、Teamfight Tactics、Legends of Runeterra、VALORANT、Riftbound、2XKO 等分别适用游戏专属政策，并链接 LoL 电竞赛事社区指南。 | 通用政策不取代游戏专属规则；使用具体游戏的数据与功能时须同时核对对应游戏政策。 |
| Riot DevRel — Hello from Riot DevRel | <https://developer.riotgames.com/devrel-update-december-2026.html> | December 2026，页面未标日 | “There is a hefty (4 digit) backlog of API key requests and some have experienced wait times of over 12 months.” “We are currently in conversation with Legal and the various game teams to refresh the policy pages.” | 文中称近期已批准数百个 Personal Key 申请；提到与“Tier 1 Partners”交流；计划更新开发者门户与政策，并预告 2027 年将调整 Development、Personal Key 可用端点。 | 申请审核存在大量积压和超过 12 个月的等待实例；现行政策页面面临改版，该页未发布新的政策文本；作者写明不能承诺申请一定获批。该页是官方现状说明，不是新的许可条款。 |
| Riot Games DevRel — Legends of Runeterra Developer Challenge Announcement | <https://www.riotgames.com/en/DevRel/legends-of-runeterra-developer-challenge-announcement> | Nov 4, 2019 | “We worked with them over the past several months to make those tools” | 官方 DevRel 页面在提及 Mobalytics 的 LoR 卡牌图鉴、构筑器、Twitch 扩展时明确说，Riot 与他们合作了多月来制作这些工具。这是官方页面可证明的具名合作实例。 | 该句只证明 2019 年 Riot 与 Mobalytics 在 LoR 这些工具上的合作；页面没有说明它们是否为付费产品，也没有证明 Mobalytics 当前处于 Approved 或 Acknowledged 状态，更不能外推到其 LoL、TFT 或《VALORANT》应用。 |

Valve 的页面证据：

| 项目/文件 | 官方 URL | 政策版本/日期 | 原文短引 | 允许 | 禁止/边界 |
|---|---|---|---|---|---|
| Valve — Steam Web API Terms of Use | <https://steamcommunity.com/dev/apiterms> | Last updated July 2010 | “Valve makes the Steam Web API available free, and you understand that Valve may change or terminate the Steam Web API entirely or your access in particular.” “...distribute Steam Data to end users for their personal use via your Application...” | 可访问 Steam Web API、在应用中实现 API，并按文档向终端用户个人使用分发 Steam Data；可按文档实现 Valve 名称、标志与链接；允许公开提及自己实现了 Steam Web API。 | 对非公开终端用户数据须有隐私政策并一致处理；只应按终端用户请求检索其数据，告知将存储的数据并存入隐私政策所列国家；不得截留或存储用户 Steam 密码；API Key 须保密且许可仅限本人及特定应用；不得使数据看起来由 Valve、Steam 背书或关联，或由第三方提供；不得违反 Steam Subscriber Agreement、不得降低 Steam 或游戏运行性能、不得创造或协助创造给多玩家游戏用户不公平竞技优势的技术；不得发未经请求的营销；每日上限 100,000 次调用；发现用户重大违约须通知 Valve 并采取补救；除公开提及实现了 API 外，未经 Valve 事先书面批准不得声称或暗示与 Valve 有其他关系；Valve 可随时以任何理由无通知终止许可。 |
| Valve — Steam Web API Documentation | <https://steamcommunity.com/dev> | 未标注更新日期 | “Valve provides these APIs so website developers can use data from Steam in new and interesting ways.” “All use of the Steam Web API requires the use of an API Key.” | 网站开发者可从 Steam 查询信息并展示在自己的网站上，输出格式支持 JSON、XML、VDF；可使用 Steam OpenID 验证用户 SteamID，避免用户向第三方输入密码；页面列出的接口会继续增加。 | 所有使用均须持有 API Key 并同意 Steam API Terms of Use；文档只描述 Steam 数据的查询与展示，没有提供整场对局原始回放文件或完整回放数据导出的承诺；页面未见像 Riot 那样的产品审批环节。 |
| Valve — Valve Game Tournaments | <https://store.steampowered.com/tourney> | 未标注更新日期 | “All tournaments where Valve games are played require you to complete and agree to the terms of our Limited Game Tournament License Agreement (Tournament Agreement).” “The Tournament Agreement is free...” | 可依赛事协议在获许可的赛事中运行和使用游戏、公开播放和表演游戏、录制赛事玩法并分发或转许可录制品、为赛事宣传使用游戏；页面列出的可用游戏包括 Dota 2 与 Counter-Strike 2；申请经审核，符合协议要求即可获批。 | 零售许可和 Steam Subscriber Agreement 都不允许被许可人自行举办锦标赛，须另行签署赛事协议；只能使用已合法取得并获许可的游戏副本；Valve 不能为 Steam 上的第三方游戏发放赛事许可；Valve 不发放赛事账号，参赛者须各有 Steam 账号；页面摘要把录制品分发限定为“private linear viewing only”，与完整协议正文的点播条款表述不完全一致，见下文案情。 |
| Valve — Limited Game Tournament License | <https://store.steampowered.com/tourney/limited_license> | 页面未标注版本或生效日期 | “royalty-free, revocable, non-transferable, non-exclusive licenses” “does not include paywalled offerings” “Only the Tournament Video Broadcast and Distribution License ... may be sublicensed to third parties.” | 第 2.1 条授予四项许可：在赛事运营期内按必要程度使用和展示 Valve IP 以运营赛事；在赛前及赛中为赛事推广使用和展示 Valve IP；赛事运营期内制作包含 Valve IP 的赛事宣传或报道视频；在广播期通过在线直播、点播平台（举例 Twitch、YouTube、Facebook）和线性电视公开传播及提供赛事视频。仅赛事视频的广播与分发许可可以转许可，且须给分许可方施加同样限制。赛事游戏须为 Steam 上未修改的当前版本，除非 Valve 书面同意修改。 | 仅限协议明确许可的用途；仅使用为运营赛事所必需的范围；赞助和营销必须只围绕赛事，不得泛化到游戏本身；不得使用“official”“authorized”或类似说法明示或暗示赛事获 Valve 背书或关联；不得把第三方 IP 与 Valve IP 混搭；不得用许可内容发行 NFT 或可交易虚拟、实体物品或周边；不得使用侵犯 Valve IP 或违反 Steam 协议的内容与赞助商；Valve 保留全部所有权；任何一方可提前 10 天书面通知无因终止，违约时 Valve 可无通知终止；赛事视频广播与分发许可在协议到期后仍存续，除非 Valve 明确终止。 |

赛事许可两处文本的差别需要单独记录。赛事介绍页的权限摘要写的是录制赛事玩法并仅以“private linear viewing only”分发及转许可录制品；完整协议第 2.1(d) 条则写明可通过在线直播与点播平台向公众提供赛事视频，并排除付费墙服务。两段文字对点播及受众范围的表述并不一致，页面上没有版本日期可用于判断先后。引用该项先例时，应把完整协议正文和介绍页摘要同时交给权利方确认。

## Riot Games：产品注册审核、官方 API 与附条件商业化

面向玩家的第三方产品接入以注册和审核为前置条件，公开产品还必须取得 Production Key。Developer Portal 文档说明，Riot 账号登录后会自动得到一个每 24 小时失效的 Development API Key，供试验和原型使用。Personal Key 面向开发者本人或小型私人社群，不能用于公开产品或公开测试；面向公众的产品必须申请 Production Key，并经 Developer Relations 审核产品提案。官方政策要求所有第三方产品在 Portal 注册并接受审核，新增功能或变更也要在产品的 Portal 页面接受审核；即便产品不使用 Riot 的官方文档 API，只要面向玩家提供服务，也必须注册。截至 2026 年 12 月，Riot DevRel 自述存在四位数数量的 API Key 申请积压，部分申请已等待超过 12 个月，因此审批在实际运行中并不是即时或确定的。

Riot 许可的数据以 API 输出和指定静态资产为界。API Terms 把 Game Information 定义为 Riot 通过 Riot Games API 自行决定提供的、源自游戏的元数据，列举了用户资料、游戏历史、统计、队伍信息和玩家偏好等；Materials 包括 API、API Key、Game Information、规范及相关材料，不包括 Riot 商标。API 参考页当前列出的相关接口包括 account-v1、summoner-v4、league-v4、match-v5、spectator-v5、tournament-v5、champion-mastery-v4，以及 TFT、LoR、VALORANT 各自的对局和排名接口。对《英雄联盟》第三方开发，政策与文档明示可用的 Riot 知识产权资产限于 Press Kit、Data Dragon 和游戏专属静态数据等，其中 Data Dragon 的说明是这些游戏数据和资产“can be used by third-party developers”。General Policies 还写明产品应使用 Riot 支持的数据摄取服务，LoL 政策禁止在 Riot API 与另一家第三方公司之间充当中介的数据经纪应用。

回放相关能力在官方文档中分为本地 Game Client API 的 Replay API，与云端开发者 API 的对局、观战数据接口。Replay API 文档说明它“allows developers to adjust the in-game camera during replays”，并给出 Riot 开源示例 League Director；默认关闭，需要在 game.cfg 加入 EnableReplayApi=1 开启。文档列出的端点是本机 127.0.0.1:2999 下的 replay/game、replay/playback、replay/render、replay/recording 和 replay/sequence，用途分别是读取对局客户端进程信息、读取或修改回放播放状态与时间点、读取或修改渲染属性、查询或开始录制并指定编码与输出路径、读取或应用镜头序列。页面没有列出下载原始回放文件、读取完整逐帧事件流或批量导出对局原始数据的接口；可确认的是 Riot 提供官方回放客户端内的相机、播放、渲染、录制与序列控制能力，以及 API 参考页列出的对局类接口，不能把前者当作完整原始回放数据的下载许可。文档同时说明 League Client API“not officially supported for use with third party applications”，不保证完整文档、服务可用时间或变更通知，但使用相关端点仍须向 Riot 报备。

官方 API 许可面向可独立运行的第三方应用或网站，并未要求产品只能运行在游戏客户端内。与此同时，Replay API 在本地运行中的游戏客户端里工作，API Terms 禁止逆向、修改游戏和开发使用 Riot IP 的游戏，核读页面也没有授权制作独立游戏客户端。素材方面，除 Data Dragon、Press Kit 和指定的游戏静态数据外，Riot 没有在公开政策中开放全部游戏美术、音效或其他客户端素材的复制许可；页面还点名保留对让用户免费使用 Riot 资产的应用（如 skin hacks）采取措施的权利。

商业化在 Riot 的现行政策中有明确入口和多项条件。General Policies 与 LoL 开发者政策写明，产品须已在 Developer Portal 注册，且产品状态为 Approved 或 Acknowledged，方可变现；必须为玩家保留免费层级，免费层级可含广告；收费内容须对原作增加新信息、新审美、新见解或新理解，即具 transformative 性质；可接受的收费方式是订阅、捐赠、众筹、赛事报名费，以及不能兑回法定货币的虚拟货币；Riot 保留判断变现是否宰客或不公平的权力；产品不得含博彩或下注功能，也不得在游戏内、加载屏或 Riot 客户端投放广告。2013 年 API Terms 另有一句，转售或许可应用、就访问 Game Information 收费或以其他方式要求付费的，须通知 Riot 并取得事先书面批准，广告在合规前提下无需另行请求许可。这两份现行可访问文本同时存在，页面没有说明二者的适用关系，本文件只记录原文。所有核读页面均未列出 API 调用价格、收入分成比例或商业许可费；Developer Portal 只按密钥类型设置调用频率限制，Personal Key 起始为每秒 20 次、每 2 分钟 100 次，Production Key 起始为每 10 秒 500 次、每 10 分钟 30,000 次，并可按产品审核情况提高。

许可的可撤回性是 Riot 文本的明示内容，技术与政策也可单方变化。API Terms 把许可描述为可撤销的有限许可，规定 Riot 可随时以任何理由终止许可，也可为任何理由停用或移除游戏与 API 的互操作，并规定终止后开发者须停止使用 Materials 并删除持有的全部 Game Information；密钥可由 Riot 随时激活、暂停或停用。2026 年 9 月的官方支持文章进一步显示，技术访问方式本身也会改变：未知第三方应用访问游戏内存从 2026-10-06 起默认被阻止，已知获批工具可延至 2027 年 4 月完成向获批 API 机制的迁移、正式申请新数据或下线受影响功能，文章称这一变动本身不会导致玩家被封禁，它阻止的是未经授权的工具与客户端交互。同时，API Terms 的“No Partnership or Endorsement”条写明，Riot 的行为不构成对任何应用的认可、认证或批准，明确包括应用已注册及已获发 Production Key 的情况。这与政策里的“Approved”状态是两套表述，产品不宜把获批状态宣传成 Riot 官方背书。

具名应用方面，Riot 没有公开完整白名单。官方支持文章说第三方应用很多，“we can’t provide a full list of which ones are safe to use”，并称获批且使用官方 Riot API 构建的应用通常较少出问题。Riot 官方 DevRel 在 2019-11-04 的《Legends of Runeterra》开发者挑战公告中，点名 Mobalytics 的卡牌图鉴、构筑器和 Twitch 扩展，并写明“We worked with them over the past several months to make those tools”，这是 Riot 官方页面可核实的具名合作。Riot 2026 年 12 月的 DevRel 更新还提到团队与“Tier 1 Partners”交流，但没有公开名单、准入条件或费率。除此之外，本次没有在直接核读的 Riot 官方页面上找到可证明 Blitz、Mobalytics 的 LoL 应用或 Overwolf 上某个具体应用处于当前 Approved 或 Acknowledged 状态的公开记录，因此不把它们写成已核实的 Riot 批准或商业授权案例。

## Valve：公开条款式 Steam API 与独立的赛事许可

Steam Web API 面向网站开发者提供 Steam 数据，采用 API Key 加使用条款的准入方式。官方文档首页写明 Valve 提供这些 API，让网站开发者查询 Steam 信息并展示在自己的网站上，所有使用都要有 API Key，并同意 Steam API Terms of Use。条款把 Steam Data 描述为通过 API 检索的关于 Steam 及 Steam 上游戏的数据，把应用限定为在 API Key 申请表中列明、由开发者拥有并运营的网站、软件应用或服务。Valve 明说该 API 免费提供，同时保留整体变更或终止 API，以及终止特定开发者访问权的权利。核读的两页中没有出现 Riot 式的产品提案审核、逐产品批准或费率表；条款称许可为开发者本人及特定应用专属，并通过 API Key 申请表识别应用。

Steam Web API 条款在许可中写入数据来源、隐私、安全和竞技公平的限制。许可仅允许为终端用户个人使用而分发 Steam Data，开发者要发布非公开终端用户数据的隐私政策，只在用户请求时取用其数据，告知将存储什么并存入隐私政策列出的国家，且不得截留或存储用户 Steam 密码。API Key 必须保密，不得与任何第三方共享；不得把数据呈现为 Valve、Steam 背书或关联，也不得让数据看起来由第三方提供；不得违反 Steam Subscriber Agreement，不得降低 Steam 或游戏运行性能，不得制造或协助制造给多人游戏玩家不公平优势的技术。条款还禁止未经请求的营销，规定每日 100,000 次调用上限，要求开发者在知悉用户重大违约时通知 Valve 并采取商业上合理的补救，并允许 Valve 随时以任何理由无通知终止许可。知识产权条写明 Steam Web API、Steam Data 和 Valve Brand 是 Valve 及许可方的财产，未明确授予的权利全部保留。

Steam Web API 许可面向独立的网站、软件应用或服务，开发者可在自己的站点展示 Steam 数据，核读文本没有授予制作独立游戏客户端的许可。核读的 API 条款与文档也没有授予复制游戏客户端、游戏美术或其他原始素材的权利，Valve 还把未明示权利全部保留。赛事许可虽在特定赛事范围内授予使用和展示 Valve IP、制作与传播赛事视频的权利，但要求使用 Steam 上未修改的当前版本游戏，所有权仍归 Valve。

从这些文本可以核实的，是 Valve 为 Steam 平台数据提供了一份公开的合同许可，不能从中核实一个面向商业回放或商业分析平台的专门批准先例。条款只写“Valve makes the Steam Web API available free”，没有出现商业化产品的单独审批、订阅收费条件、收入分成或保底费用。文本明确的是免费提供 API、向终端用户个人使用分发数据的许可，以及全部未明示权利归 Valve 保留。Steam Web API 因此适合作为公开 API 生态和条款式数据许可的参考，不能仅凭其存在就推断 Valve 批准了商业回放数据产品，也不能推断其允许超出 Steam Data 范围的原始对局数据。

Valve Developer Community 上的 CS:GO Game State Integration 页面被站点的 Anubis 反自动访问验证拦截，本次没有直接读到正文；同时，本次检索没有找到 Valve 官方发布的 Dota 2 Game Coordinator 公共 API 许可、条款或审批页面。检索中可见的 Dota 2 GC 相关库与项目是社区或第三方作品，不能当作 Valve 官方授权证据。因此本文件的 Valve 分析只建立在直接核读的 Steam Web API 条款、文档和赛事许可之上，不把 GSI、Dota 2 GC、OpenDota 或任何第三方回放解析器作为获批商业数据平台的先例。

赛事许可是 Valve 文本中的另一项独立安排，范围比 Steam API 许可更直接地涉及录制和公开传播。Valve Game Tournaments 页面写明，所有使用 Valve 游戏举办赛事的活动都必须完成并同意 Limited Game Tournament License Agreement，零售许可和 Steam Subscriber Agreement 本身都不允许被许可人举办锦标赛；赛事协议免费，申请经 Valve 审核，符合协议要求即可获批。页面列出的可适用游戏包括 Dota 2 和 Counter-Strike 2。赛事权限摘要包括运营使用游戏、公开显示与表演、录制并在限制下分发或转许可录制品、为赛事做推广；Valve 的许可范围限于已合法取得许可的游戏副本，且不为 Steam 上的第三方游戏发放许可。

完整协议把上述权利写成四项具体许可，并附带用途、赞助和终止限制。第 2.1 条的四项许可是赛事运营、赛事推广、赛事视频制作，以及赛事视频的广播与分发；许可被描述为“royalty-free, revocable, non-transferable, non-exclusive”。视频制作许可只覆盖在赛事运营期内制作、宣传或报道该赛事的包含 Valve IP 的视听内容；广播与分发许可允许在广播期通过在线直播、点播平台公开提供赛事视频，以及通过线性电视台分发，但明文排除付费墙服务。只有广播与分发许可可转许可给第三方，且分许可方必须承担同等限制。协议还禁止用“official”“authorized”等说法暗示赛事获 Valve 批准或关联，要求赞助与营销只围绕赛事本身，禁止把第三方 IP 与 Valve IP 混搭，排除包含 Valve IP 的 NFT 与可交易实体、虚拟周边，并保留 Valve 的全部所有权。协议由 Valve 接受提交时生效，运营期至赛事运营结束，但视频广播与分发许可在到期后仍存续，除非 Valve 明确终止；任何一方可提前 10 天书面通知终止，无论有无理由，违约时 Valve 可无通知终止。

Valve 官方页面确有一个第三方赛事录制、转播与分发的正式许可计划，但它与数据平台授权是两个对象。该计划要求申请和审核，许可的是在指定赛事中使用 Valve 游戏的某些权利及制作、传播赛事视频，没有授予向第三方提供 Steam Data 或原始对局数据的许可，也未在核读页面上列出获准的商业数据平台名单。是否有个别数据公司另行获得 Valve 的商业授权，本次在 Valve 官方页面上没有查到；赛事介绍页摘要“private linear viewing only”与完整协议第 2.1(d) 条之间关于点播的差别，页面亦无版本日期可供判定。引用该先例时，适宜把它记录为赛事内容和视频传播的授权模式，并注明这些文本边界。

## 对《帝国时代》回放产品的启发与不可比之处

1. 先锁定微软及《帝国时代》自己的官方接口、注册或审批计划，再确定数据来源。本次核读的两家公司中，凡能明确读到官方数据许可的，都是权利方自己发布的 API 及条款：Riot 是 Developer Portal 与 Riot Games API，Valve 是 Steam Web API。Valve 的赛事许可是另一套针对赛事视频的安排，不能替代数据接口的确认。对《帝国时代》回放产品，需要向微软确认有没有覆盖回放事件、对局统计、观战或录像分发的官方接口，是否要求注册、审核或另行签约，以及是否允许收费；Riot 与 Valve 的页面回答不了这些微软侧的问题。

2. 官方接口之外的抓包、内存读取、逆向客户端或复制游戏文件，与获准 API 是两个不同范围。Riot 在 2026 年文章中把 official API 写成唯一获准的游戏数据获取机制，明确从 2026-10-06 起默认阻断未知第三方应用访问内存，并把获批工具的过渡截止写到 2027 年 4 月；其 API Terms 还明确禁止逆向工程、反编译、反汇编和收集 API 未提供的额外 Game 或用户信息。Valve 的 Steam API 条款仅就 Steam Web API 与 Steam Data 授予有限许可，并写明未明示权利保留；社区解析器或数据网站的存在并不能证明 Valve 批准它们。把这一区分用于本案，产品若需要读取《帝国时代》的回放文件、客户端内存、加密数据或未公开字段，就必须先确认微软是否提供相应官方渠道或书面许可，不能从第三方解析器或上述公司政策直接推出可以使用。

3. Riot 的现行政策给出了商业伴侣或分析产品需要准备的条件清单，可用于向微软询问并设计商业模式。可以核实的条件包括注册与持续审核、密钥分级管理、在玩家可见位置放置不背书声明、收费产品保留免费层级、收费内容具有新增价值、不得含博彩、不得在游戏内投放广告、不得做数据经纪、不得给玩家竞争性实时优势。Riot 明确列出的收费方式有订阅、捐赠、众筹、赛事报名费与不可兑回法币的虚拟货币，这对订阅制回放分析工具是有参考价值的官方先例。它同时也提醒，获批状态只代表符合政策的状态，API Terms 明说注册和发放 Production Key 不等于 Riot 的认可、认证或批准，产品在营销中仍不能宣称官方背书。

4. 回放控制接口、赛事视频录制传播许可和通用原始回放数据授权需要分别核对。Riot 的 Replay API 文档列出的能力主要是本机回放客户端的相机、播放、渲染、录制与镜头序列控制，并有 League Director 这个官方开源示例；文档没有展示原始回放文件下载或完整逐帧事件流接口。Valve 的赛事协议允许在特定赛事中制作、直播或点播赛事视频，并排除付费墙服务，其对象是 Tournament Videos。若《帝国时代》产品包含任意时间轴跳转、逐事件查询、多人共享片段、叠加分析图层或建立跨对局回放数据库，这些功能与上述两类文本描述的对象和范围不同，需要单独请微软确认；两项先例都不能被当作已覆盖这些功能的微软许可。

5. 把撤回、变更、数据删除和迁移成本计入产品设计。Riot API 许可为可撤销的非独占许可，Riot 可随时以任何理由终止，并可在终止后要求删除持有的全部 Game Information；密钥也可随时被停用。Valve 保留随时变更 API、暂停或终止访问的权利，赛事协议也允许提前 10 天书面通知终止，无论有无理由。Riot 在 2026 年的内存访问变动还说明，技术性访问限制可以在公告后约一周生效，并只给已获批工具约半年过渡期。产品在上线前应确认能否承受接口下线、审批状态变化、授权终止后的数据删除与功能退场，并把导出与归档限制写进设计，不能把第三方游戏接口的可用性当成长期稳定条件。

6. 合作中的数据来源、密钥安全和品牌使用需要单独落实。Riot 要求 Production Key 一产品一密钥、不得把密钥写入分发代码或二进制、API 访问使用 SSL/HTTPS；Valve 要求 API Key 保密且仅用于注册的特定应用，要求隐私政策、只按终端用户请求取数、告知存储内容与存储国家，并禁止暗示 Valve 或 Steam 背书。赛事许可也禁止“official”或“authorized”等暗示官方关系的措辞，Valve 的 Steam 条款只允许公开提及实现了 Steam Web API，其他关系声明须经事先书面批准。若产品采用外部数据，建议把数据最小化、用户授权、密钥托管与轮换、可删除性、品牌免责声明列为与接口对接同等重要的交付项。

7. 本次核读的文本都是 Riot、Valve 与各自相对方之间的安排，没有证据表明它们适用于微软或《帝国时代》。Riot API Terms 的管辖法律是加利福尼亚州法，Valve Steam Web API 条款与赛事协议以华盛顿州法为准，这些是各公司与开发者之间的安排，并非微软的承诺或行业普遍规则。Riot 的商业化许可只针对其政策覆盖的获批产品，Valve 的赛事视频许可只针对其特定赛事，二者的接口覆盖、游戏类型和生态规模也与《帝国时代》不同。可借鉴的是它们如何把官方接口、注册审核、收费边界、品牌限制和终止机制写进公开文本，以及据此向微软提出的具体问题；不能把这些文本当作微软已经允许商业回放分析、独立客户端、数据复制或素材使用的证据。

## 未验证项与核读限制

1. Riot 没有公开完整的获批准应用名单。官方支持文章明说无法提供完整安全清单；2026 年 DevRel 更新只提到未具名的“Tier 1 Partners”。本次只核实到 Riot 官方 DevRel 在 2019 年确认与 Mobalytics 合作制作 LoR 卡牌图鉴、构筑器和 Twitch 扩展，未核实该合作当前是否延续、相关产品是否收费以及 Mobalytics 的 LoL 应用是否处于 Approved 或 Acknowledged 状态。Mobalytics 自家页面的搜索索引摘要出现“Mobalytics is Riot Approved”等自述，但直接抓取返回 HTTP 403，未作为已核实证据。Blitz 未在直接核读的 Riot 官方页面中找到批准或合作声明，不能把其存在写成 Riot 授权案例。

2. Overwolf 的开发者合规页写明，接入 Riot 游戏的应用须经其第三方应用流程申请批准，并称《VALORANT》的公开应用须同时获得 Riot Games 与 Overwolf 的 formal approval 才能上架。这是 Overwolf 自己作为平台方的官方文档，并非 Riot 的公告，也未证明某个具体应用已获批或付费商业化。该页还列出 Riot 对 League Classic 等模式的数据限制，本次未在 Riot 官方页面逐一交叉核对，未纳入主证据表。

3. Riot 的“Acknowledged”状态定义、Approved 与 Acknowledged 的具体差别、审核时限承诺、API 调用价格、收入分成、商业许可费或保底费用，在本次核读页面中没有找到。2013 年 API Terms 的收费事先书面批准要求，与 2025 年 General Policies、当前 LoL 文档里的“已注册且状态为 Approved 或 Acknowledged 即可变现”如何并行适用，页面没有解释，需向 Riot 取得书面说明。Riot DevRel 已在 2026 年 12 月预告政策页面将改版，新文本尚未发布。

4. Riot 是否允许从回放客户端之外获取原始回放文件、完整逐帧事件数据，或把 Game Information 用于批量归档、转售数据、训练模型等用途，本次在公开页面中没有找到明确条款。Replay API 文档只列出相机、播放、渲染、录制与镜头序列端点，Match-V5 等接口的字段级许可边界也未逐项核对。任何涉及原始回放数据复制或再分发的方案都需要向 Riot 另行确认，不能从本文件推出允许或不允许的结论。

5. Valve Developer Community 的 GSI 页面（<https://developer.valvesoftware.com/wiki/Counter-Strike:_Global_Offensive_Game_State_Integration>）被 Anubis 验证拦截，本次没有直接核读正文；Dota 2 Game Coordinator 没有找到 Valve 官方公开条款、注册审批或数据许可页面。OpenDota、第三方回放解析器、社区 GSI 库等均未被本次采信为 Valve 授权证据，CS2、Dota 2 的 GSI 或 GC 接口能否用于商业工具，属于未验证事项。Valve 赛事许可的介绍页与完整协议对点播的表述有差别，页面没有版本或日期，哪一文本在实际申请中适用需向 Valve 确认；赛事许可的实际审批时长、免费之外是否还有其他对价、是否公开过特定商业数据平台授权，本次均未查到。

6. 本文件只基于公开页面文本取证，没有登录开发者门户，没有提交任何产品申请，没有调用或测试任何 API，也没有核读 Microsoft、Xbox 或《帝国时代》的条款与开发者计划。因此本文件不能说明微软是否提供回放数据接口、是否允许商业化、审批需要多久或收费如何；这些问题的证据必须来自微软及《帝国时代》权利方的官方文件。没有证据表明 Riot 或 Valve 的政策适用于微软或《帝国时代》，本文件也不对任何条款的效力、兼容性或具体产品的合法性作判断。
