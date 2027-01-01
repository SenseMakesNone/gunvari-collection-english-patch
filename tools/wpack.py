"""Rebuild collection-menu containers with replaced leaves.

rebuild(data, {path: new_leaf_bytes}) -> new container. Untouched leaves keep their original compressed bytes.
pack16(raw) -> Wp16 stream. Literals and matches both cost 17 bits, so greedy longest match is optimal."""
import os,struct,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from wplz import unlz16
def pack16(raw):
    if len(raw)%2:raw+=b'\0'
    a=struct.unpack('<%dH'%(len(raw)//2),raw);n=len(a);i=0;tok=[];chain={}
    def add(p):
        if p+1<n:chain.setdefault((a[p],a[p+1]),[]).append(p)
    while i<n:
        best=0;d=0
        for c in reversed(chain.get((a[i],a[i+1]),())) if i+1<n else ():
            if i-c>2047:break
            if best and (i+best>=n or a[c+best]!=a[i+best]):continue
            l=2;m=min(33,n-i)
            while l<m and a[c+l]==a[i+l]:l+=1
            if l>best:
                best=l;d=i-c
                if l==m:break
        if best>1:tok.append((0,d<<5|best-2));e=i+best
        else:tok.append((1,a[i]));e=i+1
        while i<e:add(i);i+=1
    o=bytearray()
    for k in range(0,len(tok),32):
        t=tok[k:k+32];o+=struct.pack('<I',sum(f<<j for j,(f,_) in enumerate(t)))+struct.pack('<%dH'%len(t),*[v for _,v in t])
    return bytes(o)
def _build(d,b,end,path,new,used):
    t=d[b:b+4]
    if t==b'Wpbb':
        n,=struct.unpack_from('<I',d,b+4);off=list(struct.unpack_from('<%di'%n,d,b+8))
        o=bytearray(d[b:b+8+4*n]);starts=sorted({x for x in off if x>0})
        if starts:o+=d[b+8+4*n:b+starts[0]]
        res={}
        for s,e in zip(starts,starts[1:]+[end-b]):
            i=off.index(s);res[s]=len(o);o+=_build(d,b+s,b+e,path+(i,),new,used)
        for i,x in enumerate(off):
            if x>0:struct.pack_into('<i',o,8+4*i,res[x])
        return bytes(o)
    if t in(b'WpNO',b'Wp16'):
        n,=struct.unpack_from('<I',d,b+4)
        if t==b'WpNO' and d[b+8:b+12]==b'Wpbb':
            body=_build(d,b+8,b+8+n,path,new,used);return t+struct.pack('<I',len(body))+body+d[b+8+n:end]
        if path in new:
            used.add(path);x=new[path]
            if len(x)!=n:raise ValueError('leaf size changed')
            c=x if t==b'WpNO' else pack16(x)
            if t==b'Wp16':assert unlz16(c,0,n)[0][:n]==x
            return t+struct.pack('<I',n)+c+b'\0'*(-len(c)%4)
    return d[b:end]
def rebuild(d,new):
    used=set();r=_build(d,0,len(d),(),new,used)
    if used!=set(new):raise KeyError(set(new)-used)
    return r
