"""ISO allocation map: order on disc, gaps, slack, volume size, UDF check."""
import sys,struct
sys.path.insert(0,'tools')
from disc import Disc
d=Disc('Gunvari Collection + Time Crisis (Japan) (With GunCon2).iso');L=sorted((l,s,n) for n,l,s in d.walk())
pvd=d.read(16,2048);print('volume id',pvd[40:72],'sectors',struct.unpack_from('<I',pvd,80)[0],'actual',d.size//2048)
print('descriptors',[d.read(i,2048)[:6] for i in range(16,22)],'UDF anchor tag',d.read(256,4).hex())
import collections
g=collections.OrderedDict()
for l,s,n in L:
    k=n.split('/')[0] if '/' in n else n
    a=g.setdefault(k,[l,0,0,0]);a[1]+=1;a[2]+=s;a[3]=l+(s+2047)//2048
for k,(l,c,s,e) in sorted(g.items(),key=lambda x:x[1][0]):print(f'{k:14} first LBA {l:8} end {e:8} files {c:4} bytes {s:12}')
p=None;gap=0
for l,s,n in L:
    if p and l>p[0]:gap+=1;print('gap',l-p[0],'sectors before',n) if gap<8 else 0
    if p and l<p[0]:print('overlap',n)
    p=(l+(s+2047)//2048,n)
print('gaps',gap,'tail sectors',d.size//2048-p[0])
for f in('DUMMY1.BIN','DUMMY2.BIN'):
    l,s=[(l,s) for l,s,n in L if n==f][0];print(f,'all zero in 5 samples:',all(not any(d.read(l+s//2048*k//5,65536)) for k in range(5)))
