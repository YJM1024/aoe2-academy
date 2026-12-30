#!/usr/bin/env python3
"""总册自检（只读）：确认 SPEC-FULL.md 是各分册原文的逐字汇编、指纹与盘上源文件一致。

检查三项：
  A. 每份来源分册的正文（标题层级下移后）逐字出现在 SPEC-FULL.md 中（无删改、无扩写）。
  B. 总册「来源清单与指纹」中记录的 sha256 前 16 位与盘上源文件当前指纹一致（检测源分册是否已更新）。
  C. 目录列出的 13 个部分在总册中各有对应章节；章节内标题数与原分册一致。
用法：python3 scripts/verify_console.py
"""
import hashlib
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import build_console as B  # noqa: E402


def main():
    full = open(os.path.join(ROOT, 'SPEC-FULL.md'), encoding='utf-8').read()
    ok = True
    srcs = B.load_sources()
    print('parts=%d  SPEC bytes=%d  lines=%d' % (len(srcs), len(full.encode('utf-8')), full.count('\n') + 1))
    for s in srcs:
        # A: 正文逐字出现（标题下移后的形态）
        first, rest = s['text'].split('\n', 1) if '\n' in s['text'] else (s['text'], '')
        rest = rest if first.startswith('# ') else s['text']
        body = B.shift_headings(rest, +1).strip('\n')
        a = body in full
        # B: 指纹
        b = s['sha256'][:16] in full
        # C: 章节存在
        c = ('## %s %s' % (s['key'], s['title'])) in full
        if not (a and b and c):
            ok = False
            print('FAIL %s a=%s b=%s c=%s src=%s' % (s['key'], a, b, c, s['short']))
        else:
            print('ok   %s %-44s lines=%-5d sha=%s' % (s['key'], s['short'], s['lines'], s['sha256'][:12]))
    open_rows = 0
    tsv = os.path.join(ROOT, 'OPEN-ITEMS.tsv')
    if os.path.exists(tsv):
        open_rows = sum(1 for _ in open(tsv, encoding='utf-8')) - 1
    print('open-item rows=%d' % open_rows)
    print('RESULT:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
