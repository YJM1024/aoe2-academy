import sys
TARGETS={int(x,16) for x in sys.argv[1:]}
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=data[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
for i in range(0,len(text)-4,4):
    w=int.from_bytes(text[i:i+4],'little')
    if (w & 0xfc000000)==0x94000000:  # bl
        imm=w & 0x3ffffff
        if imm & 0x2000000: imm-=0x4000000
        va=TEXT_VA+i
        tgt=va+imm*4
        if tgt in TARGETS:
            print(hex(tgt),'<-',hex(va))
