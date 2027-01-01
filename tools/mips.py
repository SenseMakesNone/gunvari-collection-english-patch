"""Mini assembler for small routine replacements. Items: ints, 'label' strings, ('beq',rs,rt,'label') etc., ('jal',address)."""
R=dict(zip('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split(),range(32)))
def I(op,rs,rt,im):assert -32768<=im<65536,im;return op<<26|R[rs]<<21|R[rt]<<16|im&0xffff
def S(f,d,s,t,h=0):return R[s]<<21|R[t]<<16|R[d]<<11|h<<6|f
addiu=lambda t,s,i:I(9,s,t,i);slti=lambda t,s,i:I(10,s,t,i);andi=lambda t,s,i:I(12,s,t,i);ori=lambda t,s,i:I(13,s,t,i);lui=lambda t,i:I(15,'zero',t,i)
lw=lambda t,i,s:I(35,s,t,i);lbu=lambda t,i,s:I(36,s,t,i);lhu=lambda t,i,s:I(37,s,t,i);sh=lambda t,i,s:I(41,s,t,i);sw=lambda t,i,s:I(43,s,t,i);sd=lambda t,i,s:I(63,s,t,i);ld=lambda t,i,s:I(55,s,t,i)
addu=lambda d,s,t:S(33,d,s,t);subu=lambda d,s,t:S(35,d,s,t);slt=lambda d,s,t:S(42,d,s,t);move=lambda d,s:S(45,d,s,'zero')
sll=lambda d,t,h:S(0,d,'zero',t,h);srl=lambda d,t,h:S(2,d,'zero',t,h);sra=lambda d,t,h:S(3,d,'zero',t,h)
nop=0;jr=lambda s:R[s]<<21|8
def asm(items):
    lab={};n=0
    for c in items:
        if isinstance(c,str):lab[c]=n
        else:n+=1
    out=[]
    for c in items:
        if isinstance(c,str):continue
        i=len(out)
        if isinstance(c,tuple):
            if c[0]=='jal':c=3<<26|c[1]>>2&0x3ffffff
            else:c={'beq':4,'bne':5}[c[0]]<<26|R[c[1]]<<21|R[c[2]]<<16|lab[c[3]]-i-1&0xffff
        out.append(c)
    return out
