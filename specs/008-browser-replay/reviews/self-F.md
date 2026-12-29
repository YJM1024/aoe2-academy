# 15F · 作者自查与专题内审

**008 r1 · T012、T015 · US3 · FR-007 · SC-003 · 2026-12-27**

本次核到合成数据、视听规则及一份原创静态样片，可送 T016 非作者独审和 D、E 联审。二级美术 replay_f/field 手绘 [SVG](../prototype/field.svg) 的笔触、形状和逐格布局，用临时脚本校对、展开格组。15F 负责人 replay_f 写 [media.md](../media.md)，独立于排版脚本重算地表和事件，检查三种画面。两人均属于制作组。

## 检查、发现与返工

- 初拟与 15E 交换过两套图幅，确认只用 1120×600、格 104×52、每级高 12。复位基准纵坐标是 296，不能用 300。补明顶端 8 单位的适配空间后，照 [scene.md](../scene.md) 重算。两镜 560×304，中心分别 [5.5,3.5]、[2.5,2.5]，1 倍时斥候脚依次在 (280,152)、(332,204)，工坊脚在副镜 (280,146)。主镜点 (280,143) 对应躯干内局部 (0,−18)。
- 初渲中苇丛相似，水陆交界重复，沙洲在浅水里不够连贯。美术调整苇丛轮廓与疏密，加入湿石、砂岸和连续浅滩。复看全图、U、V，近岸笔触没有穿过未探格，远岸不烙入当前岸线。工坊和斥候脚点处地表明确，没有固化单位或资源读数。
- 本机第一次在沙箱内启动无头 Chrome 中止。获准后以临时隔离配置离线复验，页面请求拦截、静音、无外链。终版重新渲染，三份页面各有 96、56、72 个有效地形组，引用丢失、空宽画笔、页面脚本错误和外部页面请求均为 0。仅核地表，没有接入 H 的动态场景。
- 逐段与 [15D](../playback.md)、[15E](../scene.md)、[15C](../engine.md) 交叉核对。补清正放遇缺窗停在 3999 与主动定位清场的差异，区分 s03 已授权字幕和零次待发提示。媒体不可从简略回执推整段动作。补记邻接裁剪及外台沿，细化有实面的命中区与替代规格。

## 逐项结果

|输入和预期|本次实得|
|---|---|
|[world.json](../contracts/world.json) 逐格重取原点、地形、格高、四边邻格和顺序。未探不用原格高|96 格顶点与平移逐格吻合。65 草、14 苇、7 浅、10 深，8 格高地。8 段高差、20 段外框、18 段水岸无错配。46 个标识无重复，引用全部内部有效。XML 未见外部图像、脚本、文字、媒体、动画或事件处理器|
|分别制作全图与两份临时投影，删去未探格和失去依据的墙面或岸线，再加零高素面与已探静态纹理|U 保留列 0–6，现见、记忆、未知分别 48、8、40 格。V 保留列 3–11，分别 64、8、24 格。1120×600 夜蓝底下，两份均只在准许的一侧出现高台。该检查不验证生产权限和分发隔离|
|按 [15A 恢复顺序](../proof/state.md) 从首帧逐项替换，按脚点和阶段核原型应取姿态|7#1 后续五个落脚点依次 (534,257)、(560,270)、(586,283)、(612,270)、(638,257)。1750 三组朝向 90°、90°、0°。2500 为 idle。建筑进度 25、50、75、100，1450 工人转 idle。未提供足底接触或劳动相位，文档按示意定格|
|事件与媒体取受众交集，按 [会话顺序](../contracts/session.json) 读 s03、d6、d7、s11、s12|U 两条，V 三条，all 四条。跳到踏水组有字幕无触发，1450 仅 hammer，1500 无新单次声，清斥候选中和活对象，末见年龄 500 毫秒。4000 无媒体而且状态未知，5000 新代未选。此处只核逻辑回执|
|另授 all 做跨块两圈，再改端点。另复制材料只改媒体受众，再把转向提前一组|以 1000/1 起、2650/1 止，每圈 hammer、pivot、halt 各一次。改从 1000/0 起每圈多一次 splash。只把 U 加入转向提示受众仍被事件受众挡住。将 turn-start 改到第 2 组，原转向时刻断言不再成立。正式样例未改|
|按文档走查反向、重入、静音、减动、缺件、错版和失权|单次和持续声分判，重入恢复合法相位或静态姿态。无动作证据不给插值。失视撤该代实时表现，受控失联先清场。FG-01 的下令、受理和实启不获 SG-02 图声。这一行未跑播放器|

**核对版本。** 终版文件 SHA-256 前 16 位为 `field.svg 739253d59c744255`、`media.md 3459fd5e7aca0946`，输入为 `world.json 1f08f709460f97ea`、`session.json 941ac43a79937719`。以主会话冻结清单作整批依据。

## 可复制核算

在仓库根目录用 Python 3 运行下段。这里以内部源行核 S1 正常样例的可见提示，四条提示在各自获准轨上恰好没有前序隐组。一般材料须先重编本域前缀。形态和姿态另按 15A 逐事件复算。查视觉时按 15F 第 2 节先制投影再渲染，切勿把全卷当成 U 的分发包。

```python
from pathlib import Path
from xml.etree import ElementTree as ET
from collections import Counter
from copy import deepcopy
import json, re
d = Path("specs/008-browser-replay")
w,s = (json.loads((d/"contracts"/n).read_text()) for n in ("world.json","session.json"))
m=w["map"]
src=(d/"prototype/field.svg").read_text()
root=ET.fromstring(src)
ns="{http://www.w3.org/2000/svg}"
assert root.get("viewBox")=="0 0 1120 600"
ids=[a.get("id") for a in root.iter() if a.get("id")]
assert len(ids)==len(set(ids))==46
assert set(re.findall(r'(?:href="#|url\(#)([^")]+)',src))<=set(ids)
groups=root.findall(ns+"g")
order=sorted(((x,y) for x in range(12) for y in range(8)),key=lambda z:(sum(z),z[1],z[0]))
assert len(groups)==len(order)==96
counts=Counter()
for g,(x,y) in zip(groups,order):
    terrain=m["rows"][y][x]
    h=int(m["height_tiles"][y][x])
    assert [g.get("data-"+k) for k in ("x","y","terrain","h")]==[str(x),str(y),terrain,str(h)]
    u,v=456+52*(x-y),36+26*(x+y)-12*h
    assert g.find(ns+"path").get("d")==f"M{u} {v}l52 26-52 26-52-26Z"
    assert g.find(ns+"g").get("transform")==f"translate({u} {v+26})"
    expected={"edge":[],"rim":[],"shore":[]}
    for key,i,j in [("x",x+1,y),("-x",x-1,y),("y",x,y+1),("-y",x,y-1)]:
        if not (0<=i<12 and 0<=j<8):
            if key in ("x","y"):expected["rim"].append(key)
            continue
        if key in ("x","y") and h>int(m["height_tiles"][j][i]):expected["edge"].append(key)
        if terrain in "~=" and m["rows"][j][i] not in "~=":expected["shore"].append(key)
    for kind,keys in expected.items():
        a="data-"+kind
        assert sorted(keys)==sorted(q.get(a) for q in g.iter() if q.get(a))
        counts[kind]+=len(keys)
assert counts=={"edge":8,"rim":20,"shore":18}
def cues(data,o):
    events={e["id"]:e for e in data["events"] if o in e["audience"]}
    return [((events[a["event"]]["at_ms"],events[a["event"]]["prefix"]),a["cue"])
            for a in data["media"] if o in a["audience"] and a["event"] in events]
a,b,c,t=((1000,1),"splash"),((1450,1),"hammer"),((1750,3),"pivot"),((2500,1),"halt")
assert [cues(w,o) for o in ("U","V","all")]==[[a,b],[a,c,t],[a,b,c,t]]
def loop(l,r):
    return [cue for at,cue in cues(w,"all") if l<at<r]
assert loop((1000,1),(2650,1))*2==["hammer","pivot","halt"]*2
assert loop((1000,0),(2650,1))==["splash","hammer","pivot","halt"]
mut=deepcopy(w)
next(k for k in mut["media"] if k["id"]=="m-turn")["audience"].append("U")
assert cues(mut,"U")==[a,b]
next(k for k in mut["events"] if k["id"]=="turn-start")["prefix"]=2
assert cues(mut,"V")!=cues(w,"V")
r={z["in"]["request"]:z["out"] for z in s["sg"] if "in" in z}
x,y=[z["push"] for z in s["sg"] if "push" in z]
assert r["s03"]["media"]==[] and r["s03"]["caption"]=="斥候在浅滩踏水"
assert x["media"]==[{"cue":"hammer","caption":"工坊完工"}] and y["media"]==[]
assert "7#1" not in y["scene"]["objects"] and y["selection"]==[]
assert y["at_ms"]-y["scene"]["last_seen"]["7#1"]["at_ms"]==500
assert r["s11"]["status"]=="gap" and r["s11"]["media"]==[]
assert "7#2" in r["s12"]["scene"]["objects"] and r["s12"]["selection"]==[]
print(len(groups),dict(counts),[len(cues(w,o)) for o in ("U","V","all")])
```

**仍待验证。** H 实操中的足点与遮挡、动作切换、图声同步、浏览器拒绝有声后的可达性、键盘和读屏、真实供给、授权隔离、素材使用许可、听辨、双机和逐件制作质量均未由本次核算证明。无音频外放、无生产开发、无发布。
