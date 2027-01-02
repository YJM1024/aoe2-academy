# 收报缺失和已知迟释放同时发生时的验收

T109 · bf2f374027a41a067890b6080a6b9883caae493842c75ee721ed203472810467 · 原始观察来自 r3sets。主会话在 009 目录另取八组，只读复现，不改开发输入。

- 对 G1 的同一外路，假设题目及其各项数据已重新获准独立计算，缺收报不能给出确切首动与余量。已证释放不晚于 1518000 时仍不能确认机会。只要释放再迟 1 毫秒，单凭这一项就足以排除按期。没有新许可时仍先停读，不按此例重问或签发。
- [10A 的 judge](../../../snapshot/specs/009-history-design-review/10-cross-match/10A.py) 与 [11D2 的 qualify](../../../snapshot/specs/009-history-design-review/11-knowledge/11D2-field.py)逐组一致。[W03](../../../snapshot/specs/009-history-design-review/13-product/index.html) 的 timingFacts、routeValue 分开判下界和精确值。只要下界已越线，就显示至少晚多久，同时保留缺证。这里只核页面公式，未声称输入框能填任意毫秒。
- [M07 练习](../../../snapshot/specs/009-history-design-review/13-product/13B1-research.md)的 [observe](../../../snapshot/specs/009-history-design-review/13-product/13B1-research.py) 用于登记的合成表，late 与 withdraw 分题。用单个变体核对无冲突。把两个变化同时塞给局部函数时，第七、八行均返回未知，三个汇总值恰与否决相同。它不提供正式资格判定，不应用于一般组合。M07 没有登记这组双改读件。
- **开发验法**　交研究服务按 [10 的出站协议](../../../snapshot/specs/009-history-design-review/10-cross-match/exchange.md)取有权原件，复用 10A 条件，逐行比较资格、原因、成员与来源，再算三率。不要为修补演示而把「缺报」统一当成「不合格」。若支持新增组合，先补登记、许可和重签，再验证本表、撤权及还原。最低限度应验最后三行。现有正式判据一致，局部函数的使用限制在验收入口注明。

```python
from runpy import run_path
a=run_path('10-cross-match/10A.py')
k=run_path('11-knowledge/11D2-field.py')
b=run_path('13-product/13B1-research.py')
v=b['BASE']
r={name:b['observe'](row) for name,row in v.items()}
for t in [v['a']['receipt'],None]:
    for f in [1512000,1518000,1518001,1522000]:
        z=a['judge'](t,f,1560000,42000,True,'open')
        m=k['qualify'](t,f,1560000,42000,'open',0,'Y')
        q=b['observe'](dict(v['a'],receipt=t,free=f))
        assert z['eligible'] is {'Y':True,'N':False,'U':None}[m[0]]
        assert (z['eligible'] is not q[0]) == (t is None and f>1518000)
        print(t,f,z['reason'],m[0],q[0],b['scores'](dict(r,a=q)))
```

依次为送达、释放、研究判因、知识资格、练习单函数资格和其汇总分子分母。毫秒制，Y 有，N 无，U 未知。

```text
1512000 1512000 ELIGIBLE Y True [[4, 6], [3, 5], [3, 6]]
1512000 1518000 ELIGIBLE Y True [[4, 6], [3, 5], [3, 6]]
1512000 1518001 TOO_LATE N False [[4, 5], [3, 4], [3, 5]]
1512000 1522000 TOO_LATE N False [[4, 5], [3, 4], [3, 5]]
None 1512000 PREFIX_GAP U None [[4, 5], [3, 4], [3, 5]]
None 1518000 PREFIX_GAP U None [[4, 5], [3, 4], [3, 5]]
None 1518001 TOO_LATE N None [[4, 5], [3, 4], [3, 5]]
None 1522000 TOO_LATE N None [[4, 5], [3, 4], [3, 5]]
```
