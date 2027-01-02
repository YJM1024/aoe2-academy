# 第七轮两项专业退回的同版复验

候选 `b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c`。与主会话的试读、布局等八组补验分开。本次以同轮交接包为输入，在临时空目录核 120 件后运行。操作从解压根目录开始，另将各题放到下列相对位置，执行 python3 -IBS 和题目路径。原题初次复现见第七轮（本地存档）。

## specs/009-history-design-review/reviews/12/preflight/distance8.py

题目摘要 `3f6c21abb7b6ba44a66f5a380b1fdb7c1f8247bcb309787896e3aeed74b2b6b5`

```text
单独路线，共 90
10 '1' distance_conflict False None None False False
10 'absent' missing_distance False None None False False
10 -1 distance_conflict False None None False False
10 0 distance_conflict False None None False False
10 0.5 distance_conflict False None None False False
10 1 None True candidate 500 True True
10 False distance_conflict False None None False False
10 None missing_distance False None None False False
10 True distance_conflict False None None False False
与其余三路并存 0 None None ['G1.short', 'G2.outer', 'G2.short']
与其余三路并存 1 candidate 500 ['G1.short', 'G2.outer', 'G2.short']
与其余三路并存 84 candidate 42000 ['G1.outer', 'G1.short', 'G2.outer', 'G2.short']
```

## specs/009-history-design-review/reviews/12/preflight/frontend8.py

题目摘要 `056cc51b418758290da3eec48538c069a4c83dae000455a3045c0159ad243f9d`

```text
w0 0 conflict False layout None
w0 -1 conflict False layout None
w0 None unverified False layout None
w0 False conflict False layout None
w0 0.5 conflict False layout None
w0 '1' conflict False layout None
w0 1 ok True None {'value': 500, 'unit': 'ms', 'step': 1}
w0 84 ok True None {'value': 42000, 'unit': 'ms', 'step': 1}
w0 9223372036854775807 unverified True duration_out_of_range None
w0 9223372036854775808 conflict False layout None
layouts None missing_distance
G1 None missing_distance
layouts [] distance_conflict
G1 [] distance_conflict
layouts False distance_conflict
G1 False distance_conflict
layouts {} missing_distance
G1 {} missing_distance
layouts bad distance_conflict
G1 bad distance_conflict
```

## specs/009-history-design-review/reviews/12/preflight/ancestor8.py

题目摘要 `d2378ad82cf346af62a423acda25be3aacf2c05bf780ed6e894b5a3ebafd185f`

```text
layouts absent unverified ['/layouts'] ok
layouts None unverified ['/layouts'] ok
layouts [] conflict ['/layouts'] ok
layouts True conflict ['/layouts'] ok
G1 absent unverified ['/layouts/G1'] ok
G1 None unverified ['/layouts/G1'] ok
G1 [] conflict ['/layouts/G1'] ok
G1 True conflict ['/layouts/G1'] ok
outer_u absent unverified ['/layouts/G1/outer_u'] ok
outer_u None unverified ['/layouts/G1/outer_u'] ok
outer_u [] conflict ['/layouts/G1/outer_u'] ok
outer_u True conflict ['/layouts/G1/outer_u'] ok
不符次数 0
```
