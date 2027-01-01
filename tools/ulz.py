"""Namco ULZ (PS1 Time Crisis): 'ULZ\\x1a', u8 0,0,type 2,nbits; u32 literal offset, match offset, unpacked size; flag bits at 0x14."""
import struct
def unulz(b,msb=False):
    nb=b[7];lo,mo,size=struct.unpack_from('<3I',b,8);out=bytearray();fp=0x14;mask=(1<<nb)-1;fl=n=0
    while len(out)<size:
        if n==0:fl,=struct.unpack_from('<I',b,fp);fp+=4;n=32
        n-=1
        bit=(fl>>n if msb else fl>>(31-n))&1
        if bit:out.append(b[lo]);lo+=1
        else:
            v,=struct.unpack_from('<H',b,mo);mo+=2;k=(v&mask)+1
            for _ in range((v>>nb)+2):out.append(out[-k])
    return bytes(out[:size])
