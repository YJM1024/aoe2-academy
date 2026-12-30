import capstone, sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); BASE=0x100000000
md=capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN); md.skipdata=True
targets=set(int(x,16) for x in sys.argv[1:])
TEXT0=0x100000000; TEXT1=0x1047d8000
code=d[TEXT0-BASE:TEXT1-BASE]
cur=None
for ins in md.disasm(code,TEXT0):
    if ins.mnemonic=='adrp':
        try: cur=int(ins.op_str.split(', ')[1].lstrip('#'),16)
        except Exception: cur=None
    elif ins.mnemonic=='add' and cur:
        try: imm=int(ins.op_str.split('#')[-1],16)
        except Exception: imm=None
        if imm is not None and (cur+imm) in targets:
            print(hex(ins.address), hex(cur+imm), ins.mnemonic, ins.op_str)
