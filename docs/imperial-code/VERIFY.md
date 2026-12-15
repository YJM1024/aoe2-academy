# 法典如何复验

**范围**　下文记录原调研包的复验方法与历史结果。现行 [CHG-SCOPE-03](SCOPE.md) 和 V0.1 设计需独立复核，不继承本页旧裁决。脚本核对现行范围引用、十个阶段顺序、冻结的研究包和自带的 F07 桌面案例。墨线定位兼容性另按第 2 节复核。不能由此证明任何产品行为。脚本只读，不联网。使用 Python 3.10 及以上，验证环境为 Python 3.12。

## 1 运行离线检查

在解压后的本目录执行下列命令。仓内路径为 `docs/imperial-code`。

```sh
python3 -B verify.py
python3 -B verify.py --case examples/consistent.json
python3 -B verify.py --case examples/missing-e2.json
```

前两条期望退出 0。第三条**必须退出 1**，指出 G2 漏派 tech.E2。它模拟所有已派任务都呈现通过但遗漏重演的假成功。本程序按固定练习校验，案例无法自己缩小必跑范围。完整检查见 [verify.py](verify.py)。不把破坏测试的预期拒收计为正例。

在有冻结原计划的仓内可额外执行 `python3 -B verify.py --source ../../BUILD-PLAN.md`。核对固定哈希、原行位置、阶段、名称、场景和依赖。版本变化须审查差异，不能直接刷新哈希。

**读数边界**　程序检查包内相对链接、显式锚、主题编号、链接计数、冻结条目、依赖和结构约束。不会访问外站或判定资料是否仍然有效。案例用固定符号模拟身份，无法发现写着同一标识但实际发生造假的文件。未实现运行签名、业务断言、自动放行、正式 RTM 服务或通用 SDD 引擎。G1 设计、G3 真实实现、G5 独立性与 G6 部署等仍需相应的人和实证。

## 2 复核墨线 Next 兼容性

以[固定来源 78d19e2](https://github.com/YJM1024/moxian-framework/tree/78d19e27e9f09cdf30ed4ad827ba00bc9a586451/moxian-next)的 0.1.3 为实验对象。需有读取来源的权限。核心规范和上节离线检查均不依赖它。

在含 `BUILD-PLAN.md` 的项目目录运行，令 `NEXT` 指向上述源码中 `moxian-next` 的绝对路径。

```sh
PYTHONPATH="$NEXT" python3 -B -m sdd contract 'BUILD-PLAN.md#ref-F07'
PYTHONPATH="$NEXT" python3 -B -m sdd contract 'docs/imperial-code/trace/clauses.md#ref-F07'
PYTHONPATH="$NEXT" python3 -B - <<'PY'
import csv
from sdd.contracts import section
with open('docs/imperial-code/trace/baseline.csv', encoding='utf-8') as f:
    ids = [r['ID'].split('.')[1] for r in csv.DictReader(f)
           if not r['ID'].startswith('release.')]
for file in ['BUILD-PLAN.md', 'docs/imperial-code/trace/clauses.md']:
    found = 0
    for uid in ids:
        try:
            _, body = section(f'{file}#ref-{uid}')
        except ValueError as exc:
            if '匹配到 0 个章节' not in str(exc):
                raise
        else:
            if not body.startswith(f'## {uid} '):
                raise ValueError(uid)
            found += 1
    print(file, found, len(ids))
PY
```

原表 HTML 锚处在表格行内，第一条退出 1 属于预期。新视图每条有标题和相邻锚，第二条退出 0。第三条分别得到 0/153、153/153。技术到产品的反向关系也与产品到技术的 223 条边一致。视图只用于查阅，不覆盖原文。

**工具自测**　在 Next 源码目录，用已核验与源码相符的同版 wheel 安装到隔离环境后，设置 `SDD_INSTALLED_CLI` 指向该环境的 `bin/sdd`，运行 `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests`。初次未提供入口时跳过安装检查。补齐后共 40 个测试通过。复跑需对应版本的源码与工具安装，项目包不附其软件或个人目录。

## 3 原调研包独立复核

由未参与编写的复核者在无历史对话条件下审查核心规范、模板、专项与范围表，并用新题 F76 试走撤权，结论为有条件通过。此后做了以下修订。

| 发现 | 修订与复验位置 |
|---|---|
| SUP-03 漏列动画 | 补齐七项，另按用户更新记录原创媒体与历史比对的分界，见[浏览器方案](BROWSER.md) |
| T5–T7 未示范 | 增补[合成拒收、未部署与换人恢复](EXAMPLE.md)，明确真实证据缺失 |
| B3 并发与互斥的资源口径不清 | [SUP-04](trace/README.md) 保留 100 与 80 的反例，旧文逐字保留 |
| R 场景锚点和残留摘要 | 加显式锚点，清理无目标的“详见”。结构检查覆盖目标与来源 |

复核抽查了 Xbox、CaptureAge、GitHub 的公开说明与更新示例。没有验证所有外链、历史试点、游戏重演或正式发布。第二轮独立复核确认四处修订，审阅新增规划与验证程序，复跑包内正反例均符合预期。仓外原表与 Next 兼容实验由编写者复验。最终补充的首批派工草案、历史视图提示和本节复核记录由编写者自检。以上均不能替代产品独立验收。

## 4 原调研包检查结果

**补充核对**　[构建号台账](trace/replay-builds.csv)单独核对 103 个唯一构建号、来源定位、四个补充编号和未签收标记。离线脚本只检查结构。本次另读取社区清单的固定提交与默认分支，逐行对照 99 个编号，核查四个补充来源，核对走位专项在规划与验收中的引用。新增的开源调查和移动专项由编写者核对，不在初版独立复核结论内。未取得或测试 103 个游戏程序。

包内正例、18 次故障注入和单独的漏派反例在各自预期位置得到判定。包括范围错置、缺负责人、漏派、换局、错误输入类型、过期候选、错连测试、未命中、跳过、证据冲突、未知结论、断档、自审和旧决策。仅演练元数据。原始台账包含 80 个产品项、73 个技术项和 6 项整体验收。另列 9 项补充与细化。**没有为任何产品项签收。**
