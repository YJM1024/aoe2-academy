# 第八版八组补验 · 复现入口

候选 `b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c`。从本工作区 specs/009-history-design-review 目录运行。完整的验收脚本和历史包单独留在本工作区，首次接手时只给规定的交接材料。

```sh
python3 -B proof/recheck12v8.py
python3 -IBS reviews/12/preflight/editor-compare.py
shasum -a 256 reviews/12/b24fff2b7cc2ac6c/rerun.md
```

[八组逐题结果原件](rerun.md)的首段命令是共用记录程序打印的第七版入口。**第八版复现请使用上面的第一条命令**。它在原来八组中的同一位置加载 editor8，核 120 件、8 组输出和不可变的原记录。直接运行旧入口将复现已知的第七版过期许可判据失败。具体失败、判据和逐项处置见两版比较（本地存档）。

下面的主会话实测另跑了两版原包的 72 项对照。变化的 4 项都是查旧批时规则已过期，不能因当初不用处理就省略复核。没有改动交接包、原始日志或评审意见。

```text
trial ok
route6 ok
position6 ok
rules-mixed ok
rules-combinations ok
editor8 ok
clock7 ok
known7 ok
b24fff2b7cc2ac6c5401aa9698527eced7dc7beaa5c48152b939d1ed0b34920c 120 8
recheck12v8.py 189a9aaf2b4ea1014ddfbba36e44151e831e93299ab9da91c8ca3fe7a48ba23e
recheck12.py 8220097cc7e6b776dbd4a9e131afa81c6a740c1d0792e5dd230a4230a168342c
b24fff2b7cc2ac6c 复算主程序与本次所用题目见 rerun.md，时点判据另见 preflight/edit-check8.md
['M', 'wiki', 4, 2, 31] [] unavailable
['M', 'analysis', 4, 2, 31] [] unavailable
['I', 'wiki', 4, 2, 31] [] unavailable
['I', 'analysis', 4, 2, 31] [] unavailable
total 72 Counter({('unavailable', 'unavailable'): 32, ("['N26']", "['N26']"): 12, ("['supplement']", "['supplement']"): 12, ("['N26', 'supplement']", "['N26', 'supplement']"): 8, ('[]', '[]'): 4, ('[]', 'unavailable'): 4})
44613e6e47ead26e801151833f32ad78fab45eec2ffc1c272bd63b2c3feefbff  reviews/12/b24fff2b7cc2ac6c/rerun.md
Mon Dec 28 00:46:51 CST 2026
```
