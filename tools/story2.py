"""GunBarl's Theme Park in English. Edits build/files/PROGBIN/GAME02.BIN after gametext.py (whose caption routine draws the letters).
Dialogue goes through a buffer of 54 cells (3 lines of 18); a cell >= 0x2000 now holds two narrow letters."""
import os,struct,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path[:0]=['patch','tools']
sys.stdout.reconfigure(encoding='utf-8')
import mips
from mips import *
R_=mips.R
from story2_data import T
from gamefont import CH
B=0x450200;DT=0x49d7e0;PR=0x62820;PE=0x62a44
AREA=[(0x683380,0x685eb0),(0x686320,0x686c40),(0x686d20,0x687270),(0x687650,0x688d18),(0x6890d0,0x6891c8),(0x6897a0,0x6898b8),(0x6899e0,0x689a20)]
def code(l):
    l+=' '*(len(l)%2);c=[CH.index(x)+32 for x in l];return [c[i]|c[i+1]<<8 for i in range(0,len(c),2)]
def enc(s):
    o=[]
    for l in s.split('/'):
        a,*b=l.rstrip().split('{n}');assert len(b)<2;o+=code(a)
        if b:
            t=b[0]
            assert (t[:1] in ("'",',','!','.','') or t[0]==' '),l
            o+=[0xfff9]+code(t)
        n=sum(6 if x==0xfff9 else 1 for x in o[len(o)-o[::-1].index(0xfffe) if 0xfffe in o else 0:]);assert n<=18,(n,l);o.append(0xfffe)
    o[-1]=0xffff;return struct.pack(f'<{len(o)}H',*o)
# every filled cell is handed to the caption routine as a one-cell string
def printer():
    return asm([addiu('sp','sp',-0x40),sd('s0',0x10,'sp'),sd('s1',0x18,'sp'),sd('s2',0x20,'sp'),sd('ra',0x28,'sp'),move('s0','zero'),lui('s1',0x9d),addiu('s1','s1',-0x7840),
     'next',lhu('t0',0,'s1'),addiu('t1','zero',-1),andi('t1','t1',0xffff),('beq','t0','t1','skip'),addiu('t2','zero',18),
     sh('t0',0,'sp'),sh('t1',2,'sp'),move('t3','s0'),move('t4','zero'),
     'div',slt('t5','t3','t2'),('bne','t5','zero','ok'),nop,addiu('t3','t3',-18),('beq','zero','zero','div'),addiu('t4','t4',1),
     'ok',lui('t6',0x3f),lhu('a1',0x2198,'t6'),lhu('a2',0x219a,'t6'),sll('t3','t3',4),addu('a1','a1','t3'),addiu('a1','a1',8),sll('t4','t4',4),addu('a2','a2','t4'),addiu('a2','a2',8),
     move('a0','sp'),addiu('a3','zero',16),addiu('t0','zero',16),('jal',DT),addiu('t1','zero',7),
     'skip',addiu('s0','s0',1),slti('t0','s0',54),('bne','t0','zero','next'),addiu('s1','s1',2),
     ld('s0',0x10,'sp'),ld('s1',0x18,'sp'),ld('s2',0x20,'sp'),ld('ra',0x28,'sp'),jr('ra'),addiu('sp','sp',0x40)])
def insert(d,jp):
    P=printer();n=(PE-PR)//4;assert jp[PR:PR+4]==struct.pack('<I',0x27bdff80) and len(P)<=n;d[PR:PE]=struct.pack(f'<{n}I',*P,*[0]*(n-len(P)))
    S={}
    for a,t in T.items():
        for i,s in enumerate(t):
            o=struct.unpack_from('<I',jp,a+4*i)[0]-B;assert any(x<=o<y for x,y in AREA),hex(a+4*i);S[a+4*i]=enc(s)
    for a,b in AREA:d[a:b]=bytes(b-a)
    free=[list(x) for x in AREA];at={}
    for r in sorted(set(S.values()),key=len,reverse=True):
        for f in free:
            if f[1]-f[0]>=len(r):at[r]=f[0];d[f[0]:f[0]+len(r)]=r;f[0]+=len(r)+(-len(r)%4);break
        else:raise SystemExit('text area full')
    for a,r in S.items():struct.pack_into('<I',d,a,at[r]+B)
    # name entry starts on the English letters: mode 2 instead of 0 (the -1 loaded twice makes room)
    v=lambda i,r:41<<26|28<<21|R_[r]<<16|i&0xffff
    old=[v(-0x4514,'zero'),v(-0x4512,'zero'),v(-0x4510,'zero'),v(-0x450e,'zero'),addiu('v0','zero',-1),v(-0x4508,'v0'),addiu('v0','zero',-1)]
    new=[addiu('v0','zero',2),v(-0x4514,'v0'),v(-0x4512,'zero'),v(-0x4510,'zero'),v(-0x450e,'zero'),addiu('v0','zero',-1),v(-0x4508,'v0')]
    assert jp[0x9e288:0x9e2a4]==struct.pack('<7I',*old);d[0x9e288:0x9e2a4]=struct.pack('<7I',*new)
    # "Your name ... is this OK?" on the name entry screen
    for a,b,s in((0x580af8,0x580b08,' Your name'),(0x580b08,0x580b20,'  Is this OK?')):r=struct.pack('<8H',*(code(s)+[0xffff]*8)[:8]);assert len(code(s))<8;d[a:b]=r.ljust(b-a,b'\0')
    print('Theme Park lines',len(S),'bytes left over',sum(b-a for a,b in free),'of',sum(b-a for a,b in AREA),'routine',len(P),'of',n)
def main():
    jp=open('work/jp/PROGBIN/GAME02.BIN','rb').read();out='build/files/PROGBIN/GAME02.BIN';d=bytearray(open(out,'rb').read());insert(d,jp)
    assert len(d)==len(jp);open(out,'wb').write(d)
    open('docs/story2_table.tsv','w',encoding='utf-8-sig').write('file\ttable entry\tEnglish\n'+'\n'.join(f'PROGBIN/GAME02.BIN\t{a+4*i:#x}\t{s}' for a,t in T.items() for i,s in enumerate(t))+'\n')
if __name__=='__main__':main()
