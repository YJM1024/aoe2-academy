# 项目事实独立验收：report-v1.md

验收结论：初稿对 Chrono Divide、RA2WEB、OpenRA、Rosebud AI 与三个 GitHub 派生仓的主要事实分层成立，没有把 Chrono Divide 写成 EA 官方原版程序直接搬上网页或 EA 授权产品，也没有把站方打包原版素材、广告收入、确切拆分日、RA2WEB 的官方中文站身份或“完全自研”写成已证事实。须修改两处后再定稿：chronodivide.cn 的“购买指引与商品实际内容不符”判断不成立，卷宗对应概括也需要订正；PC Gamer 记者被误记为“下载自己的红警2文件”。阻断项共 **2 项**，非阻断建议 7 项。其余抽查通过，未发现其他改变结论的项目事实错误。

验收日为 2026-12-19。本次通读 `redalert-research/drafts/report-v1.md`、`redalert-research/evidence/projects.md`，并读取 `redalert-research/evidence/ea-licensing.md` 中与项目、OpenRA、Chrono 相关的章节。除卷宗外，独立重取了 Chrono `mod-sdk` 原始 README、PC Gamer 文章全文转载、Engadget 与 36氪 原文、RA2WEB 首页与《发展历程》、王二火大与《尤里的复仇》指南、chronodivide.cn 首页、Steam 商品页与 appdetails、三仓原始 README、OpenRA 官网 About／Legal／Download、Rosebud 工程文章。没有运行或下载任何游戏、安装包或仓库，没有改初稿，没有删除或移动文件，没有触碰 `.git`；本报告只新增本文件。

## 阻断项

### B1. chronodivide.cn 的 Steam 商品不匹配判断不成立

初稿短引（`report-v1.md:43`）：“推荐去 Steam 购买《命令与征服重制版合集》取得红警2正版美术，但官方商店说明该合集只含初代 C&C 与初代 Red Alert 及资料片，并不包含《红色警戒2》或《尤里的复仇》。……其购买指引与商品实际内容不符”。同段还有“它自称‘ChronoDivide 官方中文版’”。

卷宗与原始来源：`projects.md:117`、`projects.md:189`；[chronodivide.cn 首页](https://www.chronodivide.cn/)、[页面内嵌的 Steam 链接](https://store.steampowered.com/app/2229850/Command__Conquer_Remastered_Collection/)、[Steam appdetails 2229850](https://store.steampowered.com/api/appdetails?appids=2229850&cc=us&l=english)、[Steam 重制版合集 1213210](https://store.steampowered.com/app/1213210/)、`ea-licensing.md:54`、`:55`。

核实结果：chronodivide.cn 的正文确实把商品称作《命令与征服重制版合集》并称可取得红警2美术，但页面里两处“Steam 购买正版”按钮的实际链接都是 `store.steampowered.com/app/2229850/Command__Conquer_Remastered_Collection/`。slug 中写的是 `Remastered_Collection`，Steam 却按 app ID 2229850 返回《Command & Conquer Red Alert™ 2 and Yuri’s Revenge™》商品页：发行商 Electronic Arts，首发日 Mar 7, 2024，简介明确包含 Red Alert 2 与 Yuri’s Revenge；该商品正是初稿 `:63` 自己引用的红警2与尤里商店页。真正的《Command & Conquer™ Remastered Collection》是 app 1213210，首发 Jun 5, 2020，只含初代 C&C 与初代 Red Alert 的重制。也就是说，该站把商品名称写错了，但读者跟随实际链接买到的是包含红警2与尤里的商品，不能据此认定它引导购买不含红警2的合集。初稿及 `projects.md:117`、`:189` 都没有记录链接目标，把页面文案当成了实际商品。此外，首页原文是自称“ChronoDivide 全平台即时战略类游戏引擎”，并把 RA2WEB 称为“ChronoDivide 的中文版”“官方中文版”，初稿把“官方中文版”的主语写成了该域名的直接自称，与卷宗 `projects.md:189` 的准确转述也不一致。

影响：初稿据此指责该站购买指引与商品不符，属于对第三方页面的错误指控。chronodivide.cn 不能当作 Chrono 官方声明或素材授权证明的结论仍可由归属未确认、与官方主域名口径冲突支持，不必依赖这条错误论据。

建议：删除“其购买指引与商品实际内容不符”及“买重制版合集却无红警2”的推论。可改为：“该站正文把商品写作《重制版合集》并称可取得红警2美术，但实际链接指向 Steam app 2229850，即包含红警2与尤里的商品；页面商品名称有误，链接目标并非重制版合集。”同时把自称句改为“该站自称 ChronoDivide 引擎页面，并把 RA2WEB 称为 ChronoDivide 的中文版、官方中文版”，并建议对 `projects.md:117`、`:189` 的同一概括作勘误。

### B2. PC Gamer 记者只写导入文件，没有写“下载自己的红警2文件”

初稿短引（`report-v1.md:31`）：“PC Gamer 记者说下载自己的红警2文件后玩；Engadget 说必须导入原版文件，并称网站会自动填入 Internet Archive 链接；36氪则说点击下载后会自行下载并解压游戏包。”

卷宗与原始来源：`projects.md:29`、`:35`、`:37`、`:39`；[PC Gamer 原文](https://www.pcgamer.com/games/rts/im-escaping-to-the-one-place-that-hasnt-been-corrupted-by-capitalism-a-fanmade-browser-version-of-the-best-command-and-conquer/)；[PC Gamer 全文转载（标注 By Justin Wagner, PC Gamer, 2025-11-20）](https://local.newsbreak.com/pc-gamer-512865/4358565130833-i-m-escaping-to-the-one-place-that-hasn-t-been-corrupted-by-capitalism-a-fanmade-browser-version-of-the-best-command-and-conquer)。

核实结果：PC Gamer 全文只有“After importing my Red Alert 2 files and futzing around with it for a minute, it certainly seems like an impressive recreation.”，全文没有记者下载红警2文件的描述，也没有 Internet Archive 字样。卷宗 `:35` 同样只记录“After importing my Red Alert 2 files”。明确写“必须导入原版文件”并在括号里说网站自动插入 Internet Archive 链接的是 Engadget 原文；写“进入网页点 download，它会自己下载并解压游戏包”的是 36氪 原文。三者是三条不同的体验或转述，初稿把下载动作加在了 PC Gamer 头上。

影响：这不推翻“素材获取与托管方式未独立验证”的总体结论，但把 PC Gamer 错误计入下载路径，削弱了来源对应关系，而素材取得路径正是本报告的核心争点。

建议：改为“PC Gamer 记者说导入自己的红警2文件后试玩；Engadget 说必须导入原版文件，并称网站会自动填入 Internet Archive 链接；36氪则说点击下载后会自行下载并解压游戏包。”表 `report-v1.md:13` 的“用户导入原版文件，或媒体称……”也宜明确写成“据 PC Gamer 与 Engadget 报道，用户导入原版文件；Engadget 称站方页面自动填入 Internet Archive 链接；36氪记者遇到一键下载解压”，避免把导入路径与官方文档直接画等号。

## 非阻断建议

### N1. 开头把媒体转述的技术路线写成了无主语的直陈

初稿短引（`report-v1.md:3`）：“它用 TypeScript 重写了《红色警戒2》的浏览器实现，让玩家在网页里体验原版规则与素材”。卷宗 `:7`、`:21`、`:29` 已说明“可玩”等来自报道、本次未实机，`:21` 也写明 TypeScript 重写、黑盒分析来自 36氪 的转述。36氪原文确有“通过一周的努力联系上作者 Alexandru Ciucă……他告诉我——哦，我用 TypeScript 重写了红警”和“靠着录屏、慢放、逐帧分析……推导出游戏逻辑”，因此内容有出处，定性也为媒体转述；只是开篇直陈容易被读成本次确认。建议在首段加“据 36氪 转述作者”或“据公开报道”，后文保持现有分层即可。

### N2. `mod-sdk` 的兼容范围与内置包可以写得更贴原文

初稿短引（`report-v1.md:25`）：“只支持原版《红色警戒2》v1.006的 Mod”“主要为参数修复和少量自定义命令栏图标的 `ra2cd.mix`”。来源为官方 [mod-sdk README](https://raw.githubusercontent.com/Chronodivide/mod-sdk/master/README.md) 与 `projects.md:28`、`:33`。README 原文是“mostly compatible with original RA2 (v1.006) mods”，并另行列明引擎实现了尤里的“Team Alliance”模式、采用部分 YR 的修正模式 INI；这不妨碍“Yuri’s Revenge mods are NOT compatible”的结论，但“只支持”比“主要兼容”更绝对。`ra2cd.mix` 原文是“mostly INI overrides and some new assets”，内含 rules/art 覆盖与修复、命令栏图标、替换的 `mpmodescd.ini`、`ui.ini` 与自定义多人地图列表。建议分别改为“主要兼容原版红警2 v1.006 的 Mod，并明示不兼容尤里 Mod”和“主要为 INI 覆盖与少量新资源，含修复、命令栏图标、界面与模式配置等”。

### N3. RA2WEB 捐赠渠道的措辞应收回页面的原范围

初稿短引（`report-v1.md:41`）：“主页称目前不存在商业化、运营费用自担，又称已撤下公开捐赠渠道；页面却仍有……”。所查 [RA2WEB 首页](https://www.ra2web.com/) 的原文是“先前这里存在直通原合作方的捐赠渠道，由于合作中止，目前捐赠渠道已经移除。为防止误解，此处暂时不展示任何的捐赠渠道”，同页仍显示“金牌赞助商”链接 `pzds.com/?pzfrom=RWKTDJ`、“个人赞助”和“捐赠 200 元以上的，可以自由决定挂名内容”；`projects.md:58` 记录一致。“已撤下公开捐赠渠道”比页面所说“移除直通前合作方的渠道、暂不展示”更宽。建议照原范围写，反而更能显出页面各板块口径的张力。

### N4. 对 OpenRA 与 Rosebud 的几处评价性或绝对化措辞宜收窄

初稿短引（`report-v1.md:49`）：“比 Chrono Divide 更早、更成熟的开源重实现”；`:53`：“OpenRA 官方渠道未发布该移植，因此它只是第三方实验”；`:55`：“Rosebud 文章对素材风险写得比很多转载清楚”。[OpenRA About](https://www.openra.net/about/) 与页脚只能支持项目长期存在、当前有稳定版与测试版，不能量化“更成熟”；[Rosebud 工程文章](https://rosebud.ai/engineering/porting-openra-to-the-browser) 以第一人称“We ported OpenRA”发布在 Rosebud 域名，官方渠道没有该移植的公告或入口，属于本次未检得，并没有 OpenRA 官方否认文件；“比很多转载清楚”没有比较样本。建议分别写成“项目页版权标注自 2007 年起，开源重实现初代 Red Alert、Tiberian Dawn 与 Dune 2000”，以及“截至取证日未检得 OpenRA 官方发布该移植的公告或下载入口，材料只支持其为 Rosebud AI 的第三方实验”，并删去或标明“比很多转载清楚”是评论。

### N5. huangkaoya 的声明可补一句，避免“基于 RA2WEB 分析”被读成同源或承认逆向

初稿短引（`report-v1.md:45`）：“`huangkaoya/ts-redalert2` 是较活跃的上游，被 GitHub 识别为 GPL-3.0，但 README 同时写禁止商用、仅供学习研究，并称基于 RA2WEB 的分析”。所查 [原始 README](https://raw.githubusercontent.com/huangkaoya/ts-redalert2/main/README.md) 除此还明写“本项目与运行在 www.ra2web.com 站点上的版本无关”，并称“原则上不涉及对《红色警戒2》官方分发版本的逆向、反编译或者代码抄袭”。初稿已写“Tang 的自认不能扩大”，方向正确；建议在 `:45` 补上“并声明与 RA2WEB 现网版本无关、原则上不对官方发行版逆向”，使读者不会把 DD／Tang 的 AI 反编译自认延伸到上游。

### N6. “完全自研”宜照抄站方两句原文，避免把两个页面的自述合成一个更强的短标签

初稿短引（`report-v1.md:37`）：“称新引擎为完全自研、闭源并拥有完全知识产权”；`:39`：“当前主页称‘王二火大’为闭源自研引擎”。实际页面中，[RA2WEB 首页](https://www.ra2web.com/)称该项目为“首个完全基于网页技术开发的……具有完全知识产权的闭源项目”，并称已转为使用《王二火大》游戏引擎；[《发展历程》](https://www.ra2web.com/news/dslkgje/)（最后更新 2026-06-20）称 2025 年 10 月“推出完全基于自研代码重新编译的测试服‘王二火大’，逐步摆脱对原引擎的技术依赖”，同一页开头又写“游戏核心基于 Chronodivide 引擎”。卷宗 `projects.md:51`、`:55` 有据。初稿已把“完全自研”写成站方说法，并在 `:115` 明说无法确定独立研发程度，因此不阻断；改引原文可避免“完全自研”这一比站方措辞更满的短标签被单独引用。

### N7. 个别指代与名称可更精确

初稿短引（`report-v1.md:21`）：“官方 GitHub 的组织提交和版本记录只能印证团队持续维护及客户端存在”；`:27`：“RA2WEB 早期历史页和几个 fork 的 README 也称 Chrono 客户端从未开源”。卷宗 `projects.md:22` 说 PC Gamer 称单人开发者，官方组织提交作者显示 `use-strict`；“团队持续维护”可写“项目持续维护”。被引的 RA2WEB 页面是官方《发展历程》新闻页，并非单列“早期历史页”，可写“RA2WEB 官方历史页”。两处不影响事实，只是减少歧义。

## 已通过抽查

| 检查点 | 初稿位置与短引 | 复核材料 | 结果 |
|---|---|---|---|
| Chrono 的身份、媒体来源分层与未实机声明 | `report-v1.md:3`、`:7`、`:21`、`:23`、`:33`、`:113`；“本次没有实机运行任何游戏”“36氪……称联系到作者”“PC Gamer 称单人开发者 `usestrict` 从2020年10月的 pre-alpha 持续更新” | [36氪原文](https://eu.36kr.com/zh/p/3502012310166400)（2025-10-10，来源差评，作者世超）；PC Gamer 全文转载（Justin Wagner，2025-11-20）；[Engadget原文](https://www.engadget.com/gaming/you-can-now-play-command--conquer-red-alert-2-in-your-browser-213815557.html)（Will Shanklin，Nov. 20, 2025 4:38 pm EST）；`projects.md:22`–`:26`、`:35`–`:39`、`:175`–`:177` | 通过（PC Gamer 一句见 B2）。36氪确以作者回答引述 TypeScript 重写、源代码丢失、黑盒录屏逐帧分析；PC Gamer 确载 `usestrict`、solo developer、2020-10 pre-alpha、Android 与 iPhone 跨平台、有限 Mod、免费试玩与网站接受捐赠、单人 AI 开发中；Engadget 明引 PC Gamer，载 Chrome／Edge／Safari、Firefox 性能提示、移动浏览器可运行、导入原版文件、自动填入 Internet Archive 链接、战役开发中。初稿把姓名对应、首发年份、底层研究方式归为媒体来源，未写成作者直接技术确认或本次实测；此点通过。 |
| `mod-sdk` 对原版归档、音乐、格式、尤里兼容的事实 | `report-v1.md:25`；“runs with the original RA2 MIX archives”“Yuri’s Revenge mods are NOT compatible” | [官方 mod-sdk README 原文](https://raw.githubusercontent.com/Chronodivide/mod-sdk/master/README.md)；`projects.md:28`、`:33` | 通过。README 的虚拟文件系统根目录列 `ra2.mix, multi.mix, language.mix - Original RA2 mix archives`，`theme.mix` 内容转为 MP3，`glsl.png, ra2ts_l.webm` 为 SHP／BIK 转换产物，`ra2cd.mix` 随客户端内置且不在虚拟文件系统中；原文对原版 RA2 v1.006 Mod 用“mostly compatible”，对尤里 Mod 用大写的 NOT compatible。初稿结论“不能把尤里的复仇算作已证实兼容范围”准确，措辞建议见 N2。 |
| Chrono 客户端闭源与公开 SDK／周边的边界 | `report-v1.md:27`、`:29`；“官方 GitHub 组织公开的是 Mod SDK、游戏 API 示例、pvpgn-server 等周边仓库，没有完整浏览器游戏引擎代码”“不等于世界上绝无私有代码” | `projects.md:27`、`:55`、`:87`、`:96`；现场重取的 [Tang README](https://raw.githubusercontent.com/Tang-GitHub/RA2Web/main/README.md)、[DD README](https://raw.githubusercontent.com/DD-Channel/ra2-web/main/README.md) | 通过。卷宗记录官方组织仅见 `mod-sdk`、`game-api-playground`、`pvpgn-server` 等，无客户端引擎仓库；Tang 与 DD 的 README 原文都写 Chrono 所有者“从未以任何方式开源游戏客户端代码（即便存在诸如 mod-sdk 之类的周边开源内容）”。初稿没有误称完整开源，也没有把“从未开源”拔高成绝对不存在私有源码；对反编译、DRM 等采取了未证实的保留。 |
| 素材三种取得路径与托管不确定性 | `report-v1.md:13`、`:31`、`:81`、`:115`；“不能证明下载请求究竟落在 archive.org、项目服务器还是站方缓存”“现有材料同时存在用户导入与站方给下载链接的描述” | Engadget、36氪、PC Gamer 原文；mod-sdk README；`projects.md:29`、`:37`、`:177`、`:179` | 通过（B2 的 PC Gamer 归属除外）。官方文档只证明客户端读取原版归档；PC Gamer 与 Engadget 描述导入自有文件，Engadget 称站点自动插入 Internet Archive 链接，36氪称点击 download 自动下载解压。初稿没有把“站方自行打包、缓存并分发整套原版素材”写成已证，也没有反向断言站方绝不分发；风险表 `:81` 保留条件形态，并表示未终局定性。表 `:13` 的归属建议见 B2 末段。 |
| ra2web.com 现状、历史冲突与拆分日的不确定 | `report-v1.md:37`、`:113`、`:115`；“在2026年11月3日之前，曾经是……中文镜像”“双方共享流量”“至少从2025年10月起已不是镜像”“不能只凭站方文案判定” | [RA2WEB 首页](https://www.ra2web.com/)；[《发展历程》](https://www.ra2web.com/news/dslkgje/)（标发布 2026/6/20，最后更新 2026/6/20 14:15:24）；`projects.md:52`、`:115`、`:166` | 通过。首页取证日仍写“在2026年11月3日之前，曾经是某个海外项目的中文镜像站点……目前合作被中止”，并称“已经转为使用《王二火大》游戏引擎”；《发展历程》同日页面仍写“游戏核心基于Chronodivide引擎”“双方目前为对等合作关系，共享流量”，并把 2025-10 的“王二火大”称为“完全基于自研代码重新编译”的测试服、称“逐步摆脱对原引擎的技术依赖”；GitHub 存证仓 README 的“at least October 2025”见卷宗 `:52`。初稿把 2026-11-03 写成站方自述的截止点，没有定死实际拆分日，也没有判定作者、运营主体或授权条款。 |
| RA2WEB 素材、CDN、赞助展示的证据边界 | `report-v1.md:39`、`:41`；“CDN 里究竟有哪些……由谁打包和获何授权均未公开”“金牌赞助是否实际付费、是否属广告收入、冠名是否构成游戏内优势，缺少合同或价目” | RA2WEB 首页；[王二火大官网](https://www.wangerhuoda.com/)；[《尤里的复仇》网页指南](https://youlidefuchou.com/web-play-guide)；`projects.md:57`、`:58`、`:167` | 通过。RA2WEB 页脚确称“本页面宣传和游戏中出现的《Red Alert2》相关美术素材为玩家自行下载导入，与 RA2WEB LTD 无关”；指南首启资源选择确列“使用 CDN 资源”按需下载、导入本地合法文件夹或压缩包；王二火大页面列 TRX、DOGE、BTC、ETH、BCH 地址并写“这是自愿支持，与游戏内权益无关”；RA2WEB 首页同时写“目前不存在任何商业化行为，站点运营费用全部由运营方承担”，又展示金牌赞助商链接、个人赞助和 200 元以上可自定挂名内容。初稿没有把 CDN 选项写成已证分发特定 EA 素材，没有把赞助写成已证广告收入，也没有反称绝无商业痕迹。措辞见 N3。 |
| chronodivide.cn 不得当作 Chrono 官方来源 | `report-v1.md:43`；“该域名的归属未获 Chrono 官方组织确认……不能当作 Alexandru 或 Chrono 官方授权、素材来源的证明” | [chronodivide.cn](https://www.chronodivide.cn/)；[王二火大官网友情链接](https://www.wangerhuoda.com/)；`projects.md:189` | 归属判断通过，商品论据见 B1。该站取证日可读，页脚为“© 2025 ChronoDivide”，正文用官方口吻宣传 RA2WEB 与王二火大测试服，但 Chrono 官方组织、官方主域名可读材料未确认其为中文官网，且与 ra2web.com 现行“合作中止”口径冲突；王二火大官网确把它列为友情链接。把其自称当作 Alexandru 或 Chrono 官方声明的证据不足。 |
| 三个 GitHub 仓库的派生关系、GPL 与禁商用／权属冲突 | `report-v1.md:45`、`:115`；“同一派生网络”“Tang 的 README 自认用 AI 反编译 Chrono 客户端”“DD 则明说自己并非完整可玩的版本”“Tang 的自认不能推广到所有派生仓库” | 现场重取的 [huangkaoya README](https://raw.githubusercontent.com/huangkaoya/ts-redalert2/main/README.md)、[Tang README](https://raw.githubusercontent.com/Tang-GitHub/RA2Web/main/README.md)、[DD README](https://raw.githubusercontent.com/DD-Channel/ra2-web/main/README.md)；`projects.md:70`–`:101` | 通过。README 原文确认：huangkaoya 自述“基于《红色井界》RA2WEB……的分析而开发”，同时列 GPL-3.0 与“禁止商用”“仅用于学习和研究”；Tang 开头写“基于 AI 对《时空分裂（chronodivide）》客户端的反编译（game.chronodivide.com）”，并把全部权利归 Chrono 所有者，末段又写 GPL-3.0；DD 明写“这是一个开发中的项目，并非完整可玩的游戏版本”，权利含收益权归 Chrono 所有者，同时自带 GPL-3.0。卷宗元数据给出 DD 直接 fork 自 huangkaoya、Tang 经 `OpenRA2/RA2Web` 再 fork 自 huangkaoya 的链。初稿仅记录冲突、未裁许可效力，也没有把 Tang 自认扩大到官方或整个上游；提醒见 N5。 |
| OpenRA 的官方范围、GPL 与素材自我定性 | `report-v1.md:15`、`:49`、`:51`、`:107`；“官方只做初代《红色警戒》等作品的桌面版”“其引擎采用 GPLv3”“这些都是 OpenRA 的自我定性”“本次证据中没有 EA 原始许可全文” | [OpenRA About](https://www.openra.net/about/)、[Legal](https://www.openra.net/legal/)、[Download](https://www.openra.net/download/)；`ea-licensing.md:56`–`:58`、`:183`、`:187`–`:189`、`:198` | 通过。About 列 Red Alert、Command & Conquer（Tiberian Dawn）、Dune 2000，称原生支持现代 Windows、macOS、Linux，并写“OpenRA is 100% free”；Legal 写引擎是 GPL3 自由软件，原版素材不在许可内且仍属 EA，资产包基于这些游戏的 freeware releases，仅为玩家方便并“we believe falls under the spirit of”Mod 指南，同时声明 EA 未背书；Download 写 Mod 所需原版文件“used under the license granted by the C&C Franchise Modding Guidelines”，不受 OpenRA 许可覆盖，首启提示下载或复制。初稿把“基于免费发行版”和指南定性都还给 OpenRA 自述，并指出 EA 原始免费发行许可全文与范围未核，没有把 EA freeware 范围写成定论，也没有写成官方浏览器版或 RA2。 |
| Rosebud AI 第三方初代 WASM 演示与作者风险提示 | `report-v1.md:16`、`:53`、`:55`；“OpenRA 官方渠道未发布该移植，因此它只是第三方实验”“这些是作者报告与页面读数，本次既未实机”“未见 EA 授权，也未实机或核验 GPL 履行” | [Rosebud 工程文章](https://rosebud.ai/engineering/porting-openra-to-the-browser)（页面标 April 15, 2026）；`projects.md:123`–`:130`、`:182` | 通过。文章正文以“We ported OpenRA”叙述，写同一 C#/.NET 引擎编为 WebAssembly、MoonSharp 替换原生 Lua、WebRTC 数据通道替代 TCP、多人迷雾渲染 bug 仍在；素材段原文为“OpenRA’s engine is open source, but Red Alert’s original content and assets are not. Hosting EA-derived assets on a commercial product domain is a legal minefield.”，并称 OpenHV 是完全开放内容的独立项目、对公开托管是更安全基础。文章题名、列表与署名均指向 Rosebud AI，未见 OpenRA 官方发布或背书；初稿定性为第三方初代演示、未独立验证稳定可玩、未证 EA 授权与 GPL 履行，均与证据相称；“官方未发布”的措辞建议见 N4。 |
| 日期、名称、数字、引文与链接对应 | 全文抽查；2025-11-20、2025-10-10、2026-04-15、2026-06-20、2026-11-03、v1.006、200 元等 | 上述原始页面与卷宗对应行 | 基本通过。抽查到的日期、人名、项目名、商品名、引文与超链接目标均能对应；PC Gamer、Engadget、36氪、OpenRA、Rosebud、Steam、GitHub raw、RA2WEB 与王二火大链接可打开。两处例外是 B1 的 chronodivide.cn 商品判断与 B2 的 PC Gamer 动作归属。 |

## 未完成与分工边界

1. 本次没有安装、运行、下载或抓包任何游戏、项目安装包、APK、IPA、仓库或部署包，因此所有可玩性、手机支持、约 1.4K 次游玩、跨平台联机均只做来源核对，不作实测结论。Rosebud 演示页的“JoyfulPolenta／约 1.4K plays／Browser (desktop, keyboard and mouse)”读数没有重新打开核读，采信卷宗 `projects.md:125`；未发现与作者文章冲突的内容。
2. GitHub 的 stars、forks、归档状态、release／tag 数量、提交 Atom 与许可证 API 识别未重新请求，采信卷宗 `projects.md:70`、`:84`、`:95`、`:136` 等处的取证日元数据；本次现场重取的是三仓原始 README，以其文本核对初稿对许可与来源自述的引用，不补做代码同一性或权属鉴定。
3. EA 源码清单、EA 免费发行历史、GPLv3 与《Franchise Modding Guidelines》的效力关系、合理使用及各国法律结论属于另一位验收人的范围，本报告没有裁决，也没有逐项复核 `report-v1.md:57`–`:75` 与 `:79`–`:95` 的 EA 法律事实。仅提供一条超出本项目事实分工的线索：`report-v1.md:69` 写“EA 对中国 C&C 社区 Mod 另有一套《Franchise Modding Guidelines》”，而 `ea-licensing.md:44`、`:66`、`:102` 所引指南文本面向所有 C&C 游戏及宇宙的社区 Mod，未见“中国”限定；请 EA 事实或法律验收人确认并建议删去“中国”，此项不计入本项目阻断数。
4. 没有重做完整的 EA 授权、EA 背书或 DMCA 全网检索；对于“未检得”只沿用卷宗 `projects.md:171`、`:185`、`ea-licensing.md:191`、`:202` 的限定，不推断权利人态度或未来行动。PC Gamer 原站抓取仅返回题名，完整正文核对使用了标注 PC Gamer、Justin Wagner、2025-11-20 的全文转载，并与卷宗 `:35` 的直接引文及搜索片段相互印证；36氪、Engadget、GitHub raw、OpenRA、Steam、RA2WEB、王二火大与 Rosebud 文章均直接读取。
5. 初稿、两份证据文件与其他卷宗均未改动。本报告只登记事实与建议，不构成侵权、合法或授权结论。
