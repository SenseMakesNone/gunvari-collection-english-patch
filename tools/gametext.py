"""Text drawn with the games' own fonts: result comments (GunBullet, GunBarl) and GunBarl's captions.
Edits build/files/PROGBIN/GAME01.BIN and GAME02.BIN after messages.py/progart.py/mcart.py; the letters come from gamefont.py."""
import os,struct,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path[:0]=['patch','tools']
sys.stdout.reconfigure(encoding='utf-8')
from mips import *
from gametext_data import *
from gamefont import CH,CELL
from fontmap import G
import fontmap
from capus import tables
B=0x450200;rows=['file\ttext\tJapanese\tchosen English']
# ---- result comments: codes >= 0x2000 are two ASCII letters, each half a cell wide
WR=asm(['next',('beq','a2','zero','end'),addiu('a2','a2',-1),lhu('t0',0,'a1'),addiu('a1','a1',2),slti('t1','t0',0x2000),('beq','t1','zero','latin'),addiu('t2','zero',2),
 sh('t0',0,'a0'),addiu('t1','t0',1),sh('t1',2,'a0'),addiu('t1','t0',0x20),sh('t1',0x48,'a0'),addiu('t1','t0',0x21),sh('t1',0x4a,'a0'),('beq','zero','zero','next'),addiu('a0','a0',4),
 'latin',andi('t1','t0',0xff),addiu('t1','t1',-32),andi('t3','t1',31),srl('t1','t1',5),sll('t1','t1',6),addu('t1','t1','t3'),addiu('t1','t1',0x1b40),sh('t1',0,'a0'),addiu('t1','t1',0x20),sh('t1',0x48,'a0'),
 addiu('a0','a0',2),srl('t0','t0',8),addiu('t2','t2',-1),('bne','t2','zero','latin'),nop,('beq','zero','zero','next'),nop,'end',jr('ra'),nop])
def ascii16(s):s+=' '*(len(s)%2);b=s.encode();return list(struct.unpack(f'<{len(b)//2}H',b))
def pool(d,a,b,tab,recs):
    """write records one after another into a..b (4-byte aligned, identical ones shared) and point the table at them"""
    d[a:b]=bytes(b-a);at={};p=a
    for i,r in enumerate(recs):
        if r not in at:assert p+len(r)<=b,('full',hex(tab),i,len(recs));d[p:p+len(r)]=r;at[r]=p;p+=len(r)+(-len(r)%4)
        struct.pack_into('<I',d,tab+4*i,at[r]+B)
    return p-a,b-a
def jtile(d,o):
    n,=struct.unpack_from('<H',d,o);return ''.join(G[(v-0x1400>>6<<4)+((v&63)>>1)] for v in struct.unpack_from(f'<{n}H',d,o+2))
def comments(d,jp,name,wr,a,b,tab,titles,pairs):
    assert jp[wr:wr+4]==struct.pack('<I',0x27bdffd0) and len(WR)<=74;d[wr:wr+74*4]=struct.pack('<74I',*WR,*[0]*(74-len(WR)))
    recs=[]
    for s in titles:assert len(s)<=16,s;recs.append(ascii16(s))
    for s in pairs:
        l=s.split('/');assert len(l)==2 and max(map(len,l))<=32,(s,[len(x) for x in l]);recs+=[ascii16(x) for x in l]
    for i,s in enumerate(titles+[x for p in pairs for x in p.split('/')]):rows.append(f'PROGBIN/{name}.BIN\t{hex(tab+4*i)}\t{jtile(jp,struct.unpack_from("<I",jp,tab+4*i)[0]-B)}\t{s}')
    print(name,len(titles),'verdicts,',len(pairs),'comments, bytes used',pool(d,a,b,tab,[struct.pack(f'<{len(r)+1}H',len(r),*r) for r in recs]))
# ---- captions: draw_text(string,x,y,w,h,colour) at 0x49d7e0; codes 0x2000-0xfffc are two narrow letters
SPR=0x46acd4;DT=0x49d7e0
def draw_text():
    regs=['s0','s1','s2','s3','s4','s5','s6','s7','ra'];F=0xa0
    A=[addiu('sp','sp',-F)]+[sd(r,0x50+8*i,'sp') for i,r in enumerate(regs)]
    A+=[move('s0','a0'),move('s1','a1'),move('s2','a1'),move('s3','a2'),addu('s4','a2','t0'),addu('s5','a1','a3'),move('s6','t1'),
     'next',lhu('t8',0,'s0'),addiu('s0','s0',2),addiu('t0','zero',-1),andi('t0','t0',0xffff),('beq','t8','t0','end'),slt('t1','s3','s4'),('beq','t1','zero','end'),move('s7','zero'),
     addiu('t1','t0',-1),('beq','t8','t1','line'),addiu('t1','t0',-2),('beq','t8','t1','wide'),slti('t2','t8',0x2000),('bne','t2','zero','kana'),nop,
     srl('s7','t8',8),andi('t8','t8',0xff),
     'latin',addiu('t8','t8',-32),('beq','t8','zero','step8'),lui('t0',DT+TABLE+0x8000>>16),srl('t1','t8',1),sll('t1','t1',1),addu('t0','t0','t1'),lhu('t3',(DT+TABLE)-((DT+TABLE+0x8000>>16)<<16),'t0'),andi('t4','t8',1),
     ('beq','zero','zero','draw'),addiu('t5','zero',8),
     'kana',move('t3','t8'),move('t4','zero'),addiu('t5','zero',16),
     'draw',move('t9','t5'),addiu('t1','zero',8),('bne','t5','t1','draw2'),nop,srl('t1','t8',5),sll('t1','t1',2),lui('t0',DT+BITS+0x8000>>16),addu('t0','t0','t1'),lw('t0',(DT+BITS)-((DT+BITS+0x8000>>16)<<16),'t0'),S(6,'t0','t8','t0'),andi('t0','t0',1),subu('t9','t9','t0'),
     'draw2',slti('t0','t3',0x100),addiu('t6','zero',0x2c0),('bne','t0','zero','page'),addiu('t7','zero',0xfa),addiu('t6','zero',0x280),addiu('t7','zero',0xf0),addiu('t3','t3',-0x100),
     'page',andi('t0','t3',15),sll('t0','t0',2),addu('t6','t6','t0'),sll('t4','t4',1),addu('t6','t6','t4'),sw('t6',0,'sp'),srl('t3','t3',4),sll('t3','t3',4),sw('t3',8,'sp'),sw('t9',0x10,'sp'),slti('t1','t5',9),addiu('t0','zero',16),subu('t0','t0','t1'),sw('t0',0x18,'sp'),
     addiu('t0','zero',0x370),sw('t0',0x20,'sp'),sw('t7',0x28,'sp'),addiu('t0','zero',0x80),sw('t0',0x30,'sp'),sw('t0',0x38,'sp'),sw('t0',0x40,'sp'),
     move('a0','s2'),move('a1','s3'),addiu('a2','zero',0x100),addiu('a3','zero',0x100),sw('t5',0x48,'sp'),move('t0','zero'),move('t1','s6'),move('t2','zero'),('jal',SPR),move('t3','zero'),
     lw('t5',0x48,'sp'),addiu('t0','zero',8),('beq','t5','t0','step8'),nop,
     'wide',addiu('s2','s2',16),slt('t0','s2','s5'),('bne','t0','zero','next'),nop,
     'line',move('s2','s1'),('beq','zero','zero','next'),addiu('s3','s3',16),
     'step8',addiu('s2','s2',8),('beq','s7','zero','next'),move('t8','s7'),('beq','zero','zero','latin'),move('s7','zero'),
     'end']+[ld(r,0x50+8*i,'sp') for i,r in enumerate(regs)]+[jr('ra'),addiu('sp','sp',F)]
    return asm(A)
TABLE=172*4-2*len(CELL)-2*(len(CELL)%2);BITS=TABLE-12
DR=draw_text();assert len(DR)*4<=BITS,(len(DR)*4,BITS)
def narrow():
    """one bit per letter: its 8th column is blank"""
    from fontmock import glyphs,STY
    g=glyphs(STY['A'][0]);n=sum(1<<i for i,c in enumerate(CH) if not (g[c][:,7]>0).any());return [n>>32*k&0xffffffff for k in range(3)]
def cap(s):
    o=[]
    for l in s.split('/'):
        l=l.rstrip();l+=' '*(len(l)%2);c=[CH.index(x)+32 for x in l];o+=[c[i]|c[i+1]<<8 for i in range(0,len(c),2)]+[0xfffe]
    o[-1]=0xffff;return struct.pack(f'<{len(o)}H',*o)
def jcap(d,o):
    s=''
    while 1:
        w,=struct.unpack_from('<H',d,o);o+=2
        if w==0xffff:return s
        s+='/' if w==0xfffe else G[w] if w<256 else '〓'               # kanji of the menu font are not mapped
def us(f,n,first):
    r=[t for a,t in tables(f'work/pb2/PRG/{f}.PRG')[1] if len(t)==n and t[0].strip('A\x55').startswith(first)];assert len(r)==1,(f,n,len(r));return r[0]
def captions(d,jp):
    o=DT-B;assert jp[o:o+4]==struct.pack('<I',0x27bdff80);d[o:o+688]=struct.pack(f'<{len(DR)}I',*DR).ljust(BITS,b'\0')+struct.pack('<3I',*narrow())+struct.pack(f'<{len(CELL)}H',*CELL).ljust(688-TABLE,b'\0')
    for name,a,b,tab,lim,T in(('name',0x580b20,0x580e68,0x580e68,34,us('THEME',17,'Welcome to the Theme Park!')),('map',0x582a38,0x582c60,0x582c60,32,us('SELECT',14,'Welcome')),
      ('menu',0x583450,0x5845d8,0x5845d8,32,us('SELMENU',104,'Welcome')),('party',0x689a20,0x689e78,0x5825f4,32,us('SELECT',21,'Do you want')),
      ('penalty',0x689ea8,0x68a04c,0x582718,32,us('SELECT',5,'The losers')+PENALTY),('setup',0x68ae90,0x68afb0,0x587c60,32,us('JINTO',13,'Controller'))):
        T=[FIX.get((name,i),t.replace('<55>','')) for i,t in enumerate(T)];T=['/'.join(l.strip() for l in t.split('/')) for t in T]
        for i,t in enumerate(T):
            assert all(c in CH+'/' for c in t),(name,i,t);assert max(map(len,t.split('/')))<=lim,(name,i,t)
            rows.append(f'PROGBIN/GAME02.BIN\t{hex(tab+4*i)}\t{jcap(jp,struct.unpack_from("<I",jp,tab+4*i)[0]-B)}\t{t}')
        print('captions',name,len(T),'bytes used',pool(d,a,b,tab,[cap(t) for t in T]))
def pb2_comments():
    u=open('work/pb2/SLUS_007.96','rb').read();from usdec import dec
    b=0x80014800;k=0x7a854;s=[]
    for i in range(60):
        o=struct.unpack_from('<I',u,k+4*i)[0]-b;s.append(dec(u[o+1:o+1+u[o]]).strip())
    return s[:20],[s[i]+'/'+s[i+1] for i in range(20,60,2)]
def main():
    for g in('GAME01','GAME02'):
        jp=open(f'work/jp/PROGBIN/{g}.BIN','rb').read();out=f'build/files/PROGBIN/{g}.BIN';d=bytearray(open(out,'rb').read())
        if g=='GAME01':
            c=[x.format(p=p,b=q,e=e) for p,q,e in((19,38,48),(27,56,73)) for x in PB1_COMMENTS]
            comments(d,jp,g,0x550dc,0x58b0d8,0x58b98c,0x58b990,PB1_TITLES,c);assert jp[0x58b090:0x58b098]==bytes.fromhex('8615cc175e15d015');d[0x58b090:0x58b098]=b' TOTAL  '
        else:
            t,c=pb2_comments();comments(d,jp,g,0x6013c,0x575ed8,0x576674,0x576678,t,c);captions(d,jp)
        assert len(d)==len(jp);open(out,'wb').write(d)
    open('docs/gametext_table.tsv','w',encoding='utf-8-sig').write('\n'.join(rows)+'\n')
if __name__=='__main__':main()
