"""Mission banners of GunBullet and GunBarl: 256x16 4-bit pictures, LZ packed (gunlz) inside GAME01.BIN / GAME02.BIN.
The US discs hold Namco's English versions in the same format, colours and stage order (one program per stage)."""
import glob,os,re,struct,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path.insert(0,'tools')
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np, gunlz
def pix(u):m=np.frombuffer(bytes(u),np.uint8);i=np.empty(4096,np.uint8);i[0::2]=m&15;i[1::2]=m>>4;return i.reshape(16,256)
def raw(i):i=i.reshape(-1);return (i[0::2]|i[1::2]<<4).astype(np.uint8).tobytes()
def blocks(b):
    a=np.frombuffer(b[:len(b)//4*4],'<u4');r={}
    for q in np.nonzero(a==0x800)[0].tolist():
        try:u=gunlz.unlz(b,q*4)
        except Exception:continue
        u=u[0] if isinstance(u,tuple) else u
        if u and len(u)==0x800:
            i=pix(u)
            if i.max()<=6 and i.any():r[q*4]=i
    return r
def mend(i):
    """Namco's "OF" and "TYPE THE" reuse cells made for "FOR", whose letters sit one pixel to the left; that leaves the left edge of
    a missing letter as a stray upright line. Clear it where nothing follows it."""
    i=i.copy()
    for y in(0,8):
        c=i[y:y+8].reshape(8,32,8)
        for x in range(31):
            edge=np.isin(c[1:6,x,7],(2,4)).all();nxt=c[:,x+1]
            if edge and not np.isin(nxt[:,0],(2,4)).any():c[:,x,7]=0
        i[y:y+8]=c.reshape(8,256)
    return i
def us(game):
    """banners of the US disc in stage order: [(stage, number in stage, picture)]"""
    o=[]
    for f in sorted(glob.glob(f'work/{game}/**/STAGE*.PRG',recursive=True),key=os.path.basename):
        st=int(re.sub(r'\D','',os.path.basename(f)));o+=[(st,k,i) for k,(p,i) in enumerate(sorted(blocks(open(f,'rb').read()).items()))]
    o=[(a,b,mend(i)) for a,b,i in o]
    if game=='pb1':
        first=o[0][2];o=[x for x in o if x[0]==1 or not np.array_equal(x[2],first)]          # 22 unused stages repeat stage 1
        a=[x for x in o if x[0]==45];b=[x for x in o if x[0]==47];n=next(k for k,x in enumerate(o) if x[0]==45);o=[x for x in o if x[0] not in(45,47)];o[n:n]=b+a  # the Japanese program has 47 first
    return o
def letters(U):
    """8x8 cells of the US banner letters, taken from banners whose wording is known"""
    K={}
    for st,k,rows in((1,0,("PROTECT DR.DAN AND DR.DON","FROM THE HUNGRY PIRANHAS.")),(8,0,("SHOOT EACH METEORITE","BEFORE THEY REACH THE EARTH.")),(2,0,("SHOOT 15 TARGETS OR MORE.",)),(4,1,("SHOOT 24 TARGETS OR MORE.",)),(2,1,("SHOOT 20 TARGETS OR MORE.",)),(5,0,("SHOOT THE CAR 40 TIMES.",)),(27,0,("SHOOT 1 APPLE.",))):
        i=next(x[2] for x in U if x[0]==st and x[1]==k)
        for y,t in zip((0,8),rows):
            c=i[y:y+8].reshape(8,32,8).transpose(1,0,2);a=next(n for n in range(32) if c[n].any())
            for n,ch in enumerate(t):
                g=c[a+n];assert g.any()==(ch!=' '),(t,ch);g=np.where(g>2,g-2,g)
                K.setdefault(ch,g)
    return K
def compose(K,rows):
    """rows of (text, red) pieces in the US letters, centred"""
    o=np.zeros((16,256),np.uint8)
    for y,r in zip((0,8),rows):
        x=(32-sum(len(t) for t,_ in r))//2*8
        for t,red in r:
            for ch in t:
                g=K[ch];o[y:y+8,x:x+8]=np.where(g>0,g+2*red,0);x+=8
    return o
def pairs(prog):
    jp=open(f'work/jp/PROGBIN/{prog}.BIN','rb').read();J=blocks(jp);U=us('pb1' if prog=='GAME01' else 'pb2');E=[x[2] for x in U]
    if prog=='GAME01':E.append(compose(letters(U),([("ENTER YOUR NAME",0)],[("IN ",0),("10 SECONDS",1),(".",0)])))
    assert len(E)==len(J),(prog,len(E),len(J));return jp,J,dict(zip(sorted(J),E))
def table(a,o):
    """offset table (u32 count, u32 offsets from the table) of the stage whose banner starts at o"""
    for t in range(o-8,max(0,o-0x4000),-4):
        m=int(a[t//4])
        if 1<=m<=16 and a[t//4+1]==4*(m+1) and o-t in a[t//4+1:t//4+1+m].tolist():return t,m
    raise ValueError(hex(o))
def close_up(d,jp,a,z,t,m,out=()):
    """write a stage's banners one after another, leaving out those in `out`; returns (first free byte, end of the stage's space)"""
    old=a[t//4+1:t//4+1+m].tolist();u=sorted(set(old));e=gunlz.unlz(jp,t+u[-1])[1];p=t+u[0];new={}
    d[p:e]=bytes(e-p)
    for x in u:
        if t+x in out:new[x]=out[t+x]-t;continue
        b=z[t+x];assert p+len(b)<=e,(hex(t),'full');d[p:p+len(b)]=b;new[x]=p-t;p+=len(b)+(-len(b)%4)
    struct.pack_into(f'<{m}I',d,t+4,*[new[x] for x in old]);return p,e
def main():
    for prog in('GAME01','GAME02'):
        jp,J,E=pairs(prog);out=f'build/files/PROGBIN/{prog}.BIN';d=bytearray(open(out,'rb').read());a=np.frombuffer(jp[:len(jp)//4*4],'<u4').astype(np.int64);cache={}
        for e in E.values():
            if e.tobytes() not in cache:cache[e.tobytes()]=gunlz.pack(raw(e))
        z={o:cache[e.tobytes()] for o,e in E.items()};room={o:gunlz.unlz(jp,o)[1]-o for o in J};where={o:o for o in J}
        for o in J:assert d[o:o+room[o]]==jp[o:o+room[o]],hex(o)
        S={}
        for o in sorted(J):S.setdefault(table(a,o),[]).append(o)
        tight=[k for k,v in S.items() if any(len(z[o])>room[o] for o in v)];lend=[]
        size=lambda v:sum(len(z[o])+(-len(z[o])%4) for o in v)
        spare={k:max(v)+room[max(v)]-min(v)-size(v) for k,v in S.items()}
        for k,v in S.items():
            if k in tight:continue
            for o in v:d[o:o+room[o]]=z[o]+bytes(room[o]-len(z[o]))
        for k in tight:
            v=S[k];mv={}
            if spare[k]<0:
                o=min(v,key=lambda q:len(z[q]));q=min((q for q in S if q not in tight and q not in lend and q[0]>k[0] and spare[q]>=len(z[o])+8),key=lambda q:q[0]);lend.append(q)
                p,e=close_up(d,jp,a,z,*q);assert p+len(z[o])<=e;d[p:p+len(z[o])]=z[o];mv[o]=p
            close_up(d,jp,a,z,*k,out=mv)
        # read everything back through the tables, as the game does
        n=0
        for (t,m),v in S.items():
            for old,new in zip(struct.unpack_from(f'<{m}I',jp,t+4),struct.unpack_from(f'<{m}I',d,t+4)):
                assert gunlz.unlz(bytes(d[t+new:t+new+0x1000]),0)[0]==raw(E[t+old]);n+=1
        used=set()
        for (t,m),v in S.items():used.update(range(t,max(v)+room[max(v)]))
        orig=open(out,'rb').read();diff=np.nonzero(np.frombuffer(bytes(d),np.uint8)!=np.frombuffer(orig,np.uint8))[0].tolist();assert len(d)==len(orig) and set(diff)<=used
        open(out,'wb').write(d);print(prog,len(E),'banners in',len(S),'stages; table entries checked',n,'; stages closed up',len(tight),', banners moved',len(lend))
if __name__=='__main__':main()
