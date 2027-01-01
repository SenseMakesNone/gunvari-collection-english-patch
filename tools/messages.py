"""Write the English system messages into copies of GAME01/GAME02 and patch the font routine in the main program.
Needs build/files/SLPS_251.65 from bootart.py. Also writes docs/messages_table.tsv."""
import os,re,struct,sys
sys.stdout.reconfigure(encoding='utf-8')
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path[:0]=['patch','tools']
from messages_data import M,CELLS
from fontmock import glyphs,STY
import numpy as np
SJ=rb'(?:[\x81-\x9f\xe0-\xea][\x40-\xfc])+'
os.makedirs('build/files/PROGBIN',exist_ok=True)
us=set();bad=0
for p in('pb1/PRG/OPTION','pb1/PRG/SAVE','pb1/PRG/TRA','pb1/PRG/TEAM','pb2/PRG/MEMCARD'):
    us|={m.group().decode().strip() for m in re.finditer(rb'[\x20-\x7e]{28}(?=\0)',open(f'work/{p}.PRG','rb').read())}
rows=['file\toffset\tJapanese\tPS1 English match\tchosen English'];left=[];nus=nfr=0
for g,T in M.items():
    d=bytearray(open(f'work/jp/PROGBIN/{g}.BIN','rb').read());src=bytes(d);done=set()
    for o,al,ls in T:
        t=[(x,'us') if isinstance(x,str) else x for x in ls];w=max(len(x) for x,_ in t)
        for i,(x,k) in enumerate(t):
            a=o+32*i;e=src.index(0,a);n=e-a;jp=src[a:e];assert n in(28,32) and re.fullmatch(SJ,jp) and a not in done,(g,hex(a),n)
            if x and k=='us' and x not in us:print('NOT US:',x);bad=1
            s=((' '*((n-w)//2) if al=='c' else '')+x).ljust(n);assert len(s)==n,(g,hex(a),x)
            d[a:e]=s.encode();done.add(a);nus+=k=='us' and x!='';nfr+=k!='us'
            rows.append('\t'.join([f'PROGBIN/{g}.BIN',hex(a),jp.decode('cp932').rstrip('　'),x if k=='us' and x else '-',x]))
    for a,b,x in CELLS[g]:
        rows.append('\t'.join([f'PROGBIN/{g}.BIN',hex(a+b),src[a+b:a+b+len(x)].decode('cp932').strip('　'),'-',x.strip()+' (game adds digits)']))
        assert len(x)%2==0;d[a+b:a+b+len(x)]=x.encode()
    assert len(d)==len(src);open(f'build/files/PROGBIN/{g}.BIN','wb').write(d)
    E=open('work/jp/SLPS_251.65','rb').read();TAB=(0x231f38,0x231f38+600);tab=[E[0x231f38+2*i:0x231f38+2*i+2] for i in range(300)]
    # Japanese text still in this program that is made only of system-font characters
    # (one-character hits are program bytes; the digits, which the game does use singly, are always kept)
    for g2,m in [(g,m) for m in re.finditer(rb'(?<=\0)'+SJ+rb'(?=\0)',bytes(d))]+[('SLPS',m) for m in re.finditer(rb'(?<=\0)'+SJ+rb'(?=\0)',E) if not TAB[0]-2<=m.start()<TAB[1]]:
        c=[m.group()[i:i+2] for i in range(0,len(m.group()),2)]
        if all(x in tab for x in c) and len(c)>1 and m.start()>0x100000:left.append((g2,hex(m.start()),m.group().decode('cp932'),{tab.index(x) for x in c}))
assert not bad
print(nus,'lines in US wording,',nfr,'fresh or adapted')
print('still in the wide font:',[(a,b,c) for a,b,c,_ in left])
# --- font: letters replace glyphs no remaining text uses
used=set().union(*[x[3] for x in left],{0}|{tab.index(chr(0xff10+i).encode('cp932')) for i in range(10)})
NEED=49;k=next(i for i in range(1,300-NEED) if not used&set(range(i,i+NEED)));GL=0x331198
HALF=GL+128*k;BUF=HALF+48*128
E=bytearray(open('build/files/SLPS_251.65','rb').read());G=glyphs(STY['A'][0])
f=bytearray()
for c in map(chr,range(32,127)):
    g=G[c].astype(int).copy();g[15]=0;f+=bytes(int(g[y,x]<<4|g[y,x+1]) for y in range(16) for x in range(0,8,2))
E[HALF-0xff000:HALF-0xff000+len(f)]=f
print(f'letters at glyph slots {k}-{k+47}, work cell {k+48}')
# --- code: lookup(code). Top bit set = Japanese, as before; otherwise two ASCII letters joined into one cell
v0,v1,a0,a1,a2,t0,t1,t2,t3,t4,gp,ra=2,3,4,5,6,8,9,10,11,12,28,31
I=lambda op,rs,rt,im:op<<26|rs<<21|rt<<16|im&0xffff
addiu=lambda rt,rs,im:I(9,rs,rt,im);lw=lambda rt,im,rs:I(35,rs,rt,im);sw=lambda rt,im,rs:I(43,rs,rt,im);lbu=lambda rt,im,rs:I(36,rs,rt,im)
addu=lambda d,s,t:s<<21|t<<16|d<<11|33;orr=lambda d,s,t:s<<21|t<<16|d<<11|37;sll=lambda d,t,n:t<<16|d<<11|n<<6;srl=lambda d,t,n:sll(d,t,n)|2
jr=ra<<21|8;lo=lambda a:a-0x330000
code=[I(12,a0,a0,0xffff),I(12,a0,t0,0x8000),('bne',t0,0,'jp'),I(15,0,a1,0x33),
 srl(t0,a0,8),I(12,a0,t1,0xff),addiu(t2,a1,lo(HALF-32*64)),sll(t0,t0,6),addu(t0,t0,t2),sll(t1,t1,6),addu(t1,t1,t2),addiu(v0,a1,lo(BUF)),addiu(t3,0,16),addu(t4,v0,0),
 'copy',lw(v1,0,t0),lw(a2,0,t1),sw(v1,0,t4),sw(a2,4,t4),addiu(t0,t0,4),addiu(t1,t1,4),addiu(t3,t3,-1),('bne',t3,0,'copy'),addiu(t4,t4,8),jr,0,
 'jp',addiu(a1,a1,0xf38),lw(v0,-0x6cc8,gp),'next',lbu(v1,0,a1),lbu(a2,1,a1),('beq',v1,0,'none'),sll(v1,v1,8),orr(v1,v1,a2),('beq',v1,a0,'hit'),addiu(a1,a1,2),('beq',0,0,'next'),addiu(v0,v0,128),
 'hit',jr,0,'none',jr,addiu(v0,0,-1)]
lab={};n=0
for c in code:
    if isinstance(c,str):lab[c]=n
    else:n+=1
W=[c for c in code if not isinstance(c,str)]
W=[I({'beq':4,'bne':5}[c[0]],c[1],c[2],lab[c[3]]-i-1) if isinstance(c,tuple) else c for i,c in enumerate(W)]
assert len(W)<=42;W+=[0]*(42-len(W));E[0x8610:0x86b8]=struct.pack('<42I',*W);print(n,'of 42 instructions used')
open('build/files/SLPS_251.65','wb').write(E)
open('docs/messages_table.tsv','w',encoding='utf-8-sig').write('\n'.join(rows)+'\n')
