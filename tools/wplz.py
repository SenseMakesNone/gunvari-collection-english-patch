"""Collection menu containers: Wpbb = offset table, WpNO = stored, Wp16 = 16-bit LZ.
LZ: u32 flags LSB first; 1 = literal u16, 0 = u16 (distance<<5 | length-2), in u16 units."""
import struct,sys,glob
def unlz16(d,p,size):
    out=[];n=(size+1)//2;a=p
    while len(out)<n:
        fl,=struct.unpack_from('<I',d,p);p+=4
        for i in range(32):
            if len(out)>=n:break
            v,=struct.unpack_from('<H',d,p);p+=2
            if fl>>i&1:out.append(v)
            else:
                k=v>>5
                if not k:raise ValueError('zero distance')
                for _ in range((v&31)+2):
                    s=len(out)-k;out.append(out[s] if s>=0 else 0)
    return struct.pack('<%dH'%len(out),*out),p,len(out)-n
def leaves(d,b=0,path=()):
    t=d[b:b+4]
    if t==b'Wpbb':
        n,=struct.unpack_from('<I',d,b+4)
        for i,x in enumerate(struct.unpack_from('<%di'%n,d,b+8)):
            if x>0:yield from leaves(d,b+x,path+(i,))
    elif t in(b'WpNO',b'Wp16'):
        n,=struct.unpack_from('<I',d,b+4)
        if t==b'WpNO' and d[b+8:b+12]==b'Wpbb':yield from leaves(d,b+8,path)
        elif t==b'WpNO':yield path,b+8,d[b+8:b+8+n],0
        else:
            x,p,over=unlz16(d,b+8,n);yield path,b+8,x[:n],over
if __name__=='__main__':
    import collections
    c=collections.Counter();bad=0;sz=collections.Counter()
    for f in sorted(glob.glob('work/jp/DATA/*/*.BIN')):
        if 'MUSIC' in f:continue
        try:
            for path,o,x,over in leaves(open(f,'rb').read()):
                c[x[:4]]+=1;bad+=over>0
                if x[:4]==b'P2IG':
                    sz[len(x)]+=1
                    if sz[len(x)]<2:print(f[-12:],path,len(x),x[:16],x[16:208].hex(' ',4))
        except Exception as e:print('ERR',f,repr(e))
    print(c.most_common(12),'overruns',bad);print(sz.most_common(12))
