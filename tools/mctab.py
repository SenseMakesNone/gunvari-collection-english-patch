"""Tables of pictures in the second packed format: entries (u16 x, u16 y, u16 0x8000|words, u16 height, u32 pointer).
jp(prog) and us(file) return {offset of entry: (x,y,words,height,offset of data,pixels,packed length)}; palettes are uncompressed entries."""
import collections,os,struct,sys
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
import mcfmt
def entries(d,lo,hi):
    v=np.frombuffer(d[:len(d)//2*2],'<u2');n=len(v)-6;p=v[4:4+n].astype(np.int64)|v[5:5+n].astype(np.int64)<<16;w=v[2:2+n]
    ok=(w>0x8000)&(w<=0x8040)&(v[3:3+n]>0)&(v[3:3+n]<=256)&(v[:n]<1024)&(v[1:1+n]<512)&(p>=lo)&(p<hi)
    return [(i*2,int(v[i]),int(v[i+1]),int(v[i+2]&0x7fff),int(v[i+3]),int(p[i])) for i in np.nonzero(ok)[0]]
def read(d,E,base):
    r={}
    for a,x,y,w,h,p in E:
        o=p-base
        if not 0<=o<len(d)-8 or struct.unpack_from('>I',d,o)[0]+1!=w*2*h:continue
        try:b,e=mcfmt.unpack(d,o)
        except (ValueError,IndexError):continue
        r[a]=(x,y,w,h,o,b,e-o)
    return r
def jp(prog):
    d=open(f'{R}/work/jp/PROGBIN/{prog}.BIN','rb').read();return read(d,entries(d,0x450200,0x450200+len(d)),0x450200)
def us(path):
    d=open(path,'rb').read();E=entries(d,0x80010000,0x80200000)
    if not E:return {},0
    v=collections.Counter();a=np.frombuffer(d,np.uint8).astype(np.int64);be=a[:-3]<<24|a[1:-2]<<16|a[2:-1]<<8|a[3:];at=collections.defaultdict(list)
    for o in np.nonzero(be<0x10000)[0].tolist():at[int(be[o])+1].append(o)
    for _,x,y,w,h,p in E:
        for o in at.get(w*2*h,()):v[p-o]+=1
    if not v:return {},0
    base=v.most_common(1)[0][0];return read(d,E,base),base
if __name__=='__main__':
    import glob
    for f in sorted(glob.glob(R+'/work/pb1/PRG/*.PRG')+glob.glob(R+'/work/pb1/SLUS*')+glob.glob(R+'/work/pb2/PRG/*.PRG')):
        r,b=us(f);print(os.path.basename(f),len(r),hex(b))
    print('GAME01',len(jp('GAME01')),'GAME02',len(jp('GAME02')))
