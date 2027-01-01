"""Pair the pictures in the Japanese GunBullet/GunBarl files with the US discs' copies. gunpairs.py -> work/pairs.pkl + summary"""
import os,re,struct,sys,pickle
from concurrent.futures import ProcessPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,'tools')
from gunlz import leaves,unlz,tim
def tree(d):
    r={}
    for b,_,fs in os.walk(d):
        for f in fs:r[f.upper()]=os.path.join(b,f).replace('\\','/')
    return r
def load(p):
    d=open(p,'rb').read();o={}
    for path,s,e in leaves(d):
        r=unlz(d,s);b=r[0] if r else d[s:e];o[path]=(bool(r),s,e,b)
    return o
def hdr(b):
    if tim(b) is None:return None
    f,=struct.unpack_from('<I',b,4);p=8;c=None
    if f&8:n,x,y,w,h=struct.unpack_from('<IHHHH',b,p);c=(x,y,w,h);p+=n
    n,x,y,w,h=struct.unpack_from('<IHHHH',b,p);return f&3,c,(x,y,w,h)
def one(a):
    g,n,j,u=a;J,U=load(j),load(u);R=[]
    for k,(z,s,e,b) in J.items():
        if k in U and U[k][3]==b:continue
        R.append((g,n,k,z,e-s,hdr(b),b,U[k][3] if k in U else None,hdr(U[k][3]) if k in U else None))
    return n,len(J),len(U),len(R),R
def main():
    jobs=[]
    for g,jd,ud in(('1','work/jp/G1DATA','work/pb1'),('2','work/jp/G2DATA','work/pb2')):
        J,U=tree(jd),tree(ud)
        for n,p in sorted(J.items()):
            if n.endswith(('.GCM','.PRG','.VB')) or '/MUSIC/' in p:continue
            q=next((U[c] for c in(n,n.replace('STGDAT','STAGE') if g=='1' else n) if c in U),None)
            if q:jobs.append((g,n,p,q))
            else:print('no US file:',g,n)
    A=[]
    with ProcessPoolExecutor(6) as ex:
        for (g,n,_,_),(_,a,b,c,R) in zip(jobs,ex.map(one,jobs)):
            if c:print(g,n,f'leaves {a}/{b} differ {c}:',' '.join('.'.join(map(str,r[2]))+('' if r[5] else '*data')+('' if r[7] else '!noUS')+('' if r[5]==r[8] or not r[7] else '~hdr') for r in R)[:900])
            A+=R
    pickle.dump(A,open('work/pairs.pkl','wb'));print(len(A))
if __name__=='__main__':main()
