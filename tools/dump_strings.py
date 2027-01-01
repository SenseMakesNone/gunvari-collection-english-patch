"""Raw recon dump of every string candidate: docs/strings_found.tsv (offset, encoding, pointer?, text)."""
import sys,struct,re;sys.path.insert(0,'tools')
from fontmap import G
import numpy as np
B=0x450200;out=[];cnt={}
def add(g,k,o,p,t):out.append((g,k,f'0x{o:x}','ptr' if p else '-',t));cnt[g,k]=cnt.get((g,k),0)+1
for g in('GAME01','GAME02','GAME03'):
    d=open(f'work/jp/PROGBIN/{g}.BIN','rb').read();a=np.frombuffer(d[:len(d)//4*4],'<u4');tg=set((a[(a>=B)&(a<B+len(d))]-B).tolist())
    for l in open(f'work/sjis_{g}.txt',encoding='utf-8'):
        o,p,t=l.rstrip('\n').split('\t')
        if re.search('[ぁ-んァ-ヴー]',t):add(g,'sjis',int(o,16),p=='P',t)
    if g=='GAME01':
        for l in open('work/out/pb1_comments.txt',encoding='utf-8'):
            o,n,t=l.rstrip('\n').split('\t');add(g,'tilexy',int(o,16),int(o,16) in tg,t)
    for lo,hi,base in {'GAME01':((0x5d1000,0x5dd000,1),(0x82e000,0x840000,1)),'GAME02':((0x580a00,0x59c000,0),(0x683000,0x68c000,0)),'GAME03':((0x4ba400,0x4bb000,0),)}[g]:
        for x in sorted(t for t in tg if lo<=t<hi and t%2==0):
            v=[]
            for c in struct.unpack_from('<400H',d,x):
                if c in(0xffff,0x8003):break
                v.append(c)
            k=[c for c in v if c<0x200]
            if len(v)<4 or len(k)<.7*len(v) or len(set(k))<4 or sum(c<160 for c in k)<.45*len(k):continue
            s=''.join((G[c] if c<len(G) else '<%x>'%c) if base==0 and c!=0xfffe else ('/' if c in(0xfffe,0x8000) else '<%x>'%c) if (base==0 or c>=0x8000) else ('　'+G)[c] if c<80 else '<%x>'%c for c in v)
            add(g,'tile16-game' if base==0 else 'tile16-quest(partial map)',x,True,s)
open('docs/strings_found.tsv','w',encoding='utf-8').write('program\tencoding\tfile offset\tpointer\ttext\n'+'\n'.join('\t'.join(r) for r in out)+'\n')
print(cnt,len(out))
