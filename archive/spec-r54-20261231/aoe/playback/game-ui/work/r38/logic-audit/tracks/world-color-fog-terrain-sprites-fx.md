# 世界观感五线逻辑一致性审计（颜色·迷雾·地形·精灵·粒子）
## 范围
依据 `work/p1-spec/` 下五份终版规范逐编号核对当前默认实现：`p1-color/SPEC-FINAL.md`（COL-01..COL-30）、`p1-fog/SPEC.md`+THIRD/FOURTH（FOG-01..FOG-05）、`p1-terrain/SPEC-FINAL.md`（TER-01..TER-20）、`p1-sprites/SPEC-FINAL.md`（SP-01..SP-36）、`p1-fx/SPEC-FINAL.md`（FX-01..FX-23，含合并条 FX-07..10）。被测实现为 `playback/game-ui/public/app.js` 及同目录 `colorlight.js`/`colorpipe.js`/`colorpresets.json`，并对照 r37 的 color/world/merge/promote 报告与 r36/world 线索。
## 被测版本
- `public/app.js` sha256 前缀 `b4812c6d6bc71f0c`（全长 b4812c6d6bc71f0c67b65bca46e5cfedc2c2e38e36f5e74330a93776a39659bd，351267 字节，4387 行），与 SCHEMA 指定 R37-MERGE2 正式默认一致。
- `public/colorlight.js` 502 行、`public/colorpipe.js` 214 行、`public/colorpresets.json` 均在只读状态下按引用核对；两 JS 文件的独立 sha 本次未另记。
- 判定口径：当前默认启动、无 URL 开关。仅 `?colorpipe=1`、`?fog=engine`、`?flm=1`、`?terrain=legacy`、`?colorlight=0`、`?grade=`、`?tint=`、`?layers=` 等显式开关后才生效者记 OPTIN；默认启用规范标为无依据/拟合/不得进正式版的近似记 CONFLICT；规范自身未解或静态无法判定记 UNPROVEN 并注明“规范未解”。
## 覆盖统计
规则总数 **113** 条（COL 30、FOG 5、TER 20、SP 36、FX 22；FX-14 不在规范中，FX-07..10 合并条按 4 个编号逐条列出）。

| 状态 | 条数 | 占比 |
|---|---|---|
| ALIGNED | 13 | 11.5% |
| PARTIAL | 37 | 32.7% |
| ABSENT | 38 | 33.6% |
| CONFLICT | 7 | 6.2% |
| UNPROVEN | 12 | 10.6% |
| OPTIN | 6 | 5.3% |

ALIGNED：COL-03、COL-23、COL-24、COL-25、TER-20、SP-02、SP-04、SP-05、SP-10、SP-11、SP-25、SP-32、SP-33

OPTIN：FOG-01、FOG-02、FOG-03、FOG-04、TER-11、SP-12

UNPROVEN：COL-04、COL-17、FOG-05、SP-03、SP-06、SP-09、SP-14、SP-35、FX-07、FX-08、FX-09、FX-10

## CONFLICT 清单（默认行为与规范相悖，或默认启用了规范明令禁止的近似）
- **COL-01**：全屏合成程序把地形色、场景色、调制色合成为一帧，光照、阴影、雾、晕影、后处理按固定次序在同一段完成  
  依据：规范COL-01；默认无统一合成：逐格贴图→乘法光照层→精灵叠画→对整幅世界画布applyPost；不存在场景/元数据/属性表面  
  代码：public/app.js:1451-1555;public/app.js:1875;public/colorlight.js:91  
  差距：缺统一合成程序及阴影、场景、雾、晕影段；COLORPIPE为opt-in
- **TER-01**：地形=颜色缓冲+属性缓冲+合成三段，三个颜色程序共用顶点输出语义  
  依据：规范TER-01/02；默认是单段2D画布：逐格贴图填充→乘法光照层→精灵叠画，无属性缓冲与合成段  
  代码：public/app.js:1451-1555  
  差距：缺三段结构
- **SP-17**：主通道pass1完整公式：黑→队→白三点色带、蒙版权重、alpha≥0.5硬切、地形光照、tint、颜色校正、damage三通道权重  
  依据：规范SP-17及§1.6；默认玩家层为近似RGB=队伍色×主图亮度/128、alpha=蒙版/255；r37/world REPORT:12,67自述与SP-17/36不一致、“不宣称已达规范”  
  代码：public/app.js:1704-1740;public/app.js:1726-1729  
  差距：规范明说近似式不得进正式版，现为默认开
- **SP-19**：阴影是独立着色程序：采阴影层一通道输出(s,s,s,s)，meta alpha奇偶决定丢弃  
  依据：规范SP-19；默认开1/4分辨率离线阴影层：黑RGBA alpha=shadow/255、画在主图前，注释自述Strength=1无偏移为未验证近似  
  代码：public/app.js:1681-1690  
  差距：与独立阴影程序/奇偶/合成阶段暗化不一致
- **SP-31**：阴影暗化在合成程序：读阴影表面alpha夹0.375再×2，CC开乘g_ShadowStrength，lerp(场景,场景×shadowColor,w)，由meta alpha奇偶决定  
  依据：规范SP-31；默认1/4离线黑alpha层在主图前绘制，strength=1无偏移自述近似；无奇偶、无g_ShadowColor lerp  
  代码：public/app.js:1681-1690  
  差距：与规范合成阶段暗化不一致

- **COL-09**：只有合成程序的像素着色器读取后处理常量；界面与单位不经过后处理  
  依据：规范COL-09/COL-21；默认applyPost把含精灵的整幅世界画布一起套五步链，单位/精灵应被排除  
  代码：public/app.js:1875-1881;public/app.js:1889-1897  
  差距：覆盖范围与规范相反（精灵被连带）；w1-r28-world-evidence 2026-12-27 15:49 复核确认，前一版记 PARTIAL 已更正  
- **COL-21**：颜色校正只作用于合成程序：界面（HUD）与精灵不经过它  
  依据：规范COL-21；界面不受影响一项符合，精灵被整幅画布后处理覆盖  
  代码：public/app.js:1875-1888  
  差距：精灵被连带；界面/血条顺序符合  

## 重点 PARTIAL / ABSENT 清单
- **COL-02**（PARTIAL）：光照色=散射项×光照贴图第一通道+环境项+基础项，作用于地表  
  依据：规范COL-02；colorlight.lightColour为三项式且仅乘到地形画布；DIFFUSE[1.25,1.10,1.00]、AMBIENT[.30,.30,.35]、BASE[.05,.10,.15]无规范给定值  
  代码：public/app.js:1553-1554;public/colorlight.js:71-72  
  差距：三项常量无原版依据；未进入统一合成；精灵另用系数
- **COL-07**（PARTIAL）：后处理固定五步：亮度守恒饱和→对比度→亮度乘→色调混合→截断，由颜色校正开关门控  
  依据：规范COL-07；默认applyPost用Default常量.99/1.01/.95，tint_factor=0，γ=1恒等；仅末尾一次clamp，无逐步sat；作用于整幅世界画布  
  代码：public/app.js:1875-1877;public/colorlight.js:91-152  
  差距：缺逐步sat；色调/伽马不按开关；常量为代码写死
- **COL-08**（PARTIAL）：伽马exp(log(abs(c))×g_OptionGammaIntensity)不受颜色校正开关门控  
  依据：规范COL-08；公式存在但gammaIntensity写死1.0恒等，从未以非1值执行；无选项到参数的换算  
  代码：public/colorlight.js:131-152  
  差距：gamma固定1；未实现选项驱动
- **COL-16**（PARTIAL）：颜色配置由19套预设之一驱动；Default含43字段全套数值  
  依据：规范COL-16；默认仅饱和.99/对比1.01/亮度.95/色调因子0四项写死，与Default一致，其余40字段未实现；未读colorcorrection配置  
  代码：public/app.js:14-23;public/colorlight.js:91  
  差距：仅4字段且写死；无预设加载
- **COL-28**（PARTIAL）：合成输出后没有第二段sRGB转换；唯一曲线为选项gamma  
  依据：规范COL-28；applyPost未再插sRGB转换；但网页最终写入浏览器sRGB 2D画布，不存在UNORM中间表面  
  代码：public/colorlight.js:91-152;public/app.js:1875  
  差距：交换链格式未证(COL-U-01)；浏览器色彩空间未处理
- **TER-03**（PARTIAL）：可见度与光照属性只依赖归一化地图坐标采样  
  依据：规范TER-03；光照贴图按世界投影/屏幕网格栅格化，与地图归一化UV不是同一路径；无属性纹理  
  代码：public/colorlight.js:32-60;public/app.js:1506-1515  
  差距：无属性缓冲；光照UV路径不同
- **TER-07**（PARTIAL）：单层：一次各向异性采样、原样输出、不透明实心，不参与光照/雾/描边  
  依据：规范TER-07；UV模式按terrainType连续贴图不透明填充（各向异性未证），但默认colorlight光层叠乘其上（单层本不参与光照）  
  代码：public/app.js:1533-1534;public/app.js:1553-1555  
  差距：单层被施以光照贴图；无各向异性采样
- **TER-11**（OPTIN）：可见度两通道各−0.5，按1.5/5（边界开）或2/2映射夹0–1；光照取红绿通道  
  依据：规范TER-11；R30_FOG含可见度曲线，仅?fog=engine载入；默认无属性缓冲，光照用自定义lightmap  
  代码：public/app.js:287-365  
  差距：默认关；未与光照接口衔接
- **TER-14**（PARTIAL）：高度=(elevLevel+形状核)×0.4082483；每格3×3顶点、16项形状表、四角掩码×0.8426970  
  依据：规范TER-14；默认用(elev+TER_K[shape](0,0))×0.4082483得每格单高度与网格顶点、屏幕抬升；无形状四角高度表、×0.8426970、3×3细分  
  代码：public/app.js:1479-1515;public/colorlight.js:18-31  
  差距：缺形状四角高度、0.8426970与3×3顶点
- **TER-15**（PARTIAL）：顶点UV由CPU：u=(fmod(列,10)+偏移)/10，v=(fmod(行,10)+偏移)/10，每10格重复  
  依据：规范TER-15；UV模式用DOMMatrix令2048px贴图每10格(2048/204.8px)重复，默认开；无显式fmod与格内偏移  
  代码：public/app.js:1461-1468  
  差距：无显式格内相位；mip/相位按未解处理
- **TER-19**（PARTIAL）：崖壁是独立图形对象（type10、ownerId0、57条、23–25朝、绘制层2、本场18个spriteId1575）  
  依据：规范TER-19；代码无崖壁专用分支，崖壁作为世界精灵表条目走通用绘制；页面按drawLevel准入与排序（dl取ws[5]，升序）  
  代码：public/app.js:1165-1171;public/app.js:1581;public/app.js:1614  
  差距：未运行验证18个崖壁对象进入默认drawList
- **SP-01**（PARTIAL）：SLDX v4逐帧存画布宽高、热点、图层掩码与五层（主图、阴影、未解层、受损层、玩家色层）  
  依据：规范SP-01/SP-32；网页图集只有主图、阴影、玩家色掩码三层，无受损层、0x04层、元数据层  
  代码：public/app.js:932-995;public/app.js:1662-1740  
  差距：缺两层
- **SP-07**（PARTIAL）：绘制次序：绘制层级→屏幕纵深→对象内次序（主体60/旗90）→对象编号→展开序号  
  依据：规范SP-07；默认五级sort按dl、depth、order、实体id、idx，dl取ws[5]；遮挡缓冲/资源编号分桶未实现（规范称CA侧与状态，部分已证实）  
  代码：public/app.js:1614;public/app.js:1581-1597  
  差距：缺遮挡缓冲与资源编号排序
- **SP-08**（PARTIAL）：精灵定位=投影点+按比例偏移−锚点×比例；比例取原版unitTexScale等常量  
  依据：规范SP-08与§1.6：锚点定位一致；缩放比例引用CA侧配置，原版unitTexScale常数待验证(U-04)  
  代码：public/app.js:1254-1260  
  差距：原版缩放常数未证
- **SP-13**（ABSENT）：SLD受损层是另一张位图：伤害强度>0时由着色程序按三通道权重clamp0.65乘法变暗，非叠色、与火焰无关  
  依据：规范SP-13；图集无受损层，代码注释“damage/unknown04 are not drawn”  
  代码：未找到;public/app.js:932  
  差距：缺受损层与着色
- **SP-16**（PARTIAL）：队伍色与描边色为两组各9个float色，启动时写入着色常量  
  依据：规范SP-16；网页仅用JSON派生teamColors的RGB，经离线烘焙/运行时着色；无浮点9色表，无描边色  
  代码：public/app.js:941-942;public/app.js:1724-1729  
  差距：无内置表与描边色
- **SP-21**（PARTIAL）：主图alpha硬切：<0.5丢弃、≥0.5置1；半透明只在描边/阴影  
  依据：规范SP-21；图集RGBA直接drawImage常规alpha混合，无0.5阈值硬切  
  代码：public/app.js:1743  
  差距：无alpha硬切
- **SP-24**（PARTIAL）：建造中=foundation_精灵（frameNum1,facetNum3），进度约1/3、2/3时facet 0→1→2，完工切成品，不逐帧淡入  
  依据：规范SP-24；依赖回放活动精灵表提供foundation_与facet，客户端无进度→facet推算  
  代码：public/app.js:1556-1610  
  差距：未证facet推进与切换
- **SP-36**（PARTIAL）：队伍/描边色两套来源：内置9×float4表与spritecolors.json（数值不同）；绘制时附亮度alpha并整套写常量，最终采用哪套未解  
  依据：规范SP-36；网页用JSON导出TeamColors的RGB，无内置表、描边色、亮度alpha槽与运行期切换  
  代码：public/app.js:941-942;public/app.js:1724-1729  
  差距：只有JSON RGB一路
- **FX-02**（PARTIAL）：PS先深度比较再图集色×顶点色：深度UV、解码((R·65280+G·255)·0.000015+B·255)·0.030303、v3.y≥解码保留  
  依据：规范FX-02；fxParticleDepthUV/Decode/Pass/Color纯函数存在；未接入绘制  
  代码：public/app.js:506-517  
  差距：纯函数未接入绘制路径
- **FX-11**（PARTIAL）：火星片元按屏幕线段距离平方衰减：t=clamp(dot(a,b)/dot(b,b))、closest=a+t·b、d=len(v1.zw−closest)、fade=1−(d/(1−v1.x))²  
  依据：规范FX-11；fxEmberVS/fxEmberFade/fxEmberColor纯函数；未接入绘制  
  代码：public/app.js:545-571  
  差距：纯函数未接入绘制路径
- **FX-17**（PARTIAL）：轨迹步三型：等待倒计时、随机帧、活动型进度/淡入/寿命/相位/速度sin-cos/当前帧写绘制列表  
  依据：规范FX-17；fxTrajElapsedMs/DurationProgress/WaitCountdown/PickFrame/Life等纯函数；未接入  
  代码：public/app.js:584-597  
  差距：纯函数未接入绘制路径

## 其余明细
全部逐条结论、代码位与差距见同目录 `world-color-fog-terrain-sprites-fx.tsv`（7 列，每规则一行）。其中 ABSENT 行的 impl_ref 保留 `未找到` 或指向 `colorpipe.js` 中未接入的纯函数，PARTIAL 行均为默认路径已存在但不完整或以近似替代的条目。

## 未核对说明与局限
- 纯静态只读核对，未启动浏览器/游戏，未修改 `public/` 下任何文件；运行时行为（R33_LIGHT 的 WebGL 路径是否成功、r33LightApplied 实际为真等）未实机验证，按代码路径推断。
- `app.js` 4387 行未逐行通读，只精读与五线相关的区段（前 70 行开关、425–480 FLM、660 地形贴图、764–776 光照系数、932–995 图层、1158–1175 崖壁准入、1245–1260 玩家层合成、1450–1569 地形/光照、1676–1750 图层绘制、1860–1898 后处理/雾、3836–3960 开关）。`colorlight.js`、`colorpipe.js` 全文读过。
- 提示中列出的 `r30/wave1/r30-color|r30-fog|r30-terrain|r30-sprites/REPORT.md`、`r33/**`、`r34/**`、`r35/**`、`r36/world`、`r37/world2`、`r37/color/ACCEPTANCE-distance-fog.md`、`r30` 各 REPORT 未逐一重读，主要依据 `r37/world/REPORT.md`、`r37/color/REPORT.md`、`r37/merge/REPORT.md`、`r37/promote/PROMOTION.md` 与现行代码本身；这些历史报告若与代码现状不一致，以本次读到的代码为准。
- 未逐一核对 `public/colorpresets.json` 与 `public/index.html` 的哈希；仅确认其被加载/引用。
- 规范本身未解、无法静态判定的条目：COL-28（交换链格式 COL-U-01）、COL-17（参考机选项映射）、FOG-05（调色表运行期数据）、FOG-02 语义命名、SP-03、SP-06、SP-09、SP-14、SP-35、FX-07..10（仅 CA 参考）；另有 TER-14 形状核语义 U1、TER-15 相位/mip U2、TER-19 崖壁逐对象绘制未实测，已分别写进行内 gap。
- 判定边界：`colorpipe.js` 中已有但未被 app.js 任何路径调用的规范纯函数（shadowWeight/mixScene/vignette/bloomKernel/bloomTaps/downsample4/waterColour/lmBranch 等）按“默认路径没有实现”记 ABSENT，并在 evidence 注明其存在；`?colorpipe=1` 实际仅接到 postChain（COL-07/08/09 的试验）与地形光照，未接到 COL-10/11/13–15/26/29/30。
- `SP-12` 的火焰默认关（OPTIN）；`SP-19/31` 与 `SP-17` 的近似层默认开（CONFLICT），依据 r37/world REPORT 自述“不宣称已达规范”与规范 §1.6 的“不得以试验开关进入正式版”口径。
