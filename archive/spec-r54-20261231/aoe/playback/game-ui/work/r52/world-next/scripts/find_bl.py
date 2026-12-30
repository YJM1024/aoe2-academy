import sys,struct
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
d=open(BIN,'rb').read(); TEXT_OFF=0x14000; TEXT_VA=0x100014000; TEXT_SIZE=0x3daaa80
text=d[TEXT_OFF:TEXT_OFF+TEXT_SIZE]
target=int(sys.argv[1],16)
lo=int(sys.argv[2],16) if len(sys.argv)>2 else TEXT_VA
hi=int(sys.argv[3],16) if len(sys.argv)>3 else TEXT_VA+TEXT_SIZE
for i in range(lo-TEXT_VA, min(hi-TEXT_VA,len(text)-4), 4):
    w=struct.unpack_from('<I',text,i)[0]
    if (w & 0xfc000000)!=0x94000000: continue
    imm=w & 0x3ffffff
    if imm & (1<<25): imm-=1<<26
    if TEXT_VA+i+(imm<<2)==target: print("bl at %x"%(TEXT_VA+i))
