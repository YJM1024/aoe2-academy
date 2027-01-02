# 10 · 历轮问题与跨组复算

候选 `b45e2cb9d5b4ca3c0b3908de7ed1bc9d532638eea4681ca61cc20977a4ce5765`。从同版 ZIP 解至空目录，校验 204 件。下列路径均从 009 目录复验，使用 python3 -IBS。前十九轮 21 项，附加 21 项。第十五轮原题仍按当时约定复现，当前计算以 same-instant.py 保留换卷判据，并增核期末时延和冲突。程序回执仅用于逐项复核，判定以同轮内审意见为准。

## 历轮问题

### reviews/10/490f23e310858140/owner-negative.py

题目 `d3b9b9d8572c5e3fc8800303eaa924c0f738f25290bb3331f8ca9ae5ba43edd2`，返回码 0

```text
probes 13 failed 0 []
```

### reviews/10/434d2860234765fd/alarm-grid.py

题目 `654549de72be614d7b1aa37cdb6132cbcbb891dc68c780a8bf163bcb48bdd388`，返回码 0

```text
11 checked failed 0 []
```

### reviews/10/434d2860234765fd/owner-negative.py

题目 `2003fa368003f4b0ec7083838e4719f23539d4df4ae9bfffccd5dca1b7774cfc`，返回码 0

```text
close 9999 [] ['B', 'B']
close 10001 ['CLOSED0_BEFORE_CLOSE'] ['U', 'U']
close 11999 [] ['N', 'N']
close 12001 ['CLOSED1_BEFORE_CLOSE'] ['U', 'U']
retry [200, 409, 409] True [8]
fixed [200, 409, 409] True [8]
each [200, 409, 409] True [8]
sequence [200, 409, 409] True [9]
effective [200, 409, 409] True [8]
original [200, 200, 200] False [8, 9]
failed 0 []
```

### reviews/10/90d11a287dabe4c8/owner-negative.py

题目 `f738eaabbe0dc7aa2c5bee59ffd99b59bbda6b8797d3068e6495f16af53deb61`，返回码 0

```text
1518 outer expected [3, 5] accepted [[3, 5]]
1518 short expected [2, 4] accepted [[2, 4]]
1519 outer expected [3, 5] accepted [[3, 5]]
1519 short expected [2, 5] accepted [[2, 5]]
failed []
```

### reviews/10/ed4757359f4d06cf/clock-negative.py

题目 `019af6282c06d0b5afd16a5a68f67f6a8f264a22b6f2fe0e5b7a94d323018bdc`，返回码 0

```text
{'adoption': [4, 6], 'appearance': [3, 5], 'arrival': [3, 5], 'delta': [1, 2]}
{'adoption': [4, 6], 'appearance': [3, 5], 'arrival': [3, 5], 'delta': [1, 2]}
{'adoption': [4, 6], 'appearance': [3, 5], 'arrival': [3, 5], 'delta': [1, 2]}
[('c', None, None)]
[('c', None, None)]
```

### reviews/10/ed4757359f4d06cf/owner-negative.py

题目 `9c423fdb20202a552b7431b6a01663cfdaee4d80fb789a7fc04ed0c488045161`，返回码 0

```text
21 failed 0 []
```

### reviews/10/24b40298b567083f/owner-negative.py

题目 `4d7889c751febdfab21eb58824ce1b06abb8cecea240e98ad070512064db8df4`，返回码 0

```text
outcomes Counter({409: 40, 200: 9, 410: 3}) failed 0 []
```

### reviews/10/334005486d20386a/owner-negative.py

题目 `08a8bf0fe38ec9711a7b7d16aa69210474a4388c9f4169ac6f7673f80d5138b2`，返回码 0

```text
source denied Counter({403: 198})
```

### reviews/10/6ec09878b02cabe4/owner-negative.py

题目 `98597400ea302f324c47abf6f2e7c508369de5b60157ca388a093ecc637b205a`，返回码 0

```text
('bench', 'build', 409, None, '[]', False)
('bench', 'unit', 409, None, '[]', False)
('bench', 'anchor', 409, None, '[]', False)
('bench', 'method', 409, None, '[]', False)
('series', 'b4', 'G2', 200, False, None)
('series', 'b4', None, 200, False, None)
('series', 'b5', 'G2', 200, False, None)
('series', 'b5', None, 200, False, None)
FG-05 False 409 None
FG-05 True 409 None
witness loss False 200 200 stable False
witness loss True 410 200 fenced True
{'EY-01': Fraction(19, 250), 'EY-02': Fraction(11, 250), 'EY-04': Fraction(1, 25)} EY-04
expansion 403 403 True
expansion 403 403 True
pay_early 403 403 True
pay_early 403 403 True
pay_late 403 403 True
pay_late 403 403 True
pay_tie 403 403 True
pay_tie 403 403 True
blind invalid input
basis invalid input
root invalid input
```

### reviews/10/38dc2b86f7865505/owner-negative.py

题目 `3fb3be39ff83c5a3ae1bcefb47be8d8fb85b3532a013107ce49a388e3d6f36a0`，返回码 0

```text
access during read Counter({403: 280})
same key new target and old input conflict Counter({409: 9})
EC inputs only changed on reads from 7 or 8 Counter({(8, 'valid', 410): 16, (8, 'bad', 409): 16})
f {'travel': ''} 200 [2, 3]
f {'travel': '', 'path': 'blocked'} 200 [2, 3]
f {'travel': '', 'free': ''} 200 [2, 3]
f {'free': ''} 200 [2, 3]
f {'receipt': ''} 200 [2, 3]
f {'path': 'unknown'} 200 [2, 3]
missing time by source/field Counter({200: 36})
missing deadline b 1513000 1555000
missing deadline c 1758000 1803000
missing deadline d 1518000 1560000
missing deadline e 1510000 None
missing deadline f 1540000 1558000
missing deadline g None 1561000
frame 200 stable False
registry 200 stable False
control 200 stable False
lost 200 fenced True
stop at prior receipt past 410 True 5007
monitor 200 5007
stop at prior receipt future 200 False None
monitor 200 5018
stop at prior receipt limit 200 False None
monitor 200 86405000
stop at prior receipt lost 409 True 5017
monitor 200 5017
```

### reviews/10/95ebe078b2e4961e/owner-negative.py

题目 `56bd6ec66c6d1e82ccc089514b34641061591a3560e213abb632d88275ffa0aa`，返回码 0

```text
expansion work expected / observed {(409, 409): 144}
expansion slots expected / observed {(409, 409): 16}
expansion valid change expected / observed {(200, 200): 2, (410, 410): 14}
expansion unrelated expected / observed {(200, 200): 16}
pay_early work expected / observed {(200, 200): 144}
pay_early slots expected / observed {(409, 409): 16}
pay_early valid change expected / observed {(200, 200): 2, (410, 410): 14}
pay_early unrelated expected / observed {(200, 200): 16}
early tech 1 409
early tech 2 409
early tech 3 409
early tech 4 409
early tech 5 409
early tech 6 409
5017 410 True 5005 ['cost'] ['clock']
86404999 410 True 5005 ['cost'] ['clock']
86405000 410 True 5005 ['cost'] ['clock']
86405001 410 True 5005 ['cost'] ['clock']
underlying change only c False 410 True
underlying change only f False 410 True
lost report -1 5005 401 [409, 409, 409] r8
lost report 86400000 86405000 401 [409, 409, 409] r8
lost report 86400001 5005 401 [409, 409, 409] r8
```

### reviews/10/10a2c68f5e04de94/owner-negative.py

题目 `8c2f312cc9567e6c95d5c7157ee3e70cea2b688ee996056cfef9a2db956d1a82`，返回码 0

```text
m2r outer (409, False, False)
m2r short (409, False, False)
m2r unknown (409, False, False)
m2 outer (409, False, False)
m2 short (409, False, False)
m2 unknown (409, False, False)
m3 outer (200, True, True, 'yes', [4, 6], [1, 6])
m3 short (200, True, True, 'no', [3, 6], [2, 3])
m3 unknown (200, True, True, 'unknown', [3, 5], [1, 2])
d unknown unknown {'adoption': [3, 5], 'appearance': [2, 4], 'arrival': [3, 6], 'use_arrival': [1, 2], 'other_arrival': [1, 2], 'delta': [0, 1], 'bounds': [[-5, 12], [5, 12]]}
7 415 2 (415, 5007, 200, True) (415, 5007, 200, True)
7 401 2 (401, 5007, 200, True) (401, 5007, 200, True)
7 401 1 (401, 5007, 200, True) (401, 5007, 200, True)
7 400 2 (401, 5007, 200, True) (401, 5007, 200, True)
8 415 2 (401, 5007, 200, True) (401, 5007, 200, True)
6 415 1 (415, 5006, 200, True) (415, 5006, 200, True)
6 350 1 (401, 5007, 200, True) (401, 5007, 200, True)
18 415 2 (401, 5007, 200, True) (401, 5007, 200, True)
```

### reviews/10/febd201de333daf3/owner-negative.py

题目 `3eef62c3164406b25ac6a7012775b4961e97247ab77b3c6feed74d7bf17005ab`，返回码 0

```text
1559 missing None [[-1, 6], [5, 12]] expect [[-1, 6], [5, 12]]
1559 1559 accepted True
1559 1560 accepted True
1559 1561 accepted False
1560 missing None [[-1, 6], [5, 12]] expect [[-1, 6], [5, 12]]
1560 1559 BEFORE_START [[-1, 6], [5, 12]] expect [[-1, 6], [5, 12]]
1560 1560 accepted True
1560 1561 accepted False
1561 missing None [[1, 6], [5, 12]] expect [[1, 6], [5, 12]]
1561 1559 BEFORE_START [[1, 6], [5, 12]] expect [[1, 6], [5, 12]]
1561 1560 BEFORE_START [[1, 6], [5, 12]] expect [[1, 6], [5, 12]]
1561 1561 accepted False
```

### reviews/10/29a9fe3c26edd696/owner-negative.py

题目 `fa1d88c5a89f10423cf8682974de922edf5ec2c77b956227f07cdc03de7e1295`，返回码 0

```text
full freeze goal PREFIX_DRIFT [] 0
research freeze goal 409 [] 0
full seal_choices goal PREFIX_DRIFT [] 0
research seal_choices goal 409 [] 0
full seal_choices scan CHOICE_DRIFT [] 0
research seal_choices scan 409 [] 0
full seal_choices q1 VERSION_CONFLICT [] 0
research seal_choices q1 409 [] 0
full seal_choices q2 VERSION_CONFLICT [] 0
research seal_choices q2 409 [] 0
```

### reviews/10/ca03db4b947c6b11/owner-negative.py

题目 `db790e900459ccd3cf9721a1bba55d6b41212fc04588f85032e7c68417023bf2`，返回码 0

```text
108 C-E discrepancies 0 []
60 earlier closure missing launch 0 []
72 missing launch after order 0 []
```

### reviews/10/preflight/same-instant.py

题目 `d8f9e4f093e8d4297bd81b7da90cf5c7a99db31a5e11f9a2843278e8ff899770`，返回码 0

```text
delay ['latency'] cost ['cost', 'latency']
different observation after 3 False [409, 409] r8 True
different observation after 4 False [409] r8 True
different observation after 5 False [] r9 False
original decision restored after dispute 4 False 409
past decision 5 False
```

### reviews/10/da45dfd61e35f9f5/owner-negative.py

题目 `6a5f655e94d81f17cb6e80a71ed4147d1f52c4e2545369c115d2773570fbefab`，返回码 0

```text
12 alternate receipt or commit times, mismatches 0
```

### reviews/10/cc11eae057969681/owner-negative.py

题目 `03e6e27e08c6790656ebd2c42cfc51eb51584651baad077a27eb07b5e98408bc`，返回码 0

```text
18 last-time variants, wrong 0 8 missing current times, wrong 0
```

### reviews/10/ca557ecedcf19722/owner-negative.py

题目 `03e21a1be1ca96193d454aa43772bc62701651d382e4470b3258a7296ae532f4`，返回码 0

```text
18 reports and subsequent evidence revisions, wrong 0 []
```

### reviews/10/ca557ecedcf19722/registration-close.py

题目 `1e68df69bbe110dd13cf211ef32f0abf50d94594d9c2bd913817571e561c35bc`，返回码 0

```text
16 new requests on changed registrations 0 []
8 observations before and at close 0 []
```

### reviews/10/2b5b404182f02f7f/owner-negative.py

题目 `e9ee99ffc91221ad23641c090442417e42bb5c6f49032a3fef911241026b51bf`，返回码 0

```text
actual and independent supplier 24 wrong 0 []
```

## 补充核对

### reviews/10/preflight/roster-measures.py

题目 `a39d6ca0a05c9af18e6b7f0efb8c24bd265fd2d5400d935f8d8356b57eebd545`，返回码 0

```text
base [4, 6] [3, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
late [4, 5] [3, 4] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
lateReceipt [4, 5] [3, 4] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
omit5 [4, 5] [3, 4] [2, 5] [2, 3] [[2, 5], [3, 4]]
withdraw [4, 5] [3, 4] [3, 5] [-1, 3] [[-3, 5], [1, 4]]
once [3, 6] [3, 5] [3, 6] [2, 3] [[1, 6], [3, 4]]
mixed [2, 5] [2, 4] [3, 6] [1, 3] [[-5, 12], [3, 5]]
partial [3, 5] [3, 5] [3, 6] [1, 2] [[-1, 10], [3, 4]]
whatif [4, 6] [3, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
outcomeGap [4, 6] [3, 5] [3, 5] [1, 2] [[-1, 10], [2, 3]]
gap [4, 5] [3, 4] [3, 6] [-1, 3] [[-2, 3], [5, 12]]
positive [4, 6] [3, 5] [3, 6] [1, 6] [[-1, 10], [5, 12]]
surveyGap [4, 6] [3, 4] [3, 6] [1, 6] [[-1, 10], [5, 12]]
13 sample versions, eight measures each
```

### reviews/10/preflight/reader-pages.py

题目 `d8f0365140cf7516e0f79faeab06ffb6f82b832887ed7dcf96e361de247f765c`，返回码 0

```text
base 9 6 7 [4, 6] [1, 6]
late 9 5 6 [4, 5] [-1, 3]
lateReceipt 9 5 6 [4, 5] [-1, 3]
whatif 9 6 7 [4, 6] [1, 6]
surveyGap 9 6 7 [4, 6] [1, 6]
omit5 8 5 6 [4, 5] [2, 3]
withdraw 9 5 6 [4, 5] [-1, 3]
7 study editions, 6 page sizes, 42 stable readings and corresponding effect reports
```

### reviews/10/preflight/action-point.py

题目 `16854f5d9b6f7fe50987ddfc6298114bcce349051bd24c5393b7b6385fafe440`，返回码 0

```text
trials 58 different 0 []
```

### reviews/10/preflight/action-root.py

题目 `2c2e31629a9a9b4eb81a76f502e9a60cfb683bac7421d6976c2f4298e4f94e94`，返回码 0

```text
scope and clock 36 same output changed chain, unrelated alias, 7 invalid links and restoration
FG-01 original execution alias, changed parent with fixed task root, equivalent chain, cycle, restore
```

### reviews/10/preflight/batch.py

题目 `2262866aef3695b059ccc0a56b12caa901764c15d816ba4bb189b8465a6314b4`，返回码 0

```text
120 equal initial or split batches, receipt and replay identical
```

### reviews/10/preflight/posting.py

题目 `a5a5348e7661f1d68e1172d042d43fc65604076a37bd8bdfc2ed810481c37236`，返回码 0

```text
pre 7 [] True False
pre 8 [] True False
pre 86400000 ['cost'] True False
post 1 [(5007, None, 5007)]
post 11 [(5007, None, 5007)]
post 1000 [(5007, None, 5007)]
```

### reviews/10/preflight/prior-receipt.py

题目 `7ecc4932483ad728f9c4ab96865cda43fdaca5931c3d29b6b2788ee9ce0c636a`，返回码 0

```text
8 failed commits retained payment, stop, no mistaken rollback
4 orders and signature checkpoints retained independent failures
4 post-signature replacements with same code retired, no revival
```

### reviews/10/preflight/receipt-copies.py

题目 `1b0721604a8c3402236b3a5ac8df7d471d747e15932834efd785f8b62ecf8322`，返回码 0

```text
96 stopped; 12 changed valid records rejected on original key; 24 copies agree for a new receipt only
```

### reviews/10/preflight/window-receipt.py

题目 `9602cc076d48a7479179999d2e487d34855fea22b659707111a83dc1cbd5700b`，返回码 0

```text
24 stale windows, 18 changes behind same response, 4 unused window edits, 7 independent original runs
```

### reviews/10/preflight/bounds.py

题目 `f792bb0a759f123c719268040e947e0041310b2b51847c898d8404a44d8106dc`，返回码 0

```text
270 matrix
12 hash changes behind equal scores; 12 fresh issuances and old keys
empty arm '' {'adoption': [0, 6], 'appearance': [0, 5], 'arrival': None, 'use_arrival': None, 'other_arrival': None, 'delta': None, 'bounds': None} {'arrival': 'no_known_outcome', 'use_arrival': 'no_known_use_outcome', 'other_arrival': 'no_known_other_outcome', 'delta': 'empty_arm', 'bounds': 'no_defined_completion'}
empty arm '1' {'adoption': [0, 6], 'appearance': [0, 5], 'arrival': None, 'use_arrival': None, 'other_arrival': None, 'delta': None, 'bounds': None} {'arrival': 'no_known_outcome', 'use_arrival': 'no_known_use_outcome', 'other_arrival': 'no_known_other_outcome', 'delta': 'empty_arm', 'bounds': 'no_defined_completion'}
empty arm None {'adoption': [0, 6], 'appearance': [0, 5], 'arrival': [3, 5], 'use_arrival': None, 'other_arrival': [3, 5], 'delta': None, 'bounds': None} {'use_arrival': 'no_known_use_outcome', 'delta': 'empty_arm', 'bounds': 'no_defined_completion'}
```

### reviews/10/preflight/deposit.py

题目 `7977931c4bbffb2977cc15b0dd0224dbeb25ee2c8322e40840029d06af26ece4`，返回码 0

```text
69 (False, None) {'eligible': 0, 'ineligible': 6, 'pending': 0, 'adoption': [0, 0], 'appearance': [0, 0], 'arrival': [0, 0], 'use_arrival': [0, 0], 'other_arrival': [0, 0], 'unknown_use': []}
70 (None, None) {'eligible': 3, 'ineligible': 2, 'pending': 1, 'adoption': [1, 2], 'appearance': [1, 2], 'arrival': [2, 3], 'use_arrival': [1, 1], 'other_arrival': [0, 1], 'unknown_use': ['EC-05']}
80 (None, None) {'eligible': 3, 'ineligible': 2, 'pending': 1, 'adoption': [1, 2], 'appearance': [1, 2], 'arrival': [2, 3], 'use_arrival': [1, 1], 'other_arrival': [0, 1], 'unknown_use': ['EC-05']}
99 (None, None) {'eligible': 3, 'ineligible': 2, 'pending': 1, 'adoption': [1, 2], 'appearance': [1, 2], 'arrival': [2, 3], 'use_arrival': [1, 1], 'other_arrival': [0, 1], 'unknown_use': ['EC-05']}
100 (True, None) {'eligible': 5, 'ineligible': 1, 'pending': 0, 'adoption': [1, 3], 'appearance': [1, 3], 'arrival': [2, 3], 'use_arrival': [1, 1], 'other_arrival': [0, 1], 'unknown_use': ['EC-04', 'EC-05']}
101 (True, None) {'eligible': 5, 'ineligible': 1, 'pending': 0, 'adoption': [1, 3], 'appearance': [1, 3], 'arrival': [2, 3], 'use_arrival': [1, 1], 'other_arrival': [0, 1], 'unknown_use': ['EC-04', 'EC-05']}
48 checks 0 errors []
4 unseen amounts changed and 4 invalid, no stale issue or prefix exposure
```

### reviews/10/preflight/activation-clock.py

题目 `d4995c76ee6bf97cf722a1fc4e7b2a2870eeb3bcb0a42ada2576c6d502f0110c`，返回码 0

```text
Counter({(True, False): 224, 'alerts': 168, (True, True): 112, (False, False): 32, (False, True): 16})
```

### reviews/10/preflight/current-clock.py

题目 `86f3c32d231eb7012ca7b31191634f6cb20789fda5356af29c4c6ab85d3ebd9a`，返回码 0

```text
ordinary Counter({(False, False): 32, (False, True): 16, (True, False): 8, (True, True): 4})
10 missing or reversed clock variants
```

### reviews/10/preflight/method-revision.py

题目 `fb57d364637ea6d97025c92883ac418374f7319fcd0b3f05b402277b727a6bc4`，返回码 0

```text
J8 evaluation, J8 work, J9 evaluation, J9 work, d9 f91a0e968b5e7430 6b730638c8aeb610 6d5594bf88b38a79 8312530f1ec82446 20f32b57f1cd228f
J8 evaluation, J8 work, J9 evaluation, J9 work, d9 d8d962c8c00f27f4 216360bc89a34155 6d5594bf88b38a79 8312530f1ec82446 20f32b57f1cd228f
13 check at 14 200
J8 evaluation, J8 work, J9 evaluation, J9 work, d9 398d3759f2fbe808 b6ac3f62b539faa8 5079892e2804e9b0 7142ac8e2c4df23d 4ccf8ecad8cde48b
14 old supporting records, 2 old approvals, 2 old cases rejected; new case and replay OK
```

### reviews/10/preflight/retained.py

题目 `71d7ecb00f82dd6bf52c6b04a5e85121c156f679cae0cf4cc9ff3062a8e38348`，返回码 0

```text
29a9fe3c26edd696 five old successes (original), ten denials (current), three continuations refused
ca03db4b947c6b11 five old successes (original), ten denials (current), three continuations refused
3c502e2f1fbd14ba five old successes (original), ten denials (current), three continuations refused
```

### reviews/10/preflight/approval-chain.py

题目 `4143a8b3da6299a10eb7d865ddd28eedaea59d113aa8b0a61e18b114913d57d1`，返回码 0

```text
equal business report, distinct evidence, same recovery decision? False
{'rows': 50}
```

### reviews/10/preflight/discovery-revision.py

题目 `ced334d0928bc3abf7c61214b0d0d3afe90de116bd0a808a0b0d8488be008131`，返回码 0

```text
72 old refusals, 12 new reads with replay, prior and restored scope
```

### reviews/10/preflight/last-check.py

题目 `8ece3643fe461ab4dd14a53e8c26ce6bf975d07315ddec07535bd5b4522ff746`，返回码 0

```text
boundaries tested 144 different 0 []
```

### reviews/10/preflight/repeat-permit.py

题目 `d5f69f90e252942ef61b5e1b7b638b56e5793dd2b9fda4542ef57683bb1478ca`，返回码 0

```text
request False Counter({'prefix': 34, 'action': 30, 'result': 20})
request True Counter({'prefix': 34, 'action': 30, 'result': 20})
effect False Counter({'prefix': 26, 'action': 24, 'result': 16})
effect True Counter({'prefix': 26, 'action': 24, 'result': 16})
```

### reviews/10/preflight/issue-editions.py

题目 `4bac54bd783eedd654455f1f1b0b3e6db7002a1ce3aca72ac2c919f7bdf7a63d`，返回码 0

```text
['rev', 'id'] 8 pairs and 8 complete report checks
['tick_ms'] 8 pairs and 8 complete report checks
['inclusive'] 8 pairs and 8 complete report checks
['method'] 8 pairs and 8 complete report checks
['purpose'] 8 pairs and 8 complete report checks
['outcome'] 8 pairs and 8 complete report checks
['original edition restored'] 8 pairs and 8 complete report checks
research replies 112 receiver checks 56
```

### reviews/10/preflight/period-end.py

题目 `ee0659e62b69cc67138138491ce88472e99a35161f318547648cec05ec80a73e`，返回码 0

```text
receipts 240 Counter({('period', True): 160, ('early', True): 72, ('period', False): 8})
```
