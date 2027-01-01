"""Count image signatures per data group: PS1 TIM, PS2 TIM2, Wpbb containers."""
import os,struct,sys
def tims(d):
    r=[];p=d.find(b'\x10\0\0\0')
    while p>=0:
        if p%4==0 and p+20<len(d):
            f,=struct.unpack_from('<I',d,p+4)
            if f in(0,1,2,3,8,9):
                q=p+8;ok=True;clut=None
                if f&8:
                    n,x,y,w,h=struct.unpack_from('<IHHHH',d,q)
                    ok=n==12+2*w*h and 0<w<=1024 and 0<h<=512
                    clut=(q+12,w,h);q+=n
                if ok and q+12<=len(d):
                    n,x,y,w,h=struct.unpack_from('<IHHHH',d,q)
                    if n in(12+2*w*h,12+2*w*h+2) and 0<w<=1024 and 0<h<=512 and q+n<=len(d)+4:
                        r.append((p,f,clut,q+12,w,h))
        p=d.find(b'\x10\0\0\0',p+1)
    return r
if __name__=='__main__':
    for root in sys.argv[1:]:
        for b,_,fs in os.walk(root):
            t=[0]*5;ex=[]
            for f in sorted(fs):
                if f.endswith(('.GCM','.PSS','.STR')):continue
                d=open(os.path.join(b,f),'rb').read();a=len(tims(d))
                t[0]+=1;t[1]+=a;t[2]+=d.count(b'TIM2');t[3]+=d.count(b'Wpbb');t[4]+=len(d)
                ex.append('%s:%d'%(f,a))
            if t[0]:print(b,'files',t[0],'TIM',t[1],'TIM2',t[2],'Wpbb',t[3],'bytes',t[4],'|',' '.join(ex[:14]))
