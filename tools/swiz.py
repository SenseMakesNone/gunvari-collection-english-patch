"""Swizzled P2IG pictures (header byte 12 bit 3): the pixel data is uploaded as 32-bit pixels, 32 wide for wide 4-bit pictures.
read(b) -> RGBA, write(b,indices) -> bytes; order() maps every pixel to its place in the data."""
import functools
import numpy as np,ptex
B32=np.array([[0,1,4,5,16,17,20,21],[2,3,6,7,18,19,22,23],[8,9,12,13,24,25,28,29],[10,11,14,15,26,27,30,31]])
B4=np.array([[0,2,8,10],[1,3,9,11],[4,6,12,14],[5,7,13,15],[16,18,24,26],[17,19,25,27],[20,22,28,30],[21,23,29,31]])
_r=lambda s:[int(x) for x in s.split()]
_a=lambda s:[s+8*0+k for k in(0,8,32,40,64,72,96,104)]
_row=lambda f:[v+k for k in(0,2,4,6) for v in f]
_c=[_row([0,8,32,40,64,72,96,104]),_row([16,24,48,56,80,88,112,120]),_row([65,73,97,105,1,9,33,41]),_row([81,89,113,121,17,25,49,57]),
    _row([192,200,224,232,128,136,160,168]),_row([208,216,240,248,144,152,176,184]),_row([129,137,161,169,193,201,225,233]),_row([145,153,177,185,209,217,241,249])]
C4=np.array(_c+[[v+256 for v in r] for r in _c]);C32=np.array([0,1,4,5,8,9,12,13,2,3,6,7,10,11,14,15])
def t4(w,h,bw):
    y,x=np.mgrid[:h,:w];return ((y//128*bw+x//128)*32+B4[y%128//16,x%128//32])*512+C4[y%16,x%32]
_d=[[0,4,16,20,32,36,48,52],[8,12,24,28,40,44,56,60],[33,37,49,53,1,5,17,21],[41,45,57,61,9,13,25,29],[96,100,112,116,64,68,80,84],[104,108,120,124,72,76,88,92],[65,69,81,85,97,101,113,117],[73,77,89,93,105,109,121,125]]
_d=[[v+k for k in(0,2) for v in r] for r in _d];C8=np.array(_d+[[v+128 for v in r] for r in _d])
def t8(w,h,bw):
    y,x=np.mgrid[:h,:w];return ((y//64*bw+x//128)*32+B32[y%64//16,x%128//16])*256+C8[y%16,x%16]
def up32(W,H,bw):
    y,x=np.mgrid[:H,:W];a=((y//32*bw+x//64)*32+B32[y%32//8,x%64//8])*64+(y%8//2)*16+C32[(y%2)*8+x%8];return (a[...,None]*8+np.arange(8)).reshape(-1)
@functools.lru_cache(None)
def order(w,h,bits=4):
    """the first upload shape that covers the picture exactly"""
    n=w*h;k=32//bits;tx=t4 if bits==4 else t8
    for W in(8,16,32,64,128,256,512):
        H=n//k//W
        if H<1 or H*W*k!=n:continue
        for bu in(1,2,4,8):
            if bu*64<W:continue
            for bt in(1,2,4,8):
                if bt*128<w and bt<w/128:continue
                u=up32(W,H,bu)
                if bits==8:u=u[::2]//2
                t=tx(w,h,bt);inv=np.full(max(u.max(),t.max())+1,-1);inv[u]=np.arange(n);o=inv[t]
                if (o>=0).all():return o
    return None
def indices(b):
    w,h,psm,co,cs,po,ps=ptex.info(b)
    if not b[12]&8:return ptex.indices(b)
    o=order(w,h,4 if psm==0x14 else 8)
    if o is None:return None
    if psm==0x13:return np.frombuffer(b,np.uint8,ps,po)[o]
    r=np.frombuffer(b,np.uint8,ps,po);return np.stack([r&15,r>>4],1).reshape(-1)[o]
def write(b,i):
    w,h,psm,co,cs,po,ps=ptex.info(b);o=order(w,h);f=np.zeros(w*h,np.uint8);f[o.reshape(-1)]=i.reshape(-1);o2=bytearray(b);f=f[::2]|f[1::2]<<4;o2[po:po+len(f)]=f.tobytes();o2=bytes(o2);assert (indices(o2)==i).all();return o2
