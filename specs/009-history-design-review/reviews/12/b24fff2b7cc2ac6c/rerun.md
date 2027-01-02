# 第十二阶段 · 复算补充

本轮交接摘要 `b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c`。逐字节核对压缩包后在空目录展开。补充题与复算器置于验收区，不供交接首轮阅读。按 009 目录的 `python3 -B proof/recheck12.py` 可重做。此处核对第六轮内审布局、回位，原在研试读及第七轮授课与编辑题。各轮独立裁决另存。

复算器 SHA-256 `8220097cc7e6b776dbd4a9e131afa81c6a740c1d0792e5dd230a4230a168342c`。

## trial

`reviews/12/preflight/trial.py`  ·  `95c2f364ad5bbf94b92106ae09e7e0eaef0f490bedbb9865f13e7c5d436351ab`  ·  返回码 0

```text
fresh 2 remaining [42000] end [42000] cost (90, 60) within [True]
fresh 1 remaining [62000] end [62000] cost (90, 60) within [False]
complete 2 remaining [30000] end [30000] cost (50, 60) within [True]
complete 1 remaining [50000] end [50000] cost (50, 60) within [False]
continuing 2 remaining [37000] end [42000] cost (50, 60) within [True]
continuing 1 remaining [57000] end [62000] cost (50, 60) within [False]
unclear 2 remaining [37000, 42000] end [42000, 47000] cost (50, 60) within [True, False]
unclear 1 remaining [57000, 62000] end [62000, 67000] cost (50, 60) within [False, False]
G1 outer_u 0 42000 1518000 6000
G1 outer_u 6000 48000 1512000 0
G1 outer_u 6001 48001 1511999 -1
G1 short_u 0 18000 1542000 30000
G2 outer_u 0 50000 1510000 -2000
G2 short_u 0 18000 1542000 30000
2outer ['1outer', '1short', '2short', 'actual']
M ['actual']
```

## route6

`reviews/12/preflight/route6.py`  ·  `80b80f8fbd86f97f6f3a4ba2548f9c257a777862a3c2ab1476c154b9224089f7`  ·  返回码 0

```text
side variant w0 w1 w2 w3 w4 w5 m1 m2 m3 m4
G1 double unavailable unavailable ok unavailable ok ok ok ok ok ok
G1 absent unavailable unavailable ok unavailable ok ok ok ok ok ok
G1 replace unavailable unavailable ok unavailable ok ok ok ok ok ok
G1 cosmetic unavailable unavailable ok unavailable ok ok ok ok ok ok
G1 renamecode ok ok ok ok ok ok ok ok ok ok
G1 duplicatecode ok ok ok ok ok ok ok ok ok ok
G1 reverse ok ok ok ok ok ok ok ok ok ok
G2 double ok ok ok ok ok ok ok ok ok ok
G2 absent ok ok ok ok ok ok ok ok ok ok
G2 replace ok ok ok ok ok ok ok ok ok ok
G2 cosmetic ok ok ok ok ok ok ok ok ok ok
G2 renamecode ok ok ok ok ok ok ok ok ok ok
G2 duplicatecode ok ok ok ok ok ok ok ok ok ok
G2 reverse ok ok ok ok ok ok ok ok ok ok
pair gone ('unverified', 'mapping', None, False) ('ok', None, None, False) ('unverified', 'mapping_missing', 6000, False)
pair repeat ('conflict', 'mapping_conflict', None, False) ('ok', None, None, False) ('conflict', 'mapping_conflict', 6000, False)
pair role ('conflict', 'mapping_conflict', None, False) ('ok', None, None, False) ('conflict', 'mapping_conflict', 6000, False)
pair unrelated ('ok', None, None, False) ('ok', None, None, False) ('ok', None, 6000, True)
pair wrong_unit ('conflict', 'mapping_conflict', None, False) ('ok', None, None, False) ('conflict', 'mapping_conflict', 6000, False)
pair no_rows ('unverified', 'mapping', None, False) ('ok', None, None, False) ('unverified', 'mapping_missing', 6000, False)
pair new_page ('ok', None, None, False) ('ok', None, None, False) ('ok', None, 6000, True)
```

## position6

`reviews/12/preflight/position6.py`  ·  `4cd08b927b1abac508c9cd4fe20d1114f51c14a80028836b58c643fb887f03b4`  ·  返回码 0

```text
十问，同室按材料判断，跨室不回，三个有定位的入口换请求号
counter_hidden ok 旧图谱位置已停
counter_no_protocol ok 旧图谱位置已停
contradictory_conditions conflict 旧图谱位置已停
```

## rules-mixed

`reviews/12/preflight/rules-mixed.py`  ·  `82037999d365a69f64fe9df7a71072ab3db4dce7d375384a2f161c2d4f32d464`  ·  返回码 0

```text
one ('conflict', 'rules', [{'field': 'G1.outer.rules.rounding', 'status': 'conflict', 'gaps': ['/rules/rounding']}], {'distance': {'value': 84, 'unit': 'illustrative_distance', 'step': 1}}) [('member', 'ok'), ('route', 'conflict'), ('layout', 'ok'), ('member', 'ok')]
two ('unverified', 'speed', [{'field': 'G1.outer.rules.speed_u_per_s', 'status': 'unverified', 'gaps': ['/rules/speed_u_per_s']}], {'distance': {'value': 84, 'unit': 'illustrative_distance', 'step': 1}}) [('member', 'ok'), ('route', 'unverified'), ('layout', 'ok'), ('member', 'ok')]
both ('conflict', ['rules.rounding', 'rules.speed_u_per_s'], [{'field': 'G1.outer.rules.rounding', 'status': 'conflict', 'gaps': ['/rules/rounding']}, {'field': 'G1.outer.rules.speed_u_per_s', 'status': 'unverified', 'gaps': ['/rules/speed_u_per_s']}], {'distance': {'value': 84, 'unit': 'illustrative_distance', 'step': 1}}) [('member', 'ok'), ('route', 'conflict'), ('layout', 'ok'), ('member', 'ok')]
[{'endpoint': 'inclusive', 'motion': 'same_speed_clear_outer', 'party': 4, 'preparation_ms': 0, 'rounding': 'floor_ms'}]
两两 300 Counter({('w0', 'conflict'): 30, ('w1', 'ok'): 30, ('w2', 'conflict'): 30, ('w3', 'ok'): 30, ('w4', 'conflict'): 30, ('w5', 'conflict'): 30, ('m1', 'ok'): 30, ('m2', 'conflict'): 30, ('m3', 'conflict'): 30, ('m4', 'conflict'): 30})
```

## rules-combinations

`reviews/12/preflight/rules-combinations.py`  ·  `c8e922bb12181bf1e6a2abf125d3f74bc5d42c80f43462ec1808c5cd2689c843`  ·  返回码 0

```text
8748 Counter({('short', 'conflict'): 4118, ('outer', 'conflict'): 3990, ('outer', 'unverified'): 378, ('short', 'unverified'): 254, ('outer', 'ok'): 6, ('short', 'ok'): 2})
```

## editor8

`reviews/12/preflight/editor8.py`  ·  `edb8b2a8f43ecf914dfddb3933b12653ebe4ff08132a527ce0d4bba10bdde8b5`  ·  返回码 0

```text
Counter({('31', '旧批拒读'): 36, ('31', '新批未取'): 36, ('34', '重取'): 36, ('30', ('N26',)): 12, ('30', ('supplement',)): 12, ('30', ('N26', 'supplement')): 8, ('30', ()): 4})
```

## clock7

`reviews/12/preflight/clock7.py`  ·  `be1c47e7ce5cbac55a9e79ff7fe7666c8c4b876ef6281f7950eeebe15cc64c43`  ·  返回码 0

```text
时间锚点、当时可知、六项请求及余量 24
0 False conflict conflict ['ready', 'layout'] [('FG-01.match.ready_ms', 'conflict'), ('G1.outer.layout.distance', 'conflict')]
0 None unverified conflict ['ready', 'layout'] [('FG-01.match.ready_ms', 'unverified'), ('G1.outer.layout.distance', 'conflict')]
0 1512001 unverified conflict ['ready', 'layout'] [('FG-01.match.ready_ms', 'unverified'), ('G1.outer.layout.distance', 'conflict')]
0 1512000 ok conflict layout [('G1.outer.layout.distance', 'conflict')]
None False conflict conflict ['ready', 'layout'] [('FG-01.match.ready_ms', 'conflict'), ('G1.outer.layout.distance', 'unverified')]
None None unverified unverified ['ready', 'layout'] [('FG-01.match.ready_ms', 'unverified'), ('G1.outer.layout.distance', 'unverified')]
None 1512001 unverified unverified ['ready', 'layout'] [('FG-01.match.ready_ms', 'unverified'), ('G1.outer.layout.distance', 'unverified')]
None 1512000 ok unverified layout [('G1.outer.layout.distance', 'unverified')]
84 False conflict conflict ready [('FG-01.match.ready_ms', 'conflict')]
84 None unverified unverified ready []
84 1512001 unverified unverified ready []
84 1512000 ok ok None []
```

## known7

`reviews/12/preflight/known7.py`  ·  `4b04c3a2b68728f0267f1f5a3f0c479a610a654cb7da4d16300a1704324ee44a`  ·  返回码 0

```text
四问三种布局，原无、晚到、晚知、组内未齐的公开提示一致
```
