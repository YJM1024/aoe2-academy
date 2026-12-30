# 网页红警相关项目事实取证

取证日：2026-12-19（Asia/Shanghai）。范围只包括公开网页、公开仓库文档与文件元数据。本次没有运行、下载或安装任何游戏、安装包、APK 或 IPA，没有登录游戏，也没有进行代码来源鉴定。文中的“可玩”“已发布”均指页面、文档或报道所载，不能替代实机验收。本稿只列事实与事实空白，不提供侵权、合法或授权是否成立的法律结论。

证据等级只评价某项事实的来源，不评价其合法性。A 指作者、运营方或项目文档明示；B 指页面、源码文件、提交记录或许可证文件可直接核对；C 指可信媒体或第三方的说法；D 指缺乏直接证据的推测。自述属于 A，但自述内容本身仍可能是单方主张。GitHub 的许可证识别也是平台识别结果，不代表法院对许可效力的判断。

## 结论摘要

网上确实存在可以公开访问的原版《红色警戒2》规则与素材的网页重实现，主线是 **Chrono Divide**。其官方 GitHub 组织的模组开发文档明示客户端运行在原版 `ra2.mix`、`multi.mix`、`language.mix` 等 MIX 归档上。PC Gamer 与 Engadget 在 2025-11-20 均报道它可公开试玩：PC Gamer 记者仅称导入其 Red Alert 2 文件后试玩；Engadget 称必须导入原版文件，并称网站会自动填入 Internet Archive 的链接；36 氪此前称点 download 后会自动下载并解压游戏包。PC Gamer 还称它自 2020-10 的 pre-alpha 起持续更新。它是本次候选中公开运营技术证据最完整、并在 2025 年获英语与中文媒体集中报道的原版红警2网页重实现；OpenRA 的历史和影响更大，但 OpenRA 官方产品针对的是初代 Red Alert、Tiberian Dawn 与 Dune 2000，并非红警2。

**ra2web.com 在取证日不是 Chrono Divide 的简单别名。** 该站现自述曾在 2026-11-03 之前作为海外项目的中文镜像，合作已经中止，现已改用“王二火大”引擎，并自称闭源、拥有完全知识产权。其历史确实是中文镜像，2025 年报道中的“阿晨与 Alexandru Ciucă”不能直接套到 2026 年的同一运营主体、同一代码库上。该站的价格、捐赠、资源导入与授权说法有多处需要分别取证，详见事实卡。

GitHub 上的 `huangkaoya/ts-redalert2`、`DD-Channel/ra2-web`、`Tang-GitHub/RA2Web` 属于同一 fork 网络，不能算三个独立项目。最活跃的上游 `huangkaoya/ts-redalert2` 自述是需自行导入正版游戏资源的开源网页 RTS 引擎；`DD-Channel/ra2-web` 的 README 明说“并非完整可玩的游戏版本”；`Tang-GitHub/RA2Web` 的 README 自述基于 AI 对 Chrono Divide 客户端的反编译，同时标 GPL-3.0，并把全部权利归于 Chrono Divide 所有者。没有证据表明这些仓库是 Chrono Divide 官方客户端或 RA2WEB 当前“王二火大”引擎的公开源码。

OpenRA 是真实的 GPLv3 开放源代码重实现，但浏览器运行证据主要来自 Rosebud AI 自己发布的工程文章与演示页，不能表述为“OpenRA 官方推出网页版”。Rosebud AI 的演示针对的是 **OpenRA 的 Red Alert（初代）**，文章还明示原版 Red Alert 素材不属于开源许可，并把在商业产品域名托管 EA 衍生素材称为法律风险；它把完全开放内容的 OpenHV 称为更适合公开产品的路线。另有 `sp00nznet/redalert2-recomp` 把红警2与尤里的复仇的发行版 Win32 程序静态重编译为原生 C，要求用户自有游戏副本，发布的是 Windows、Linux、macOS 原生安装器；浏览器 WebAssembly 宿主是另一条实验性 fork 路线，尚未见上游公开托管为成熟网页游戏。

## Chrono Divide

| 项目项 | 取证结果 |
|---|---|
| 正式名称与地址 | Chrono Divide，中文媒体译“时空分裂”。项目站为 <https://chronodivide.com/>，游戏入口为 <https://game.chronodivide.com/>，官方 GitHub 组织为 <https://github.com/Chronodivide>。 |
| 作者与团队 | PC Gamer 2025-11-20 称由单人开发者 `usestrict` 维护，Discord 名 `El Presidente`。36 氪同日前的报道称联系到作者 Alexandru Ciucă，并称其为有 15 年经验的罗马尼亚程序员；`DD-Channel/ra2-web` 的 README 也直接写出 Alexandru Ciucă 是原作者。官方组织的提交作者显示为 `use-strict`。真实姓名的独立官方署名页本次未直接读到，故姓名与网名对应关系为 C，维护组织归属为 A/B。 |
| 首发与取证日状态 | PC Gamer 称“it released in pre-alpha in October 2020, and has continually received updates through this year”（C）。官方 `mod-sdk` 提交 Atom 显示从 2023-11-18 的 `v0.53` 一直到 2026-11-22T08:08:55Z 的 `v0.85` 均有版本记录，最新一次作者 `use-strict`（B）。取证日 `game.chronodivide.com` 返回 HTTP 200，标题为“Red Alert 2: Chrono Divide”（B）；主站对自动化请求返回 HTTP 403（站方防护，不是停服证据）。独立媒体报道集中在 2025-10，不能把 2025 年当作上线年。 |
| 如何获得运行 | 浏览器打开游戏入口。PC Gamer 记者只写“After importing my Red Alert 2 files and futzing around with it for a minute”，即导入我的 Red Alert 2 文件后试玩。Engadget 说必须导入原版文件，并称网站自动填入 Internet Archive 的链接；36 氪记者则描述点 download 后自动下载并解压游戏包。三条报道应分别归属，全自动下载细节和素材托管位置未独立复测，见下。 |
| 手机与平台 | Engadget 2025-11-20：Chrome、Edge、Safari 可玩，Firefox 也支持但开发者建议追求性能者避开，“It even works in mobile browsers”。PC Gamer 同日记其有 Android 与 iPhone 跨平台联机、有限 Mod 支持。均为当时的报道，取证日未复测移动端。 |
| 功能 | PC Gamer 记者确认能导入文件、打排位，称当时单人 AI 与战役仍在开发；Engadget 称跨平台多人使用全部原版地图、部分 Mod，战役模式仍在开发。36 氪 2025-10-10 称有单机、联机、天梯、Mod。三篇不矛盾地指向多人/遭遇战可用，但不能据此认定完整战役或今日功能清单。 |
| 代码来源与许可 | 官方组织公开仓库列表取证日显示 `mod-sdk`、`game-api-playground`、`pvpgn-server`，未见游戏客户端引擎源码；`mod-sdk` 的用途是提供新 Mod 或适配现有 RA2 Mod 的文档与资源，不是客户端引擎代码。RA2WEB 官方历史页把 Chronodivide 引擎称为闭源项目；Tang 与 DD 的 README 亦称客户端从未开源。准确表述应为“公开证据显示客户端闭源，官方只公开了模组 SDK、API 示例等周边”，不是声称世界上绝无私有源码。 |
| 素材来源 | **A，作者项目文档明示。** 官方 `mod-sdk` README 说引擎“runs with the original RA2 MIX archives”，浏览器虚拟文件系统根目录列有 `ra2.mix, multi.mix, language.mix - Original RA2 mix archives`，`theme.mix` 的音乐转为 MP3，部分 SHP、BIK 转为 `glsl.png`、`ra2ts_l.webm`。同一文档还说明客户端内置一个 `ra2cd.mix`，主要是 INI 覆盖、修复与部分自定义命令栏图标，不是整套美术替代。 |
| 素材取得路径 | **A 证明需要原版归档；C 说明网页端的获取方式。** 官方文档证明原版 MIX 最终位于浏览器私有存储。PC Gamer 记者只称导入其 Red Alert 2 文件后试玩；Engadget 称必须导入原版文件，并称站方页面自动填入 Internet Archive 链接；36 氪记者称点 download 后自动下载并解压游戏包。没有读到“由 EA 服务器提供素材”的证据，也没有读到 Chrono Divide 将完整原版资源作为自身开源包发布的证据。下载请求到底落到 archive.org 还是项目 CDN、是否有站方缓存或自带压缩包，本次没有抓网络包，不能细分。 |
| 免费、捐赠与付费 | PC Gamer：项目“free to try”，开发者在其网站接受捐赠。Engadget 称打开浏览器即可试，未提收费墙。未在可读的一手页面找到内购、广告联盟或付费订阅价目；主站 403 使完整捐赠条目无法逐项核对，因此只写“公开版本免费，媒体报道接受捐赠”，不把“完全无商业化”写成已证实。此处的免费指公开试玩不收费。 |
| 官方授权、背书或下架 | 在可读的官方 GitHub、EA 官网、公开搜索与媒体报道中，未发现 EA 或 Microsoft 向 Chrono Divide 授权、背书或合作的声明，也未见针对它的可信 DMCA 通知或主管机关下架公告。没有发现不能推断为没有授权，更不能由长期公开运营推出默示许可。 |

关键原文与解释如下。官方 `mod-sdk` README（<https://github.com/Chronodivide/mod-sdk>，原文 <https://raw.githubusercontent.com/Chronodivide/mod-sdk/master/README.md>）写明：“Because it runs with the original RA2 MIX archives, it maintains backwards compatibility, aside from a few breaking changes”。这说明网页版还原大量原版行为靠的是在重写引擎中加载原版素材，而非重新制作全部美术音频。README 同时明确：“**IMPORTANT: Yuri's Revenge mods are NOT compatible.**” 同页只称兼容原版 RA2 v1.006 的 Mod，因此 **Chrono Divide 官方文档支持的是原版红警2，不支持把尤里的复仇算作它的已证实功能**。RA2WEB 近年宣传《尤里的复仇》，发生在它宣称切换引擎与另建站点的时期，不能倒推为 Chrono Divide 原作者加入了 YR。

PC Gamer 原文（<https://www.pcgamer.com/games/rts/im-escaping-to-the-one-place-that-hasnt-been-corrupted-by-capitalism-a-fanmade-browser-version-of-the-best-command-and-conquer/>，页面元数据 `datePublished` 为 2025-11-20T19:15:46Z，作者 Justin Wagner）称项目为 solo developer `usestrict` 维护。文章引项目网站自述：“the project initially started out as an experiment and was meant to prove that it was possible to have a fully working, cross-platform RTS game running in a web browser”，并称已有可玩版本后目标为追平原版功能。它记录的实际体验是：“After importing my Red Alert 2 files and futzing around with it for a minute, it certainly seems like an impressive recreation.” PC Gamer 全文没有说记者下载了红警2文件，没有说明文件从何取得，也没有 Internet Archive 链接或“必须导入”的表述；它只记录导入动作，强制导入及 Internet Archive 链接出自 Engadget，点 download 自动下载解压出自 36 氪，不能归于 PC Gamer。这是 C 级媒体使用记录。

Engadget（<https://www.engadget.com/gaming/you-can-now-play-command--conquer-red-alert-2-in-your-browser-213815557.html>，Will Shanklin，页面标注 Nov. 20, 2025 4:38 pm EST）说：“You'll need to import the original game files to begin. (The website automatically inserts a link to them on the Internet Archive.)” 这是“导入原版文件，站方给 Internet Archive 链接”的直接媒体表述。它没有说明 Internet Archive 上那份拷贝得到了 EA 何种许可，也没有展示实际下载流向。

36 氪（<https://eu.36kr.com/zh/p/3502012310166400>，2025-10-10 07:18，来源“差评”，作者世超）是理解 2025 年舆论的关键 C 级材料：报道称记者联系作者，Alexandru 用 TypeScript 重写红警，红警2原源代码已丢失，因此靠黑盒逆向工程、录屏和逐帧分析推导行为，原版美术素材与 `rules.ini` 直接使用；并称进入网页点 download 会自行下载解压游戏包。技术上“黑盒逆向行为、重写逻辑、沿用原版数据与素材”是媒体转述作者的说法，未见到作者技术长文或源码逐文件核对。网易 2025-10-17 的《没有源代码，有人竟然用5年重写〈红警2〉？》（<https://www.163.com/dy/article/KC2CCU4M051181GK.html>）标明来源“差评X.PIN”并保留同一作者与内容，属于同稿转载，不能算第二份独立证明。网易还称 GitHub 名为 `redalert2` 的仓库“反编译了 Chrono Divide 的代码并开源”，链接指向 huangkaoya 的仓库；这一指称与下文的仓库现行 README 冲突，单独列为未证实。

关于逆向的直接证据边界：官方文档可证客户端读取并转换原版 MIX、SHP、BIK 等文件；媒体可证作者自述对游戏行为做了黑盒逆向并重写 TypeScript。**没有直接证据证明 Chrono Divide 官方抄用了泄露原版源码、反编译了原版可执行程序、绕过 DRM，或使用 EA 服务器抓取素材。** “Chrono Divide 客户端被反编译”是 Tang 仓库对自己代码来源的自述，不能反过来当成 Chrono Divide 作者实施了反编译的证据。原版 RA2 源代码是否曾丢失、当年是否考虑开源，本次只看到媒体说法，未作为已证事实使用。

取证限制：直接请求 `https://chronodivide.com/` 返回 HTTP 403，正文为 Imunify360 的 bot-protection 提示；Wayback CDX 接口能列出多个快照，但回放接口返回 HTTP 429，本稿没有引用未读到的快照正文。主站 FAQ、捐赠页全文、隐私条款及完整更新日志因此未直接取证；官方技术事实以可读的官方 GitHub 组织、`mod-sdk` README、提交 Atom 与游戏入口标题为主，运营事实辅以 PC Gamer、Engadget、36 氪。

## RA2WEB（红色井界）与“王二火大”

| 项目项 | 取证结果 |
|---|---|
| 正式名称与地址 | RA2WEB，中文品牌“红色井界™”，取证日首页同时以“王二火大”宣传新引擎、排位赛等。主站 <https://www.ra2web.com/>，中文游戏入口 <https://game.ra2web.com/>，英文版 <https://www.ra2web.com/?lang=en>；官方组织 <https://github.com/ra2web>；站群另链“王二火大” <https://www.wangerhuoda.com/> 与“尤里的复仇”入口 <https://youlidefuchou.com/>。 |
| 运营者与作者 | 官方法律声明称 RA2WEB® 是 RA2WEB LTD 注册商标，`© 2026 RA2WEB`。2025-10-10 36 氪称中文镜像站由北京前端程序员阿晨制作，自述此前逆向 JS、增加移动快捷面板，Alexandru 后为其提供 API 并致谢（C）。这只证明媒体在 2025 年如此报道；取证日官网不列自然人作者，亦无证据表明阿晨与 Alexandru 是同一人、同一公司或现仍共同运营。 |
| 首发与当前阶段 | 官方《红色井界（RA2WEB）发展历程》（<https://www.ra2web.com/news/dslkgje/>，页面标发布并最后更新 2026-06-20）自述：2023-08 完成“网页红警-联机对战平台”软件著作权登记；2023-09 面向中文玩家推出；2023-10 月独立访客 300 万；2024-02 发布可自由分发的本地部署版；2024-03 商标在英国注册；2025-10 推完全自研重编译测试服“王二火大”。这些是单方历史陈述，登记号、证书、商标注册号、流量原始数据本次均未核验。取证日主站 HTTP 200，`game.ra2web.com` HTTP 200，加载页显示“王二火大-联机对战平台”“加载版本 0.87.3-racc5a19”（B）。 |
| 与 Chrono Divide 的关系 | 当前主页明说：“在2026年11月3日之前，曾经是某个海外项目的中文镜像站点……目前合作被中止。”同一页称已转用《王二火大》引擎。这是 2025 年镜像身份与 2026 年拆分的第一方说明（A）。不过官方 2026-06-20 的新闻仍称“游戏核心基于Chronodivide引擎”“双方目前为对等合作关系，共享流量”，另一篇同日词条仍把引擎写作 Chronodivide；官方组织仓库 `ra2web/ra2web.github.io` 的 README 更称“has not been the Chinese mirror of Chronodivide since at least October 2025”。三处日期与关系口径不一致，**可确定的是现在并非同一官方站点；确切的拆分日、是否同一作者、合作或授权条款不能只靠站方文案确定**。 |
| 如何获得运行 | 主站按钮指向浏览器游戏入口，并另列 B 站“必定能打开版”；取证日游戏入口只返回加载器，未登录、未实际开局。关联的《尤里的复仇》站首页称“单机免登录，联机需登录”，指南称浏览器入口可进单机遭遇战与联机大厅；“王二火大”站称网页端可在电脑、手机、平板浏览器直接进入，并称当前“不删档测试中”。这些是运营方功能自述（A），独立可玩性未实测。 |
| 手机支持 | 官方主页称支持 PC、Mac、iPhone、Android，移动端自动切换触控、按钮、虚拟摇杆；官方历史词条还列 iPad、Android 平板及部分国产系统。属运营方明示（A），本次未实机复测机型或性能。 |
| 代码来源与许可 | 当前主页称“首个完全基于网页技术开发的……游戏引擎，具有完全知识产权的闭源项目”，并称已转为《王二火大》引擎。官方组织 `ra2web/ra2web.github.io` 的 LICENSE（原文 <https://raw.githubusercontent.com/ra2web/ra2web.github.io/main/LICENSE>）声明“版权所有 © RA2WEB。保留一切权利”“仅用于存证和资源下载”“不授予任何开源许可”（A/B）。该组织也确实公开了周边项目，如 `ra2web-custom-ai`（GPLv3）、`ra2web-proxy`（Apache-2.0）、API、SDK、Agent 工具等；这些不能证明当前完整客户端引擎已开源。 |
| 早期技术实现的自认 | `ra2web/ra2web-proxy` README（<https://raw.githubusercontent.com/ra2web/ra2web-proxy/main/README.md>）称其为“边缘合规安全网关”，“用于转发官方的 Chronodivide 客户端，并动态注入代码和内容，以满足区域合规要求”。这是官方组织早期仓库对自己代理、改写行为的直接描述（A/B）。它证明存在转发与注入实现；是否取得 Chronodivide 权利人许可、注入内容是否受许可，公开材料未给出。 |
| 素材来源与渠道 | **A，但口径有张力且对象分层。** 主站页脚称：“本页面宣传和游戏中出现的《Red Alert2》相关美术素材为玩家自行下载导入，与 RA2WEB LTD 无关。”历史词条则称游戏自带“独立原创内容，可直接游玩”，玩家可另行导入《红色警戒》正版美术素材改变视觉风格；又提到阵营、单位等可加载“共和国之辉”等 Mod。被主站列为《尤里的复仇》入口的 `youlidefuchou.com/web-play-guide` 明说首次启动可选“使用 CDN 资源”按需下载，或导入自己合法取得的原版文件夹/压缩包，战役还可能提示安装独立战役资源（<https://youlidefuchou.com/web-play-guide>，页面引用的截图目录标 `guide-20261209`）。因此历史镜像期依赖 Chronodivide 原版 MIX 要求；现时站方一面主张自有原创内容，一面由其关联站提供 CDN 资源选项。**CDN 里具体打包了哪些原版美术、音频、地图、影片，是否全部来自玩家导入，来源与授权文件均未公开；页脚免责声明不能代替这些事实。** 未发现资源由 EA 服务器分发的证据。 |
| 免费、捐赠、赞助与广告 | 当前主页称“目前不存在任何商业化行为，站点运营费用全部由运营方承担”，并称原有直通前合作方的捐赠渠道已移除，暂不展示任何捐赠渠道；同时又展示“金牌赞助商”链接 `pzds.com/?pzfrom=RWKTDJ`（带来源追踪参数）、个人赞助及“捐赠 200 元以上的，可以自由决定挂名内容”。官方 2026-06-20 词条称其为“免费闭源网页即时战略游戏”。关联的“王二火大”站另列 TRX、DOGE、BTC、ETH、BCH 地址，称赞助用于服务器与持续开发、自愿且“与游戏内权益无关”。可证的事实是公开游玩未标价且有捐赠/赞助展示；赞助是否构成广告收入、金牌赞助是否付费及金额，未见合同或价目，不能写成已证实付费广告或纯无收入。 |
| 官方授权、背书或下架 | 官方 2026-06-20 历史词条自称与美国艺电、腾讯“无任何股权、合作或授权关系”。这是运营方声明，不是 EA 的确认函。未发现 EA 或 Microsoft 向 RA2WEB／王二火大授权、合作、背书或投资的可信一手证据，也未发现 EA 对它的可信 DMCA 通知或下架公告。早期转发官方 Chronodivide 客户端是否经授权、现在使用“王二火大”引擎是否含 Chronodivide 或第三方开源代码，均无公开授权链可核。 |

2025 年报道与 2026 年现状必须分栏阅读。36 氪 2025-10-10 记“北京一个前端程序员阿晨，做了一个中文镜像网站 ra2web”，称其做汉化、付费 CDN 加速、用两周逆向 JS 给移动端加强制攻击与编队等面板；并称 Alexandru 知道后为中文站开发 API、将其写进致谢。这段与 Chrono Divide 官方 SDK 及当时媒体报道互相吻合为“中文镜像”性质（C），但运营者真实身份、付费 CDN 是否全由个人承担、逆向的具体范围及后来是否得到授权，未独立核到。该报道同时说“目前 GitHub 上有个叫 redalert2 的仓库，里面反编译了 Chrono Divide 的代码并开源”，此时 link 指向 huangkaoya 的旧路径；现行 `huangkaoya/ts-redalert2` README 与提交历史并不这样表述，不能把报道当作已完成代码同一性鉴定。

2026 年官方历史页《什么是红色井界》（<https://www.ra2web.com/news/EQWR9DLA/>，2026-06-20）仍把引擎列为 Chronodivide，称“免费闭源网页即时战略游戏”、开发商 RA2WEB LTD、“发行日期：持续开发中”，并说当时主要支持单机自定义对战与多人联机，“尚未开放剧情模式”。主页取证日却宣传战役、高级 AI、赛车、王二火大新引擎。两页都是官方材料，可能反映不同时点的更新；在未取得带时间的公告原文或版本记录前，只能确认口径变化，不把单页宣传当作全部已上线功能。亦未把其自述的软件著作权登记、英国商标当成权属或授权已获司法确认的证据。

## huangkaoya/ts-redalert2

| 项目项 | 取证结果 |
|---|---|
| 正式名称与地址 | `huangkaoya/ts-redalert2`，原名或旧路径 `huangkaoya/redalert2` 会重定向到该仓库。<https://github.com/huangkaoya/ts-redalert2>，README 原文 <https://raw.githubusercontent.com/huangkaoya/ts-redalert2/main/README.md>。 |
| 作者、创建与状态 | GitHub 页面元数据：非 fork，创建于 2025-05-25T08:45:35Z，公开、未归档；取证日页面显示约 1,071 stars、276 forks。提交 Atom 最新为 2026-12-16T14:04:13Z，之前有 2026-11-29 澄清 README 的项目独立性与许可、2026-11-05 恢复 GPLv3 许可证并把归属改为红色井界／RA2WEB 等提交（B）。这是三仓中持续维护、贡献者较多的上游。 |
| 定位与可玩证据 | README 称“用 TypeScript 和 Three.js 开发的开源网页版即时战略引擎”，支持遭遇战、录像回放、弹幕互动对战，尤里的复仇兼容性“仍在开发”“尚未验证完整的尤复战役、阵营或第三方 MOD 兼容性”。快速开始是本地克隆、装 Bun/Node、`bun run dev`，用桌面 Chrome/Edge 打开本地 HTTPS 地址，再按提示导入拥有合法副本的《红色警戒2》文件夹；找 `ra2.mix`、`language.mix`、`multi.mix`，`theme.mix` 可选。仅测试渲染可不导入资源。README 称进入遭遇战可选地图、阵营、电脑对手；这是作者对本地部署后可玩的自述（A），本次未运行，不能确认完整战役、平衡性或广泛线上可玩。 |
| 发布渠道 | GitHub 页面 `releases` 元数据为 0、`tags` 为 0，releases Atom 无发布条目；README 未给出由作者运营的公网直接游玩地址，只有本地开发、构建预览和从源码运行说明（B）。第三方若自行 fork 部署，不等于官方发布。 |
| 代码来源与许可 | 现 README 的“项目来源与声明”称：“基于《红色井界》RA2WEB www.ra2web.com 的分析而开发……本项目与运行在 www.ra2web.com 站点上的版本无关”。又声明原则上不涉及对官方发行版红警2的逆向、反编译或代码抄袭，拒绝 AI 逆向转录官方红警2生成的代码合入；VXL 渲染借鉴 OpenRA，MIX 加解密使用 XCC 的 `mix_decode.cpp`（GPL-3.0 或更高），据此采用 GPL-3.0。GitHub 平台识别其许可证为 GPL-3.0（B）。README 同时写“可以自由使用、修改和分发，但禁止商用”及“仅用于学习研究”，与 GPL 的商用许可文字并存，是否构成额外限制须另行判断。 |
| 归属变化线索 | 2026-11-05 的提交 `0c40190433b1fe8a69f7a7fb45de8b03431bce96` 标题为“Restore the GPLv3 license and attribute the project to 红色井界 / RA2WEB.”，说明称许可证文件曾被缩成占位符，README 曾把归属写作 Chronodivide 而非红色井界／RA2WEB；同日 `8a5c6aec710c051826c83b45c906aad9fdb23852` 称 MIX 解码来自 XCC GPL-3.0-or-later，所以项目留在 GPL-3.0。以上是仓库作者提交记录所载（B），显示归属、许可文本曾变动；不能据此判定代码最初由谁独立创作。 |
| 素材与收费 | 游玩时用户自行导入正版红警2游戏资源，仓库仅维护引擎；未见其向玩家分发原版完整素材的证据。代码自述开源、无付费入口；未见捐赠或广告，仅有“禁止商用／学习研究”文字。README 致谢列 Chronodivide、《红色井界》RA2WEB、OpenRA/XCC 等，不能等同于获它们全部背书或完成许可审计。 |

36 氪 2025-10-10 的报道把 `redalert2` 仓库作为“反编译了 Chrono Divide 代码并开源”的例子，但取证日该旧路径重定向到 `ts-redalert2`，其现行 README 明说基于 RA2WEB 分析、与 RA2WEB 运行版本无关，并否认对官方红警2的逆向。2026-11-05 的提交又确实显示项目曾把归属写作 Chronodivide、后改为 RA2WEB。合理解读只能是：**项目承认受过 Chronodivide／RA2WEB 影响，且归属文字曾改；媒体所说“整体反编译自 Chrono Divide”未被当前作者确认，具体复制了哪些表达、哪些是独立实现，公开材料无法裁决。** 应把它列为有实际代码、活跃维护、需自备资源的开源式重实现，不能因有仓库就称官方或当然合法，也不能无视代码与提交记录把它当作空壳。

## DD-Channel/ra2-web

| 项目项 | 取证结果 |
|---|---|
| 正式名称与地址 | `DD-Channel/ra2-web`，README 内标题“RA2Web React”。<https://github.com/DD-Channel/ra2-web>，原文 <https://raw.githubusercontent.com/DD-Channel/ra2-web/main/README.md>。 |
| 作者与仓库状态 | GitHub 元数据：组织所有、为 fork，父仓库直接是 `huangkaoya/ts-redalert2`；创建于 2025-09-06T09:13:51Z，最新提交 Atom 为 2025-09-13T23:20:23Z，作者 `huangkaoya`；releases 0、tags 0（B）。不能把它当作独立原创或持续活跃到 2026 年的主线。 |
| 自述开发阶段 | README 明写：“**注意：这是一个开发中的项目，并非完整可玩的游戏版本。**”游戏逻辑、UI、网络对战仍在开发，网络部分描述为“计划中（基础框架已搭建）”。从时间、fork 关系和 README 看，它是上游早先快照形成的开发分支，不能以 Tang 仓库或媒体对其它仓库的功能描述替代它自己的状态说明（A/B，分支定性含时间线推断）。 |
| 定位、运行与素材 | README 称基于《时空分裂》客户端的中文版 RA2WEB 分析而开发，意欲用较新 React、Three.js 重构；称支持或计划支持 MIX、SHP、VXL、INI、音频包等格式，要求现代浏览器及本地文件访问权限，给出 `npm run dev` 的本地启动方式，要求玩家确保有合法红警2副本，仅用于学习研究。未见由该 fork 运营的公网游玩入口；不把上游可导入原版资源的说明直接等同于此 fork 已完整可玩。 |
| 代码与素材许可的自相矛盾 | README 开头声明项目所有权利包括收益权归 Chronodivide 所有者，并直接点名原作者 Alexandru Ciucă；声称 Chronodivide 从未以任何方式开源客户端，警告植入广告、弹幕红警收礼、封装收费、以作者身份骗取赞助或充电等均属侵权。末段却又写“本项目基于 GNU GPL v3.0 许可证开源”，GitHub 页面也识别为 GPL-3.0（A/B）。一边把全部权利归他人并限制商业，一边自带 GPL 授权文本，是文本内部冲突，不是本次可裁的许可结论。 |
| 免费／付费与官方关系 | README 无捐赠、付费或广告入口，自述学习研究、不用于商业；没有 EA／Microsoft 授权或背书证据，也没有其为 Chrono 官方或 RA2WEB 现今引擎的证据。 |

## Tang-GitHub/RA2Web

| 项目项 | 取证结果 |
|---|---|
| 正式名称与地址 | `Tang-GitHub/RA2Web`，README 内标题“RA2Web React”。<https://github.com/Tang-GitHub/RA2Web>，原文 <https://raw.githubusercontent.com/Tang-GitHub/RA2Web/main/README.md>。 |
| 作者与仓库状态 | GitHub 元数据：公开 fork，父仓库为 `OpenRA2/RA2Web`，后者本身是 `huangkaoya/ts-redalert2` 的 fork；Tang 仓创建于 2025-11-04T08:08:50Z。提交 Atom 最新条目停在 2025-08-07T15:21:17Z，作者 `huangkaoya`，系继承的上游历史；releases 0、tags 0（B）。仓库所有者显示 Tang-GitHub，但可见提交均指向上游作者，不能据此认定 Tang 独立开发了客户端。 |
| 自述代码来源 | README 开头：“免责声明：这是基于 AI 对《时空分裂（chronodivide）》客户端的反编译（game.chronodivide.com），并意图基于最新的react和three版本进行重构。但所有权利归《时空分裂（chronodivide）》的所有者所有。”还称未经所有者许可严禁任何商业行为，并称所有者从未以任何方式开源游戏客户端代码，“即便存在诸如mod-sdk之类的周边开源内容”。这是仓库对自身来源最直接的自认（A），可支持“该 fork 自称 AI 反编译 Chrono 客户端”这一事实；反编译的完整性、由谁实际执行、是否有授权均未知。 |
| 功能宣传与证据落差 | README 称是“红色警戒2的源代码”，支持单人、多人、地图编辑器、Mod、回放，列线上游玩链接 `https://game.ra2web.com`，并要求首次运行导入红警2安装目录或文件。可是无 release、无独立实测；链接站点在 2026-12-19 是自称已换用《王二火大》引擎的 RA2WEB 入口，README 未证明该 fork 就是现网构建。故“支持多人/回放等”仅属 README 自述（A），不能据此判定现时可玩或当前官网使用它。 |
| 素材与许可冲突 | README 明示首次需导入红色警戒2游戏文件，代码仓库自身不等于素材授权或素材包。末段称“本项目基于 GNU General Public License v3.0（GPL-3.0）许可证开源”，有 GPL 全文，GitHub 元数据显示 SPDX `GPL-3.0`（B）；开头却称全部权利归 Chrono Divide 所有者，只有其许可才可非商业利用。GPL 标签与第三方权利的声明同时存在，记录冲突即可，不能挑一句当作最终许可。 |
| 收费与官方关系 | README 未提供捐赠、广告或付费入口，商业使用受限；未发现 EA／Microsoft 授权、背书、合作或 DMCA 的可信证据。它是上游派生 fork，不是 Chrono Divide 官方组织仓库，也没有当前 RA2WEB 官方承诺其为“王二火大”源码的证据。 |

`huangkaoya/ts-redalert2` 的 GPL 文本、`DD-Channel/ra2-web` 的“所有权利归 Chrono 所有者”及 `Tang-GitHub/RA2Web` 的“AI 反编译＋GPL-3.0”三者不能互相替代。尤其不能把 Tang README 的自认推广为 huangkaoya 上游全部代码的来源；后者 2026-11 的 README 与提交明确改为基于 RA2WEB 分析、否认对官方发行版逆向。谁最早从哪种客户端、经过何种授权取得并改写哪些内容，是本次没有鉴定清楚的事实。

## OpenRA

| 项目项 | 取证结果 |
|---|---|
| 正式名称、网址、团队 | OpenRA，<https://www.openra.net/>，官方仓库 <https://github.com/OpenRA/OpenRA>；网站页脚标“©2007-2026 The OpenRA Developers”。官方 About 称其为开放源代码项目，重制并现代化初代 Red Alert、Command & Conquer（Tiberian Dawn）、Dune 2000，目标不是红警2。 |
| 发布与取证日状态 | Download 页取证日显示最新稳定版 `release-20250330`、最新测试版 `playtest-20261026`，官方首页 2026-10-25 公告测试版，平台为 Windows、macOS、Linux 原生。首次公开发布的确切日期未在本次所读页面找到，不把首个版权年当作首发日。GitHub README 与官网均称三个随发行提供的官方 Mod；没有列出浏览器／WebAssembly 为官方下载或支持平台。 |
| 运行、手机与浏览器 | 官方渠道是桌面原生安装包；系统手机不是官方发布平台。浏览器运行并非官方 OpenRA 下载入口提供。下文 Rosebud AI 的演示是被其文章称为基于 OpenRA 代码的第三方浏览器实验，不可写成 OpenRA 官方网页红警。 |
| 代码与许可 | 官网 Legal：“OpenRA is free software, licenced under the GPL3 license.” GitHub README 写 GPLv3 或任何较后版本，仓库 `COPYING` 是 GNU GPL v3 全文；本次 `LICENSE` 路径 404，许可证实际文件名为 `COPYING`（B）。GPL 只覆盖引擎／项目代码，不把 EA 原版素材纳入。 |
| 素材来源与获得 | About 页：“OpenRA is 100% free… When you run a mod for the first time the game can automatically download the original game assets, or you can use the original game disks.” Download 与 Legal 更精确：引擎 GPLv3 免费，Mod 需要原版游戏文件，使用时受 EA 的 C&C Modding Guidelines 许可约束，文件不被 OpenRA 许可证覆盖；首次运行会提示下载或从原盘复制。Legal 称其提供的是“asset packages based on the freeware releases of these games as a convenience”，并认为这符合 EA 指南的精神；OpenRA 官方页面同时载明 EA 未背书也不支持该产品。故初代 Red Alert／Tiberian Dawn 的素材有 EA 免费软件发行作为来源依据，EA 另以有条件的社区 Mod 许可处理资产使用；源码 GPL 与素材许可明确分开。Dune 2000 或其它具体 Mod 的支持条件不能一概等同于免费软件，提示下载／复制本身也不证明每种素材的授权已经终局确定（OpenRA 陈述为 A，最终许可范围为待判断事实）。 |
| 收费与捐赠 | About 写“100% free”，代码 GPL，官方未把游玩设为付费；README 只请人赞助镜像服务器带宽。未读取到游戏内广告或付费墙，亦未把其等同于无任何运营捐款。 |
| EA 授权、背书或下架 | EA 官方规则与 OpenRA 官方页均明示非 EA 官方：OpenRA About、Download 与 README 多有“EA has not endorsed and does not support this product.”。OpenRA Legal 自述依赖 EA Modding Guidelines 及免费发行版，不等于 EA 逐项目审批或背书；未见 EA 对 OpenRA 的 DMCA 通知或下架，也未见 Microsoft 的角色。 |

EA 的现行规则是核对素材许可时的一手材料。EA《Franchise Modding Guidelines》（<https://www.ea.com/games/command-and-conquer/news/modding-faq>，页面日期 2025-02-27，标 Revision 2 (2025)）称：“EA does not object to your use of the C&C video games in your community Mods, provided you comply with the following guidelines.” 规则要求非商业、免费分发；不得出售、许可收费、设置付费交易功能，不得借 Mod 广告；捐赠只可为开发成本，只能出现在网站或分发站，不能出现在游戏玩法内，不得给捐赠者游戏内优势或私人访问，企业捐赠者不得列入致谢。EA 还保留随时撤回许可、禁用 Mod 的权利。关于素材它写 C&C 美术、音乐等仍归 EA，授予 Mod 创作者“revocable, limited, non-exclusive, non-commercial license to use the C&C Assets solely in connection with, and as a part of, the Mod”，并明确“Your Mod must not include any music files from any C&C games.”。这些是 EA 的正式政策和其自我保留的权利，是否逐条适用于 Chrono Divide、RA2WEB、Rosebud 的形态是法律判断，公开材料没有 EA 对这三个项目的个别适用意见。

EA 同时公布了部分代码开源与商业发行事实。EA 2025-02-27《C&C Steam Workshop Support & Source Code》（<https://www.ea.com/games/command-and-conquer/command-and-conquer-remastered/news/steam-workshop-support>）宣布在 GPL 下公开恢复后的 Command & Conquer（Tiberian Dawn）、C&C Red Alert、Renegade、Generals／Zero Hour 源代码，列表不含 Red Alert 2。EA Steam 官方发行页（<https://store.steampowered.com/app/2229850/>）显示《Command & Conquer Red Alert™ 2 and Yuri’s Revenge™》由 Electronic Arts 发行，页面首发日 Mar 7, 2024，状态为商业销售／EA Play；《Command & Conquer™ Remastered Collection》（<https://store.steampowered.com/app/1213210/>）首发 Jun 5, 2020，内容是初代 C&C 与 Red Alert 的重制及三个资料片，**不包含红警2或尤里的复仇**。因此红警2／尤里的复仇不能套用初代 RA／TD 的免费软件与 GPL 源码说明。商品名称与链接目标还须分开核对：`chronodivide.cn` 正文把推荐商品写作《重制版合集》，但其按钮实际指向 app 2229850，Steam 按该 app ID 返回的是红警2与尤里的商品；真正的《Remastered Collection》是 app 1213210，见下文勘误。

## Rosebud AI 的 OpenRA 浏览器移植

| 项目项 | 取证结果 |
|---|---|
| 正式名称、URL、作者、日期 | Rosebud AI 工程文章，URL <https://rosebud.ai/engineering/porting-openra-to-the-browser>。取证日页面 JSON-LD 的 author 为 Organization “Rosebud AI”，正文无个人署名；工程索引 <https://rosebud.ai/engineering> 标日期 **Apr 15, 2026**。地址 slug、HTML title 与搜索索引仍用“Porting OpenRA to the Browser: A 25-Year-Old RTS in WebAssembly”，渲染正文 H1 现为“Red Alert in a tab: Escaping two decades of desktop assumptions”，索引题名为“What Breaks When You Put a 25-Year-Old RTS in a Browser Tab”。题名变化不影响 URL、日期与内容。 |
| 项目性质与官方关系 | 文章第一人称“**We ported OpenRA**”，说把它移植到浏览器，托管与发布在 Rosebud AI 域名，演示页开发者显示 JoyfulPolenta。官方 OpenRA 首页、About、Download、Games、GitHub README 与新闻检索未看到此移植的公告、下载链接或合作背书。因此可证实的是 Rosebud AI 自己发布的第三方工程与演示；将文中的“The real OpenRA engine is now officially doing exactly that via WebAssembly”理解为 OpenRA Developers 官方发布，证据不足，也可能是强调“真实原版 C#/.NET 引擎本体”而非另写仿制。官方身份未证实，不写成已由 OpenRA 官方认证。 |
| 是否公开发布 demo、可否玩 | 文章“Play Here”指向 <https://rosebud.ai/play/ra-multiplayer-2>。取证日页面 HTTP 200，标题为“Play ra-multiplayer - Free Online Game”，站点 Rosebud，页面显示加载游戏，开发者 JoyfulPolenta、约 1.4K plays、平台 Browser (desktop, keyboard and mouse)。页面描述称有基地建设、单位控制、遭遇战、任务、存档、静态导出；同时页面注明这是基于官方 OpenRA 项目与 Red Alert Mod 构建的版本，不等于官方发行。**公开托管与介绍存在是 B；当前实际可玩、稳定性和素材完整性没有由本次运行验证。** 文章自述遭遇战和脚本化战役可用、存档持久；仍存在多人迷雾在 WebGL 合成时偶发显示已隐藏地形的渲染 bug，作者称游戏状态正确但画面错误（A，技术自述）。 |
| 技术证据与范围 | 文章称同一 OpenRA C#/.NET 引擎编为 WebAssembly，静态文件即可启动；替换原生 Lua 绑定为纯托管 MoonSharp、保留协议并用 WebRTC 数据通道替换 TCP、仅用信令服务器发现房间。它针对的是 **OpenRA 的 Red Alert（初代）**，不是红警2，也没有证据是 YR。文章还说同引擎的 OpenHV（完全开放内容的独立项目）也能在浏览器跑 boot、shellmap、skirmish 与 static export。这里仅记作者报告，未复现。 |
| 素材来源与法律姿态 | 文章“A note on the assets”明说：“OpenRA's engine is open source, but Red Alert's original content and assets are not. Hosting EA-derived assets on a commercial product domain is a legal minefield.”并称对面向公众托管的路线，完全开放内容的 OpenHV 是更安全基础。这足以证明作者明知该公开 RA 演示使用 EA 衍生素材、且自认在商业产品域名公开托管存在法律风险（A）。它没有列出逐个素材的授权文件，也没有说已获得 EA 许可；相反其表述预设需要另行解决素材权属。不能据此认定文章承认违法，法律风险是作者自己的判断。 |
| 代码许可、收费与官方授权 | 上游 OpenRA 引擎是 GPLv3；文章中未见浏览器适配代码的公开仓库、源码提供方式或单独许可说明，Rosebud 的演示页也没有。底层 GPL 与网页移植是否履行源码提供义务，需要移植代码由谁持有、是否分发改动后的二进制、是否提供对应源码等事实，本次均缺。演示页标“Free Online Game”，未见对试玩收费或捐赠要求；Rosebud 作为 AI 游戏平台自身有商业服务，不据此说此演示收费。未发现 EA／Microsoft 对该移植的授权、背书或合作公告，也未发现可信的下架或 DMCA 通知。 |

这篇文章能成立的结论是：**Rosebud AI 在 2026-04-15 公开报告并托管了一个由 OpenRA 引擎编译成 WebAssembly 的初代 Red Alert 浏览器演示，技术上公开材料远多于一句“可在浏览器跑”；现有材料不足以把它视为 OpenRA 官方网页红警，它也不是原版红警2。** 文章承认的 EA 衍生素材、未解决的多人迷雾渲染问题，以及未找到的浏览器适配源码与许可文件，都表明它仍是第三方技术演示；若要用于商业部署，还缺素材许可、适配代码许可与源码提供等事实。

## 补充：sp00nznet/redalert2-recomp 与浏览器宿主

`sp00nznet/redalert2-recomp`（<https://github.com/sp00nznet/redalert2-recomp>，创建于 2026-10-04T03:11:52Z，非 fork，取证日约 282 stars、47 forks，MIT）主线是**原生静态重编译**，不是网页项目。README 称从红警2发行版 `game.exe` 1.006 与尤里复仇 `gamemd.exe` 1.001 的 Win32 二进制静态重编译为原生 C；这与 OpenRA“另写引擎、重实现规则”不同，它运行 Westwood 自己的代码经转换后的 C。需要玩家自有《Command & Conquer: Red Alert 2 and Yuri’s Revenge》Steam 或 EA App 安装副本；README 明说“Nothing from the game is in this repository or downloaded for you; everything is built on your machine from your copy.”（A）。Release Atom 显示 2026-10-19 起有 alpha，最新 **v0.1.4 时间为 2026-11-21T21:25:05Z**，提供 Windows、Linux、macOS 原生安装器，并归功于多位社区贡献者；作者称 RA2、YR 两边均能从开场、菜单、遭遇战打到战役与结算，并有脚本化试玩检查，但本次未下载运行，可玩程度为作者自述（A）。实际采用规模只有 star/fork 等间接指标，无独立用户量调查。

其代码许可与素材、生成物边界很明确。README 与 LICENSE 标 MIT，仅覆盖该仓库自己的 host、脚本、工具、分析摘要等；`NOTICE.md`（<https://raw.githubusercontent.com/sp00nznet/redalert2-recomp/main/NOTICE.md>）称游戏可执行文件、数据、影片、音乐与美术不在仓库并被 `.gitignore` 排除，用户必须自有副本；并称从二进制 lift 的生成代码是原二进制的衍生作品，适用原权利人的许可，MIT 只到项目自己的工作。由此可证素材来源是用户所持发行版，站方不分发游戏文件；不能由 MIT 推出原版代码或素材被 MIT 授权。未发现它与 EA／Microsoft 有授权合作或对其下架的通知。

浏览器另一路线见 `zdiemer/redalert2-recomp`（<https://github.com/zdiemer/redalert2-recomp>，为 sp00nznet 仓的 fork，创建于 2026-10-10T05:44:58Z，无 releases）。其 `docs/wasm.md`（<https://raw.githubusercontent.com/zdiemer/redalert2-recomp/main/docs/wasm.md>）标题“WebAssembly port”，开头“Work in progress”。文档说明用 Emscripten 等从本机自有安装构建，生成本地网页，由 `tools/wasm/serve.py` 在 `127.0.0.1` 本地服务，零售文件、lifted sources 与 WASM 输出都不提交或上传。文档记录 2026-10-10 Chrome 154 上 RA2 遭遇战与盟军战役在浏览器输入、画面、音频等方面的测试数据，也记录 YR 的浏览器遭遇战、开场影片与盟军战役检查；同时列“Browser bring-up is in progress”，多人、Mod 重启、持久存档等尚待浏览器验证（A/B 文档与时间，未复现）。该 fork 的 README 把 WebAssembly 称为“experimental… in progress”；**这是有公开技术文档和本地构建实验的路线，尚不是成熟、广泛可玩的公网网页红警服务。** sp00nznet 上游 main README 取证日仍只列原生安装器，没有 WebAssembly 下载入口。

关于 `hauxir`：其 GitHub 公开仓库列表可见 `hauxir/redalert2-recomp` 与 `hauxir/pcrecomp`，均为上游 fork，所读 README 未提 WebAssembly 浏览器宿主。另一方面，官方 `sp00nznet/redalert2-recomp` 的 Release v0.1.4 明确归功 `@hauxir` 的 PR #35，即 macOS 可双击 `.app`；较早版本也归功其修复。故本次证据把 hauxir 定位为原生重编译的社区贡献者，未确认其是单独的广泛可用浏览器红警宿主作者。hauxir 的 star 数等不代表其 fork 是官方版本。

`youlidefuchou.com/open-source` 另称 B 站《尤里的复仇》网页版基于 `sp00nznet/redalert2-recomp`（MIT），并指向上游 `main` 的固定提交 `16606ecd81a30f33e824f6bdbabd8f5afa6e352d`，称该提交含网页适配与 `README-WEB.md`；`/mobile-open-source` 又列 Android／iOS 客户端基于 redalert2-recomp 与 pcrecomp 的 MIT 基线并含本地改动。取证日实际请求该上游提交与原 `main` 的 `README-WEB.md`、`docs/wasm.md` 均返回 404，直接取得的 sp00nznet `main` 与固定提交 README 也无 WebAssembly 字样；可读的浏览器构建说明在 `zdiemer` fork。故这只是关联站点单方来源声明，B 站链接取证日只返回“登录提示”，未能确认其公网可玩、其固定源码确含所述网页代码或其源码提供安排。该站同时提醒“不表示上游对本网站、品牌或发布方式的认可”，并称原版素材不随 MIT 授权。此项列为补充中的未证实线索，不并入 Chrono Divide 或 OpenRA 主线。

## 交叉对照

| 项目 | 实际定位 | 代码公开与声明许可 | 素材或原件来源 | 取证日公开可玩状态 | 付费相关 |
|---|---|---|---|---|---|
| Chrono Divide | 原版红警2的浏览器重写引擎／客户端，官方运营 | 客户端闭源；官方公开 Mod SDK、API 示例等周边 | 原版 RA2 MIX 等；PC Gamer 记者称导入其红警2文件后试玩，Engadget 称必须导入原版文件并自动填入 Internet Archive 链接；36 氪另记一键下载解压，实际字节流向未核 | 官方游戏子域在线、官方仓库持续更新；多家媒体确认此前可试玩 | 免费试玩，媒体报道接受捐赠；未见收费墙证据 |
| RA2WEB／王二火大 | 前中文镜像／合作方，现自称独立闭源站群，主推 YR 与合家欢 RTS | 自述完全知识产权闭源；存证部署仓自定“保留一切权利”；周边有开源仓库 | 历史随 Chronodivide 需原版；现称自有原创并可导入原版，关联站另给 CDN 选项；CDN 包内容许可未公开 | 主页、加载器、关联站与测试声明可读；本次未登录实测 | 称当前无商业化、已撤公开展示捐赠渠道；有金牌赞助展示、个人冠名档；新引擎站列加密捐赠地址 |
| huangkaoya/ts-redalert2 | 活跃的 TypeScript／Three.js 开源网页 RTS 引擎，本地部署 | GitHub 识别 GPL-3.0；README 又写禁止商用、仅供学习；部分取自 OpenRA、XCC 的声明 | 用户自行导入有合法副本的 RA2 原版文件；YR 支持开发中 | 作者称本地装好后可打遭遇战；无 GitHub release、无作者公网入口，未独立运行 | 免费开源；无捐赠或广告入口所见 |
| DD-Channel/ra2-web | huangkaoya 的早期 fork／React 重构开发中 | GitHub 识别 GPL-3.0，README 又称全部权利及收益归 Chrono 所有者 | 原版格式解析，需自有游戏副本；无完整可玩证据 | README 明确“并非完整可玩的游戏版本”；无 release | 自述学习研究非商业；无付费入口 |
| Tang-GitHub/RA2Web | 同一网络的派生 fork，README 自称 AI 反编译 Chrono 客户端 | GitHub 识别 GPL-3.0，README 同一段又归全部权利 Chrono 所有者；最新继承提交停在 2025-08 | 自述导入 RA2 原版；不提供授权证明 | 无 release；README 列官方游戏链接不等于该代码现网运行 | 禁未经许可商业利用；无捐赠广告入口 |
| OpenRA 官方 | GPLv3 的独立 RTS 重实现，初代 RA／TD／Dune 2000，原生桌面 | GPLv3／later，`COPYING` 可查；EA 明示未背书 | 代码独立开源；素材另属 EA，官方称由免费软件发行版制作包、首启可下载或用光盘；与 EA 有限可撤许可相关 | 官方稳定版、测试版长期可下载，桌面原生；非 RA2，无官方浏览器版 | 官方称 100% free；可赞助镜像带宽 |
| Rosebud AI 浏览器移植 | 第三方基于 OpenRA 的初代 Red Alert WASM 实验与公开 demo | 上游 GPLv3；浏览器改动源码与许可文件本次未找到 | 文章自认使用 EA 衍生原版内容、不是开源素材；推荐 OpenHV 纯开放内容 | 2026-04-15 文章、公开演示页及作者可玩自述；本次未运行，仍有自述多人渲染 bug | 演示标 Free Online Game；Rosebud 平台本身商业，不等于此 demo 收费 |
| sp00nznet/redalert2-recomp 原生线 | 从用户持有的发行版二进制静态重编译为 C，原生桌面 | 自有代码 MIT；lifted code 被 NOTICE 认作二进制衍生，素材不采 MIT | 用户自有 Steam／EA App RA2+YR；仓库与工具不分发、不代下游戏文件 | 多个公开原生 release，最新 v0.1.4；作者称可玩，未独立运行 | 免费代码；用户需自有游戏副本，无捐赠收费入口所见 |
| zdiemer 浏览器 fork | 实验性 WASM 本地构建，非主线原生发行 | 继承上游 MIT；独立文档说明本地生成物不上传 | 用户本机安装的 EA 版原版数据，自建本地服务 | 文档 WIP、无 release、无官方公网入口；B 站部署来源另有未证实矛盾 | 研究性开源构建，未标价 |

## 法律意义：需要哪些事实才能判断

以下只列证据缺口，不给出侵权、合法、合理使用、默示许可或合规的结论。

| 问题 | 已可确认的事实 | 仍缺的关键事实 |
|---|---|---|
| Chrono Divide 是否得到 EA 容忍或授权、素材使用处于何范围 | 客户端需原版 RA2 MIX 等并实际公开运营多年；EA 有可撤销的非商业社区 Mod 政策与版权声明，OpenRA 官方页面并载明 EA 未背书该产品 | 无 EA 对 Chrono 的个别许可、书面确认或执法/下架决定可读；无从判断其是否自认符合哪些 Mod 条件；官方网站完整声明因 403 未读；涉音乐文件、捐赠、平台广告等具体事实不完整 |
| Chrono 客户端代码权利与重写来源 | 官方组织未见客户端源码；媒体称作者自述 TypeScript 重写与黑盒行为分析 | 无源代码同一性鉴定、无作者完整技术说明、无原版反编译或提取工具的直接证据；不把媒体“逆向工程”一词等同于盗用源码或规避技术措施 |
| RA2WEB 历史镜像及现在站群的授权链 | 官网承认前为中文镜像后称合作中止；早期官方组织自述代理并动态注入 Chronodivide 客户端；现自述另用引擎、闭源、拥有完全知识产权 | 无与 Alexandru／Chronodivide 的许可、代理、二次开发、商标使用或终止协议；无“王二火大”从零研发的代码审计或第三方鉴定；媒体称的软件著作权登记与商标未验证证书；官方自己给出的关系日期矛盾 |
| RA2WEB 素材与收费的边界 | 页脚声称播放与游戏中原版风素材由玩家自导、不关运营方；关联站又给 CDN 资源选项；有金牌赞助展示与个人捐赠冠名档；新引擎站列加密货币捐赠 | 未公开 CDN 资源清单、字节来源、打包者、许可与下载日志；赞助是否付费、冠名是否构成游戏内优势或广告未公开；不能靠免责声明单独判定其责任，也不能仅凭展示判定实际广告收入 |
| GitHub 三仓的许可是否自洽、代码来源是否干净 | 三个仓库有真实代码历史；README 的 GPL 声明与“权利归 Chrono”“禁止商用”等文字并存；Tang 自认 AI 反编译；huangkaoya 归属叙述和许可证文本曾变更 | 没有针对各文件的作者、贡献者、AI 生成、复制来源审计；没有 Chrono 权利人授权或追认；GPL 是项目自称、平台检测还是有效授予，须看具体文件权属，本次不裁；GPL 与额外商业限制冲突需法律解释 |
| OpenRA 代码与素材分离及 Rosebud 移植许可 | OpenRA 官方明确 GPL 只管引擎，素材属 EA、社区 Mod 许可可撤；Rosebud 自述基于 OpenRA，承认 EA 衍生素材在商业域的风险 | 无 EA 对 OpenRA 或 Rosebud 的单独背书文件，也无 EA 对具体资产包逐项许可公开；Rosebud 浏览器改动源码是否发布、由谁拥有、以何许可提供、是否属于 GPL 分发、素材打包范围，均无公开材料；不将作者的风险措辞当裁决 |
| 静态重编译与浏览器 fork 的权利边界 | 作者自述从发行版二进制转换、用户须自有副本、仓库不提供游戏数据；MIT 只管自有工具，NOTICE 承认生成 C 为二进制衍生；浏览器 fork 仅本地构建 WIP | 无 EA 对静态重编译或发行转换工具、原生安装器的许可或禁止文件；无对“用户自行转换是否属私人复制、分发工具是否提供规避手段”的司法判断；浏览器 fork 的公开部署是否真实、是否履行其自称上游许可义务未证；不以未下架推断获准 |
| 是否存在官方执法、DMCA 或下架 | 公开可读的 EA 官方规则保留撤销 Mod 许可、禁用 Mod 的权利；多个页面强调未获 EA 背书 | 本次公开检索未发现可信的 EA／Microsoft 对 Chrono Divide、RA2WEB、OpenRA、Rosebud、redalert2-recomp 发出的 DMCA、律师函、平台撤稿或诉讼材料；未查到不等于从未发生或权利人不保留追究，不能把沉默写成授权 |

## 未验证项与易误读点

1. 本次没有实机运行任何项目，也未下载安装包、游戏包、APK、IPA。所有“可玩”“支持手机”“跨平台”“联机”“存档可用”“测试通过”均为相应作者、文档或媒体的陈述；没有独立复现帧率、战役完成度、现时服务器、mod 兼容列表或漏洞。
2. `chronodivide.com` 对本次请求返回 403，官方 FAQ、隐私政策、捐赠全文及完整历史更新日志未直接读取。PC Gamer 引用项目官网的文字与官方 GitHub 可核；不把搜索摘要、第三方转载当成已逐字读过的官方原文。Wayback CDX 有快照列表，但回放 429，未使用快照正文。Chrono Divide 首次公开日期 2020-10 仅来自 PC Gamer，未获官方 changelog 独立确认；作者真实姓名与网名对应为 C。
3. Chrono Divide 素材取得路径的三条报道动作不同：PC Gamer 记者仅写导入其 Red Alert 2 文件后试玩，没有说下载或文件取得方式；Engadget 写必须导入原版文件并称站方自动填入 Internet Archive 链接；36 氪记者写点 download 后自动下载并解压。本次未追网络请求，不知道下载自动化的服务器、缓存、是否使用站方自带压缩包、所链 archive.org 拷贝的授权状态；也没有证明素材来自 EA 服务器，或证明站方一定自行打包原版资源。
4. 不能把 RA2WEB 官网现在宣传战役、赛车、高级 AI、YR 当成全部已测；官方自己不同日期的词条功能口径不同。与 Chronodivide 是否仍在合作、到底哪天结束、是否存在共同作者或授权，站方网页彼此日期不一致，需要合同、公告或域名/公司注册资料才能定。阿晨是否为现运营公司实控人、RA2WEB LTD 注册地及商标注册号未独立核验；“英国注册成功”“软件著作权登记”只是自述。
5. RA2WEB 现时素材并非完全查清。页脚称玩家自行导入，关联站明确提供“使用 CDN 资源”，但 CDN 包清单、是否原创替换、哪些是 EA 原版美术/音频、是否包含受限音乐的授权都未知。不能把历史镜像加载 Chrono 原版 MIX 的事实无条件延续为 2026 新引擎每个素材的来源，也不能只信页脚“与运营方无关”。
6. 三个 GitHub 仓库只核读了 README、许可证声明或 GitHub 元数据、提交 Atom，没有逐文件比对 Chrono 客户端或官方 RA2 源码。Tang 的“AI 反编译客户端”是它对自身的主张，不能扩大为 huangkaoya 上游或 Chrono 官方行为；36 氪称 huangkaoya 仓库反编译 Chronodivide 的说法与当前 README 及提交归属矛盾，未判定哪一方准确。各仓库 GPL 声明与“权利归他人”“禁止商用”冲突，仅记录，不裁效力。GitHub stars、forks、提交数和日期是取证日页面读数，会动态变化。
7. OpenRA 官方素材包逐项授权、EA 是否实际认可 OpenRA 对免费软件发行版的使用、EA 政策对独立重实现而非游戏内 Mod 的适用范围，均无司法或 EA 个别文件。EA 的 2010 年前后免费发行历史本次未读取到可稳定回放的原新闻页；采用 OpenRA 官方 Legal 的说明为“基于免费软件发行版”，并未将此写成 EA 现仍提供官方下载网站。
8. Rosebud AI 移植是否得到 OpenRA 官方认可、其浏览器适配是否开源、是否存在公开源码和 GPL 合规声明、demo 的所有素材逐项来源均未证。可证的是文章作者 Organization、日期、演示 URL、页面读数、作者报告的技术方案、公开承认的 EA 衍生素材与未解决多人渲染 bug；“公开托管”不等于已独立测通，“未找到官方公告”也不等于能证明官方永久否认。
9. `hauxir` 仅核到公开 fork 与原生重编译 Release 致谢，未找到其单独署名的成熟浏览器红警宿主。`youlidefuchou.com` 的 MIT／固定提交来源声明与上游实际文件不一致未解，B 站链接只返回登录提示；不能将关联站自述当成该公网部署已合规或已可玩。
10. `punnerud/mpe-ra` 未纳入本稿；即使存在原创 Red Alert 灵感 WASM 游戏，也不能证明原版红警美术、音频、规则或官方网页版可用。`chronodivide.cn` 的归属另见下节。
11. 未发现 EA／Microsoft 授权、背书或 DMCA 只是所读材料与公开检索范围内的结果，不是对不存在私下沟通、未公开许可或未来行动的事实断言。Microsoft 在本次材料中未显示对任何这些红警项目有许可或运营关系。

## 域名与宣传材料的归属提醒

`chronodivide.cn`（<https://www.chronodivide.cn/>）取证日可读。页头自称“ChronoDivide 全平台即时战略类游戏引擎”，称 TypeScript 重写、独立知识产权、闭源；该页把 RA2WEB 称为“ChronoDivide 的中文版”“官方中文版”，而非页面直接自称“官方中文版”。其正文推荐通过 Steam 购买《命令与征服重制版合集》取得正版红警2美术，但取证日实际解析页面锚点，两处 Steam 按钮的 `href` 都是 `https://store.steampowered.com/app/2229850/Command__Conquer_Remastered_Collection/`，按钮文字分别为“Steam 购买正版红色警戒”与“Steam 购买正版 - 获取游戏素材”。Steam 按 app ID 2229850 返回的是《Command & Conquer Red Alert™ 2 and Yuri’s Revenge™》（发行商 Electronic Arts，页面首发日 Mar 7, 2024），即包含红警2与尤里的商品；真正的《Command & Conquer™ Remastered Collection》是 app 1213210。故此处是页面正文把商品名称写错，实际链接目标并非不含红警2的重制版合集，不能认定该站引导购买不含红警2的商品，也不能说其购买指引与链接指向的商品内容不符。该页同时被 `wangerhuoda.com` 列为友链，宣传的是 RA2WEB 与王二火大测试服；其归属未获 Chrono Divide 官方组织或主域名可读页面确认，并与 2026-12-19 的 `ra2web.com` 自述合作中止相冲突。本稿**不把 `chronodivide.cn` 当作 Alexandru Ciucă／官方 Chrono Divide 的一手声明或官方素材来源，也不据它判断素材许可或正式中文站归属**；其实际控制人未核，只作来源风险标注。

同样，2025 年媒体把 Chrono Divide 与 ra2web 合写，是基于当时中文镜像关系；取证日引用时必须保留日期。RA2WEB 当前主页、6 月历史词条、GitHub 部署仓 README 自己的时间口径都不同，不能混写成“始终同一项目、同一作者、同一引擎、同一授权状态”。

## 已实际核读的页面与读取限制

以下均为取证日实际请求的页面或原始文件，正文引用以上文链接与短引为准。项目页与原始 README 计一手，GitHub 提交 Atom、发布 Atom、页面内嵌元数据与许可证用于日期、fork、release 和许可识别，EA 官方政策／Steam 商品页计一手，PC Gamer／Engadget／36 氪计媒体。

1. 官方／第一方：`ra2web.com` 首页、英文版、`news/` 索引、`news/dslkgje/`《发展历程》、`news/EQWR9DLA/`《什么是红色井界》、`tos/`、`game.ra2web.com`；`wangerhuoda.com`；`youlidefuchou.com` 首页、`web-play-guide`、`open-source`、`mobile-open-source`；`ra2web/ra2web.github.io` 与 `ra2web-proxy` 的原始 README、`ra2web.github.io` 原始 LICENSE；官方组织 `github.com/ra2web` 与 repositories 列表元数据。
2. Chrono 第一方：`github.com/Chronodivide` 与 `github.com/orgs/Chronodivide/repositories`；`Chronodivide/mod-sdk` 页面、`master/README.md` 原文、`commits/master.atom`；`game.chronodivide.com`。`chronodivide.com` 与 `www` 入口、`/faq` 等返回 403，CDX 快照回放 429，均已注明限制。`chronodivide.cn` 仅作为归属待核与链接目标勘误材料。
3. GitHub 同源仓库：`Tang-GitHub/RA2Web`、`DD-Channel/ra2-web`、`huangkaoya/ts-redalert2`、父层 `OpenRA2/RA2Web` 及旧链接 `huangkaoya/redalert2`；三者原始 README、提交 Atom、发布 Atom，以及仓库 HTML 中的 fork 父级、创建时间、许可证、star/fork/release 元数据。`OpenRA2/RA2Web` 仅核元数据用于 fork 链。
4. OpenRA 与 EA：`openra.net` 首页、`about/`、`download/`、`legal/`、`games/`、`news/`（首页所载更新）；`OpenRA/OpenRA` 的 `bleed/README.md`、`bleed/COPYING`；EA《Franchise Modding Guidelines》两个同文 URL（`/news/modding-faq` 与 Remastered 路径）；EA《C&C Steam Workshop Support & Source Code》；Steam 的 RA2+YR app 2229850、package 799317 与 Remastered app 1213210。EA 旧 IR 新闻链接只重定向到 EA 首页，未作为正文引用。
5. Rosebud：`rosebud.ai/engineering/porting-openra-to-the-browser` 原文与 HTML 元数据、`rosebud.ai/engineering` 索引、`rosebud.ai/play/ra-multiplayer-2` 演示介绍页（只读介绍，未加载运行游戏内容）。
6. 重编译补充：`sp00nznet/redalert2-recomp` 页面、原始 README、LICENSE、NOTICE、releases Atom 及 GitHub 元数据；`zdiemer/redalert2-recomp` 页面、fork 元数据、原始 README、`docs/wasm.md`、releases Atom；`hauxir/redalert2-recomp`、`hauxir/pcrecomp` 页面元数据与 README；对 sp00nznet main 与 youlidefuchou 所列固定提交的 `README-WEB.md`、`docs/wasm.md` 路径做了只读存在性核验；B 站公开链接仅返回登录提示。
7. 媒体：PC Gamer 页面（用公开 HTML 正文核对全文与 `datePublished`）、Engadget、36 氪欧洲中文站、网易转载。搜索摘要只用于找线索，未把搜索摘要当成最终依据；36 氪与网易为同源稿件，Engadget 明引 PC Gamer，独立性有限，不能统计成四份互相独立的证实材料。

本取证只新增并写入本文件，未修改其它项目文件，未删除或移动文件，未执行 commit、push 或任何 `.git` 操作，未下载运行游戏或安装包。
