import struct,sys
d=open(sys.argv[1],'rb').read()
off,=struct.unpack_from('<I',d,32); n,sx=struct.unpack_from('<HH',d,48)
S=[struct.unpack_from('<10I',d,off+40*i) for i in range(n)]
nm=lambda b,o:d[b+o:d.index(b'\0',b+o)].decode('latin1')
for s in S: print('%-20s type=%x addr=%08x off=%08x size=%x'%(nm(S[sx][4],s[0]),s[1],s[3],s[4],s[5]))
for s in S:
    if s[1]==2:
        st=S[s[6]][4]; names=[nm(st,struct.unpack_from('<I',d,s[4]+i)[0]) for i in range(0,s[5],16)]
        print('symbols',len(names)); print([x for x in names if any(k in x.lower() for k in('tim','font','text','lang','decode','lz','wpbb','mess'))][:120])
