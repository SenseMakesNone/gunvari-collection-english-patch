"""GunBullet Quest in English: script, narration, names, letters and buttons, all from the US disc.
Edits build/files/PROGBIN/GAME01.BIN (after banners.py) and writes build/files/G1DATA/QUEST/*.BIN.
Text cells: a value >= 0x4000 holds two US letter codes (7 bits each) drawn 8 pixels wide; smaller values are the old 16-pixel letters."""
import os,struct,sys,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path[:0]=['patch','tools']
sys.stdout.reconfigure(encoding='utf-8')
import mips
from mips import *
from story1_data import *
B=0x450200;QB=0x800efb38;NB=2148744232
US=open('work/pb1/PRG/QUEST.PRG','rb').read();UN=open('work/pb1/QUEST/QUEST08.PRG','rb').read()
# ---- US letter codes
CODE={' ':0,'!':0x44,'?':0x46,'&':0x47,'/':0x48,'.':0x49,',':0x4a,'“':0x4d,'”':0x4e,"'":0x5d,'-':0x42,'~':0x43}
CODE.update({chr(65+i):2+i for i in range(26)});CODE.update({chr(97+i):34+i for i in range(26)});CODE.update({str(i):0x4f+i for i in range(10)})
CTL={'/':0xe0,'<cr>':0xe1,'<clr>':0xe2,'<end>':0xe3,'<key>':0xe4,'<wait>':0xe5}
def enc(s):
    """our own wording -> US codes; a new line is '|'"""
    o=[]
    for t in re.findall(r'<\w+>|.',s):o.append(0xe0 if t=='|' else CTL[t] if t in CTL else int(t[1:-1],16) if len(t)==4 and t[0]=='<' else CODE[t])
    return bytes(o)+b'\xe3'
WIDE={8:5,9:2,10:5,13:8,14:8,17:4,18:8,19:2}                       # cells an inserted number or name can take
def cells(b,where=''):
    """US string (bytes up to e3) -> 16-bit codes; checks every line against the 16 cells of the text box"""
    o=[];half=None;col=row=0;page=1
    def flush():
        nonlocal half,col
        if half is not None:o.append(0x4000|half<<7);half=None;col+=1
    for x in b:
        if x<0x80:
            if half is None:half=x
            else:o.append(0x4000|half<<7|x);half=None;col+=1
            continue
        assert 0xe0<=x<=0xf3,(where,hex(x));flush()
        if x-0xe0 in WIDE:col+=WIDE[x-0xe0]
        elif x in(0xe0,0xe2):
            if col>16:LONG.append((where,col,show(b)))
            row=0 if x==0xe2 else row+(col>0);page=max(page,row+1);col=0
        o.append(0x8000|x-0xe0)
    if col>16:LONG.append((where,col,show(b)))
    if page>3:ROWS.append((where,page,show(b)))
    assert b[-1]==0xe3;return struct.pack(f'<{len(o)}H',*o)
LONG=[];ROWS=[];INV={v:k for k,v in CODE.items()}
def show(b):return ''.join(INV.get(x,'/' if x==0xe0 else '<%x>'%x) for x in b)
def name(t,n):
    """fixed field of n cells"""
    t=t.rstrip();c=enc(t)[:-1] if isinstance(t,str) else bytes(t).rstrip(b'\0');assert len(c)<=2*n,(show(c),n);c=c.ljust(2*n,b'\0')
    return struct.pack(f'<{n}H',*[0x4000|c[2*i]<<7|c[2*i+1] if c[2*i]|c[2*i+1] else 0 for i in range(n)])
def center(t,n):p=(2*n-len(t))//2;return name(' '*p+t,n)
# ---- the three places that draw letters. Slots are the routines' own stack variables.
def lhgp(t,i):return 33<<26|28<<21|R_[t]<<16|i&0xffff
R_=mips.R
lh=lambda t,i,s:I(33,s,t,i)
def jmp(a):return ('J',a)
def assemble(A,at):
    """asm() plus ('J',file offset): an absolute jump"""
    x=asm([0x7fffff00|k if False else (c if not(isinstance(c,tuple) and c[0]=='J') else 2<<26|(c[1]+B)>>2&0x3ffffff) for k,c in enumerate(A)]);return x
def grid(i,x,y,w,h,u,v,eu,ev,page,X,Y,zx,zy,alloc,again,go):
    """one pass per half cell: skip blanks, reserve the sprite as before, work out place and letter"""
    return [lw('t0',i,'fp'),srl('t1','t0',1),sll('t1','t1',1),lui('t2',0xa0),addu('t1','t1','t2'),lh('t1',0x2c78,'t1'),andi('t2','t0',1),
     ('beq','t1','zero','skip'),slti('t3','t1',0x4000),('beq','t3','zero','pair'),nop,('bne','t2','zero','skip'),nop,('beq','zero','zero','go'),nop,
     'pair',('bne','t2','zero','second'),andi('t1','t1',0x3fff),srl('t1','t1',7),'second',andi('t1','t1',0x7f),('bne','t1','zero','go'),nop,
     'skip',jmp(again),nop,
     'go']+alloc+[
     # code again (the reserve call changed the registers)
     lw('t0',i,'fp'),srl('t1','t0',1),sll('t1','t1',1),lui('t2',0xa0),addu('t1','t1','t2'),lh('t1',0x2c78,'t1'),andi('t2','t0',1),
     sra('t8','t0',5),sll('t8','t8',4),andi('t9','t0',31),sll('t9','t9',3),slti('t3','t1',0x4000),('beq','t3','zero','p2'),addiu('t4','zero',15),
     sll('t5','t1',4),andi('t5','t5',0xf0),andi('t6','t1',0xf0),sra('t7','t1',8),addiu('t9','t9',8),('beq','zero','zero','put'),addiu('t7','t7',0x18),
     'p2',('bne','t2','zero','s2'),andi('t1','t1',0x3fff),srl('t1','t1',7),'s2',andi('t1','t1',0x7f),andi('t5','t1',31),sll('t5','t5',3),srl('t6','t1',5),sll('t6','t6',4),addiu('t7','zero',0x18),addiu('t4','zero',7),addiu('t9','t9',3),
     'put',sh('t5',u,'fp'),sh('t6',v,'fp'),sh('t7',page,'fp'),*X('t0'),addu('t9','t9','t0'),*zx('t1'),move('t2','zero'),
     # t4 = 15 or 7 texels (the eighth column is always blank): width = zoom*t4/256
     sll('t2','t1',4),subu('t2','t2','t1'),addiu('t3','zero',15),('beq','t4','t3','w'),nop,sll('t2','t1',3),subu('t2','t2','t1'),'w',sra('t3','t2',8),sh('t3',w,'fp'),sra('t3','t2',9),subu('t9','t9','t3'),sh('t9',x,'fp'),
     *Y('t0'),addu('t8','t8','t0'),*zy('t1'),sll('t2','t1',4),subu('t2','t2','t1'),sra('t3','t2',8),sh('t3',h,'fp'),sra('t3','t2',9),subu('t8','t8','t3'),sh('t8',y,'fp'),
     addiu('t3','zero',15),sh('t3',ev,'fp'),('beq','t4','t3','e'),nop,addiu('t3','zero',7),'e',sh('t3',eu,'fp'),jmp(go),nop]
def words(d,a,e):return list(struct.unpack_from(f'<{(e-a)//4}I',d,a))
def poke(d,a,e,A):
    x=assemble(A,a);assert len(x)<=(e-a)//4,('too long',hex(a),len(x),(e-a)//4);struct.pack_into(f'<{(e-a)//4}I',d,a,*x,*[0]*((e-a)//4-len(x)));return len(x)
def code(d,jp):
    one=lambda a,old,new:(struct.unpack_from('<I',jp,a)[0]==old or sys.exit(('unexpected code',hex(a),hex(struct.unpack_from('<I',jp,a)[0]))),struct.pack_into('<I',d,a,new))
    mem=lambda hi,lo:(lambda t:[lui(t,hi),lh(t,lo,t)])
    # dialogue box: reserve = 0x89000..0x89040 of the original
    n=poke(d,0x88fe4,0x89244,grid(0x34,0x22,0x24,0x26,0x28,0x1a,0x1c,0x2a,0x2c,0x14,lambda t:[lhu(t,0,'fp'),addiu(t,t,0x10)],lambda t:[lhu(t,4,'fp'),addiu(t,t,0x10+0)],
      lambda t:[lhgp(t,-0x5956)],lambda t:[lhgp(t,-0x5954)],words(jp,0x89000,0x89044),0x89bd0,0x89244));print('dialogue code',n,'of',(0x89244-0x88fe4)//4)
    one(0x88fd0,slti('v0','v1',0x40),slti('v0','v1',0x80))
    # narration
    n=poke(d,0x98644,0x988a4,grid(0x2c,0x1a,0x1c,0x1e,0x20,0x12,0x14,0x22,0x24,0xc,lambda t:[addiu(t,'zero',0x20)],lambda t:[addiu(t,'zero',0xa8)],
      mem(0x3f,0x139a),mem(0x3f,0x139c),words(jp,0x98660,0x986a4),0x99260,0x988a4));print('narration code',n,'of',(0x988a4-0x98644)//4)
    one(0x98630,slti('v0','v1',0x40),slti('v0','v1',0x80))
    # single letter (x,y,code): a pair is drawn in two rounds; 0x38(fp) counts them
    A=[sw('zero',0x38,'fp'),lw('t1',8,'fp'),
     'round',lw('t1',8,'fp'),('beq','t1','zero','out'),slti('t3','t1',0x4000),('bne','t3','zero','go'),lw('t2',0x38,'fp'),('bne','t2','zero','second'),andi('t1','t1',0x3fff),srl('t1','t1',7),'second',andi('t1','t1',0x7f),('beq','t1','zero','next'),nop,
     'go']+words(jp,0x5ab8c,0x5abd0)+[
     lw('t1',8,'fp'),lw('t2',0x38,'fp'),lhgp('t0',-0x5956),lhu('t9',0,'fp'),slti('t3','t1',0x4000),('beq','t3','zero','p2'),sra('t4','t0',5),
     sll('t5','t1',4),andi('t5','t5',0xf0),andi('t6','t1',0xf0),sra('t7','t1',8),addiu('t7','t7',0x18),subu('t9','t9','t4'),sll('t3','t0',4),subu('t3','t3','t0'),sra('t3','t3',8),('beq','zero','zero','put'),addiu('t4','zero',15),
     'p2',('bne','t2','zero','s2'),andi('t1','t1',0x3fff),srl('t1','t1',7),subu('t9','t9','t4'),'s2',andi('t1','t1',0x7f),andi('t5','t1',31),sll('t5','t5',3),srl('t6','t1',5),sll('t6','t6',4),addiu('t7','zero',0x18),addiu('t3','t4',-1),addiu('t4','zero',7),
     'put',sh('t5',0x1e,'fp'),sh('t6',0x20,'fp'),sh('t7',0x18,'fp'),sh('t9',0x26,'fp'),sh('t3',0x2a,'fp'),sh('t4',0x2e,'fp'),
     lhgp('t0',-0x5954),lhu('t9',4,'fp'),sra('t4','t0',5),subu('t9','t9','t4'),sh('t9',0x28,'fp'),sll('t3','t0',4),subu('t3','t3','t0'),sra('t3','t3',8),sh('t3',0x2c,'fp'),addiu('t4','zero',15),sh('t4',0x30,'fp'),
     jmp(0x5ad2c),nop,
     'next',lw('t1',8,'fp'),slti('t3','t1',0x4000),('bne','t3','zero','out'),lw('t2',0x38,'fp'),('bne','t2','zero','out'),addiu('t2','zero',1),('beq','zero','zero','round'),sw('t2',0x38,'fp'),
     'out']+words(jp,0x5b6b8,0x5b6d8)
    A[A.index('round')-1]=nop
    x=assemble(A,0);n=poke(d,0x5ab8c,0x5ad2c,A);print('letter code',n,'of',(0x5ad2c-0x5ab8c)//4)
    # position of the 'next' label
    k=0
    for c in A:
        if c=='next':break
        if not isinstance(c,str):k+=1
    j=2<<26|(0x5ab8c+4*k+B)>>2&0x3ffffff
    struct.pack_into('<2I',d,0x5b6b8,j,0)
    struct.pack_into('<2I',d,0x5ab84,0,0)                                  # fall into the new code, which does its own zero test
# ---- text
def jp_end(d,o):
    while struct.unpack_from('<H',d,o)[0]!=0x8003:o+=2
    return o+2
class Pool:
    def __init__(s,d,jp,areas,strings):
        s.d=d;s.at={};s.free=[];cov=bytearray(len(jp))
        for o in strings:e=jp_end(jp,o);cov[o:e]=b'\1'*(e-o)
        for a,b in areas:
            left=[k for k in range(a,b) if jp[k] and not cov[k]];assert not left,('not text',hex(left[0]),len(left))
            d[a:b]=bytes(b-a);s.free.append([a,b])
        s.size=sum(b-a for a,b in areas)
    def put(s,r):
        if r in s.at:return s.at[r]
        for f in s.free:
            if f[0]+len(r)<=f[1]:o=f[0];f[0]+=len(r)+(-len(r)%4);s.d[o:o+len(r)]=r;s.at[r]=o;return o
        sys.exit('text does not fit')
T=[(0x5956a8,149,0),(0x595900,185,150),(0x595be8,263,337)]+[(0x596008+0x108*i,65,600+65*i) for i in range(7)]+[(0x596740,11,1055),(0x596770,65,1066)]
TYPOS=[('NORMALSHOES','NORMAL SHOES'),('surounded','surrounded'),('brining','bringing'),('If you best certain','If you beat certain'),('AN SLOW','A SLOW'),('should watchout','should watch out')]
SEEN=set()
def ustr(b,o):
    """US string, with the US script's own spelling slips corrected"""
    r=b[o:b.index(b'\xe3',o)+1]
    for x,y in TYPOS:
        k=enc(x)[:-1]
        if k in r:r=r.replace(k,enc(y)[:-1]);SEEN.add(x)
    return r
def script(d,jp,rows):
    P=[(a+4*i,0x3a7b4+4*(o+i)) for a,n,o in T for i in range(n)]
    js=[struct.unpack_from('<I',jp,a)[0]-B for a,_ in P];nj=[struct.unpack_from('<I',jp,0x5d3720+4*i)[0]-B for i in range(32)]
    pool=Pool(d,jp,[(min(js),0x83f010),(0x5d1fa0,0x5d3720)],js+nj);mis=0
    for (a,p),o in sorted(zip(P,js),key=lambda x:x[0][0]):
        s=ustr(US,struct.unpack_from('<I',US,p)[0]-QB);s=enc(OWN[o]) if o in OWN else s
        struct.pack_into('<I',d,a,pool.put(cells(s,hex(a)))+B);rows.append(('GAME01',a,show(s)))
    for i in range(32):
        s=ustr(UN,struct.unpack_from('<I',UN,0x9f5c+4*i)[0]-NB);struct.pack_into('<I',d,0x5d3720+4*i,pool.put(cells(s,'narration %d'%i))+B);rows.append(('GAME01',0x5d3720+4*i,show(s)))
    return pool
def names(d,jp,pool,rows):
    def put(a,b,t):d[a:a+len(b)]=b;rows.append(('GAME01',a,t))
    g=lambda o,n:show(US[o:o+n]).rstrip()
    for i in range(108):t=g(0x36fe8+21*i,20);t=SHORT.get(t,t);put(0x592108+16*i,name(t,8),t)
    for i in range(60):
        t=g(0x378c4+21*i,20)[:16].rstrip();a=0x5927c8+18*i;put(a,name(ITEMS.get(i,t),8),t)      # the ninth cell is a flag, not text
    for i in range(65):t=g(0x37dcc+17*i,16);t=MONSTERS.get(t,t);put(0x592c18+16*i,name(t,8),t)
    for i in range(7):
        s=US[0x36b18+132*i:0x36b18+132*i+132];rows4=[s[33*k:33*k+32] for k in range(4)];rows4=rows4 if i<2 else rows4[3:]+rows4[:3];put(0x591c30+128*i,b''.join(name(r.ljust(32,b'\0'),16) if r.strip(b'\0') else bytes(32) for r in rows4),' '.join(show(r).strip() for r in rows4))
    for i,t in enumerate(PLACES):a=0x58e798+22*i;put(a,center(t,10)+bytes(2),t)
    for i,t in enumerate(STATUS):put(0x596988+14*i,name(t,7),t)
    # adjectives: four cells instead of three, so a space fits before the monster's name
    adj=pool.put(b''.join(name(t,3)+struct.pack('<H',0x4000 if len(t)==6 else 0) for t in('Weird','Scary','Fierce','Brutal')))+B
    lab=b''.join(struct.pack('<2h',x,y)+c for y,t in LABELS for k,c in enumerate(name(t,(len(t)+1)//2)[j:j+2] for j in range(0,2*((len(t)+1)//2),2)) for x in(64+8+16*k,))
    lb=pool.put(lab)+B;n=len(lab)//2
    def hilo(a,b,v,old):
        w,=struct.unpack_from('<I',jp,a);x,=struct.unpack_from('<I',jp,b);l=x&0xffff;assert ((w&0xffff)<<16)+l-(65536 if l>>15 else 0)==old,(hex(a),hex(w),hex(x))
        struct.pack_into('<I',d,a,w&0xffff0000|(v+0x8000)>>16);struct.pack_into('<I',d,b,x&0xffff0000|v&0xffff)
    for a,b in((0x8865c,0x88660),(0x886a8,0x886ac)):hilo(a,b,adj,0x9e2e00)
    for a,b in((0x8c7bc,0x8c7c0),(0x8c7d8,0x8c7dc),(0x8c7f4,0x8c7f8)):hilo(a,b,lb,0x9e6af0)
    one=lambda a,old,new:(struct.unpack_from('<I',jp,a)[0]==old or sys.exit(('unexpected code',hex(a))),struct.pack_into('<I',d,a,new))
    wt=pool.put(b''.join(name(t,4) for t in WEIGHT))+B;ft=pool.put(b''.join(name(t,8) for t in FORTUNE))+B
    for a,b in((0x8cd84,0x8cd88),(0x8cdb8,0x8cdbc)):hilo(a,b,wt,0x9e6b60)
    for a,b in((0x8cee4,0x8cee8),(0x8cf18,0x8cf1c)):hilo(a,b,ft,0x9e6bc0)
    one(0x8cd4c,sll('v0','v0',1),sll('v0','v0',2));one(0x8cd54,addu('v1','v1','v0'),addu('v1','v0','zero'));one(0x8cd60,slti('v0','a0',3),slti('v0','a0',4))
    one(0x8ceb4,sll('v0','v0',2),sll('v0','v0',3));one(0x8cec0,slti('v0','v1',4),slti('v0','v1',5))
    for a in(0x88648,0x88694):assert struct.unpack_from('<I',jp,a)[0]==sll('v0','v0',1);struct.pack_into('<2I',d,a,sll('v0','v1',2),0)
    assert struct.unpack_from('<I',jp,0x88628)[0]==slti('v0','v1',3);struct.pack_into('<I',d,0x88628,slti('v0','v1',4))
    assert struct.unpack_from('<I',jp,0x8c7a0)[0]==slti('v0','v1',0x36);struct.pack_into('<I',d,0x8c7a0,slti('v0','v1',n))
# ---- pictures
def blocks(b):
    from gunlz import unlz,tim
    p=0;o=[]
    while p<len(b)-8:
        r=unlz(b,p)
        if not r or tim(r[0]) is None:assert not any(b[p:]),hex(p);break
        o.append((p,r[0]));p=(r[1]+3)&~3
    return o
def stretch(b,n):
    """LZ stream of b ending in the last 4 bytes of an n-byte slot: matches are written out as plain bytes until it is long enough, so nothing after it moves"""
    from gunlz import pack,unlz
    s=pack(b)
    if len(s)>n:return None
    q=[];p=4;m=0
    while m<len(b):
        f=s[p];p+=1
        for k in range(8):
            if m>=len(b):break
            if f>>k&1:q.append((0,1));p+=1;m+=1
            else:v=s[p]|s[p+1]<<8;q.append((v>>5,(v&31)+3));p+=2;m+=(v&31)+3
    tok=len(q);by=sum(2 if d else 1 for d,_ in q);plain=set()
    size=lambda t,y:4+(t+7)//8+y
    for i in sorted((i for i,x in enumerate(q) if x[0]),key=lambda i:-q[i][1]):
        if size(tok,by)>n-4:break
        l=q[i][1]
        if size(tok+l-1,by+l-2)<=n:tok+=l-1;by+=l-2;plain.add(i)
    t=[]
    for i,x in enumerate(q):t+=[(0,1)]*x[1] if i in plain else [x]
    o=bytearray(struct.pack('<I',len(b)));i=m=0
    while i<len(t):
        f=0;u=bytearray()
        for k in range(8):
            if i>=len(t):break
            d,l=t[i];i+=1
            if d:u+=struct.pack('<H',d<<5|l-3)
            else:f|=1<<k;u.append(b[m])
            m+=l
        o.append(f);o+=u
    r=unlz(bytes(o)+bytes(8),0);assert r[0]==b and n-4<len(o)<=n and r[1]==len(o),(len(o),n);return bytes(o).ljust(n,b'\0')
def soften(b,n):
    """change as few 4-bit pixels as possible to nearly identical colours until b packs into n bytes"""
    from gunart import parts,pal
    from gunlz import pack
    _,_,_,p,w,h=parts(b);q=pal(b)[:16].astype(int);C=[[int(x)>>k&31 for k in(0,5,10)] for x in q]
    near=lambda i,j,t:(q[i]==0)==(q[j]==0) and max(abs(a-c) for a,c in zip(C[i],C[j]))<=t
    for t in range(1,10):
        T=[[near(i,j,t) for j in range(16)] for i in range(16)];ok=[[T[a&15][c&15] and T[a>>4][c>>4] for c in range(256)] for a in range(256)]
        o=bytearray(b);e=p+2*w*h;i=p+1;todo=[]
        while i<e:
            best=(0,0,0)
            for k in range(max(p,i-2047),i):
                m=x=0
                while m<34 and i+m<e and ok[o[i+m]][o[k+m]]:x+=o[i+m]!=o[k+m];m+=1
                if m>=4 and (m-x,m)>best[:2]:best=(m-x,m,k)
            s,m,k=best
            if m:
                was=bytes(o[i:i+m]);o[i:i+m]=bytes(o[k+z] for z in range(m)) if k+m<=i else was
                if bytes(o[i:i+m])!=was and len(pack(bytes(o)))<=n:return bytes(o)
                i+=m
            else:i+=1
    sys.exit('picture cannot be made to fit')
STAMP=[(0x36,3,0xb0,'CREDIT'),(0x3a,16,0x80,'  Choose an item to throw away'),(0x4b,8,0xb4,'Press a button\x5c')]   # first tile record, tiles, place in the kanji page, text (\x5c is the heart); blank tiles right of and below each, or the edges bleed
def stamps():
    """fixed 16-pixel tiles the game stamps without any text code: (record, place, left letter, right letter)"""
    o=[]
    for r,n,p,t in STAMP:
        c=[0x5c if x=='\x5c' else CODE[x] for x in t];assert len(c)<=2*n;c+=[0]*(2*n-len(c));o+=[(r+k,p+k,c[2*k],c[2*k+1]) for k in range(n)]
    return o
def stamp_records(d,jp):
    """point those tile records at the English tiles: page 25, same palette and size"""
    for r,c,_,_ in stamps():
        o=0x58bd48+20*r;w=struct.unpack_from('<10h',jp,o);assert w[0]==0 and w[1] in(24,25) and w[4:]==(16,16,960,447,16,1),(hex(r),w)
        struct.pack_into('<3h',d,o+2,25,576+(c&15)*4,256+(c>>4<<4))
def pictures():
    from gunart import parts,idx,setidx
    from gunlz import pack
    import numpy as np
    J='work/jp/G1DATA/QUEST/';j=open(J+'QUESTTIM.BIN','rb').read();A=blocks(j);U=[b for _,b in blocks(open('work/pb1/QUEST/QUESTTIM.BIN','rb').read())]
    assert len(A)==451 and len(U)==450
    new={}
    def swap(jb,ub):
        a=parts(jb);b=parts(ub);assert a[0]==b[0] and a[4:]==b[4:] and a[2]==b[2],(a,b)
        o=bytearray(jb);o[a[1]:a[1]+2*a[2]]=ub[b[1]:b[1]+2*b[2]];z=2*a[4]*a[5];o[a[3]:a[3]+z]=ub[b[3]:b[3]+z];return bytes(o)
    for k in range(22,451):
        x=swap(A[k][1],U[k-1]) if parts(A[k][1])[4:]==parts(U[k-1])[4:] and parts(A[k][1])[0]==parts(U[k-1])[0] else None
        if x is None:print('different shape, kept',k)
        elif x!=A[k][1]:new[k]=x
    ends=[p for p,_ in A[1:]]+[len(j)]
    for k in new:
        n=ends[k]-A[k][0]
        if len(pack(new[k]))>n:x=soften(new[k],n);print('  softened',k,sum(a!=b for a,b in zip(x,new[k])),'bytes of pixels');new[k]=x
    # letters: the US sheet replaces the first four rows of the Japanese one
    f=idx(A[20][1]).copy();s=idx(U[20]);f[:64]=0;f[:s.shape[0]]=s[:64];new[20]=setidx(A[20][1],f)
    # stamped messages: two letters per 16-pixel tile, over kanji 0x180-0x19f, which no English text uses, and the empty rows from 0x1b0
    g=idx(A[21][1]).copy();assert not g[176:].any();g[128:160]=0
    for _,c,x,y in stamps():
        v,h=c>>4<<4,(c&15)<<4;g[v:v+16,h:h+16]=np.hstack([f[(q>>5)*16:(q>>5)*16+16,(q&31)*8:(q&31)*8+8] for q in(x,y)])
    new[21]=setidx(A[21][1],g)
    print('pictures changed',len(new),sorted(new)[:60])
    o=bytearray(j);cut=[0,171876,225624,len(j)]
    for k in new:
        a=A[k][0];q=stretch(new[k],ends[k]-a);assert q,('picture too long',k,ends[k]-a);o[a:ends[k]]=q
    C=blocks(bytes(o));assert [p for p,_ in C]==[p for p,_ in A] and [b for _,b in C]==[new.get(k,b) for k,(_,b) in enumerate(A)]
    os.makedirs('build/files/G1DATA/QUEST',exist_ok=True);open('build/files/G1DATA/QUEST/QUESTTIM.BIN','wb').write(o)
    for i in range(3):open(f'build/files/G1DATA/QUEST/QESTTIM{i}.BIN','wb').write(o[cut[i]:cut[i+1]])
def main():
    jp=open('work/jp/PROGBIN/GAME01.BIN','rb').read();out='build/files/PROGBIN/GAME01.BIN';d=bytearray(open(out,'rb').read());rows=[]
    code(d,jp);pool=script(d,jp,rows);names(d,jp,pool,rows);print('text left over',sum(b-a for a,b in pool.free),'of',pool.size)
    assert len(SEEN)==len(TYPOS),SEEN;print('lines too long:',len(LONG));[print('  ',x) for x in LONG];print('pages over 3 lines:',len(ROWS));[print('  ',x) for x in ROWS]
    stamp_records(d,jp);assert len(d)==len(jp);pictures();open(out,'wb').write(d)
    open('docs/story1_table.tsv','w',encoding='utf-8-sig').write('file\toffset\tEnglish\n'+'\n'.join(f'PROGBIN/{f}.BIN\t{a:#x}\t{t}' for f,a,t in rows)+'\n')
if __name__=='__main__':main()
