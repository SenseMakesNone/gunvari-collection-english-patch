import re,sys
sys.stdout.reconfigure(encoding='utf-8')
which=sys.argv[1]
if which=='us':
    for f in('PRG/QUEST.PRG','QUEST/QUEST00.PRG','QUEST/QUEST08.PRG'):
        d=open('work/pb1/'+f,'rb').read()
        t=''.join(chr(b+63) if 34<=b<=59 or 2<=b<=27 else ' ' if b in(0,1,28,29,30,31,32) else '|' for b in d)
        R=[m.group() for m in re.finditer(r"[A-Za-z |]{20,}",t) if len(re.findall(r'\b(the|you|is|to|and|of|in|it)\b',m.group()))>2]
        print('##',f,'runs',len(R),'letters',sum(c.isalpha() for r in R for c in r))
        for r in R[:4]:print('   ',re.sub(' +',' ',r)[:260])
elif which=='slus':
    d=open('work/pb1/SLUS_004.81','rb').read()
    S=[(m.start(),m.group().decode()) for m in re.finditer(rb'[\x20-\x7e]{5,}',d)]
    k=[s for o,s in S if 0x69000<=o<=0x6d000];print(len(k),k[:90])
else:
    # JP quest: tile codes. u8 or u16; hiragana page starts at index 2 (a) per font image
    d=open('work/jp/PROGBIN/GAME01.BIN','rb').read()
    g=(' 'u'　あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん')
    for name,enc in(('u8 +1',lambda c:bytes([g.index(c)-1])),('u8',lambda c:bytes([g.index(c)])),('u16 ',lambda c:g.index(c).to_bytes(2,'little')),('u16-1',lambda c:(g.index(c)-1).to_bytes(2,'little'))):
        for w in('ありかとう','ください','ところ','ました','ている','わたし','あなた'):
            if all(c in g for c in w):
                p=b''.join(enc(c) for c in w);n=d.count(p)
                if n:print(name,w,n,hex(d.find(p)),end=' ; ')
    print()
