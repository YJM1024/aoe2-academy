# 网页版红警调查：Chrono Divide、EA 开源代码与授权边界

确有这回事。公开材料中，最突出的项目叫 Chrono Divide（中文媒体译“时空分裂”），它用 TypeScript 重写了《红色警戒2》的浏览器实现，让玩家在网页里体验原版规则与素材；它没有把 EA 的官方原版程序直接搬进浏览器，也不是 EA 的官方产品。另一个容易混淆的是中文站 RA2WEB，它曾自述为海外项目的中文镜像，取证日已称合作中止并改用“王二火大”引擎；OpenRA 是真实存在的 GPL 开源重实现，但官方只做初代《红色警戒》等作品的桌面版，Rosebud AI 的浏览器演示则是基于 OpenRA 的第三方初代实验。

这些项目证明了技术上可行，也说明公开运营数年的项目确实可能被权利人注意到；它们没有证明 EA 已授权、默认容忍或提供了合法安全港。EA 的确开放了部分源代码，但那是《红色警戒》第一代、《泰伯利亚黎明》等作品，不是《红色警戒2》或《尤里的复仇》的引擎，更不等于开放原版美术、音乐和商标。对用户来说，只做个人研究可以低风险地学习合法公开代码；若想公开或商业运营带原版红警画面的产品，应先取得适当书面授权，否则就应走原创资产与独立代码的路线。

下文把项目方、代码作者的自述，媒体转述和可以核对的一手文件分开。报告日期为2026年12月19日，本次没有实机运行任何游戏。所谓“可玩”“支持手机”“约1.4K次游玩”均来自页面、作者或报道，不是本次性能验收；本报告也不对任何项目作侵权、违法或犯罪结论。

## 项目地图：同名的不都是《红色警戒2》

| 项目 | 它实际是什么 | 代码与素材从哪来 | 商业化与授权状态 |
|---|---|---|---|
| Chrono Divide | 独立开发者的《红色警戒2》浏览器重实现，客户端闭源；媒体报道2025年11月可试玩。 | 官方模组工具包明示运行在原版 `ra2.mix` 等归档上；用户导入原版文件，或媒体称站方给 Internet Archive 链接、记者遇到一键下载，具体托管方式未独立验证。 | PC Gamer 称可免费试玩、开发者在网站接受捐赠；未检得 EA 授权、背书或可信 DMCA。 |
| RA2WEB／王二火大 | 中文站群，取证日自称已从 Chronodivide 中文镜像切换为“王二火大”闭源引擎。 | 页面称原版美术由玩家自行导入；关联《尤里的复仇》指南又提供“使用 CDN 资源”选项，授权链未公开。 | 有金牌赞助、个人冠名及捐赠展示，不能写成纯无商业痕迹；自称与 EA 无授权关系，独立证据未见。 |
| OpenRA 官方 | 独立的 GPLv3 开源即时战略引擎，重制初代 Red Alert、Tiberian Dawn、Dune 2000；官方桌面 Windows、macOS、Linux。 | 引擎代码开源；原版素材不属 GPL，材质包按免费发行版另行提供，仍称归 EA，并声明 EA 未背书。 | 官方称100%免费；不是《红色警戒2》，也没有官方浏览器版。 |
| Rosebud AI 浏览器演示 | 第三方基于 OpenRA／WebAssembly 的初代 Red Alert 演示，文章日期2026年4月15日。 | 作者写明使用原版 Red Alert 衍生素材，并提醒在商业产品域名托管存在法律风险；浏览器适配源码未核得。 | 演示标免费，不是 OpenRA 官方发布；未见 EA 授权，也未实机或核验 GPL 履行。 |
| 若干 TypeScript 仓库 | 自称开源网页红警的派生代码，活跃度、完成度、README 权属说法互相冲突。 | 多要求用户自行导入原版文件；部分自称源于 Chronodivide／RA2WEB 分析，个别自认 AI 反编译。 | GitHub 标 GPL-3.0 不证明已经确权，也不是 Chrono 或 RA2WEB 官方客户端源码。 |

## Chrono Divide：浏览器重写，靠原版文件运行

项目的公开线索要按时间看。PC Gamer 与 Engadget 在2025年11月20日报道其已经公开可试玩，PC Gamer 称单人开发者 `usestrict` 从2020年10月的 pre-alpha 持续更新；36氪在2025年10月10日称联系到作者 Alexandru Ciucă，并称他用 TypeScript 重写红警2，因官方原始代码不可得而依靠黑盒逆向、录屏与逐帧分析推导行为。真实姓名与网名的对应、首发年份及底层研究方式主要来自媒体，官方 GitHub 的组织提交和版本记录只能印证团队持续维护及客户端存在，不能替代独立技术鉴定。[PC Gamer](https://www.pcgamer.com/games/rts/im-escaping-to-the-one-place-that-hasnt-been-corrupted-by-capitalism-a-fanmade-browser-version-of-the-best-command-and-conquer/)、[Engadget](https://www.engadget.com/gaming/you-can-now-play-command--conquer-red-alert-2-in-your-browser-213815557.html)、[36氪](https://eu.36kr.com/zh/p/3502012310166400)。

报道称可在 Chrome、Edge、Safari 与移动浏览器运行，PC Gamer 还提到 Android 与 iPhone 跨平台联机、有限 Mod 支持，Engadget 称 Firefox 能运行但开发者建议追求性能者避开。功能上，三篇报道指向多人或遭遇战、部分 Mod 已可用，同时称单人 AI、战役等仍在开发。本文没有打开游戏或安装包，也不把2025年的报道当成今天完整功能的清单。

官方的技术事实主要来自 [Chronodivide 的 mod-sdk](https://github.com/Chronodivide/mod-sdk)。README 写项目“runs with the original RA2 MIX archives”，并在浏览器虚拟文件系统根目录列出 `ra2.mix`、`multi.mix`、`language.mix` 等原版归档；音乐经转换成为 MP3，部分图形与过场转换为网页可用的格式，客户端还内置主要为参数修复和少量自定义命令栏图标的 `ra2cd.mix`。同一页用粗体提醒“Yuri's Revenge mods are NOT compatible”，只支持原版《红色警戒2》v1.006的 Mod。也就是说，官方文档能证明的是**原版红警2**的素材接入，不应把《尤里的复仇》算作 Chrono Divide 已经证实的兼容范围。

客户端本身是闭源的。官方 GitHub 组织公开的是 Mod SDK、游戏 API 示例、pvpgn-server 等周边仓库，没有完整浏览器游戏引擎代码；不能因为组织叫 Chrono 或仓库带 SDK 就把这些外围工具当作整款游戏的开源。RA2WEB 早期历史页和几个 fork 的 README 也称 Chrono 客户端从未开源，这些只是相互印证的公开记录，不等于世界上绝无私有代码。[官方组织](https://github.com/Chronodivide)

客户端如何得到重写知识，公开材料的边界也需要划清。官方文档能证明它实际读取并转换原版 MIX、SHP、BIK 等文件；媒体转述作者称靠黑盒行为观察、录屏和逐帧分析重写 TypeScript。本次没有直接证据证明 Chrono 官方抄用了泄露的原版源码、反编译原版可执行程序、绕过 DRM 或使用 EA 服务器抓取素材。即使都叫“逆向工程”，观察外部行为、解析文件格式、复制程序代码与规避技术措施也是不同行为，不能仅凭媒体用了这个词就下结论。

素材怎么送到浏览器里，报道并不完全一致。PC Gamer 记者说下载自己的红警2文件后玩；Engadget 说必须导入原版文件，并称网站会自动填入 Internet Archive 链接；36氪则说点击下载后会自行下载并解压游戏包。官方文档只足以证明原版归档最终被客户端读取，不能证明下载请求究竟落在 archive.org、项目服务器还是站方缓存，也没有证据表明素材由 EA 服务器分发或站方把完整资源做成了自己的开源包。若站方自行打包、缓存并把含原版素材的整套游戏提供给用户，它自己实施复制、改编或网络传播的风险更高；若只是用户从自有正版导入本地，开发者的直接提供证据较弱，但仍可能有终端复制、帮助诱导、协议与其他风险，详见后文风险表。

公开版本免费，PC Gamer 称开发者在网站接受捐赠；主站对自动化访问返回403，完整 FAQ、捐赠页和隐私条款没有直接读到。因此在可读证据内，没有发现收费墙、内购或广告联盟；也不能把“媒体称接受捐赠”写成“绝对没有任何商业化”。EA 官网、GitHub、公开搜索和报道中均未检得对 Chrono Divide 的授权、背书、合作或针对它的可信 DMCA，这些属于“本次未找到”，既可能说明尚未发生公开行动，也不能推出默示许可。

## RA2WEB与同名仓库：镜像、换引擎和权属疑问

RA2WEB 的现状与2025年的报道必须分开。它现在自述在2026年11月3日之前曾是海外项目的中文镜像，随后中止合作并改用“王二火大”引擎，称新引擎为完全自研、闭源并拥有完全知识产权；同一站群还另设《尤里的复仇》入口。不过官网2026年6月的历史文章仍写核心基于 Chronodivide、双方共享流量，GitHub 存证仓 README 又称至少从2025年10月起已不是镜像。这些第一方材料日期冲突，能够确定的是它现在自称已不是 Chrono 官方中文站；确切拆分日、作者与运营主体、过去的合作或授权条款，不能只凭站方文案判定。[RA2WEB 首页](https://www.ra2web.com/)、[发展历程](https://www.ra2web.com/news/dslkgje/)

代码与素材的说法也有层次。当前主页称“王二火大”为闭源自研引擎；官方组织确有少量周边仓库采用开放许可，但不能证明客户端整体开源。页脚一面称游戏中原版相关美术由玩家自行下载导入、与 RA2WEB 无关；关联的《尤里的复仇》指南又明确提供首启选择“使用 CDN 资源”或导入自己合法取得的原版文件，另有原创内容和 Mod 加载的说法。CDN 里究竟有哪些 EA 原版美术、音频、地图、影片，是否混有受限音乐、由谁打包和获何授权均未公开，页脚声明不能代替资源清单。[《尤里的复仇》网页指南](https://youlidefuchou.com/web-play-guide)

商业化状态同样不能写成非黑即白。主页称目前不存在商业化、运营费用自担，又称已撤下公开捐赠渠道；页面却仍有带来源追踪的“金牌赞助商”链接、个人赞助与200元以上可自定挂名内容的展示，新引擎站另列加密货币捐赠地址并称与游戏内权益无关。可以确认的是公开试玩未标价且存在赞助／捐赠展示；金牌赞助是否实际付费、是否属广告收入、冠名是否构成游戏内优势，缺少合同或价目，不能断言已产生广告收入，也不能称完全无商业痕迹。

域名 `chronodivide.cn` 容易让人误以为是主站中文版。它自称“ChronoDivide 官方中文版”，推荐去 Steam 购买《命令与征服重制版合集》取得红警2正版美术，但官方商店说明该合集只含初代 C&C 与初代 Red Alert 及资料片，并不包含《红色警戒2》或《尤里的复仇》。该域名的归属未获 Chrono 官方组织确认，其购买指引与商品实际内容不符，不能当作 Alexandru 或 Chrono 官方授权、素材来源的证明。

网上自称“开源网页红警2”的几个仓库也需要压低期待。`huangkaoya/ts-redalert2` 是较活跃的上游，被 GitHub 识别为 GPL-3.0，但 README 同时写禁止商用、仅供学习研究，并称基于 RA2WEB 的分析；`Tang-GitHub/RA2Web` 与 `DD-Channel/ra2-web` 属于同一派生网络，Tang 的 README 自认用 AI 反编译 Chrono 客户端，但不能扩大为所有项目或 Chrono 官方都反编译，DD 则明说自己并非完整可玩的版本。源码、许可和权属叙述互相冲突时，GPL 标签只反映平台识别或仓库声明，不证明作者拥有全部权利或完成了许可合规。[上游仓库](https://github.com/huangkaoya/ts-redalert2)、[Tang 仓库](https://github.com/Tang-GitHub/RA2Web)、[DD 仓库](https://github.com/DD-Channel/ra2-web)

## OpenRA与Rosebud：初代开源与第三方浏览器实验

OpenRA 是比 Chrono Divide 更早、更成熟的开源重实现，但对象是初代《红色警戒》、Tiberian Dawn 与 Dune 2000，不是《红色警戒2》。官网 About 与下载页显示其官方发行是 Windows、macOS、Linux 原生版本，未列浏览器或 WebAssembly 为官方支持平台。其引擎采用 GPLv3，官网 Legal 明确区分“代码是自由软件”和“原版游戏素材不在该许可证内、仍属 EA 财产”。[OpenRA About](https://www.openra.net/about/)、[Legal](https://www.openra.net/legal/)、[Download](https://www.openra.net/download/)

OpenRA 的素材包按官网说法来自相关游戏的免费发行版，是以方便玩家为目的提供的。Legal 称其“相信符合”EA《命令与征服》Mod 指南的精神，下载页则称素材依该指南使用，这些都是 OpenRA 的自我定性。EA 官方页面没有点名认可 OpenRA，OpenRA 反而在官网与 GitHub 醒目声明“EA has not endorsed and does not support this product.”。其免费软件发行的历史范围在本次证据中没有 EA 原始许可全文，不能把 OpenRA 的解释当作 EA 的确认，更不能由此推出第二代或商业重制也可免费使用素材。

Rosebud AI 于2026年4月15日发布工程文章，称把 OpenRA 的 C#/.NET 引擎编译为 WebAssembly，并以 WebRTC 替换联网传输，公开了浏览器演示页。演示面向初代 Red Alert，桌面键盘鼠标，页面显示开发者 JoyfulPolenta、约1.4K次游玩；这些是作者报告与页面读数，本次既未实机，也未查得浏览器适配代码的公开仓库或 GPL 源码履行安排。OpenRA 官方渠道未发布该移植，因此它只是第三方实验，不是“OpenRA 官方推出网页红警”，更不是红警2。[Rosebud 工程文章](https://rosebud.ai/engineering/porting-openra-to-the-browser)、[演示页](https://rosebud.ai/play/ra-multiplayer-2)

Rosebud 文章对素材风险写得比很多转载清楚。OpenRA 引擎开源，但原版红警的内容与资产不开源，在商业产品域名托管 EA 衍生素材是“legal minefield”，若要做面向公众的产品，完全开放内容的 OpenHV 是更安全的基础。这既不是法律裁决，也不是已经侵权的自认。它至少说明做过浏览器移植的团队自己也知道，技术上跑起来和取得素材商业许可是两回事。

## EA到底开放了什么代码

EA 在2025年2月27日发布《C&C Steam Workshop Support & Source Code》，宣布以 GPL 公开恢复后的《Command & Conquer》（Tiberian Dawn）与《C&C Red Alert》源码，同时发布 Renegade 的完整源码、Generals 与 Zero Hour 的完整源码，并更新 Mod 指南以配合 Steam Workshop。更早在2020年，EA 还以 GPLv3 公开了重制版合集中的 `TiberianDawn.dll`、`RedAlert.dll` 与地图编辑器源码；2025年又有 `CnC_Modding_Support` 等模组支持文件。它们都是真实、可核对的官方发布，但名单中没有《红色警戒2》或《尤里的复仇》的游戏引擎。[EA 公告](https://www.ea.com/games/command-and-conquer/command-and-conquer-remastered/news/steam-workshop-support)、[重制版仓库](https://github.com/electronicarts/CnC_Remastered_Collection)、[第一代 Red Alert 仓库](https://github.com/electronicarts/CnC_Red_Alert)

这些 C&C 源码仓库都采 GPLv3 加额外条款，GitHub 元数据在取证日显示相关六个仓库均已归档，README 表示只供保存、不提供支持、不接受合并请求。README 还提醒源码不能拿来即编译：Red Alert 恢复代码尚需努力才能完整编译，Tiberian Dawn 缺少部分核心引擎库，使用编译出的二进制还要求拥有相应游戏。开源公告证明权利人有选择地释放了代码，不证明这些代码构成现成、可无障碍商业发布的完整现代游戏。

本次检得与《红色警戒2》有关的 EA 官方开源只有任务编辑器。EA 组织下的 `CNC_TS_and_RA2_Mission_Editor` 自2024年起以 GPLv3 提供 FinalSun／FinalAlert2 地图任务编辑器源码，第三方库可能另有许可；它不是游戏引擎，不能据此说红警2引擎已开源，也没有附赠素材许可。另一方面，Steam 的《Command & Conquer Red Alert™ 2 and Yuri’s Revenge™》仍由 EA 发行、页面首发日为2024年3月7日，是付费商业游戏；《Remastered Collection》则只是初代 C&C 与初代 Red Alert 的重制，不包括红警2。[任务编辑器](https://github.com/electronicarts/CNC_TS_and_RA2_Mission_Editor)、[Steam 红警2与尤里](https://store.steampowered.com/app/2229850/)、[Steam 重制版合集](https://store.steampowered.com/app/1213210/)

## GPL 与 Mod 指南：两套许可不能混成一份万能授权

GPLv3 是著作权许可，允许商业使用、修改和分发，也对收费分发副本不作禁止，但要求履行开源义务。向用户交付编译后的浏览器程序时，通常须提供对应源码、保留许可与版权声明、注明修改及日期，并让整体继续受 GPL 约束；把 GPL 代码与自研前端等合成一个程序，也可能被认定整体须按 GPL 发布。EA 的源码还按 GPL 第7条附加了不授予商标或形象权、分发须保留声明与条款、不得冒称原版、承担合同责任时须赔偿 EA 等条件。闭源或拒供对应源码地商业分发，可能先构成许可违约或侵权；仅把“GitHub 上有 GPL 代码”写进商业计划，并不能履约。[GPLv3](https://www.gnu.org/licenses/gpl-3.0.html)

EA 对中国 C&C 社区 Mod 另有一套《Franchise Modding Guidelines》，页面日期2025年2月27日、标 Revision 2（2025）。它的态度是：只要遵守指南，EA 不反对用 C&C 游戏制作社区 Mod。指南把 Mods 定为必须非商业、免费分发：不能出售、许可或出租收费，不能含任何支持金钱交易的功能，也不能用 Mod 为商品或服务做广告；捐赠只能用于开发成本，只能在 Mod 网站或分发站提出，不能出现在游戏内玩法中，不得给捐赠者特殊访问、关卡、图形标记、能力、单位、地图等游戏内优势，所有玩家须能玩到同一 Mod。只有个人捐赠者可列入致谢，公司、有限责任公司、合伙企业等捐助者不能列入；EA 明确保留随时撤回许可、禁用 Mod 和处罚的权利。[EA Mod 指南](https://www.ea.com/games/command-and-conquer/news/modding-faq)

指南授予的素材许可很窄：EA 美术、音乐、代码等仍归 EA，Mod 作者只取得“可撤回、有限、非独占、非商业”的许可，而且只能作为 Mod 的一部分、与 Mod 相关地使用。指南特别规定 Mod 不得含任何 C&C 游戏音乐文件；须在网站顶部及源码仓库至少一个根级许可文件显著写“EA has not endorsed and does not support this product.”，不得用 EA 美术、标识或商标推广，也不能冒充官方或获关联；纯文字客观说明“适用于某款 C&C 游戏”则被允许。它不是通用素材包，也不允许把原版音乐单独拿出来做回放或换皮工程。

最棘手的是 GPL 与这份指南的文本张力。指南说自己补充而不取代其他 EA 规则，并明确把 GPL 条款纳入；若其他 EA 规则与指南冲突，指南优先。但 GPLv3 对“附加限制”和条件冲突另有规定，要求不得追加限制，并规定无法同时满足许可和其他义务时不得传播相关作品。政策中“非商业”的 Mod 条件能否约束依 GPL 取得代码的人、是否构成进一步限制，本次公开材料没有法院结论，EA 也没有给出解释。稳妥的做法是按 GPL 履行全部源码和声明义务，同时把素材、音乐和商标完全另算；商业发布不要依赖这一冲突给自己兜底，具体项目应由律师审查。

这套区分也是普通读者最该记住的：GPL 只可能许可权利人有权授权的程序代码，不会顺带许可原版美术、音乐、地图、标志或 RA2/YR 未开源引擎。EA 的 Mod 指南是另一项针对社区 Mod 的、可撤回的有限素材许可，不是对所有粉丝网页的概括豁免；独立的网页客户端、总转换重制或第三方商业回放器是否属于它说的 Mod，文本没有定义，收费、广告、付费订阅或含原版音乐更不在其允许范围。发现公开源码是事实，不能直接推出某个粉丝网页或商业产品合法。

## 按行为看风险：相同素材，不同做法风险差别很大

| 事实形态 | 主要涉及什么 | 风险判断 |
|---|---|---|
| 站方自行打包、托管或自动分发含原版美术、音频、地图、界面的整套可玩重制 | 把原版素材数字化存入服务器、网页资源目录并让公众获得，主要是复制、改编与信息网络传播；免费不消除民事风险。 | **高**。如果素材和代码由站方主动提供，开发者通常是直接行为人；广告、订阅或收费还会加强商业性证据。Chrono Divide 是否属此形态尚无定论，现有材料同时存在用户导入与站方给下载链接的描述。 |
| 仅用户自有正版安装，浏览器在本机读取运行，不上传、不随包分发 | 开发者直接提供素材的证据较弱，但用户端内存、缓存仍可能再现作品，开发者测试、演示或帮助用户也可能被评价。 | **中高，非零**。若要求把原版文件上传到网站、由服务器代读、缓存或渲染，就转向前一种高风险；“本地”只在真实数据流确为本机处理时才有意义。 |
| 按 GPLv3 使用 EA 初代开源代码，合法开源交付 | 代码著作权许可可覆盖商业使用，但须满足对应源码、声明、修改标记、整体授权等义务；素材与商标不在 GPL 内。 | **代码许可风险可降低，素材风险仍在**。须逐项履约并为每件美术、音乐、地图另找授权或自创；把 GPL 初代代码与 RA2/YR 素材或未开源代码混用不会扩大许可。 |
| 依 EA Mod 指南发布社区 Mod | 非商业、免费、可撤回，仅作为 Mod 一部分使用 EA 资产，禁止原版音乐、广告和受限捐赠。 | **只能在窄条件内**。独立网页、商业回放器或总转换是否属于 Mod 未明确，不能自行贴“同人 Mod”标签取得豁免；商业化明显超出指南。 |
| 完全原创引擎、美术、音乐、界面与剧情，仅保留即时战略通用玩法 | 著作权保护具体表达，不保护抽象规则与玩法类型；但使用官方名称、图标、仿官方外观或整体照搬规则数值、界面仍可能涉及商标、混淆或不正当竞争。 | **著作权风险较低，整体非零**。不能借用“Red Alert／红色警戒”作产品来源标识，也不能把自己重画但高度相似的角色、建筑和界面当作安全。 |

这张表以中国大陆著作权思路为主，因为读者最可能在中国经营或发布。版权保护的是具体角色、美术、音乐、过场、界面和程序表达，不是“整款游戏版权”一个笼统对象，也不是资源采集、基地建设、兵种克制这些规则本身。重写引擎只能绕开对方程序代码的复制问题，不能使浏览器里原样呈现的原版美术变成原创；引擎、美术、音乐、地图各自可能属于不同权利客体，素材逐件是否具有独创性也应具体判断。

中国的合理使用是《著作权法》第24条的封闭列举，个人学习、研究或欣赏限于私人使用，评论引用须适度，免费表演也有严格条件；把整套素材公开做成可替代原作的完整游戏，难以靠“学习研究”“同人免费”归入例外。民事侵权一般不以营利为前提，广告、收费或订阅主要会强化商业目的和赔偿评价，并不是免费的反而自动免责。若实际绕过有效加密、DRM、许可校验等技术措施，还可能另行触发技术措施规则；本次没有证据证明 Chrono Divide 或 OpenRA 绕过了这些措施，不能把一般逆向分析直接等同技术规避。[中国著作权法](http://www.npc.gov.cn/c2/c30834/202011/t20201119_308796.html)、[计算机软件保护条例](https://www.gov.cn/gongbao/content/2013/content_2339471.htm)

美国和欧盟也没有“免费粉丝游戏安全港”。美国合理使用按17 U.S.C. §107的目的性质、作品性质、使用数量与市场影响综合判断，免费和非营利有利于第一因素，但不是决定一切；完整复刻同目的可玩体验通常不够转化，也容易替代原作或许可市场。欧盟版权指令的复制与向公众提供权保护较宽，引用等例外范围有限并由成员国具体实施，整套可玩游戏难称适当引用。[美国版权法 §107](https://www.law.cornell.edu/uscode/text/17/107)、[欧盟 InfoSoc 指令](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32001L0029)

免费、无广告、个人制作、没有收到 DMCA 或多年没有被起诉，都只是事实或执法迹象，不能生成授权、默示许可或弃权。反过来说，公开项目存在也不等于法院已经判它侵权；EA 没有公开表态不等于默许。本报告不为 Chrono Divide、RA2WEB、OpenRA 或 Rosebud AI 的任一具体行为下终局结论，也不由民事风险推断任何个人已经犯罪。

合同与平台规则是另一层风险，不因著作权判断有争议就消失。即便浏览器游戏没有复制引擎代码，安装或使用原版游戏的许可、发行平台条款及 EA 的 Mod 政策仍可能限制提取、修改、再分发、收费或投放广告；违反这些约定会先产生违约、账号或平台处罚问题，也可能与侵权主张竞合。用户“已经买了正版”通常只说明取得有限使用资格，并不等于可以把安装文件拆成网页素材供公众使用；开发者也不能仅凭用户点击了自担责任声明，就当然摆脱自己在素材整理、托管和推广中的角色。

## 对产品负责人的启示

网页版红警值得当作技术案例看，不能当作“别人已经做过，所以我也能做”的授权先例。它证明浏览器可以承载复杂即时战略交互，也证明版权方不一定马上采取公开行动；对于要融资、收费或长期经营的团队，这两个事实都不足以覆盖上线后的法律与平台风险。真正合规的做法，是把代码来源、素材来源、品牌使用、收费方式和目标地区逐项说清，而不是用“粉丝”“非官方”“免费”概括产品。

如果坚持公开或商业使用原版红警的角色、音乐、画面、地图或界面，应先由律师做权利与素材清单，再向 EA 按具体项目寻求书面许可。请求应落到哪些游戏版本、哪些素材和代码、是否允许网页重制或回放、是否可修改与再授权、收费和广告方式、发行地域、期限及宣传标识；EA 是商业权利方，可能愿意或不愿意谈都不由粉丝惯例保证。没有统一公开的网页重制授权可套，不要把发给开源仓库许可、Mod 投稿或客服的询问当作已经申请商业授权，也不要在公开演示后再补谈。

准备接洽时，团队至少应把三张清单写到可以让外部律师复核。代码清单逐仓库记录作者、来源、许可证与修改，区分 EA 官方 GPL 代码、OpenRA 上游、第三方库和来源自述不清的 fork；素材清单逐项记录角色、建筑、地图、音乐、音效、影片、字体和界面来自自创、第三方授权还是原版文件，尤其排查音乐；商业清单记录产品名、域名、图标、宣传截图、收费、广告、捐赠和赞助是否触及原版标识或 Mod 非商业条件。三张清单交叉后，才能知道究竟该申请版权素材许可、处理软件许可义务，还是只调整品牌和收费方式，单靠一份商业计划书无法代替。

如果只是个人学习研究，较清楚的路线是读 OpenRA、EA 已开源初代代码的许可证和源码，按 GPL 及 EA 附加条款使用，并只处理自己合法取得的原版文件；不要把公开代码理解为原版美术随便用。若要开发商业产品，较稳的是采用有合法许可的代码并逐件解决素材，或者完全原创代码与资产、自有显著名称，仅在客观次要位置说明类型灵感，不用官方 Logo、图标、角色或高度相似的美术与界面。EA 的 GPL 和 Mod 规则只针对 EA 内容，不能搬到微软《帝国时代》或其他权利人的游戏上。

在所有这些项目中，OpenRA 的处理方式比 Chrono Divide 的曝光度更有参考价值。它公开承认引擎代码许可证不覆盖 EA 原版素材，声明 EA 未背书，把源码权利和资产权利分开；同时其素材包是否逐件获权仍有自述与 EA 原始文本的空白，不能把 OpenRA 当作免费再利用所有红警素材的通行证。读者可以把这种区分作为检查表：代码是否真的开源、许可证是否履行、素材是否另有依据、商标是否越界、收费是否违约，分别回答，不能用一项“免费同人”的答案覆盖全部。

对回放类工具，还要特别区分“统计事实”和“游戏表达”。胜负、经济曲线、出兵时间、单位数量等事实性数据，与用原版角色头像、地图、音效和整套界面重播比赛，版权风险并不相同；只输出自行设计的统计图和文字更接近数据复盘，但前提是数据取得方式、游戏协议、平台规则和个人信息处理本身合法。若产品核心卖点就是让用户看到原版美术、听见原版音乐或像官方客户端一样观战，最终还是回到是否取得 EA 或相应权利人的授权，不能换一个“回放工具”的名称就躲开素材问题。

## 证据局限与核心来源

公开取证日为2026年12月19日。本次没有安装、下载或实机运行任何网页游戏、安装包、APK 或 IPA，没有登录项目，没有抓包追踪素材下载，没有做代码同一性、素材逐件来源或 GPL 履行鉴定，也没有联系 EA、项目作者或平台。Chrono Divide 主站对自动化访问返回403，其 FAQ、隐私条款、捐赠页全文与完整更新日志未读到，相关技术事实主要取官方 GitHub 文档，运营事实主要取 PC Gamer、Engadget 与36氪。媒体可能相互引用，36氪与网易为同源稿，不能算四份独立验证；Chrono 的下载托管细节、作者真实姓名与首发日期仍有证据等级限制。

RA2WEB 的官网历史、GitHub 存证 README 与不同日期文章口径冲突，现有证据无法确定确切拆分日、现运营者或“王二火大”的独立研发程度。CDN 资源清单、授权与打包者未公开，赞助是否付费、冠名是否含游戏内权益也未证；本报告只记录页面展示，不推断已获利或违法。三个 fork 仅核读 README、许可、提交与元数据，没有逐文件比对，也没有裁定 GPL 文本与“禁止商用”“权利归 Chrono”之间哪个有效；Tang 的自认不能推广到所有派生仓库。Rosebud 的浏览器适配源码、GPL 义务与演示素材逐项授权均未核得，EA 对 OpenRA、Chrono Divide 等未表态也只是公开检索结果，并非从未有私下沟通的证明。

核心一手来源与报道如下：

1. 项目与媒体：[Chrono Divide 官方 GitHub](https://github.com/Chronodivide)、[mod-sdk README](https://github.com/Chronodivide/mod-sdk)；[PC Gamer](https://www.pcgamer.com/games/rts/im-escaping-to-the-one-place-that-hasnt-been-corrupted-by-capitalism-a-fanmade-browser-version-of-the-best-command-and-conquer/)、[Engadget](https://www.engadget.com/gaming/you-can-now-play-command--conquer-red-alert-2-in-your-browser-213815557.html)、[36氪](https://eu.36kr.com/zh/p/3502012310166400)；[RA2WEB](https://www.ra2web.com/)、[《尤里的复仇》网页指南](https://youlidefuchou.com/web-play-guide)。
2. 开源与第三方实验：[OpenRA About](https://www.openra.net/about/)、[Legal](https://www.openra.net/legal/)、[Download](https://www.openra.net/download/)；[Rosebud AI 工程文章](https://rosebud.ai/engineering/porting-openra-to-the-browser)、[演示页](https://rosebud.ai/play/ra-multiplayer-2)；[Ts-redalert2](https://github.com/huangkaoya/ts-redalert2)、[Tang RA2Web](https://github.com/Tang-GitHub/RA2Web)、[DD ra2-web](https://github.com/DD-Channel/ra2-web)。
3. EA 许可与发行：[2025年2月27日源码公告](https://www.ea.com/games/command-and-conquer/command-and-conquer-remastered/news/steam-workshop-support)；[Franchise Modding Guidelines](https://www.ea.com/games/command-and-conquer/news/modding-faq)；[CnC_Red_Alert](https://github.com/electronicarts/CnC_Red_Alert)、[CnC_Tiberian_Dawn](https://github.com/electronicarts/CnC_Tiberian_Dawn)、[CnC_Remastered_Collection](https://github.com/electronicarts/CnC_Remastered_Collection)、[CNC_TS_and_RA2_Mission_Editor](https://github.com/electronicarts/CNC_TS_and_RA2_Mission_Editor)；[Steam 红警2与尤里](https://store.steampowered.com/app/2229850/)、[Steam 重制版合集](https://store.steampowered.com/app/1213210/)；[GPLv3](https://www.gnu.org/licenses/gpl-3.0.html)。
4. 法律参照：[《著作权法》（2020修正）](http://www.npc.gov.cn/c2/c30834/202011/t20201119_308796.html)、[《计算机软件保护条例》](https://www.gov.cn/gongbao/content/2013/content_2339471.htm)、[美国17 U.S.C. §107](https://www.law.cornell.edu/uscode/text/17/107)、[欧盟 InfoSoc 指令2001/29/EC](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:32001L0029)。
