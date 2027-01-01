"""Pair JP and US archive images, count which differ: how much art needs English."""
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gunlz import images
import numpy as np
def tree(d):
    r={}
    for b,_,fs in os.walk(d):
        for f in fs:
            if f.endswith('.BIN'): r[re.sub('^STAGE(?=\d\d\.)','STGDAT',f) if 'pb1' in d else f]=os.path.join(b,f)
    return r
for j,u in(('work/jp/G1DATA','work/pb1'),('work/jp/G2DATA','work/pb2')):
    J,U=tree(j),tree(u);T=np.zeros(5,int);rows=[]
    for f,p in sorted(J.items()):
        A=[(x[0],x[2]) for x in images(open(p,'rb').read())]
        if not A: continue
        if f not in U: rows.append((f,len(A),'JP only'));continue
        B=[x[2] for x in images(open(U[f],'rb').read())]
        keys={(b.shape,b.tobytes()) for b in B}
        un=[(q,a) for q,a in A if (a.shape,a.tobytes()) not in keys]
        jk={(a.shape,a.tobytes()) for _,a in A}
        ub=[b for b in B if (b.shape,b.tobytes()) not in jk]
        shapes=[b.shape for b in ub];sz=0
        for q,a in un:
            if a.shape in shapes: shapes.remove(a.shape);sz+=1
        T+=[len(A),len(A)-len(un),len(un),sz,0]
        if un: rows.append((f,len(A),'differ %d, same-size US candidate %d'%(len(un),sz)))
    print('##',j,'images',T[0],'identical',T[1],'differ',T[2],'of which same-size US candidate',T[3])
    for r in rows: print('  ',*r)
