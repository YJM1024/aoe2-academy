import zlib, struct, sys
def read_png(path):
    data=open(path,'rb').read()
    pos=8; idat=b''; w=h=0; ct=0; bitd=8
    while pos<len(data):
        ln=struct.unpack('>I',data[pos:pos+4])[0]; typ=data[pos+4:pos+8]; chunk=data[pos+8:pos+8+ln]; pos+=12+ln
        if typ==b'IHDR':
            w,h,bitd,ct,_,_,il=struct.unpack('>IIBBBBB',chunk)
            if il: raise Exception('interlaced')
        elif typ==b'IDAT': idat+=chunk
        elif typ==b'IEND': break
    raw=zlib.decompress(idat)
    ch={0:1,2:3,4:2,6:4}[ct]; bpp=ch
    stride=w*ch
    rows=[]; prev=bytearray(stride); p=0
    for y in range(h):
        f=raw[p]; p+=1
        line=bytearray(raw[p:p+stride]); p+=stride
        for i in range(stride):
            a=line[i-bpp] if i>=bpp else 0
            b=prev[i]
            c=prev[i-bpp] if i>=bpp else 0
            if f==1: line[i]=(line[i]+a)&255
            elif f==2: line[i]=(line[i]+b)&255
            elif f==3: line[i]=(line[i]+((a+b)>>1))&255
            elif f==4:
                pa=abs(b-c); pb=abs(a-c); pc=abs(a+b-2*c)
                pr=a if (pa<=pb and pa<=pc) else (b if pb<=pc else c)
                line[i]=(line[i]+pr)&255
        rows.append(line); prev=line
    return w,h,ch,rows
if __name__=='__main__':
    for path in sys.argv[1:]:
        w,h,ch,rows=read_png(path)
        if ch<4: print(path,'no alpha',w,h); continue
        minx=miny=10**9; maxx=maxy=-1; cnt=0
        for y in range(h):
            row=rows[y]
            for x in range(w):
                a=row[x*4+3]
                if a>0:
                    cnt+=1
                    if x<minx: minx=x
                    if x>maxx: maxx=x
                    if y<miny: miny=y
                    if y>maxy: maxy=y
        print(path,w,h,'alpha bbox x',minx,maxx,'y',miny,maxy,'nonzero',cnt)
        # alpha>128 bbox
        minx=miny=10**9; maxx=maxy=-1
        for y in range(h):
            row=rows[y]
            for x in range(w):
                if row[x*4+3]>128:
                    minx=min(minx,x); maxx=max(maxx,x); miny=min(miny,y); maxy=max(maxy,y)
        print('   alpha>128 bbox x',minx,maxx,'y',miny,maxy)
