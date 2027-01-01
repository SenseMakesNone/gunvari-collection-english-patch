"""MD5+SHA-1 of every input file. checksums.py write|verify"""
import hashlib,glob,sys,os
from concurrent.futures import ThreadPoolExecutor
F=sorted(glob.glob('*.iso')+glob.glob('English References/**/*.*',recursive=True));F=[f.replace('\\','/') for f in F if os.path.isfile(f)]
def h(f):
    m,s=hashlib.md5(),hashlib.sha1()
    with open(f,'rb') as i:
        while b:=i.read(1<<22):m.update(b);s.update(b)
    return f'{m.hexdigest()}  {s.hexdigest()}  {os.path.getsize(f)}  {f}'
with ThreadPoolExecutor(4) as e:R=list(e.map(h,F))
if sys.argv[1]=='write':
    assert not os.path.exists('docs/checksums.txt'),'already recorded'
    open('docs/checksums.txt','w',encoding='utf-8').write('\n'.join(R)+'\n');print(len(R),'recorded');print(R[-1] if 'iso' in R[-1] else [r for r in R if '.iso' in r][0])
else:
    o=open('docs/checksums.txt',encoding='utf-8').read().split('\n')[:-1];print('MATCH' if o==R else 'MISMATCH',len(o),len(R));[print(a) for a in set(o)^set(R)]
