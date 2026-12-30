import sys
BIN="/Users/yangjunmin/Library/Application Support/Steam/steamapps/common/AoE2DE/Age Of Empires II.app/Contents/MacOS/Age Of Empires II"
data=open(BIN,'rb').read()
a=int(sys.argv[1],0); b=int(sys.argv[2],0)
i=a
while i<b:
    if 32<=data[i]<127:
        j=i
        while j<b and 32<=data[j]<127: j+=1
        print(hex(i), repr(data[i:j].decode('latin1')))
        i=j
    i+=1
