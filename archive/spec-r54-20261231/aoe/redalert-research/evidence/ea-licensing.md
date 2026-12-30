# EA 对《命令与征服：红色警戒》系列源代码、游戏素材、同人/Mod 的公开授权取证

调查日期：2026-12-19（Asia/Shanghai）。本文只记录公开文本与取证结果，不构成法律意见。

取证方法：直接抓取 EA 官方公告、EA 官方商店页、EA 官方 GitHub 仓库的 README/LICENSE.md 与提交 Atom feed，以及 Valve 公开商店数据和 OpenRA 官方网站、GitHub 文本。直接核读的一手网页与原始文件超过 30 个。GitHub 提交时间按原始 UTC 值记录，网页发布日期按页面显示记录。确定度：高＝EA 一手页面或仓库原始文件直接支持；中＝有间接转述，或结论属于“本次未检得”；低＝线索不足。

## 一、结论摘要与确定度

| 结论 | 确定度 |
|---|---|
| EA 在 2025-02-27 宣布并以官方 GitHub 仓库发布《命令与征服》（Tiberian Dawn）、《红色警戒》（Red Alert）、Renegade、Generals 与 Zero Hour 的恢复后完整源码；同时新增 C&C Modding Support 内容包。 | 高 |
| EA 在 2020 年已以 GPLv3 发布《命令与征服：重制版合集》的 TiberianDawn.dll、RedAlert.dll 与 Map Editor 的源码；这些是按重制版需要改写为 DLL 的组件，不是原版游戏的完整可执行源码，也不含红色警戒 2。 | 高 |
| 上述代码仓库均采用 GPLv3 加 GPLv3 第 7 条附加条款。六份 LICENSE.md 的附加条款正文相同，内容涉及商标与形象权、版权声明保留、赔偿、来源标注与免责声明，没有写入“禁止商业使用”或“不得收费分发”。GPLv3 正文本身允许对副本收取任意价格。 | 高（针对文本） |
| EA 的《Franchise Modding Guidelines》Revision 2（页面日期 2025-02-27）规定 Mod 必须非商业、免费分发，不得销售、许可、出租收费，不得含任何货币交易功能，不得做广告；捐赠只允许在 Mod 网站或分发站提出并受多项限制。EA 给予 Mod 作者的素材许可为可撤销、有限、非独占、非商业，且仅限作为 Mod 的一部分使用。 | 高（针对文本） |
| Modding Guidelines 与 GPL 的关系存在未决的文本冲突：Policy 自称与其他 EA 规则（明确包括 GPL 条款）冲突时优先并适用；GPLv3 对附加条款、进一步限制和冲突条件另有规定。本记录陈列双方原文，不裁决哪一方在法律上优先。 | 高（冲突存在）；法律效力未定 |
| 红色警戒 2 与《尤里的复仇》没有检得 EA 公开的游戏引擎源码。EA 官方组织下与 RA2/YR 有关的 GPLv3 源码仓库只有 FinalSun/FinalAlert2 任务编辑器（2024 年起）。红色警戒 2 与尤里的复仇仍作为《The Ultimate Collection》的组成部分出售。 | 高（就本次已检得范围） |
| OpenRA 官方页面自述其引擎为 GPLv3、原版游戏素材不属于该许可且仍属 EA 财产，并醒目声明“EA has not endorsed and does not support this product.”本次未检得 EA 对 OpenRA 的认可、授权或 DMCA 声明。 | 高（对 OpenRA 自述）；EA 未表态为中 |
| 本次未检得 EA 对 Chrono Divide 的官方认可、授权、合作或许可声明，也未检得 EA 或平台针对它的 DMCA 通知。媒体称“EA 没有干预”不构成许可。 | 中（仅表示本次未检得） |

对红色警戒 2 的网页项目而言，能够直接援引的 EA 公开文本只有面向全体 C&C Mod 的 Modding Guidelines，以及 2024 年公开的任务编辑器源码；EA 在 2020 年与 2025 年公开的源码都不包含红色警戒 2 的游戏引擎。EA 没有发布专门针对网页客户端、独立重制或商业性回放器的许可。

## 二、时间线

| 日期 | 事项 | 依据与说明 |
|---|---|---|
| 2007-08-31 | EA 在《命令与征服》12 周年活动中免费提供原版 Command & Conquer Gold（Tiberian Dawn 金版）下载。 | [Ars Technica 2007-09-02](https://arstechnica.com/gaming/2007/09/ea-gives-away-command-and-conquer-gold/) 引述 EA 公告；EA 原始活动页本次未检得。OpenRA 官方 FAQ 也称“Electronic Arts have released both C&C and RA as freeware”。 |
| 2008-08-31 | EA 在系列 13 周年活动中免费提供原版 Red Alert 下载。 | [PCMag 2008-09-03](https://www.pcmag.com/archive/download-command-conquer-red-alert-for-free-231540) 引述 EA 公告；EA 原始活动页本次未检得。OpenRA 官方 FAQ 同前。 |
| 2020-03-30 | 官方仓库 `electronicarts/CnC_Remastered_Collection` 建立（空初始提交）。 | GitHub 提交 Atom feed 与仓库元数据。 |
| 2020-05-27 | 该仓库出现“Initial Source Code commit”，说明为原版 Tiberian Dawn 与 Red Alert 源码改写为 DLL、兼容重制版发行版；同日加入 License 文件。 | 提交 `03416d24…`，updated `2020-05-27T19:16:20Z`；仓库 `master` 分支。 |
| 2020-06-05 | 《Command & Conquer Remastered Collection》正式发售。EA 新闻稿称 TiberianDawn.dll、RedAlert.dll 及其对应源码“Earlier this week”已按 GPLv3 发布。 | EA 新闻稿与 Steam 数据。仓库最早源码提交为 2020-05-27 UTC，仓库对外公开的确切时刻未单独核得。 |
| 2020-09-10 | 仓库加入“C&C Remastered Map Editor”初始提交；现行 LICENSE.md 将 Map Editor 列入 GPLv3 授权范围。 | 提交 `e37e174b…`。 |
| 2024-03-05 | 官方仓库 `CNC_TS_and_RA2_Mission_Editor`（FinalSun/FinalAlert2 任务编辑器）出现首个提交。 | 提交 `a547a31a…`，`2024-03-05T19:56:45Z`；README 与 GitHub API 标注 GPLv3。仅编辑器，不是红警 2 引擎。 |
| 2025-02-24 至 2025-02-25 | `CnC_Modding_Support` 出现空初始提交与“Initial commit of C&C Modding Support files.”内容提交。 | 提交 `522072d8…` 与 `ad30a977…`。 |
| 2025-02-27 | EA 发布《C&C Steam Workshop Support & Source Code》并更新《Franchise Modding Guidelines》为 Revision 2。同日 GitHub 上 `CnC_Tiberian_Dawn`、`CnC_Red_Alert`、`CnC_Renegade`、`CnC_Generals_Zero_Hour` 出现源码、LICENSE.md 与 README 提交。 | EA 页面日期 February 27, 2025。各仓库提交时间为 2025-02-27 UTC；按北京时间落在 2 月 27 日晚至 2 月 28 日凌晨。 |
| 2025-05-08 | `CnC_Modding_Support` 才加入 LICENSE.md 与 README.md。 | 提交 `3aad8e41…`，`2025-05-08T13:26:24Z`。该仓库内容先于许可证文件约两个半月出现，原因仓库未说明。 |
| 2026-12-19 | 上述六个 C&C 源码/支持仓库在 GitHub API 中均为 `archived: true`；README 称仓库仅供保存、不提供支持、不接受 PR。Steam 与 EA 页面仍在销售重制版与 Ultimate Collection。 | GitHub API 仓库元数据、README、Steam appdetails、EA 商店页。 |

## 三、许可与公告证据表

| 名称 | 官方 URL | 发布日期/版本 | 短引原文 | 适用客体 | 限制/不确定 |
|---|---|---|---|---|---|
| EA《C&C Steam Workshop Support & Source Code》 | https://www.ea.com/games/command-and-conquer/command-and-conquer-remastered/news/steam-workshop-support | February 27, 2025 | “we are releasing the fully recovered source code for Command & Conquer (aka, Tiberian Dawn) and C&C Red Alert under the GPL license!”；“we are also releasing the complete source code for C&C Renegade under the GPL license.”；“we are releasing the full source code under GPL for C&C Generals and its expansion pack, Zero Hour!”；“to allow users to upload their custom maps!” | Tiberian Dawn、Red Alert、Renegade、Generals、Zero Hour 源码；更多 C&C 标题的 Steam Workshop 用户地图；SAGE 游戏 Modding Support 包 | 公告不含 RA2/YR 源码；“full source”与实际能否编译是两回事；明确称用户生成内容受 Modding Guidelines 约束且该指南已为此更新。 |
| EA 新闻稿《Command & Conquer Remastered Collection Available Now on Steam and Origin; Welcome Back, Commanders》 | https://news.ea.com/press-releases/press-releases-details/2020/Command--Conquer-Remastered-Collection-Available-Now-on-Steam-and-Origin-Welcome-Back-Commanders/default.aspx | June 05, 2020 | “Earlier this week the TiberianDawn.dll and RedAlert.dll and their corresponding source code was released under the GPL version 3.0 license” | 重制版合集的两个 DLL 及对应源码 | 新闻稿仅指 DLL；发布时间措辞与仓库提交日期略有差异；未说原版完整可执行源码。 |
| EA《Franchise Modding Guidelines》 | https://www.ea.com/games/command-and-conquer/news/modding-faq | February 27, 2025；Revision 2 (2025) | “Your Mods must be non-commercial and distributed free-of-charge.”；“EA grants the Mod creator a revocable, limited, non-exclusive, non-commercial license to use the C&C Assets solely in connection with, and as a part of, the Mod and subject to the terms of this Policy.”；“Your Mod must not include any music files from any C&C games.”；“EA reserves the right, in its sole discretion, to revoke this license at any time.” | 对 C&C 游戏及宇宙的一切 modifications、alterations、extensions，含 add-ons、modified UI、new levels、maps、updates；Mods 属于 EA User Agreement 定义的 UGC | 非商业、免费、捐赠受限、不得广告；可撤销；禁止 EA 商标与暗示背书；Policy 自称与 GPL 等其他 EA 规则冲突时优先。文本未专门定义网页客户端、独立引擎、总转换重制是否属于 Mod。 |
| 同页《Command & Conquer Franchise Modding FAQ》 | https://www.ea.com/games/command-and-conquer/news/modding-faq | 随 Revision 2 同页 | “Electronic Arts has released the full source code for the community under the GPL license for the following games: C&C Red Alert、C&C Tiberian Dawn、C&C Renegade、C&C Generals、C&C Generals - Zero Hour”；“The DLL source code has also been released for the C&C Remastered Collection under the GPL license.”；“User maps, custom units, gameplay logic, and data can be modified, and art and audio can also be replaced.”；“mods will only work in single player Skirmish and single player Custom Missions” | 源码仓库清单；重制版可改内容；其余标题的 Workshop 用户地图/自定义任务 | 页面列出的 FAQ 问题共 9 个，未见以“Can I sell my mod?”“Can I accept donations?”“Can I use source code commercially?”为独立标题的问答；相关限制写在正文。重制版 Mod 仅限单人遭遇战和单人自定义任务，部分可兼容单人战役。 |
| `electronicarts/CnC_Red_Alert` README 与 LICENSE.md | https://github.com/electronicarts/CnC_Red_Alert | 源码与 LICENSE 提交 2025-02-27；仓库已归档 | “This repository includes source code for Command & Conquer Red Alert. This release provides support to the Steam Workshop for the game.”；“The current state of the source code does not fully compile and will require some effort to restore it.”；“To use the compiled binaries, you must own the game.”；“licensed under the GPL v3 license, with additional terms applied.” | 红色警戒 1 原版恢复源码；GPLv3 加附加条款 | 需自备或重写 DirectX 5 SDK、DirectX Media 5.1 SDK、Greenleaf GCL、HMI SOS 的替代；原构建环境为 Watcom C/C++ 10.6 与 Borland TASM 4.0，仅 Win32；并非拿来即可编译。 |
| `electronicarts/CnC_Tiberian_Dawn` README 与 LICENSE.md | https://github.com/electronicarts/CnC_Tiberian_Dawn | 源码与 LICENSE 提交 2025-02-27；仓库已归档 | “This repository includes source code for Command & Conquer.”；“does not fully compile and does not contain the core engine libraries (you can find these in the Red Alert code repository)”；“licensed under the GPL v3 license, with additional terms applied.” | Tiberian Dawn 原版恢复源码；GPLv3 加附加条款 | 明确缺少核心引擎库，并指向 Red Alert 仓库；需旧工具链 Watcom 10.6、TASM 4.0、MASM 6.11d；用编译二进制须拥有游戏。 |
| `electronicarts/CnC_Renegade` README 与 LICENSE.md | https://github.com/electronicarts/CnC_Renegade | 源码与 LICENSE 提交 2025-02-27；另有 2025-03-03 清理提交；仓库已归档 | “This repository includes source code for Command & Conquer Renegade. This release provides support to the Steam Workshop for the game.”；“To use the compiled binaries, you must own the game.”；“licensed under the GPL v3 license, with additional terms applied.” | Renegade 源码；GPLv3 加附加条款 | 依赖 DirectX 8+、RAD Bink、RAD Miles、NvDXTLib、Lightscape、Umbra、GameSpy、GNU Regex、SafeDisc、Microsoft Cab Archive Library、RTPatch、Java Runtime Headers 等；现代 MSVC 下需大量修改才能编译。 |
| `electronicarts/CnC_Generals_Zero_Hour` README 与 LICENSE.md | https://github.com/electronicarts/CnC_Generals_Zero_Hour | 源码与 LICENSE 提交 2025-02-27；仓库已归档 | “This repository includes source code for Command & Conquer Generals, and its expansion pack Zero Hour. This release provides support to the Steam Workshop for both games”；“licensed under the GPL v3 license, with additional terms applied.” | Generals 与 Zero Hour 两款游戏的源码，同一个仓库；GPLv3 加附加条款 | README 列有 DirectX 9 SDK、STLport 4.5.3、3DSMax 4 SDK、NVASM、BYTEmark、RAD Miles、RAD Bink、SafeDisc、GameSpy、ZLib 1.1.4、LZH-Light 等依赖；用编译二进制须拥有游戏。EA 组织下没有另一个独立的 `CnC_Generals` 仓库。 |
| `electronicarts/CnC_Remastered_Collection` README 与 LICENSE.md | https://github.com/electronicarts/CnC_Remastered_Collection | 仓库 2020-03-30 建立；源码 2020-05-27；Map Editor 2020-09-10；仓库已归档 | “This repository includes source code for TiberianDawn.dll, RedAlert.dll and the Map Editor for the Command & Conquer Remastered Collection.”；“Electronic Arts Inc. released only TiberianDawn.dll, RedAlert.dll and the Command & Conquer Map Editor and their corresponding source code under the GPL V3 below, with additional terms at the bottom.” | 仅重制版合集中的 TiberianDawn.dll、RedAlert.dll 与 Map Editor；GPLv3 加附加条款 | “only” 明确排除完整游戏引擎、可执行程序、启动器及重制版素材；用编译二进制须拥有重制版合集。 |
| `electronicarts/CnC_Modding_Support` README 与 LICENSE.md | https://github.com/electronicarts/CnC_Modding_Support | 内容提交 2025-02-24 至 2025-02-25；LICENSE.md 与 README.md 提交 2025-05-08；仓库已归档 | “This repository includes content and assets that may assist the Command & Conquer modding community.”；内容类别 “Xml、Schemas、Libraries、Shaders、Maps”；“has released the contents of this repository … under the GPL V3 license below, with additional terms at the bottom.” | Renegade、Generals、Generals Zero Hour、C&C3 Tiberium Wars、C&C3 Kane’s Wrath、Red Alert 3、Red Alert 3 Uprising、C&C4 Tiberian Twilight 的模组支持源文件 | 是重制资产管线用的 XML、Schema、脚本、着色器、地图等源文件，不是这些游戏的完整 C++ 引擎源码；README 未说明 LICENSE.md 为何晚于内容提交两个半月。 |
| `electronicarts/CNC_TS_and_RA2_Mission_Editor` README | https://github.com/electronicarts/CNC_TS_and_RA2_Mission_Editor | 首次提交 2024-03-05，后续至 2024-03-18；GitHub API license 为 GPL-3.0 | “This repository contains the source code for the FinalSun/FinalAlert (YR) 2 Mission Editor.”；“Unless otherwise stated, the source code provided in this repository is licenced under the GNU General Public License version 3.”；“Third party libraries in the 3rdParty folder may be licensed differently.” | Tiberian Sun、Red Alert 2、Yuri’s Revenge 的 FinalSun/FinalAlert2 任务编辑器源码 | 仅是地图/任务编辑器，不含 RA2/YR 游戏引擎；第三方库许可可能不同；README 称 archive repository、不再维护。 |
| EA《Command & Conquer™ The Ultimate Collection》商品页 | https://www.ea.com/games/command-and-conquer/command-and-conquer-the-ultimate-collection | 页面列 Release Date Oct 2, 2012；抓取于 2026-12-19 | “10 base games and 7 in-depth expansion packs”；“On EA app starting from $6.99 -65% $19.99”；“You are buying a license to access this digital content per the EA User Agreement.” | 经典游戏合集的付费商品 | 付费，价格与折扣随时变化；页面注明部分在线功能不再提供。 |
| Steam《Command & Conquer™ The Ultimate Collection》bundle 页与 appdetails | https://store.steampowered.com/bundle/39394/Command__Conquer_The_Ultimate_Collection/ ； https://store.steampowered.com/api/appdetails?appids=2229850&cc=us&l=english | 抓取于 2026-12-19 | Bundle 列表包含 “Command & Conquer: Red Alert 2”“Command & Conquer: Red Alert 2: Yuri's Revenge”；RA2/YR app 的 `is_free:false`，`release_date` 为 “Mar 7, 2024”。 | 原版 RA1、RA2、尤里的复仇等经典作品的付费发行 | Steam 数据为美国区（cc=us）；页面显示限时折扣，不构成许可文本。 |
| Steam《Command & Conquer™ Remastered Collection》appdetails | https://store.steampowered.com/api/appdetails?appids=1213210&cc=us&l=english | 抓取于 2026-12-19；页面 release_date “Jun 5, 2020” | `is_free:false`；`price_overview` 初始 $19.99、当日折后 $1.99、折扣 90%；商店描述 “Steam Workshop support for User Maps”“Mod Support — Create, share, and play mods with the Steam Workshop.” | 重制版合集本体；仅含 Tiberian Dawn、Red Alert 及三个资料片 | 付费；折扣为动态价格。2025 年新闻页当前仍提供 EA App、Steam、Epic 的购买链接。 |
| OpenRA《Legal》 | https://www.openra.net/legal/ | 抓取于 2026-12-19；页面无版本日期 | “OpenRA is free software, licenced under the GPL3 license.”；“The original game assets are not covered by this license and remain property of Electronic Arts Inc. We provide asset packages based on the freeware releases of these games as a convenience to our players, which we believe falls under the spirit of the Command & Conquer™ Franchise Modding Guidelines.”；“EA has not endorsed and does not support this product.” | OpenRA 引擎代码；原版游戏素材资产包 | 这是 OpenRA 的自述与法律立场；“we believe falls under the spirit”不是 EA 的授权声明。 |
| OpenRA《Download》 | https://www.openra.net/download/ | 抓取于 2026-12-19 | “The OpenRA mods require files from the original games, which are used under the license granted by the C&C Franchise Modding Guidelines. These files are not covered by the OpenRA license, and you will be prompted to download or copy them the first time you run a mod.”；“EA has not endorsed and does not support this product.” | OpenRA 各 Mod 所依赖的原版游戏文件 | “used under the license granted by the … Guidelines” 是 OpenRA 自己的定性；EA 官方页面未检得对 OpenRA 的点名许可。 |
| OpenRA GitHub README 与 Wiki FAQ | https://github.com/OpenRA/OpenRA ； https://raw.githubusercontent.com/wiki/OpenRA/OpenRA/FAQ.md | 抓取于 2026-12-19 | README：“EA has not endorsed and does not support this product.”；GPLv3 or later。FAQ：“OpenRA is a clean-room implementation of the original Westwood engine based on reverse engineering the game-files without any disassembling, DLL injections or binary patches of the original executables.”；“Since Electronic Arts have released both C&C and RA as freeware, we mirror stripped-down versions of the game's assets separately.”；“These game assets are not covered by OpenRA's GNU General Public License. We assume the files are available for individual use and may not be put for commercial gain.” | OpenRA 引擎与其依赖资产的性质说明 | OpenRA 的自我描述；EA 未确认其“clean-room”或免费资产再利用的定性。“may not be put for commercial gain”是 OpenRA 的假设，不是 EA 授权条款。 |

## 四、关键原文摘录

### 4.1 Franchise Modding Guidelines（Revision 2，页面日期 2025-02-27）

适用范围与总态度：

> This Policy applies to all modifications, alterations, or extensions of the C&C video games and universe, including add-ons, modified UI and new levels, maps and updates. EA does not object to your use of the C&C video games in your community Mods, provided you comply with the following guidelines.

非商业与广告：

> Your Mods must be non-commercial and distributed free-of-charge. Therefore, Mods cannot be sold, licensed, rented for a fee, nor can the Mod contain features that would support monetary transactions of any type. Mods may not be used to advertise any goods or services.

捐赠是禁止募捐的例外，但受限制：

> Mod developers are allowed to fund their development costs through donations, subject to the following restrictions:
>
> - Requests for donations must be limited to the Mod website or distribution site and not appear within the Mod gameplay itself.
> - Donors may not be provided with any in-game special advantages, such as private access to a Mod, special levels, graphical markers, special text, abilities, units, maps, etc. That is, all users must be able to play the same Mods without having to pay extra to do so.
> - Donors that are corporations, limited liability companies, partnerships, etc., cannot be listed in the credits section of a Mod; only individuals may be listed.

“商业赞助”未作为独立条目出现；文本禁止用 Mod 为任何商品或服务做广告，也禁止把公司、有限责任公司、合伙企业等捐赠者列入致谢。只有个人捐赠者可以列入。

署名与商标：

> You must include the following statement prominently at the top of your website and in at least one root-level license file in any source-code repositories for your project (e.g., a README file or equivalent): “EA has not endorsed and does not support this product.” Do not promote your Mod in a way that suggests that it’s endorsed or approved by or affiliated with EA in any manner or that it is an official product or service of EA. Do not use EA artwork, logos or trademarks (including game logo treatments, the names Electronic Arts, EA or “Command & Conquer” or the logos or names) to promote your Mod. However, you may use plain text to state that your Mod is for Command & Conquer and/or for a specific C&C game or expansion pack in the franchise (e.g., “Command & Conquer,” “Tiberian Dawn,” “Red Alert,” “Renegade,” “Generals,” and/or “Kane’s Wrath,” as applicable).

安全、完整性与下架权：

> To maintain the integrity of C&C and ensure the best possible gaming experience for our players, EA reserves the right, in its sole discretion, to revoke permission to use, distribute or make Mods at any time, to disable any Mod, and to take disciplinary action against players who take part in any of these activities.

知识产权归属与素材许可：

> C&C assets, including game code, art, music, and all other content, are and shall remain the sole and exclusive property of EA (the “C&C Assets”). To the extent any C&C Assets are used in Mods, EA grants the Mod creator a revocable, limited, non-exclusive, non-commercial license to use the C&C Assets solely in connection with, and as a part of, the Mod and subject to the terms of this Policy. Your Mod must not include any music files from any C&C games. EA reserves the right, in its sole discretion, to revoke this license at any time.

与 GPL 及其他 EA 规则的关系：

> These guidelines supplement and don’t supersede any other EA rules that apply to your Mod, including the GPL license terms and conditions under which we have distributed both our C&C Remastered Collection DLL source code and source code of some of our other C&C games, and the EA User Agreement, which are specifically incorporated into this Policy. In the event that the terms of this Policy are in conflict with the terms of these other EA rules, the terms of this Policy will supersede and govern. For clarity, Mods constitute “UGC” as that term is defined in our EA User Agreement.

结尾声明：

> Please remember that EA does not pre-screen, endorse, or specifically support any C&C Mod. Please use Mods with caution and understand there may be a risk.

关于文本未回答的问题：Guidelines 没有出现“remake”“web client”“standalone”“total conversion”等专门定义；它把适用对象写成对 C&C 电子游戏及宇宙的 modifications、alterations、extensions，并以“your use of the C&C video games in your community Mods”为前提。文本也没有明示 Mod 作者必须先拥有游戏；明确写“you must own the game”的是各源码仓库 README 中关于使用编译二进制的内容。

### 4.2 Modding FAQ 的适用范围与限制

FAQ 的“Where can modders access source code released by EA?”列出五款完整源码游戏：C&C Red Alert、C&C Tiberian Dawn、C&C Renegade、C&C Generals、C&C Generals - Zero Hour；同时列出 `CnC_Modding_Support` 的源文件，以及《C&C Remastered Collection》的 DLL 源码（GPL，位于游戏安装目录的 `SOURCECODE` 文件夹和 GitHub）。

FAQ 对重制版允许的修改内容写明：

> User maps, custom units, gameplay logic, and data can be modified, and art and audio can also be replaced.

FAQ 对重制版 Mod 的运行范围写明：

> For the Command & Conquer Remastered Collection, mods will only work in single player Skirmish and single player Custom Missions. Certain mods may also be compatible with single player Campaign missions.

对 2025 年新增 Workshop 的其他标题，FAQ 说支持用户地图和自定义任务，内容能上传到 Workshop 的范围因标题而异；这些标题列的是 Renegade、Generals 与 Zero Hour、C&C3 Tiberium Wars 与 Kane’s Wrath、C&C3 Red Alert 3 与 Uprising、C&C4 Tiberian Twilight。红色警戒 2 与尤里的复仇不在这些名单中。

FAQ 的“How do I upload a mod to the Steam Workshop?”说明重制版的推荐上传工具是一款第三方免费工具，EA 注明：

> This tool is unsupported and not developed by EA. Please use this tool with caution.

首次提交者须在浏览器登录 Workshop 并同意 Steam Workshop license agreement 的 Terms and Conditions。Workshop 的空间、分发与订阅条款属于 Valve 的规则，不来自 EA 的 GPL 或 Mod Guidelines；EA 2025 年公告另称，原创作者应有权决定其内容是否及如何在 Steam Workshop 分发。

### 4.3 GPLv3 与 LICENSE.md 的附加条款

各仓库 LICENSE.md 开头对授权对象的表述：

- `CnC_Red_Alert`：“Electronic Arts Inc. has released the source code for Command & Conquer Red Alert under the GPL V3 license below, with additional terms at the bottom.”
- `CnC_Tiberian_Dawn`：“…has released the source code for Command & Conquer under the GPL V3 license below, with additional terms at the bottom.”
- `CnC_Renegade`、`CnC_Generals_Zero_Hour` 使用同样的“source code … under the GPL V3 … with additional terms”句式，分别点名 Renegade、以及 Generals 与 Generals Zero Hour。
- `CnC_Remastered_Collection`：“Electronic Arts Inc. released only TiberianDawn.dll, RedAlert.dll and the Command & Conquer Map Editor and their corresponding source code under the GPL V3 below, with additional terms at the bottom.”
- `CnC_Modding_Support`：“Electronic Arts Inc. has released the contents of this repository (https://github.com/ElectronicArts/CnC_Modding_Support) under the GPL V3 license below, with additional terms at the bottom.”

六份 LICENSE.md 均嵌入完整 GPLv3 正文，并在末尾列出相同的“ADDITIONAL TERMS per GNU GPL Section 7”。附加条款全文较短，要点如下：

1. 不授予商标或形象权：“No trademark or publicity rights are granted. This license does NOT give you any right, title or interest in "Command & Conquer" or any other Electronic Arts trademark. You may not distribute any modification of this program using any Electronic Arts trademark or claim any affiliation or association with Electronic Arts Inc. or its affiliates or their employees.”
2. 分发必须带版权声明与条款：“Any propagation or conveyance of this program must include this copyright notice and these terms.”
3. 承担合同责任时须赔偿 EA：“If you convey this program (or any modifications of it) and assume contractual liability for the program to recipients of it, you agree to indemnify Electronic Arts for any liability that those contractual assumptions impose on Electronic Arts.”
4. 不得歪曲来源：“You may not misrepresent the origins of this program; modified versions of the program must be marked as such and not identified as the original program.”
5. 免责声明：在适用法律允许的最大范围内按“AS IS”提供、不附任何明示或默示担保，并限制默示担保、适销性、特定用途适用性、不侵权等责任。

附加条款没有“non-commercial”“non-commercial use only”“may not charge”之类限制，也没有 EA 可撤销 GPL 授权的文字。GPLv3 正文中的相关规则原文包括：

- 第 2 条：“All rights granted under this License are granted for the term of copyright on the Program, and are irrevocable provided the stated conditions are met.”
- 第 4 条：“You may charge any price or no price for each copy that you convey, and you may offer support or warranty protection for a fee.”
- 第 7 条：“All other non-permissive additional terms are considered ‘further restrictions’ within the meaning of section 10. If the Program as you received it, or any part of it, contains a notice stating that it is governed by this License along with a term that is a further restriction, you may remove that term.”
- 第 10 条：“You may not impose any further restrictions on the exercise of the rights granted or affirmed under this License.”
- 第 12 条：“If conditions are imposed on you (whether by court order, agreement or otherwise) that contradict the conditions of this License, they do not excuse you from the conditions of this License. If you cannot convey a covered work so as to satisfy simultaneously your obligations under this License and any other pertinent obligations, then as a consequence you may not convey it at all.”

依据上述文本，可以确定三点事实。第一，LICENSE.md 的附加条款属于 GPLv3 第 7 条所列的允许类型，涉及商标与形象权限制、通知与署名保留、赔偿、来源标注和担保免责；仅从 LICENSE.md 文本看，商业使用与收费分发没有另行被禁止。第二，EA 的《Franchise Modding Guidelines》另对 Mods 规定“必须非商业、免费分发”，并自称与 GPL 等规则冲突时以该 Policy 为准。第三，GPLv3 正文对进一步限制与冲突条件有相反方向的明文规定。二者如何适用、哪项条款有效，属于法律判断，本记录只并列原文。

另需区分 GitHub 的自动识别：上述六个仓库的 GitHub API `license` 字段均显示 “Other / NOASSERTION”，但仓库内 LICENSE.md 原文写明 GPL V3 加附加条款；`CNC_TS_and_RA2_Mission_Editor` 被 GitHub API 识别为 `gpl-3.0`。判断许可内容应以仓库内 LICENSE.md/README 原文为准。

自称与其他规则冲突时优先的条款只出现在 Modding Guidelines，不在任何一份 LICENSE.md 的附加条款中。

## 五、GPL 代码与 EA 资产的权利矩阵

下表把仓库中的代码、游戏内素材和商标分开记录。“可商用”列只陈述公开文本的字面规定；其法律效力与文本冲突不在本记录中裁决。

| 客体 | 公开文本来源 | 文本允许的商业使用 | 主要条件 | 不涵盖或不确定 |
|---|---|---|---|---|
| 红色警戒 1、Tiberian Dawn 的恢复源码 | `CnC_Red_Alert`、`CnC_Tiberian_Dawn` 的 LICENSE.md | GPLv3 正文未禁止商业使用，并允许对副本收费；附加条款未另设非商业限制 | 遵守 GPLv3：分发时提供对应源码、保留许可与版权声明、修改版本作标记、整体按 GPL 授权等；附加条款要求保留版权声明与条款、不冒用来源、不主张 EA 关联、承担合同责任时赔偿 EA；使用编译二进制须拥有游戏 | EA Modding Guidelines 又要求 Mods 非商业并自称冲突时优先，和 GPL 的关系未决；源码不保证可直接编译；GPL 不授予商标权 |
| Renegade、Generals 与 Zero Hour 的恢复源码 | `CnC_Renegade`、`CnC_Generals_Zero_Hour` 的 LICENSE.md | 同上 | 同上；Generals 与 Zero Hour 在同一仓库、同一许可 | 同上；依赖较多旧 SDK，迁移到现代编译器需修改 |
| 重制版的 TiberianDawn.dll、RedAlert.dll 与 Map Editor 源码 | `CnC_Remastered_Collection` 的 LICENSE.md | GPLv3 正文未禁止商业使用并允许收费；附加条款无独立非商业限制 | 同上；README 要求使用编译二进制者拥有重制版合集 | 只授权这三个组件的对应源码；重制版整套游戏、引擎可执行程序、启动器、美术与音乐不在该 GPL 授权内；与 Guidelines 的冲突同上 |
| `CnC_Modding_Support` 中的 XML、Schema、脚本、着色器、地图等源文件 | 该仓库 LICENSE.md/README | GPLv3 正文未禁止商业使用并允许收费；附加条款无独立非商业限制 | 同上；仓库是“contents … under GPL V3” | 不是完整游戏引擎源码；2025-05-08 才加入 LICENSE.md；与 Guidelines 的冲突同上 |
| FinalSun/FinalAlert2 任务编辑器源码 | `CNC_TS_and_RA2_Mission_Editor` README 与 GitHub API | README 称除另有说明外为 GPLv3；GitHub API 识别为 GPL-3.0 | 保留版权与许可、披露修改等；README 要求分发时自行满足第三方库许可 | 仅任务编辑器；第三方库可能另行许可；不含 RA2/YR 引擎 |
| 游戏内艺术、贴图、模型、地图、过场视频、音效、音乐、单位配音等 EA 游戏素材（不属于上述代码仓库的部分） | Modding Guidelines“Intellectual property ownership; license from EA”段 | 不允许商业使用：许可明文为 non-commercial | 仅限“solely in connection with, and as a part of, the Mod”；遵守整个 Policy；可撤销；不得包含任何 C&C 游戏音乐文件；不得广告；捐赠只按限制进行 | 不是 GPL；文本把许可限定为作为 Mod 的一部分，独立程序或独立素材包是否属于许可范围并未明确，不能假定覆盖；EA 称可随时撤销。短视频/音效能否替换受 FAQ 与 Policy 双重约束 |
| 原版游戏的可执行程序与未开源的引擎二进制 | 商品页、EA 新闻稿、README | 未检得可商业再分发的公开许可 | 购买《Ultimate Collection》或相应商品，按 EA User Agreement 使用；README 称使用编译出的二进制须拥有游戏 | 零售许可的具体范围需查 EA User Agreement；不属于 GPL 代码 |
| EA 商标、标识、游戏名称与官方美术 | GPL LICENSE 附加条款第 1 条；Modding Guidelines“No EA affiliation” | 不授予商业性商标使用或促销使用 | 不得用 EA 商标、标识、官方美术推广或暗示背书；可在纯文字中说明 Mod 面向某款 C&C 游戏；须在网站顶部与源码仓库根级许可文件写明“EA has not endorsed and does not support this product.” | GPL 的代码许可不包含商标权；Policy 的纯文字指明用途许可不等于可以使用官方 Logo |
| Steam Workshop 用户上传内容 | EA 2025 公告、Modding FAQ、Steam 页面 | 取决于上传者自己的授权与 Valve 条款，EA 的 GPL 不自动覆盖 | Mods 属 EA User Agreement 定义的 UGC，同时受 Modding Guidelines 约束；上传须同意 Steam Workshop license agreement；EA 强调原创作者对内容分发的决定权 | 未逐条核读 Valve 的 Workshop 条款全文；workshop 订阅与平台分发规则不在本记录范围 |

## 六、红色警戒 1 与红色警戒 2 / 尤里的复仇的差异

| 项目 | 红色警戒 1（含 Tiberian Dawn 对照） | 红色警戒 2 / 尤里的复仇 |
|---|---|---|
| EA 官方游戏引擎源码 | 有。2025-02-27 起 `CnC_Red_Alert` 与 `CnC_Tiberian_Dawn` 以 GPLv3 加附加条款公开恢复源码；README 说明编译受限、需旧工具链和缺失依赖的替代 | 本次未检得。EA 官方 GitHub 组织下未检得 RA2/YR 游戏引擎源码仓库；检索 `org:electronicarts CnC` 返回 7 个仓库，无 RA2/YR 游戏仓库；检索 `org:electronicarts "Red Alert 2"` 返回 0。 |
| EA 官方重制版 DLL 源码 | 有。`CnC_Remastered_Collection` 含 TiberianDawn.dll、RedAlert.dll 与 Map Editor，2020-05-27 起提交，GPLv3 加附加条款 | 无对应重制版。Remastered Collection 内容是 Tiberian Dawn、Red Alert 及 Covert Ops、Counterstrike、Aftermath，不含 RA2/YR。 |
| 其他 EA 官方开源代码 | `CnC_Modding_Support` 提供 Renegade、Generals/ZH、C&C3 TW/KW、RA3/Uprising、C&C4 的模组支持源文件，不含 Tiberian Dawn 或 Red Alert 的引擎代码 | 仅有 `CNC_TS_and_RA2_Mission_Editor`，2024-03-05 起，GPLv3；这是 FinalSun/FinalAlert2 任务编辑器，不能据此推导游戏引擎源码已公开。 |
| Steam Workshop / 官方 Mod 工具 | 重制版合集自 2020 年起支持 Steam Workshop 的 Mod 与用户地图；FAQ 允许改用户地图、自定义单位、玩法逻辑与数据，也可替换美术和音频；Mod 仅限单人遭遇战与单人自定义任务，部分兼容战役 | 2025 年新增 Workshop 支持名单不含 RA2/YR；FAQ 的“Additional Command & Conquer titles”也只列 Renegade、Generals/ZH、C&C3、RA3、C&C4。RA2/YR 保留经典版地图/任务编辑器 FinalSun、FinalAlert2 的 GPLv3 源码。 |
| 商业发行状态（2026-12-19） | 《Ultimate Collection》包含原版 C&C、Red Alert 及相关资料片，付费；《Remastered Collection》另行付费销售，Steam 美国区当日折后 $1.99 | 《Ultimate Collection》包含 Red Alert 2、Yuri’s Revenge，付费；Steam 单列 “Command & Conquer Red Alert™ 2 and Yuri’s Revenge™”，`is_free:false`，release_date 2024-03-07；未见 EA 当前提供免费官方下载页。 |
| 适用许可 | 源码按各自仓库的 GPLv3 加附加条款；游戏素材与商标按 EA 的 Modding Guidelines 及商标规则；两套文本存在前述冲突 | 无 GPL 引擎源码可援引；若使用 EA 游戏素材制作 Mod，EA 的政策文本是“所有 C&C 游戏及宇宙”的修改均适用。独立网页客户端是否属于 Policy 所称 Mod，文本未回答；未检得 EA 的专门许可。 |

关于历史上的免费提供：Ars Technica 在 2007-09-02 的报道与 PCMag 在 2008-09-03 的报道引述 EA 公告，称 EA 分别免费提供 Command & Conquer Gold 与原版 Red Alert；OpenRA 官方 FAQ 也以“EA 已将 C&C 与 RA 作为 freeware 发布”作为其资产包做法的事实前提。但本次没有定位到可直接引用的 EA 原始活动页全文，EA 当前商品页只显示付费销售。免费发布的具体许可范围、期限及是否可再分发，在已检得文本中没有明确回答。

## 七、OpenRA 与 Chrono Divide 的公开记录

OpenRA 的代码许可与素材许可被其官方文本明确分开。引擎代码是 GPL3（GitHub README 写作 GPL version 3 or later），原版游戏素材不在该许可内，OpenRA 称其仍属 EA 财产。OpenRA 下载页说其 Mod 需要原版游戏文件，“used under the license granted by the C&C Franchise Modding Guidelines”；Legal 页措辞较弱，仅说基于 freeware 发行版的素材包是便利玩家的做法，“which we believe falls under the spirit of the … Guidelines”。这两种说法都是 OpenRA 的自我定性。OpenRA 自己在官网 About、Legal、Download 与 GitHub README 醒目标注“EA has not endorsed and does not support this product.”

本次核读的 EA 官方页面没有点名认可或授权 OpenRA，也没有检得 EA 对 OpenRA 的 DMCA 通知。EA 2025-02-27 公告点名 CnCNet、W3DHub、C&C Online 等社区将因源码发布受益，但未点名 OpenRA，也未对这些项目作许可或背书。OpenRA Wiki FAQ 把自身描述为“clean-room implementation … based on reverse engineering the game-files”，并称其镜像的是 EA freeware 发行版中剥离后的部分素材；该自我描述不替代 EA 的授权。

Chrono Divide 方面，本次检索 EA 官网、EA GitHub 与公开网页，未检得 EA 对它的官方认可、合作、授权或针对它的 DMCA 通知。直接抓取 chronodivide.com 返回 HTTP 403（Imunify360 bot-protection），未读到其自身 FAQ 或免责声明全文。[GIGA 的一篇报道](https://www.giga.de/games/command-conquer-alarmstufe-rot-2-so-koennt-ihr-den-strategie-hit-aus-den-90ern-gratis-im-browser-zocken--01KAXCV2G6QTK1YCH1DF3E9SVP)称 EA 似乎尚未干预该项目，这类媒体观察不属于 EA 授权、弃权或容忍的法律声明，不能据此认定获得许可。

## 八、未验证项与取证边界

1. 法律效力未决。Modding Guidelines 的“Policy 与其他 EA 规则冲突时优先”条款，能否约束依 GPLv3 使用源码的人、是否构成 GPLv3 第 7 条所称 further restriction，以及商业性使用 GPL 代码同时使用 EA 素材时的具体后果，均属于法律判断。本记录只陈列 Policy、GPLv3 第 2、4、7、10、12 条与附加条款原文。
2. 独立网页客户端、从零重写的引擎、总转换和商业回放器是否属于 Modding Guidelines 所称 Mod，EA 文本没有定义；本次未检得 EA 对这些形态的专门许可、FAQ 或执法说明。OpenRA 与 Chrono Divide 都没有检得 EA 的单独授权文件。
3. 编译可行性未测试。EA 公告称 Tiberian Dawn、Red Alert 为“fully recovered source code”，README 同时称 Red Alert 源码“does not fully compile”、Tiberian Dawn 缺核心引擎库且需从 Red Alert 仓库补齐；Renegade、Generals/ZH 也列有大量旧 SDK。没有克隆仓库、安装旧工具链或尝试构建，无法确认当前可编译程度。
4. 历史免费发布的 EA 原始页面未检得全文。2007-08-31 的 Command & Conquer Gold 与 2008-08-31 的 Red Alert 免费活动依据 [Ars Technica](https://arstechnica.com/gaming/2007/09/ea-gives-away-command-and-conquer-gold/)、[PCMag](https://www.pcmag.com/archive/download-command-conquer-red-alert-for-free-231540) 引述的 EA 公告，以及 OpenRA 官方 FAQ 的自述；EA 原始活动页的 Wayback 查询未获得免费下载页全文（抓到的 ea.com/redalert/ 2008-09-04 快照显示的是 Red Alert 3 宣传站）。免费许可的范围、是否永久、是否允许第三方再分发素材，均未验证。
5. 红色警戒 2 / 尤里的复仇引擎源码属于“本次未检得”。检索范围包括 `electronicarts` GitHub 组织公开仓库搜索；不排除 EA 在其他渠道、其他账号或未公开方式持有源码。关于“源码遗失所以未公开”的说法只见于媒体与社区转述，未采信为事实。
6. 部分时间点只有提交元数据。重制版仓库最早源码提交为 2020-05-27 UTC，EA 2020-06-05 新闻稿只说“Earlier this week”；仓库从私有转为公开的精确时刻没有核得。2025-02-27 的 EA 页面日期、GitHub UTC 提交日期与部分平台转载日期可能相差一天，本记录统一按 UTC 提交与页面标注记录。`CnC_Modding_Support` 在 2025-05-08 前的许可状态，仓库没有说明；只能确认其 LICENSE.md 在该日提交。
7. 商店价格与国际可比性。EA 页面与 Steam 数据抓取于 2026-12-19，Steam 使用美国区（cc=us）；显示的 $1.99、$6.96、$6.99 等是当日动态折扣，不保证其他地区或日期一致。未登录 EA App 客户端核对实际结算价格，只核对了公开网页。
8. Chrono Divide 的自述未读全，因网站返回 403。对其只成立“未检得 EA 官方授权/DMCA”的结论，不能推断 EA 的态度或项目素材来源的合法性。EA 官方页面检索也可能受地区化站点与搜索引擎索引范围限制，未检得不等同于不存在。
9. 未逐条核读 EA User Agreement、Steam Workshop license agreement 与 Steam Subscriber Agreement 全文；本记录只引用 Policy/FAQ 对它们的点名与援引，不能说明其中对 UGC 的具体授权范围。
