"""P2IG pixels: read() -> RGBA array; write() -> new leaf bytes using the texture's own palette (unswizzled textures)."""
import struct
import numpy as np
def info(b):
    lw,lh=struct.unpack_from('<HH',b,0x20);psm,=struct.unpack_from('<I',b,0x24)
    return (1<<lw,1<<lh,psm)+struct.unpack_from('<4I',b,0x40)
def palette(b):
    w,h,psm,co,cs,po,ps=info(b);p=np.frombuffer(b,np.uint8,cs,co).reshape(-1,4)
    if psm==0x13:
        i=np.arange(256);p=p[(i&~0x18)|((i&8)<<1)|((i&16)>>1)]
    return p
def indices(b):
    w,h,psm,co,cs,po,ps=info(b);assert not b[12]&8,'swizzled';r=np.frombuffer(b,np.uint8,ps,po)
    if psm==0x14:r=np.stack([r&15,r>>4],1).reshape(-1)
    return r[:w*h].reshape(h,w)
def read(b):return palette(b)[indices(b)]
def write(b,new):
    """Unchanged pixels keep their exact index; changed ones take the nearest palette entry."""
    w,h,psm,co,cs,po,ps=info(b);p=palette(b).astype(int);i=indices(b).copy();old=p[i];ch=(old!=new).any(2)
    q=new[ch].astype(int);u,inv=np.unique(q,axis=0,return_inverse=True);d=(p[None]-u[:,None])**2;d[...,3]*=4
    i[ch]=d.sum(2).argmin(1)[inv.reshape(-1)];f=i.reshape(-1).astype(np.uint8)
    if psm==0x14:f=f[::2]|f[1::2]<<4
    o=bytearray(b);o[po:po+len(f)]=f.tobytes();return bytes(o)
