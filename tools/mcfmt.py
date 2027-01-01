"""Second packed format, used by GunBarl's memory card screens: u32 big-endian (size-1), then flag bytes (LSB first, 1 = literal)
and u16le matches (distance << 4 | length-3). Positions before the start of output read as zero."""
import struct
def unpack(d,p):
    n=struct.unpack_from('>I',d,p)[0]+1;p+=4;o=bytearray()
    while len(o)<n:
        f=d[p];p+=1
        for b in range(8):
            if len(o)>=n:break
            if f>>b&1:o.append(d[p]);p+=1
            else:
                v=d[p]|d[p+1]<<8;p+=2;D=v>>4
                if D==0:raise ValueError('distance 0')
                for _ in range((v&15)+3):s=len(o)-D;o.append(o[s] if s>=0 else 0)
    if len(o)!=n:raise ValueError('overrun')
    return bytes(o),p
def pack(b):
    """smallest encoding (dynamic programming over literals and matches that stay inside the data)"""
    n=len(b);best=[None]*n;H={}
    for i in range(n):
        L0=D0=0;c=H.setdefault(bytes(b[i:i+3]),[])
        for k in reversed(c):
            if i-k>4095 or L0==18:break
            L=0
            while L<18 and i+L<n and b[k+L]==b[i+L]:L+=1
            if L>L0:L0,D0=L,i-k
        best[i]=(L0,D0) if L0>=3 else (0,0);c.append(i)
    cost=[0]*(n+1);use=[1]*n
    for i in range(n-1,-1,-1):
        cost[i]=cost[i+1]+9
        for L in range(3,best[i][0]+1):
            if cost[i+L]+17<cost[i]:cost[i]=cost[i+L]+17;use[i]=L
    out=bytearray(struct.pack('>I',n-1));i=0
    while i<n:
        f=0;buf=bytearray()
        for bit in range(8):
            if i>=n:break
            if use[i]==1:f|=1<<bit;buf.append(b[i])
            else:buf+=struct.pack('<H',best[i][1]<<4|use[i]-3)
            i+=use[i]
        out.append(f);out+=buf
    r=bytes(out);assert unpack(r,0)[0]==bytes(b);return r
