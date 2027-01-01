import sys,struct,re,glob,os;sys.path[:0]=['tools']
import numpy as np
from usdec import dec
def tables(f):
    """pointer tables whose entries lead to ff-terminated US caption strings: [(offset,[texts])]"""
    u=open(f,'rb').read();v=np.frombuffer(u[:len(u)//4*4],'<u4').astype(np.int64)
    n=len(v);best=(0,0)
    isp=(v>=0x80010000)&(v<0x80200000)
    # base: pointer p -> file offset p-base where the byte before is ff or 0 and the string decodes
    cand={}
    ends={m.end() for m in re.finditer(rb'\xff\0{0,3}',u)}
    P=v[isp][:4000]
    import collections
    c=collections.Counter()
    st=[(e+3)//4*4 for e in ends if e+8<len(u) and 0<=u[(e+3)//4*4]<26 and 32<=u[(e+3)//4*4+1]<58]
    for q in set(P.tolist()):
        for s in st[:120]:c[q-s]+=1
    base=c.most_common(1)[0][0];T=[];k=0
    while k<n:
        r=[]
        while k<n and isp[k]:
            o=int(v[k]-base)
            if not 0<=o<len(u):break
            e=u.find(b'\xff',o)
            if e<0 or e-o>120 or any(b>0xa9 and b not in(0xfe,) for b in u[o:e]):break
            r.append(dec(u[o:e]));k+=1
        if len(r)>1:T.append(((k-len(r))*4,r))
        k+=1
    return base,T
if __name__=='__main__':
    for f in sys.argv[1:]:
        b,T=tables(f);print('==',f,hex(b))
        for a,r in T:
            if sum(' ' in x for x in r)>=2:
                print(hex(a),len(r))
                for i,x in enumerate(r):print('  ',i,x)
