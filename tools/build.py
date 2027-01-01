"""Build a patched ISO from the untouched original.

usage: build.py OUT.iso [REPLACEMENT_DIR]
Every file under REPLACEMENT_DIR (default build/files) replaces the disc file with the same path.
Replacements must be no longer than the original file; shorter ones are zero padded, so no
sector, directory record or UDF entry ever changes. The original is opened read-only.
"""
import hashlib,os,sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from disc import Disc
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC=os.path.join(ROOT,'Gunvari Collection + Time Crisis (Japan) (With GunCon2).iso')
SIZE=3329818624;MD5='c8477afb80b0780e11b229167b3c3bf2'
def copy(src,dst):
    h=hashlib.md5()
    with ThreadPoolExecutor(1) as ex,open(src,'rb') as i,open(dst,'wb') as o:
        job=None
        while b:=i.read(1<<24):
            if job:job.result()
            job=ex.submit(h.update,b);o.write(b)
        if job:job.result()
    return h.hexdigest()
def digest(p):
    h=hashlib.md5()
    with open(p,'rb') as f:
        while b:=f.read(1<<24):h.update(b)
    return h.hexdigest()
def main():
    out=os.path.abspath(sys.argv[1]);rep=os.path.abspath(sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,'build','files'))
    if os.path.dirname(out)!=os.path.join(ROOT,'build') or os.path.exists(out) and os.path.samefile(out,SRC):sys.exit('output must be inside build/')
    if os.path.getsize(SRC)!=SIZE:sys.exit('wrong source size')
    index={n:(l,s) for n,l,s in Disc(SRC).walk()};todo=[]
    for d,_,fs in os.walk(rep):
        for f in fs:
            p=os.path.join(d,f);n=os.path.relpath(p,rep).replace(os.sep,'/')
            if n not in index:sys.exit('not on disc: '+n)
            b=open(p,'rb').read()
            if len(b)>index[n][1]:sys.exit(f'{n}: {len(b)-index[n][1]} bytes too long')
            todo.append((n,b.ljust(index[n][1],b'\0')))
    m=copy(SRC,out)
    if m!=MD5:os.remove(out);sys.exit('source MD5 mismatch '+m)
    with open(out,'r+b') as o:
        for n,b in todo:o.seek(index[n][0]*2048);o.write(b);print('replaced',n)
    r=digest(out);print('source MD5 ok; output',os.path.getsize(out),r,'IDENTICAL' if r==MD5 else 'modified')
if __name__=='__main__':main()
