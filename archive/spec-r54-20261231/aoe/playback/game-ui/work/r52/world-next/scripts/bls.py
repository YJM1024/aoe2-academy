import sys,re
# print bl targets from disasm log with line numbers
for ln in open(sys.argv[1]):
    m=re.search(r'bl\s+#0x([0-9a-f]+)',ln)
    if m: print(ln.split(':')[0], m.group(1))
