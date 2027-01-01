"""mkpatch.py NEW.iso OUT.xdelta : VCDIFF (RFC 3284, xdelta3-compatible, no secondary compression) patch from the original ISO to NEW.iso.
Data that only moved inside an 8 MB window is copied from the original, so the patch holds little beyond what is new."""
import os,sys,struct,zlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SRC=os.path.join(R,'Gunvari Collection + Time Crisis (Japan) (With GunCon2).iso');W=1<<23;K=32
def vi(n):
    o=[n&127];n>>=7
    while n:o.append(n&127|128);n>>=7
    return bytes(o[::-1])
M=[np.uint64(x) for x in(0x9E3779B97F4A7C15,0xC2B2AE3D27D4EB4F,0x165667B19E3779F9,0x27D4EB2F165667C5)]
def hashes(b,at):
    """64-bit mix of the 32 bytes at each offset in at"""
    a=np.frombuffer(b,np.uint8);h=np.zeros(len(at),np.uint64)
    for k in range(4):
        v=np.zeros(len(at),np.uint64)
        for j in range(8):v|=a[at+8*k+j].astype(np.uint64)<<np.uint64(8*j)
        h=(h^v)*M[k];h^=h>>np.uint64(29)
    return h
def window(job):
    src,new,pos,n=job
    with open(src,'rb') as f:f.seek(pos);s=f.read(n)
    with open(new,'rb') as f:f.seek(pos);t=f.read(n)
    ins=[]                                                     # ('C',address,length) or ('A',start,length)
    def copy(a,l):
        if l:ins.append(('C',a,l))
    def add(a,l):
        if l:ins.append(('A',a,l))
    if s==t:copy(0,n)
    else:
        S=np.frombuffer(s,np.uint8);T=np.frombuffer(t,np.uint8);bl=np.nonzero(np.add.reduceat(S!=T,np.arange(0,n,2048)))[0];regs=[]
        for b in bl.tolist():
            if regs and regs[-1][1]>=b*2048-65536:regs[-1][1]=min(n,b*2048+2048)
            else:regs.append([b*2048,min(n,b*2048+2048)])
        at=np.arange(0,n-K,K);hs=hashes(s,at);order=np.argsort(hs,kind='stable');hs=hs[order];at=at[order];p=0
        for a,e in regs:
            copy(p,a-p);p=a;i=a;q=np.arange(a,max(a,min(e,n-K)))
            if len(q):
                h=hashes(t,q);x=np.minimum(np.searchsorted(hs,h),len(hs)-1);ok=hs[x]==h;cand=q[ok].tolist();fr=at[x[ok]].tolist()
            else:cand=fr=[]
            # same-place runs of 32 bytes or more are candidates as well
            for c,f in zip(cand,fr):
                if c<i:continue
                f=c if s[c:c+K]==t[c:c+K] else f
                if s[f:f+K]!=t[c:c+K]:continue
                l=K;st=4096
                while l<e-c and f+l<n:
                    m=min(st,e-c-l,n-f-l);u=S[f+l:f+l+m]!=T[c+l:c+l+m];z=int(u.argmax()) if u.any() else -1
                    if z>=0:l+=z;break
                    l+=m
                b=0
                while c-b>i and f-b>0 and s[f-b-1]==t[c-b-1]:b+=1
                add(i,c-b-i);copy(f-b,l+b);i=c+l
            add(i,e-i);p=e
        copy(p,n-p)
    D=bytearray();I=bytearray();A=bytearray();chk=bytearray()
    for k,a,l in ins:
        if k=='C':I+=b'\x13'+vi(l);A+=vi(a)
        else:I+=b'\x01'+vi(l);D+=t[a:a+l]
    body=vi(n)+b'\0'+vi(len(D))+vi(len(I))+vi(len(A))+struct.pack('>I',zlib.adler32(t))+D+I+A
    return b'\x05'+vi(n)+vi(pos)+vi(len(body))+body,len(D)
def main():
    new,out=sys.argv[1:3];n=os.path.getsize(SRC);assert n==os.path.getsize(new);J=[(SRC,new,p,min(W,n-p)) for p in range(0,n,W)];add=0
    with ProcessPoolExecutor(6) as ex,open(out,'wb') as f:
        f.write(b'\xd6\xc3\xc4\0\0')
        for b,d in ex.map(window,J):f.write(b);add+=d
    print('windows',len(J),'new data',add,'patch size',os.path.getsize(out))
if __name__=='__main__':main()
