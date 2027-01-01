"""Match PB3 images: JP separate files vs. US sector-aligned packs."""
import os,sys,struct,glob
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gunlz import images,table
def packs(p):
    d=open(p,'rb').read();c=[]
    for o in range(0,len(d),2048):
        if table(d,o,len(d)):c.append(o)
    return d,c
us={};n=0
for f in('work/pb3/STAGE.BIN','work/pb3/PRGBIN.BIN'):
    d,c=packs(f)
    for i,o in enumerate(c):
        e=c[i+1] if i+1<len(c) else len(d)
        for path,s,a in images(d[o:e]):us.setdefault((a.shape,a.tobytes()),(os.path.basename(f),i,path));n+=1
print('US PB3 images',n,'unique',len(us))
T=D=0;un={};rows=[]
for f in sorted(glob.glob('work/jp/G3DATA/S*/**/*.BIN',recursive=True)):
    A=list(images(open(f,'rb').read()));m=[(p,a) for p,s,a in A if (a.shape,a.tobytes()) not in us]
    T+=len(A);D+=len(m)
    for p,a in m:un.setdefault((a.shape,a.tobytes()),a)
    rows.append('%s %d/%d'%(os.path.basename(f),len(m),len(A)))
print('JP PB3 images',T,'without identical US image',D,'unique',len(un));print(' | '.join(rows))
