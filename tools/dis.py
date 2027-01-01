"""Tiny R5900 disassembler (common ops). dis.py FILE VBASE FILEOFF START END"""
import struct,sys
R='zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
I={8:'addi',9:'addiu',10:'slti',11:'sltiu',12:'andi',13:'ori',14:'xori',24:'daddi',25:'daddiu'}
M={32:'lb',33:'lh',35:'lw',36:'lbu',37:'lhu',39:'lwu',40:'sb',41:'sh',43:'sw',55:'ld',63:'sd',30:'lq',31:'sq',49:'lwc1',57:'swc1',26:'ldl',27:'ldr',34:'lwl',38:'lwr'}
S={0:'sll',2:'srl',3:'sra',4:'sllv',6:'srlv',7:'srav',8:'jr',9:'jalr',10:'movz',11:'movn',24:'mult',25:'multu',26:'div',27:'divu',16:'mfhi',18:'mflo',33:'addu',35:'subu',36:'and',37:'or',38:'xor',39:'nor',42:'slt',43:'sltu',45:'daddu',47:'dsubu',56:'dsll',58:'dsrl',59:'dsra',60:'dsll32',62:'dsrl32',63:'dsra32'}
def dis(x,pc):
    o=x>>26;s,t,d,h=R[x>>21&31],R[x>>16&31],R[x>>11&31],x>>6&31;i=x&0xffff;si=i-65536 if i>>15 else i
    if x==0:return 'nop'
    if o==0:
        f=x&63;n=S.get(f,'sp%d'%f)
        return f'{n} {d},{t},{h}' if f in(0,2,3,56,58,59,60,62,63) else f'{n} {d},{s},{t}'
    if o in(2,3):return ('j' if o==2 else 'jal')+' %x'%((pc&0xf0000000)|(x&0x3ffffff)*4)
    if o in(4,5,20,21):return {4:'beq',5:'bne',20:'beql',21:'bnel'}[o]+f' {s},{t},{pc+4+si*4:x}'
    if o in(6,7,22,23):return {6:'blez',7:'bgtz',22:'blezl',23:'bgtzl'}[o]+f' {s},{pc+4+si*4:x}'
    if o==1:return f'bcond{x>>16&31} {s},{pc+4+si*4:x}'
    if o==15:return f'lui {t},{i:x}'
    if o in I:return f'{I[o]} {t},{s},{si:#x}'
    if o in M:return f'{M[o]} {t},{si:#x}({s})'
    return '.word %08x'%x
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read();v,f,a,b=[int(z,16) for z in sys.argv[2:6]]
    for p in range(a,b,4):print('%x: %s'%(p,dis(struct.unpack_from('<I',d,p-v+f)[0],p)))
