"""Put the US discs' menu, button and HUD pictures into the GunBullet and GunBarl files.

Every picture keeps the Japanese TIM header (size, VRAM position, palette position); only pixels and
colours change. Archives are rebuilt and must not exceed the original length. Writes build/files/G?DATA/...
Needs work/pairs.pkl (made by gunpairs.py). gunart.py [--sheet] also draws build/gunart_*.png.
"""
import os,sys,struct,pickle
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R);sys.path.insert(0,'tools')
from gunlz import table,leaves,unlz,tim,pack as lz
from gunpairs import tree,load,hdr
# ---- pictures that stay Japanese-disc versions: {(game,file): paths or None for the whole file}
hw=lambda *a:{(i,) if isinstance(i,int) else i for i in a}
KEEP={('1','STGCOM.BIN'):{(0,34)},('1','STGDAT00.BIN'):None,                                  # GUNCON2, logo animation (brand.py does it)
 ('1','OPT_OBJ.BIN'):hw(106,107),('1','SB_OBJ.BIN'):hw(58,59,118,119,121),('1','TM_OBJ.BIN'):hw(58,59,113,114),('1','TN_OBJ.BIN'):hw(58,59,114,115),
 ('2','TITLE.BIN'):None,('2','STGCOM.BIN'):{(0,34),(1,54)},          # title (brand.py does it), GUNCON2, game font
 ('2','JINTORI.BIN'):{(0,i) for i in(32,33,34,37,38)},('2','SELTEAM.BIN'):None,('2','SELTNMT.BIN'):None, # hardware drawings
 ('2','OPTCHR.BIN'):{(0,i) for i in(15,17,24,25,52,53)},('2','SELCOM.BIN'):{(0,24)},('2','STGDAT76.BIN'):{(5,5)},
 ('2','THMCOM.BIN'):{(0,22),(0,26),(0,30),(0,31),(0,15)},('2','THMOPEN.BIN'):None,('2','THMDAN.BIN'):None,
 ('2','STGDAT14.BIN'):None,('2','STGDAT30.BIN'):None,('2','STGDAT17.BIN'):None,('2','STGDAT67.BIN'):None,('2','STGDAT80.BIN'):None}   # pub backdrops, 1PLAYER signs, MISS
def parts(b):
    """(mode, clut offset or 0, colours, pixel offset, words wide, high)"""
    f,=struct.unpack_from('<I',b,4);p=8;c=n=0
    if f&8:l,_,_,w,h=struct.unpack_from('<IHHHH',b,p);c=p+12;n=w*h;p+=l
    _,_,_,w,h=struct.unpack_from('<IHHHH',b,p);return f&3,c,n,p+12,w,h
def pal(b):m,c,n,*_=parts(b);return np.frombuffer(b,'<u2',n,c)
def idx(b):
    m,_,_,p,w,h=parts(b);a=np.frombuffer(b,np.uint8,2*w*h,p).reshape(h,2*w)
    return np.stack([a&15,a>>4],2).reshape(h,4*w) if m==0 else a
def setidx(b,i):
    m,_,_,p,w,h=parts(b);i=i.astype(np.uint8)
    if m==0:i=i[:,::2]|i[:,1::2]<<4
    assert i.shape==(h,2*w);return b[:p]+i.tobytes()+b[p+2*w*h:]
def fit(b,rgb):
    """indices into b's own first palette nearest to an RGB picture; pure black becomes the see-through colour"""
    q=pal(b)[:16].astype(int);P=np.stack([(q>>s&31)<<3 for s in(0,5,10)],1);z=np.nonzero(q==0)[0]
    used=np.unique(idx(b));ok=np.zeros(16,bool);ok[used]=1
    D=((rgb[:,:,None].astype(int)-P)**2).sum(3)+np.where(ok,0,10**7);i=D.argmin(2)
    if len(z):i[(rgb==0).all(2)]=z[0]
    return i
def ink(a):m=a.max(2)>60;x=np.nonzero(m.any(0))[0];y=np.nonzero(m.any(1))[0];return a[y[0]:y[-1]+1,x[0]:x[-1]+1]
def squash(a,w):return a if a.shape[1]<=w else np.asarray(Image.fromarray(a).resize((w,a.shape[0]),Image.LANCZOS))
def place(o,a,x0,y0,x1,y1,al='c'):
    """clear the box and put a's ink in it"""
    a=squash(ink(a),x1-x0-1);assert a.shape[0]<=y1-y0,(a.shape,y0,y1);o[y0:y1,x0:x1]=0
    x=x0 if al=='l' else x1-a.shape[1] if al=='r' else (x0+x1-a.shape[1])//2;y=(y0+y1-a.shape[0]+1)//2;o[y:y+a.shape[0],x:x+a.shape[1]]=a
class US:
    """pictures by (game,file,path), read from the pairs"""
    def __init__(s,A):s.A={(r[0],r[1],r[2]):r for r in A}
    def __call__(s,g,f,*p):return tim(s.A[g,f,p][7])
    def jp(s,g,f,*p):return tim(s.A[g,f,p][6])
def letters(u,t):
    F=u('2','STGCOM.BIN',1,54);o=[]
    for c in t:
        o.append(np.zeros((16,4,3),np.uint8) if c==' ' else F[120:136,8*(ord(c)-65):][:,:8] if c<='Z' else F[136:152,8*(ord(c)-97):][:,:8])
    return np.hstack(o)
def words(u,g):
    """sheet of numbers, labels and units (first 200 rows are laid out alike in both games)"""
    o=u('2','STGCOM.BIN',0,30).copy()
    if g=='1':
        o=o[:200];s=u('1','STGCOM.BIN',0,30);miss=s[64:80,0:48]
        place(o,miss,160,32,208,48,'l')
        for x,(a,b) in zip((0,48,96,144,192),((0,48),(52,92),(98,146),(150,186),(194,256))):place(o,s[64:80,a:b],x,64,x+48,80)
    sh=u('2','STGCOM.BIN',0,31);j=u.jp('2','STGCOM.BIN',0,30);hit=o[96:112,0:16].copy()
    o[96:112,32:48]=0;place(o,sh[64:80,32:48],32,96,48,112)                                          # PTS, clearer than the US 'Poi-nt(s)'
    place(o,letters(u,'SAVE'),80,96,112,112)                                                        # mamore
    for x in(128,144):o[96:112,x:x+16]=hit                                                          # hon, tsu
    o[64:80,240:256]=hit                                                                            # dai
    place(o,letters(u,'LIFE'),176,128,224,144);place(o,letters(u,'WORD'),224,128,256,144)
    o[152:160,0:62]=o[160:168,0:62]                                                                              # "1 LIFE LOST" over the Japanese small print
    return o
def units(u,g):
    o=u('2','STGCOM.BIN',0,31).copy();hit=o[64:80,0:16].copy()
    if g=='1':o[32:64,:140]=0
    o[64:80,80:96]=hit;o[64:80,112:128]=hit
    place(o,letters(u,'Credits'),0,0,96,16);o[0:16,126:164]=0
    return o
def label(b,rgb_us,rows):
    o=tim(b).copy();o[:rows]=rgb_us[:rows];return o
SKIP=[('1', 'SELECT.BIN', 70), ('1', 'STGCOM.BIN', 32), ('2', 'SELCOM.BIN', 16), ('2', 'STGCOM.BIN', 32)]
PAUSE={34:'GUNCON 2',35:'CONTROLLER',36:'To CONTINUE playing,',37:'On a Controller: Press Start',38:'On a GunCon 2: Press Pause',39:'To EXIT game,',40:'Press and hold A and B, and',41:'shoot.',42:'Press and hold \0, and'}
def pauseline(k,like):
    """a pause screen line, centred in a picture of like's size; \0 = the Cross button. The game draws lines 40-42 8 pixels left of centre"""
    h,w=like.shape[:2];f=ImageFont.truetype('C:/Windows/Fonts/Lato-Bold.ttf',14);z=13;T=PAUSE[k].split('\0');L=[f.getlength(t) for t in T];n=round(sum(L)+z*(len(T)-1))
    x=(w-n)//2+(8 if k>39 else 0);assert x>0 and x+n<w,(k,x,n,w);m=Image.new('L',(w,h));d=ImageDraw.Draw(m)
    for t,l in zip(T,L):
        d.text((round(x),12),t,font=f,fill=255,anchor='ls');x+=l
        if t is T[0] and len(T)>1:
            q=Image.new('L',(z*8,z*8));e=ImageDraw.Draw(q);e.ellipse((4,4,z*8-5,z*8-5),outline=255,width=11);r=z*4;c=25
            for v in(1,-1):e.line((r-c,r-c*v,r+c,r+c*v),fill=255,width=12)
            m.paste(q.resize((z,z),Image.LANCZOS),(round(x),1));x+=z
    return np.repeat(np.asarray(m)[...,None],3,2)
def specials(u):
    """{(game,file,path): picture}; stored with the Japanese palette"""
    S={}
    for g,f,p in(('1','STGCOM.BIN',(0,30)),('1','SELECT.BIN',(0,68)),('2','STGCOM.BIN',(0,30)),('2','SELCOM.BIN',(0,14)),('2','THMCOM.BIN',(0,14))):S[g,f,p]=words(u,g)
    for g,f,p in(('1','STGCOM.BIN',(0,31)),('1','SELECT.BIN',(0,69)),('2','STGCOM.BIN',(0,31)),('2','SELCOM.BIN',(0,15)),('2','THMMAP.BIN',(0,33))):S[g,f,p]=units(u,g)
    # skip prompt: the game joins "botan de" (0-48) or "hikigane de" (48-80) with "hayaokuri dekimasu" (80-160)
    s=u('2','STGCOM.BIN',0,32);o=s.copy();o[56:72]=0;sh=u('2','STGCOM.BIN',0,46)[:,:48]
    place(o,s[56:72,48:95],0,56,48,72,'r');place(o,sh,48,56,80,72,'r');place(o,s[56:72,95:144],80,56,160,72,'c')      # centred: the cell is drawn centred under "Button"
    # continue prompt: the game draws columns 0-104 as the first line and 104-176 as the second, each centred
    c=ink(o[40:56,100:192]).copy();q=ink(o[40:56,:96]).copy();o[40:56,:192]=0;place(o,q,1,40,103,56,'c');place(o,c,105,40,175,56,'c')
    for g,f,k in SKIP:S[g,f,(0,k)]=o
    # pause screen, one font and size for every line; GunBullet has the two PAUSE lines the other way round. GunBalina's stages copy GunBarl's
    for g,f,d in(('1','STGCOM.BIN',0),('1','SELECT.BIN',46),('2','STGCOM.BIN',0)):
        for i in range(34,43):S[g,f,(0,i+d)]=pauseline({37:38,38:37}.get(i,i) if g=='1' else i,u.jp(g,'STGCOM.BIN',0,i) if i>34 else np.zeros((16,96,3),np.uint8))
        if g=='1':S[g,f,(0,37+d)]=np.asarray(Image.fromarray(pauseline(38,np.zeros((16,240,3),np.uint8))).resize((192,16),Image.LANCZOS))   # the game draws this one 240 wide
    t=np.zeros((16,32,3),np.uint8);place(t,u('1','STGCOM.BIN',2,9)[:,:38],0,0,32,16);S['1','STGCOM.BIN',(2,9)]=t
    S['1','STGCOM.BIN',(2,12)]=u('2','STGCOM.BIN',2,12)
    S['1','STGDAT50.BIN',(3,2)]=u('2','STGDAT76.BIN',3,2)
    # number gaps: "dai _ taan", "nokori _ taan", "dai _ shiai", "ato _ suteeji"
    def gap(f,k,l,r,xl,xr):
        s=u('2',f,0,k);o=np.zeros_like(u.jp('2',f,0,k));h=o.shape[0]
        if l:place(o,np.hstack([np.pad(s[:,a:b],((0,0),(0,1),(0,0))) for a,b in l]),0,0,xl,h,'l')
        if not l:o[:]=0
        if r:place(o,s[:,r[0]:r[1]],xr,0,o.shape[1],h,'l')
        S['2',f,(0,k)]=o
    global GAP;gap('JINTORI.BIN',17,*GAP[0]);gap('JINTORI.BIN',18,*GAP[1]);gap('SELVS.BIN',2,*GAP[2]);gap('SELVS.BIN',3,*GAP[3])
    for i in range(21,25):S['2','JINTORI.BIN',(0,i)]=u('2','JINTORI.BIN',0,i)[:,4:124]
    for f,k in(('OPT_OBJ.BIN',82),('SB_OBJ.BIN',57),('TM_OBJ.BIN',57),('TN_OBJ.BIN',57)):
        b=u.A['1',f,(k,)][6];S['1',f,(k,)]=label(b,u('1',f,k),14)
    o=u.jp('1','OPT_OBJ.BIN',80).copy();bg=np.array(o[4,2]);w=ImageFont.truetype('C:/Windows/Fonts/ArchivoNarrow-Bold.ttf',11)
    m=Image.new('L',(80,20));ImageDraw.Draw(m).text((2,2),'INITIALIZE',font=w,fill=255);m=np.asarray(m);y=np.nonzero(m.any(1))[0];x=np.nonzero(m.any(0))[0];m=m[y[0]:y[-1]+1,x[0]:x[-1]+1]
    m=np.asarray(Image.fromarray(m).resize((min(42,m.shape[1]),m.shape[0]),Image.LANCZOS));o[3:12,3:45]=bg;yy=3+(9-m.shape[0])//2;xx=(48-m.shape[1])//2
    o[yy:yy+m.shape[0],xx:xx+m.shape[1]]=(bg*(1-m[...,None]/255.)).astype(np.uint8);S['1','OPT_OBJ.BIN',(80,)]=o
    # "Shoot to choose!" and the exit question were never translated in one of the two US games; borrow them from the other
    S['1','STGCOM.BIN',(0,46)]=S['1','SELECT.BIN',(0,92)]=u('2','STGCOM.BIN',0,46);S['2','STGCOM.BIN',(0,43)]=u('1','STGCOM.BIN',0,43)
    o=u('1','SELECT.BIN',0,75).copy();c=ink(o[150:178,70:136]).copy();o[150:178,70:136]=0;o[168:168+len(c),76:76+c.shape[1]]=c;S['1','SELECT.BIN',(0,76)]=o   # CIVILIAN on the captions' row (US pictures are numbered one lower)
    for f,a,b in(('SB_OBJ.BIN',136,137),('TM_OBJ.BIN',132,133),('TN_OBJ.BIN',133,134)):                # US 'Calibraing' typo: use the options file's picture
        for k,s in((a,178),(b,179)):S['1',f,(k,)]=u('1','OPT_OBJ.BIN',s)
    import gamefont;gamefont.add(S,u)
    return S
# (left letter columns, right word columns, left width, right start)
GAP=[[((4,18),(59,74)),None,22,74],[(),(48,64),23,42],[((2,12),(39,49)),None,16,50],[(),(41,64),16,34]]
def compose(job):
    g,n,jp,us=job;A=[r for r in PAIRS if r[0]==g and r[1]==n];u=US(PAIRS);S=specials(u);d=open(jp,'rb').read();new={};log=[]
    keep=KEEP.get((g,n),set());al0=load(jp);raw={}
    if n in('SELECT.BIN','SELCOM.BIN'):
        raw={r[2]:r[7] for r in A if not r[5] and len(r[6])==1452}
        if g=='1':raw.update({(3,k):u.A['2','SELCOM.BIN',(2,k)][7] for k in(3,8)})                    # "Press Start!" instead of "Press the button"
        raw={k:struct.pack('<3I',2,12,1420)+v[12:1420]+v[struct.unpack_from('<I',v,8)[0]:][:32] for k,v in raw.items()}
    if g=='1' and n=='SELECT.BIN':                                                                  # the US file lacks picture 0.92; the rest match by VRAM position
        U=load(us);by={hdr(v[3]):v[3] for k,v in U.items() if hdr(v[3])};A=[(*r[:7],by.get(r[5]),r[5] if r[5] in by else None) for r in A if r[5]]
    done={r[2] for r in A}
    for k,v in al0.items():                                                                          # pictures both discs share that still hold Japanese
        if (g,n,k) in S and k not in done:A.append((g,n,k,v[0],0,hdr(v[3]),v[3],None,None))
    for k,v in raw.items():                                                                          # 88x32 buttons without a TIM header: 12-byte table, pixels, 16 colours
        z,_,_,b=al0[k];assert b[:12]==v[:12] and len(b)==len(v)==1452;new[k]=(z,v);log.append((k,'US'))
    for _,_,k,z,_,H,b,ub,UH in A:
        if (g,n,k) in S:
            o=S[g,n,k];assert o.shape==tim(b).shape,(g,n,k,o.shape,tim(b).shape);new[k]=(z,setidx(b,fit(b,o)));log.append((k,'redrawn'));continue
        if not H or keep is None or k in keep:continue
        if g=='1' and n=='SELECT.BIN' and k in((0,0),(0,80)):continue
        if not ub or H[0]!=UH[0] or H[2][2:]!=UH[2][2:]:log.append((k,'left as is'));continue
        t=tim(b);v=tim(ub)
        if (t==v).all():continue
        q=bytearray(setidx(b,idx(ub)));m,c,cn,*_=parts(b);m2,c2,cn2,*_=parts(ub);w=2*min(cn,cn2);q[c:c+w]=ub[c2:c2+w]
        if (n,k)==('OPT_OBJ.BIN',(224,)):assert q[c:c+2]==b'\xe0\3';q[c:c+2]=b'\0\0'                    # this US label has a green backdrop
        q=bytes(q);assert (n,k)==('OPT_OBJ.BIN',(224,)) or (tim(q)==v).all(),(n,k);new[k]=(z,q);log.append((k,'US'))
    # palettes used by more than one picture: an unchanged picture must not lose its colours
    al={k:v[3] for k,v in load(jp).items()}
    for k in list(new):
        b=al[k]; q=new[k][1]
        if k in raw:continue
        if pal(b).tobytes()==pal(q).tobytes():continue
        c=hdr(b)[1]
        for k2,b2 in al.items():
            h2=hdr(b2)
            if k2 not in new and h2 and h2[1] and h2[1][:2]==c[:2] and pal(b2)[:16].tobytes()==pal(b)[:16].tobytes():
                if hdr(b)[0]==0:
                    f=setidx(b,fit(b,tim(q)));e=np.abs(tim(f).astype(int)-tim(q)).max();new[k]=(new[k][0],f);log.append((k,f'palette shared with {k2}, refit err {e}'))
                else:log.append((k,f'8-bit palette shared with {k2}'))
                break
    def build(s,e,path):
        t=table(d,s,e)
        if t is None:
            if path not in new:return d[s:e]
            z,b=new[path]
            if not z:assert len(b)==e-s;return b
            c=lz(b);assert unlz(c,0)[0]==b;return c+b'\0'*(-len(c)%4)
        o=[];off=[];pos=t[0]
        for i,a in enumerate(t):
            f=s+(t[i+1] if i+1<len(t) else e-s);off.append(pos);c=build(s+a,f,path+(i,)) if f>s+a else b'';o.append(c);pos+=len(c)
        return struct.pack('<I',len(t))+struct.pack('<%dI'%len(t),*off)+d[s+4+4*len(t):s+t[0]]+b''.join(o)
    keepnew=dict(new);new.clear();assert build(0,len(d),())==d,n;new.update(keepnew)
    r=build(0,len(d),())
    chk={p:(unlz(r,s) or (r[s:e],))[0] for p,s,e in leaves(r)};assert chk.keys()==al.keys()
    for k in al:assert chk[k]==(new[k][1] if k in new else al[k]),(n,k)
    if '--sheet' in sys.argv:pickle.dump([(k,al[k],new[k][1]) for k in sorted(new)],open(f'work/art_{g}_{n}.pkl','wb'))
    if new and len(r)<=len(d):
        p='build/files/'+jp.split('work/jp/')[1];os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(r.ljust(len(d),b'\0'))
    return g,n,len(new),len(d),len(r),log
PAIRS=pickle.load(open('work/pairs.pkl','rb')) if os.path.exists('work/pairs.pkl') else []
def main():
    J={g:tree(f'work/jp/G{g}DATA') for g in'12'};U={g:tree(f'work/pb{g}') for g in'12'};jobs=[]
    for g,n in dict.fromkeys((r[0],r[1]) for r in PAIRS):jobs.append((g,n,J[g][n],U[g].get(n) or U[g].get(n.replace('STGDAT','STAGE'))))
    bad=0
    with ProcessPoolExecutor(6) as ex:
        for g,n,c,a,b,log in ex.map(compose,jobs):
            o=[l for l in log if l[1]!='US'];bad+=b>a;print(g,n,'pictures',c,'size',a,'->',b,'TOO LONG' if b>a else '',' '.join(f"{'.'.join(map(str,k))}:{t}" for k,t in o if t!='redrawn'))
    if bad:sys.exit('some files too long')
if __name__=='__main__':main()
