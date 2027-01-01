"""GunBullet Training/Data and GunBarl memory card pictures (second packed format, see mcfmt/mctab): US pictures into
build/files/PROGBIN/GAME01.BIN and GAME02.BIN, inside the space the Japanese ones used. Runs after messages.py and progart.py."""
import difflib,os,struct,sys
from concurrent.futures import ProcessPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));sys.path.insert(0,R+'/tools')
import mcfmt,mctab
B=0x450200
KEEP={0x63cc30}                                   # drawing of the GunCon 2 and DualShock 2: right for the PS2 as it is
PAL={0x632d40:(512,499),0x63dc50:(368,247),0x63ff30:(368,251),0x63ff50:(368,252)}      # colours that differ on the US disc
TWIN=(0x661620,0x5e6270)                          # the same background twice; both uses share the second, the first makes room
MOVE={'GAME01':{0x5f65a0:0x661620,0x62ce60:0x661620+9104,0x629540:0x5f65a0},'GAME02':{0x597e40:0x597f90,0x597f90:0x598280,0x598280:0x597e40}}
def pairs(prog,us):
    J=mctab.jp(prog);U,base=mctab.us(R+'/work/'+us);jk,uk=list(J),list(U);r={}
    for a,b,c in difflib.SequenceMatcher(None,[J[k][:4] for k in jk],[U[k][:4] for k in uk],autojunk=False).get_matching_blocks():
        for i in range(c):
            x,y=J[jk[a+i]],U[uk[b+i]]
            if x[5]!=y[5] and x[4] not in KEEP:assert r.setdefault(x[4],y[5])==y[5]
    return r
def main():
    for prog,srcs in(('GAME01',('pb1/PRG/TRA.PRG','pb1/PRG/SAVE.PRG')),('GAME02',('pb2/PRG/MEMCARD.PRG',))):
        jp=open(f'{R}/work/jp/PROGBIN/{prog}.BIN','rb').read();out=f'{R}/build/files/PROGBIN/{prog}.BIN';d=bytearray(open(out,'rb').read());J=mctab.jp(prog);new={}
        for s in srcs:new.update(pairs(prog,s))
        with ProcessPoolExecutor(6) as ex:Z=dict(zip(new,ex.map(mcfmt.pack,new.values())))
        size={x[4]:x[6]+(-x[6]%16) for x in J.values()};mv=MOVE[prog];free={o:size[o] for o in new}      # slot = packed length rounded up to 16
        if prog=='GAME01':
            a,b=TWIN;A,C=[next(x for x in J.values() if x[4]==o) for o in TWIN];assert A[5]==C[5] and A[2:4]==C[2:4];free[a]=size[a]
            for k,x in J.items():
                if x[4]==a:struct.pack_into('<I',d,k+8,b+B)
        for o,n in free.items():assert d[o:o+n]==jp[o:o+n],hex(o);d[o:o+n]=bytes(n)
        used=[]
        for o,z in Z.items():
            t=mv.get(o,o);h=next(f for f in free if f<=t<f+free[f]);assert t%16==0 and t+len(z)<=h+free[h],(hex(o),len(z));used.append((t,t+len(z)));d[t:t+len(z)]=z
            for k,x in J.items():
                if x[4]==o:struct.pack_into('<I',d,k+8,t+B)
        used.sort();assert all(a[1]<=b[0] for a,b in zip(used,used[1:]))
        if prog=='GAME01':
            u=open(R+'/work/pb1/PRG/TRA.PRG','rb').read();_,base=mctab.us(R+'/work/pb1/PRG/TRA.PRG');U,_=mctab.us(R+'/work/pb1/PRG/TRA.PRG')
            for o,(x,y) in PAL.items():
                q={u[p-base:p-base+32] for a in range(min(U)-0x600,max(U)+0x600,2) for X,Y,w,h,p in[struct.unpack_from('<4HI',u,a)] if (X,Y,w,h)==(x,y,16,1) and 0<=p-base<len(u)-32}
                assert len(q)==1,(hex(o),len(q));d[o:o+32]=q.pop()
        N=mctab.read(bytes(d),mctab.entries(d,B,B+len(d)),B);assert list(N)==list(J)
        for k,x in J.items():assert N[k][5]==new.get(x[4],x[5]) and N[k][:4]==x[:4],hex(k)
        assert len(d)==len(jp);open(out,'wb').write(d);print(prog,len(new),'pictures;',len(J),'table entries read back correctly')
if __name__=='__main__':main()
